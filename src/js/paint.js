/* ============================================================
   THE PAINTER
   Draws the 3D world with the graphics chip (WebGL2). A frame is one
   list of numbers: a header (camera, light, weather), then batches of
   things (model, how many, where), poses of people and animals,
   effects (smoke, glows, flames) and signs. No outside library.
   ============================================================ */
const HEAD = 96, INST = 12, FX = 12, SIGN = 12, BONES = 8, POSE = BONES * 8, WORLD = 112;        // floats per entry; WORLD = width of the ground map in meters

// Must not use anything from outside: a copy of its text also runs in a worker, see Stage.
// pre: first find out what is in front (chips by Apple do that by themselves). soft: for weak chips; draws a smaller picture, then smooths the edges and sharpens it while it is made bigger
// q: 0 to 2, how fine the light is. n: dots of the shadow map. gl: when the canvas was already asked
function Painter(canvas, { pre = false, soft = false, q = 2, n = 2048, gl = null } = {}) {
  gl ||= canvas.getContext('webgl2', { alpha: false, antialias: !soft, depth: true, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); if (!gl) return null;
  const COMMON = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DShadow; precision highp sampler2DArray;
layout(std140) uniform Frame { vec4 F[24]; mat4 VP, SM; vec4 G[4]; };
#define uCam F[0].xyz
#define uTime F[1].w
#define uSun F[2].xyz
#define uSunCol F[3].rgb
#define uNight F[3].w
#define uSky F[4].rgb
#define uDust F[4].w
#define uGnd F[5].rgb
#define uFogD F[5].w
#define uFogCol F[6].rgb
#define uFireCol F[7].rgb
#define uFire F[7].w
#define uFireY F[8].x
#define uRing F[8].y
#define uSoft F[8].z
#define uHeat F[8].w
#define uWind F[9].xy
#define uStorm F[9].w
#define uExpo F[10].z
#define uSatur F[10].w
#define uVig F[11].w
#define uGrade F[13].rgb
#define uContr F[13].w
#define uRes G[0].xy
#define uDpr G[0].z
const float WORLD = 112.;
#define DETAIL_N 256.       // width of one detail picture, see detail.js
`, LIGHT = `
uniform sampler2DShadow uShade; uniform sampler2DArray uDetail; uniform sampler2D uGround, uPolar, uPeaks;
float grain() { return fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); }
float sunShadow(vec3 P, vec3 N) {
  vec3 q = P + N * G[1].x; vec4 s = SM * vec4(q, 1.); vec3 c = s.xyz * .5 + .5; if (any(greaterThan(abs(c - .5), vec3(.499)))) return 1.; float t = G[1].y, z = c.z - G[1].z;
#if QUALITY > 1
  float a = grain() * 6.283; vec2 r = vec2(cos(a), sin(a)) * t * 1.7; float v = 0.;
  v += texture(uShade, vec3(c.xy + r, z)) + texture(uShade, vec3(c.xy - r, z)) + texture(uShade, vec3(c.xy + vec2(-r.y, r.x), z)) + texture(uShade, vec3(c.xy + vec2(r.y, -r.x), z)); r *= .45;
  v += texture(uShade, vec3(c.xy + r, z)) + texture(uShade, vec3(c.xy - r, z)); return v / 6.;
#elif QUALITY > 0
  return (texture(uShade, vec3(c.xy + vec2(t, t * .4), z)) + texture(uShade, vec3(c.xy - vec2(t, t * .4), z)) + texture(uShade, vec3(c.xy + vec2(-t * .4, t), z)) + texture(uShade, vec3(c.xy + vec2(t * .4, -t), z))) * .25;
#else
  return texture(uShade, vec3(c.xy, z));
#endif
}
float fireShadow(vec3 P) { float r = length(P.xz); float h = textureLod(uPolar, vec2(atan(P.z, P.x) / 6.2831853, r / 56.), 0.).r; return smoothstep(-.8 - r * .06, .5 + r * .03, P.y - h); }
vec3 litAt(vec3 alb, vec3 N, vec3 P, vec3 V, float ao, float wrap, float spec, float gloss, float sss, float lampAt) {
  float sh = sunShadow(P, N), nl = dot(N, uSun), d = max(0., (nl + wrap) / (1. + wrap)); vec3 sun = uSunCol * d * mix(1., sh, F[2].w);
  vec3 toF = vec3(0., uFireY, 0.) - P; float fd = length(toF); toF /= fd; float fs = fireShadow(P + N * .25), fa = uFire / (1. + fd * fd * .011) * smoothstep(62., 24., fd) * (.16 + .84 * smoothstep(3., 11., length(P.xz))); float fl = max(0., (dot(N, toF) + .3 + wrap * .3) / (1.3 + wrap * .3)); vec3 fire = uFireCol * fa * (fl * fs + .12);
  float up = N.y * .5 + .5; vec3 amb = mix(uGnd, uSky, up) * ao; float lamp = lampAt * smoothstep(6.5, .4, P.y) * (.55 + .45 * abs(N.y)); vec3 c = alb * (sun * mix(1., ao, .35) + amb + fire * mix(1., ao, .6) + vec3(1., .53, .19) * lamp * (.4 + .6 * lamp) * (2.75 - 1.75 * dot(alb, vec3(.333))) * uNight * mix(1., ao, .5));
  if (sss > 0.) { float b = max(0., dot(-V, uSun) * .5 + .5); c += sss * uSunCol * sh * b * b * b * .10; } if (spec > 0.) { vec3 H = normalize(uSun + V); c += spec * uSunCol * sh * pow(max(0., dot(N, H)), gloss) * (.04 + .02 * gloss) * step(0., nl); vec3 H2 = normalize(toF + V); c += spec * uFireCol * fa * fs * pow(max(0., dot(N, H2)), gloss * .6) * (.05 + .02 * gloss); float fr = 1. - max(0., dot(N, V)); fr *= fr; c += uSky * fr * fr * spec * .9 * ao; }
  return c;
}
vec3 lit(vec3 alb, vec3 N, vec3 P, vec3 V, float ao, float wrap, float spec, float gloss, float sss) { return litAt(alb, N, P, V, ao, wrap, spec, gloss, sss, uNight > 0. && P.y < 6.5 ? textureLod(uGround, P.xz / WORLD + .5, 0.).a : 0.); }
float glint(vec2 p, vec3 V) { vec2 g = p * 9., i = floor(g), f = fract(g); float h = fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453), h2 = fract(h * 91.7), h3 = fract(h * 37.3); vec2 q = f - vec2(.25 + .5 * h2, .25 + .5 * h3); float on = pow(max(0., cos((h * 40. + dot(V.xz, vec2(31., 23.)) + V.y * 19.))), 26.); return on * smoothstep(.16, .02, length(q)); }
float glint3(vec3 P, vec3 V) { vec3 g = P * 8., i = floor(g), f = fract(g); float h = fract(sin(dot(i, vec3(127.1, 311.7, 74.7))) * 43758.5453); vec3 q = f - vec3(.3 + .4 * fract(h * 91.7), .3 + .4 * fract(h * 37.3), .3 + .4 * fract(h * 17.9)); float on = pow(max(0., cos((h * 40. + dot(V.xz, vec2(31., 23.)) + V.y * 19.))), 26.); return on * smoothstep(.17, .02, length(q)); }
vec3 fog(vec3 c, vec3 P) {
  vec3 d = P - uCam; float l = length(d), y = max(.5, abs(d.y)) * sign(d.y + 1e-4), h = F[6].w; float x = clamp(d.y * h, -30., 30.), k = exp(-max(0., uCam.y) * h) * (abs(x) < 2e-3 ? 1. - x * .5 : (1. - exp(-x)) / x); float f = 1. - exp(-uFogD * l * clamp(k, 0., 6.));
  float su = max(0., dot(d / l, uSun)); su *= su; vec3 g = uFogCol + uSunCol * .22 * su * su * su; g += uFireCol * uFire * .034 * exp(-length(P.xz) * .11); return mix(c, g, clamp(f, 0., 1.));
}
vec3 tone(vec3 c) {
  c = max(vec3(0.), c * uExpo * .82); c = (c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14); float l = dot(c, vec3(.25, .62, .13)); c = max(vec3(0.), mix(vec3(l), c, uSatur)); c = pow(c, vec3(1. / 2.2)) * uGrade; c = mix(c, c * c * (3. - 2. * c), uContr);
  vec2 q = gl_FragCoord.xy / uRes * 2. - 1.; float iz = F[9].z; if (iz > 0.) { vec2 s = gl_FragCoord.xy / uDpr; float i1 = textureLod(uDetail, vec3(s * .0046, 9.), 0.).b, i2 = textureLod(uDetail, vec3(s * .013 + .4, 9.), 0.).b, e = max(abs(q.x) * .96, abs(q.y)); e = smoothstep(1.32 - iz * .62, 1.42 - iz * .30, e + (i1 - .5) * .42 + (i2 - .5) * .16); c = mix(c, vec3(.74, .88, 1.) * (.42 + .5 * i2 + .25 * i1), e * .8); }
  return c * (1. - uVig * smoothstep(.35, 1.9, dot(q, q))) + (grain() - .5) / 255.;
}
`, THING_V = `
invariant gl_Position;
layout(location=0) in vec3 aPos; layout(location=1) in uvec2 aMat; layout(location=2) in vec3 aNor; layout(location=3) in uint aPart; layout(location=4) in vec4 aCol; layout(location=5) in vec2 aUv;
uniform highp sampler2D uData; uniform int uBase; uniform float uK; uniform int uPose;
#if !defined(SHADOW) && !defined(DEPTH)
out vec3 vPos, vNor, vCol; out vec2 vUv; out vec4 vAux; out float vMat; out vec4 vI2;
#endif
vec4 data(int i) { return texelFetch(uData, ivec2(i & 255, i >> 8), 0); }
vec3 turn(vec4 q, vec3 v) { return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
vec3 unpack(float f) { return vec3(floor(f / 65536.), floor(mod(f, 65536.) / 256.), mod(f, 256.)) / 255.; }
void main() {
  int b = uBase + gl_InstanceID * 3; vec4 i0 = data(b), i1 = data(b + 1), i2 = data(b + 2); vec3 p = aPos * uK, n = aNor; int m = int(aMat.x); vec3 col = aCol.rgb; float ext = aCol.a, grow = i1.y;
#ifdef BONED
  int k = uPose + int(i1.y) * 16 + int(aPart) * 2; vec4 q = data(k), o = data(k + 1); p = turn(q, p * vec3(1., 1., 1.) * o.w) + o.xyz; n = turn(q, n); if (m == 11) col *= unpack(i2.x); else if (m == 12) col *= unpack(i2.y); else if (m == 13) col *= unpack(i2.z); else if (m == 14) col *= unpack(i2.w); grow = 1.;
#else
  if (m == 5) p += n * (i1.z - 1.) * ext * .55 * step(.001, ext);
  if (m == 8 || m == 9) { float w = (m == 8 ? ext : ext * ext * .9), s = uTime * (1.3 + uStorm) + i0.x * .35 + i0.z * .27; float g = length(uWind); vec2 dir = uWind / max(g, .01); float c = cos(-i0.w), sn = sin(-i0.w); dir = vec2(dir.x * c - dir.y * sn, dir.x * sn + dir.y * c); p.xz += dir * w * (.05 * g + .05 * g * sin(s) + .025 * sin(s * 2.7 + p.y * 2.) ) * (1. + uStorm); }
  if (grow < 1.) { float t = grow * 1.22 - float(aPart) / 255.; if (t <= 0.) p = vec3(0., -900., 0.); else { float e = clamp(t / .22, 0., 1.), u = 1. - e; float f = 1. - u * u * u + sin(e * 9.4) * u * u * .22; p.y += (1. - f) * 3.2; p.xz *= mix(1.25, 1., f); } }
#endif
  p *= i1.x; float sq = i2.w;
#ifndef BONED
  if (i2.z < 0.) { float a = cos(i2.z), e = sin(i2.z); p.yz = vec2(p.y * a + p.z * e, p.z * a - p.y * e); n.yz = vec2(n.y * a + n.z * e, n.z * a - n.y * e); }
#endif
#ifndef BONED
  p.y *= 1. + sq; p.xz *= 1. - sq * .4;
#endif
  float c = cos(i0.w), s = sin(i0.w); p = vec3(p.x * c + p.z * s, p.y, p.z * c - p.x * s) + i0.xyz; n = vec3(n.x * c + n.z * s, n.y, n.z * c - n.x * s);
#ifdef SHADOW
  gl_Position = SM * vec4(p, 1.);
#else
  gl_Position = VP * vec4(p, 1.);
#ifndef DEPTH
  vPos = p; vNor = n; vCol = col * col; vUv = aUv / 256.; vAux = vec4(float(aMat.y) / 255., ext, i1.w, i1.z); vMat = float(m); vI2 = i2;
#endif
#endif
}`, THING_F = `
in vec3 vPos, vNor, vCol; in vec2 vUv; in vec4 vAux; in float vMat; in vec4 vI2; out vec4 o;
//                       plain wood  stone brick metal snow  windw fire  cloth pine  ice   coat  coat2 skin  hair  fur   coal  glass straw gold  leaf
const float LAY[21] = float[21](0., 1., 2., 3., 4., 5., 0., 2., 7., 8., 9., 11., 7., 0., 8., 8., 2., 9., 8., 4., 7.);
const float SCA[21] = float[21](1., .62, .5, .6, .55, .4, 1., .5, 1.3, 1.1, .5, 2.2, 2.2, 1., 1.6, 2.4, .9, .4, 1.2, .8, 1.);
const float BUM[21] = float[21](0., .55, .9, 1.1, .35, .5, 0., .6, .5, .8, .3, .5, .35, 0., .6, .42, 1.2, .1, .8, .25, .3);
const float SPE[21] = float[21](0., .12, .12, .08, 1.0, .10, .8, 0., .03, .0, 1.2, .04, .05, .10, .12, .0, .55, 1.2, .05, 1.7, .1);
const float GLO[21] = float[21](8., 14., 12., 10., 34., 26., 60., 8., 8., 8., 60., 8., 8., 16., 14., 8., 30., 70., 8., 42., 12.);
void main() {
  int m = int(vMat + .5); vec3 N = normalize(vNor), V = normalize(uCam - vPos); float ao = vAux.x; if (!gl_FrontFacing && (m == 8 || m == 5 || m == 19 || m == 20 || m == 4)) { N = -N; if (m == 4) ao *= .22; } vec2 uv = m == 5 ? vPos.xz + vPos.y * vec2(.62, .47) : vUv; vec4 d = texture(uDetail, vec3(uv * SCA[m], LAY[m])); 
#if QUALITY > 1
  if (m == 5) d = mix(d, texture(uDetail, vec3(vec2(vPos.x + vPos.z * .8, vPos.y * 1.15) * SCA[5], 5.)), smoothstep(.72, .42, abs(N.y)));
#endif
  vec3 alb = vCol; float k = d.b - .5, bu = BUM[m], cap = 0.;
  if (m == 2 && vAux.y > .5) {                     // mountains: a picture knows their relief; snow lies on everything that is not too steep, bare rock shows its layers
    vec4 q = texture(uPeaks, vUv * .01); vec2 g = q.rg * 2. - 1.; N = normalize(vec3(g.x, sqrt(max(.03, 1. - dot(g, g))), g.y)); ao = q.b; bu = 0.; float w = smoothstep(.35, .65, abs(N.z) / (abs(N.x) + abs(N.z) + .001)); vec3 da = texture(uDetail, vec3(vPos.zy * .035, 2.)).rgb - .5, db = texture(uDetail, vec3(vPos.xy * .035, 2.)).rgb - .5, ds = texture(uDetail, vec3(vPos.xz * .03, 5.)).rgb - .5; float n1 = texture(uDetail, vec3(vPos.xz * .009, 5.)).b - .5, ro = mix(da.b, db.b, w);
    cap = smoothstep(.47, .57, N.y + n1 * .3 + ro * .30 + (.5 - ao) * .16 + smoothstep(14., 1., vPos.y) * .4); N = normalize(N + mix(mix(vec3(0., da.g, da.r), vec3(db.r, db.g, 0.), w) * 1.1, vec3(ds.r, 0., ds.g) * .35, cap)); alb = mix(alb * (.80 + 1.1 * ro) * (.90 + .20 * sin(vPos.y * .55 + n1 * 12.)), vec3(.84, .89, .98), cap); ao = .30 + .70 * ao; k = 0.;
  }
#if QUALITY > 0
  if (bu > 0.) { vec3 dp1 = dFdx(vPos), dp2 = dFdy(vPos); vec2 du1 = dFdx(uv), du2 = dFdy(uv); vec3 T = cross(dp2, N) * du1.x + cross(N, dp1) * du2.x, B = cross(dp2, N) * du1.y + cross(N, dp1) * du2.y; float im = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12)); N = normalize(N + (T * (d.r - .5) + B * (d.g - .5)) * im * bu * 1.6); }
#endif
  if (m == 8 && !gl_FrontFacing) alb *= .62;
  float r = length(vPos.xz), warm = smoothstep(uRing + uSoft, uRing - uSoft, r);
  if (m == 6) {                                    // window: glows in the evening
    float g = vAux.z; vec2 q = vUv - .5; float fl = 1. + .07 * sin(uTime * 7. + vI2.x * 40.) + .05 * sin(uTime * 13.3 + vI2.x * 17.); vec3 c = mix(vec3(1., .42, .10), vec3(1., .74, .34), clamp(1.15 - dot(q, q) * 3.4, 0., 1.)) * (1.0 + .9 * uNight) * fl * g; vec3 dark = lit(vec3(.05, .08, .13), N, vPos, V, ao, 0., 1., 60., 0.) + uSky * .16; o = vec4(tone(fog(mix(dark, dark * .4 + c * 1.6, min(1., g)), vPos)), 1.); return;
  }
  if (m == 7) {                                    // embers
    vec2 q = vUv * .7; float n = texture(uDetail, vec3(q * .42 + vec2(uTime * .03, -uTime * .045), 13.)).b * 1.1 + texture(uDetail, vec3(q * 1.0 + vec2(-uTime * .05, -uTime * .10), 13.)).b * .7; float h = clamp(uFire * .42 * (.5 + vAux.y * .55), 0., 1.25), e = clamp(n * 2.1 - 1.55, 0., 1.5) * h + h * .16; vec3 c = mix(vec3(.10, .03, .02), vec3(1., .20, .03), smoothstep(.02, .45, e)); c = mix(c, vec3(1., .62, .16), smoothstep(.4, .95, e)); c = mix(c, vec3(1., .93, .62), smoothstep(.95, 1.6, e)); o = vec4(tone(fog(c * (.35 + 1.5 * h * smoothstep(0., .7, e)) * (.35 + .65 * ao) , vPos)), 1.); return;
  }
  if (m == 17) {
    vec3 F0 = dot(N, V) < 0. ? -N : N; vec2 q = vUv * 1.7 + (V.xy - N.xy * dot(V.xy, N.xy)) * .35; float n1 = texture(uDetail, vec3(q * .23, 13.)).b, n2 = texture(uDetail, vec3(q * .9, 8.)).b, lv = smoothstep(.40, .66, n1 * .8 + n2 * .35 + (.5 - vUv.y) * .10); vec3 inside = mix(vec3(.05, .10, .055), mix(vec3(.10, .30, .06), vec3(.42, .55, .14), n2), lv); float sh = sunShadow(vPos, F0); vec3 L = uSky * .9 + uSunCol * .55 * sh + vec3(1., .72, .34) * vAux.z * (.5 + 1.1 * uNight); vec3 R = reflect(-V, F0); float fr = .10 + .75 * pow(1. - max(0., dot(F0, V)), 3.); vec3 sky = mix(uGnd * 1.2, F[12].rgb * .8 + uSky * .3, smoothstep(-.2, .5, R.y)); vec3 c = mix(inside * L, sky, fr) + uSunCol * sh * pow(max(0., dot(R, uSun)), 60.) * 1.4; float fe = smoothstep(.62, .85, F0.y + k * .8) * uDust * (1. - warm) * .55; c = mix(c, lit(vec3(.84, .89, .97), F0, vPos, V, 1., .2, 0., 1., 0.), fe * smoothstep(.45, .7, d.b + .15)); o = vec4(tone(fog(c, vPos)), 1.); return;
  }
  float wrap = .0, sss = 0., spec = SPE[m], gloss = GLO[m];
  if (m == 5) { alb = vec3(.86, .91, .99) * (1. + k * .16); wrap = .28; sss = 1.; }
  else if (m == 9) { alb *= 1. + k * 1.1; wrap = .3; }
  else if (m == 15) { alb *= 1.04 + k * .42; wrap = .34; sss = .6; }
  else if (m == 13) { wrap = .25; }
  else if (m == 1) alb *= 1. + k * 1.5; else if (m == 3) alb *= .35 + d.b * 1.15; else if (m == 10 || m == 17) { alb = mix(alb, vec3(.9, .97, 1.), d.b * .35); sss = 1.; } else if (m == 4 || m == 19) alb *= 1. + k * .7; else alb *= 1. + k * 1.0;
#ifndef BONED
  if (m != 5 && m != 10 && m != 17) { float du = smoothstep(.62, .9, N.y + k * .9) * uDust * (1. - warm * .93) * step(.0, vPos.y); alb = mix(alb, vec3(.84, .89, .97), du); }
  if (vI2.z > 0. && m != 5) { float q = textureLod(uDetail, vec3(vPos.xz * .21 + vPos.y * vec2(.17, .23), 13.), 1.).b * .7 + textureLod(uDetail, vec3(vPos.zx * .6 + vPos.y * .5, 9.), 1.).b * .3; q = smoothstep(1. - vI2.z, 1.22 - vI2.z, q + (1. - ao) * .25); alb = mix(alb, vec3(.62, .80, .95), q * .82); spec = max(spec, q * .8); gloss = mix(gloss, 40., q); }
#else
  { float du = smoothstep(.45, .95, N.y + k * .6) * uStorm * (1. - warm) * .8; alb = mix(alb, vec3(.84, .89, .97), du); }
#endif
  vec3 c = lit(alb, N, vPos, V, ao, wrap, spec, gloss, sss); if (m == 5) c += glint3(vPos, V) * (uSunCol * 1.1 + uSky) * (1. - uStorm); if (m == 19) c += alb * uSky * .35; if (m == 10) c += uSky * .12 + vCol * max(0., vAux.z - 1.) * (.55 + .9 * pow(1. - max(0., dot(N, V)), 1.5) + .5 * k);
#ifdef BONED
  { float rim = 1. - max(0., dot(N, V)); c += rim * rim * rim * uSky * .35; }
#endif
  if (vI2.y > 0.) { 
#ifndef BONED
    c += vec3(1., .72, .32) * vI2.y * (.10 + .5 * pow(1. - max(0., dot(N, V)), 2.));
#endif
  }
  o = vec4(tone(fog(c, vPos)), 1.);
}`, LAND_V = `
layout(location=0) in vec3 aPos; layout(location=1) in vec4 aNor; uniform sampler2D uGround; out vec3 vPos, vNor; out float vAo;
void main() { vec3 p = aPos; vec2 uv = p.xz / WORLD + .5; float in_ = step(abs(uv.x - .5), .497) * step(abs(uv.y - .5), .497); vec4 g = textureLod(uGround, uv, 0.); float r = length(p.xz), deep = smoothstep(uRing - uSoft * .6, uRing + uSoft * 1.2, r) * (1. - g.r * .85 * in_) * (1. - g.b * in_); p.y += deep * .34 * uDust; vPos = p; vNor = aNor.xyz; vAo = aNor.w; gl_Position = VP * vec4(p, 1.); }`, LAND_F = `
in vec3 vPos, vNor; in float vAo; out vec4 o; float LD;
// the size of a dot on the ground is measured once; then every picture can be looked up only where it is needed
#define D(q, s, l) textureLod(uDetail, vec3((q) * (s), l), LD + log2(s))
float bareAt(float r, vec4 g, float n1, float n2) { float melt = smoothstep(uRing + uSoft, uRing - uSoft * .7, r + (n1 - .5) * 9. + (n2 - .5) * 3.); return melt * .95 + g.b * .8 + (n2 - .5) * .8 * (1. - .82 * melt * melt) - (1. - g.b) * g.g * .10; }
void main() {
  vec3 P = vPos, V = normalize(uCam - P); vec2 uv = P.xz / WORLD + .5; vec4 g = textureLod(uGround, uv, 0.); float in_ = step(max(abs(uv.x - .5), abs(uv.y - .5)), .497); g *= in_; float r = length(P.xz); vec3 N0 = normalize(vNor), N = N0;
  { vec2 a = dFdx(P.xz), b = dFdy(P.xz); float A = dot(a, a), B = dot(b, b), M = max(A, B); LD = .5 * log2(max(max(M * .22, sqrt(A * B)), 1e-10)) + log2(DETAIL_N); }
  vec4 d1 = D(P.xz, .062, 5.); float n1 = d1.b, n2 = D(P.xz, .115, 13.).b, raw = bareAt(r, g, n1, n2), bare = smoothstep(.42, .56, raw), lip = 0.;
#if QUALITY > 0
  if (raw > .16 && raw < .84) { vec2 st = uSun.xz * .22; float b2 = smoothstep(.42, .56, bareAt(length(P.xz + st), textureLod(uGround, uv + st / WORLD, 0.) * in_, n1, D(P.xz + st, .115, 13.).b)); lip = clamp((b2 - bare) * 1.2, -1., 1.); }
#endif
  float cliff = smoothstep(.80, .66, N0.y + (n2 - .5) * .22), tr = g.r * (1. - bare), wet = 0., pl = 0.; vec3 alb = vec3(0.); vec2 b = vec2(0.); float dd = .5;
  if (bare < .997) {                                // snow and trodden snow
    vec4 d2 = D(P.xz, .31, 5.); dd = d2.b; alb = vec3(.86, .91, .99) * (1. + (d2.b - .5) * .10 + (n1 - .5) * .10); b = (d1.rg - .5) * .5 + (d2.rg - .5) * .42;
    if (tr > .004) { vec4 foot = D(P.xz, .30, 12.); alb = mix(alb, vec3(.60, .62, .68) * (.80 + foot.b * .42), tr * .8); b = mix(b, (foot.rg - .5) * .9, tr); }
  }
  if (bare > .003) {                                // earth, grass, stones: wide patches whose pattern never seems to repeat
    vec4 ear = D(P.xz, .55, 10.); vec2 w1 = mat2(.83, .56, -.56, .83) * P.xz; float b3 = D(w1 + 4.8, .027, 13.).b * .6 + D(P.xz + 32.7, .0113, 13.).b * .4; wet = smoothstep(.56, .44, b3 + (n2 - .5) * .12);
    float mo = D(w1 + 2.34, .171, 13.).b * .55 + D(mat2(.34, .94, -.94, .34) * P.xz, .43, 13.).b * .45, rd = smoothstep(.36, .74, g.r + (n2 - .5) * .5); pl = smoothstep(.42, .62, g.b + (n2 - .5) * .55); vec2 be = (ear.rg - .5) * 1.1;
    vec3 earth = mix(vec3(.046, .034, .029), vec3(.098, .071, .056), ear.b) * mix(1.08, .66, wet); float gr = smoothstep(.485, .60, b3 + (mo - .5) * .5) * (1. - g.r); earth = mix(earth, mix(vec3(.052, .062, .034), vec3(.128, .134, .070), ear.b), gr * .8);
    if (rd > .004) { vec4 peb = D(w1, .78, 6.); earth = mix(earth, vec3(.098, .092, .094) * (.34 + peb.b * 1.05), rd * .85); be = mix(be, (peb.rg - .5) * 1.1, rd); } if (pl > .004) { vec4 cob = D(P.xz, .36, 6.); earth = mix(earth, vec3(.20, .20, .225) * (.35 + cob.b * 1.15), pl); be = mix(be, (cob.rg - .5) * 1.5, pl); }
    float thin = smoothstep(.47, .60, b3 * .42 + n1 * .22 + mo * .36) * smoothstep(.34, 1., r / max(1., uRing)) * (1. - rd) * (1. - pl) * (.35 + .65 * uDust); earth = mix(earth, vec3(.80, .86, .95), thin * .62); alb = mix(alb, earth, bare); b = mix(b, be, bare);
  }
#if QUALITY > 0
  N = vec3(N0.x + b.x, N0.y, N0.z + b.y);
#endif
  if (cliff > .003) { vec4 ro = D(vec2(P.x + P.z, P.y * 1.5), .16, 2.); vec3 rock = vec3(.155, .165, .20) * (.45 + ro.b * 1.1); float shelf = smoothstep(.5, .75, ro.b + (N0.y - .5) * .8); rock = mix(rock, vec3(.80, .86, .95), shelf * .8 * cliff); alb = mix(alb, rock, cliff); 
#if QUALITY > 0
    N += cliff * vec3(ro.r - .5, 0., ro.r - .5) * .9;
#endif
  } N = normalize(N);
  float ao = vAo * (1. - g.g * .72), sn = (1. - bare) * (1. - cliff);
  float lk = 0.; if (F[16].z > 0.) { float q = length((P.xz - F[16].xy) * vec2(1., 1.25)) + (n1 - .5) * 5.; if (q < F[16].z) { lk = smoothstep(F[16].z, F[16].z - .5, q) * (1. - smoothstep(.52, .60, d1.b + dd * .3 - .12)); vec4 ic = D(P.xz, .085, 9.); alb = mix(alb, mix(vec3(.10, .26, .36), vec3(.62, .82, .90), clamp(ic.b * 1.1 - .2, 0., 1.)), lk); N = normalize(mix(N, vec3((ic.r - .5) * .12, 1., (ic.g - .5) * .12), lk)); } }          // the lake
  vec3 c = litAt(alb, N, P, V, ao, .22 * sn, max(lk * 1.3, bare * (.14 + .75 * wet * (1. - pl) + .16 * pl)), mix(18., 70., lk), sn, g.a); c *= 1. + lip * .34 * (1. - cliff); if (sn > .5 && tr < .4 && uStorm < .9 && LD < 4.) c += glint(P.xz, V) * (uSunCol * 1.2 + uSky) * (1. - uStorm);
  // rings: warmth shown on the ground, and the chosen place
  if (uHeat > 0.) { float w = smoothstep(uRing + uSoft * 1.5, 0., r); vec3 hc = mix(vec3(.10, .32, .85), vec3(1., .42, .08), smoothstep(.12, .62, w)); float ln = 1. - smoothstep(0., .10, abs(r - uRing) - .03); float wave = smoothstep(.86, 1., sin(r * 1.1 - uTime * 2.4) * .5 + .5) * smoothstep(uRing + 1., uRing - 2., r) * .4; c = mix(c, c * .55 + hc * .42, uHeat * .55 * smoothstep(56., 40., r)); c += vec3(1., .66, .28) * (ln * .95 + wave * .35) * uHeat; }
  if (F[15].w > 0.) { float q = length(P.xz - F[15].xy); if (abs(q - F[15].z) < 2.) { float t = atan(P.z - F[15].y, P.x - F[15].x); float w = (1. - smoothstep(.05, .13, abs(q - F[15].z))) * smoothstep(-.15, .25, sin(t * 9. + uTime * 1.6)) + exp(-abs(q - F[15].z) * 3.2) * .32; c += vec3(1., .74, .34) * w * F[15].w * 1.1; } }
  o = vec4(tone(fog(c, P)), 1.);
}`, SKY_V = `
out vec2 vQ; void main() { vQ = vec2(float((gl_VertexID << 1) & 2), float(gl_VertexID & 2)) * 2. - 1.; gl_Position = vec4(vQ, .99999, 1.); }`, SKY_F = `
in vec2 vQ; out vec4 o; uniform vec3 uRt, uUp, uFw;
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float swirl(vec2 p) { return p.y * .34 + p.x * .10 + (textureLod(uDetail, vec3(p * .040 + vec2(uTime * .0011, uTime * .0005), 5.), 4.).b - .5) * 5.5 + .17 * sin(p.x * 1.25 + uTime * .031 + p.y * .3) + .06 * sin(p.x * 2.9 - uTime * .047); }
vec3 lights(vec3 d) {                               // northern lights: curtains of light. The ray is cut with each curtain directly, so they stay fine and even
  vec2 q = d.xz / (d.y + .10); float A = swirl(q * .55), B = swirl(q * 1.35), s = B - A, g = s > 0. ? 1. : -1., k = s > 0. ? ceil(A) : floor(A); vec3 a = vec3(0.);
  for (int i = 0; i < 3; i++, k += g) { float t = (k - A) / s; if (t > 1.2) break; vec2 p = q * mix(.55, 1.35, t); t += (k - swirl(p)) / s; p = q * mix(.55, 1.35, t); t += (k - swirl(p)) / s * .7; if (t < 0. || t > 1.) continue; p = q * mix(.55, 1.35, t);
    float u = p.x * .95 - p.y * .30, r = textureLod(uDetail, vec3(u * .21 + uTime * .0042, k * .37 + uTime * .0011, 7.), 1.).b, r2 = textureLod(uDetail, vec3(u * .055 - uTime * .0021, k * .61 + uTime * .0006, 5.), 2.).b; r = .16 + 5.4 * r * r * r; r *= smoothstep(.32, .60, r2) * 1.5 + .10;
    float h = smoothstep(0., .07, t) * (exp(-t * 4.2) + .22 * exp(-t * 1.4) * (1. - t)); a += mix(mix(vec3(.10, 1., .46), vec3(.10, .85, .70), smoothstep(.05, .3, t)), vec3(.60, .20, 1.), smoothstep(.18, .75, t)) * h * r * min(2.2, .8 / (abs(s) + .16)) * smoothstep(.05, .16, abs(s)); }
  return a * smoothstep(.015, .16, d.y) * .42;
}
void main() {
  vec3 d = normalize(uFw + vQ.x * uRt + vQ.y * uUp); float y = max(0., d.y); vec3 top = F[11].rgb, hor = F[12].rgb; vec3 c = mix(hor, top, 1. - exp(-y * 4.2)); float s = max(0., dot(d, uSun)); c += uSunCol * (pow(s, 5.) * .16 + pow(s, 60.) * .55) + vec3(1., .97, .9) * smoothstep(.99955, .9998, s) * (F[12].w > .5 ? 1.6 : 5.);
  if (F[10].y > 0.) { vec2 g = vec2(atan(d.z, d.x) * 60., d.y * 90.), i = floor(g), f = fract(g) - .5; float q = h2(i); vec2 off = (vec2(h2(i + 3.), h2(i + 9.)) - .5) * .7; float tw = .6 + .4 * sin(uTime * (1. + q * 4.) + q * 90.); c += step(.90, q) * smoothstep(.10, .0, length(f - off)) * tw * F[10].y * smoothstep(.02, .25, d.y) * (.5 + 1.6 * h2(i + 5.)); }
  if (F[10].x > 0. && d.y > .01) c += lights(d) * F[10].x;
  float cl = texture(uDetail, vec3(d.xz / (d.y + .16) * .07 + uTime * .0012, 5.)).b * .65 + texture(uDetail, vec3(d.xz / (d.y + .16) * .19 - uTime * .002, 5.)).b * .35; cl = smoothstep(.50 - uStorm * .3, .82, cl) * smoothstep(.0, .22, d.y); c = mix(c, mix(hor * 1.05 + uSunCol * .14, uFogCol, uStorm), cl * (.55 + uStorm * .4)); c = mix(c, uFogCol, clamp(uStorm * 1.1 + smoothstep(.16, -.02, d.y) * .9 * min(1., uFogD * 90.), 0., 1.)); o = vec4(tone(c), 1.);
}`, FX_V = `
uniform highp sampler2D uData; uniform int uBase; uniform vec3 uRt, uUp; out vec2 vQ; out vec4 vC, vS; out vec3 vW;
vec4 data(int i) { return texelFetch(uData, ivec2(i & 255, i >> 8), 0); }
void main() {                                       // a: place, size; b: color, strength; c: kind, turn, p, stretch
  int b = uBase + gl_InstanceID * 3; vec4 a = data(b), c = data(b + 1), s = data(b + 2); vec2 q = vec2(float(gl_VertexID & 1), float(gl_VertexID >> 1)) * 2. - 1.; vQ = q; vC = c; vS = s; vec2 r = q * vec2(1., max(.01, s.w)); vec3 w; int kind = int(s.x + .5); float k = kind == 2 ? 1. : cos(s.y), n = kind == 2 ? 0. : sin(s.y); r = vec2(r.x * k - r.y * n, r.x * n + r.y * k);
  if (kind == 4 || kind == 7) w = a.xyz + vec3(r.x, 0., r.y) * a.w; else if (kind == 2) w = a.xyz + (uRt * r.x + vec3(0., 1., 0.) * (r.y + s.w * .8)) * a.w; else w = a.xyz + (uRt * r.x + (kind == 5 ? vec3(0., 1., 0.) : uUp) * r.y) * a.w;
  vW = w; vec4 p = VP * vec4(w, 1.); if (kind == 0 || kind == 1) { vec4 z = VP * vec4(w + normalize(uCam - w) * a.w * (kind == 0 ? .8 : .35), 1.); p.z = z.z / z.w * p.w; } gl_Position = p;
}`, FX_F = `
in vec2 vQ; in vec3 vW; in vec4 vC, vS; out vec4 o;
void main() {
  int kind = int(vS.x + .5); float d = length(vQ); vec4 c = vec4(0.); if (kind != 2 && kind != 5 && d >= 1.) discard;
  if (kind == 0) { float f = 1. - d; f = f * f * (.45 + .75 * f * f); c = vec4(vC.rgb * f * vC.a, 0.); }                               // glow
  else if (kind == 1) {                                                                                                          // smoke: soft puff with light from the sun and from below
    float n = texture(uDetail, vec3(vQ * .11 + vS.z, 5.)).b * .6 + texture(uDetail, vec3(vQ * .32 + vS.z * 1.7, 5.)).b * .4; float a = smoothstep(1., .15, d + (n - .5) * 1.5) * vC.a; vec3 L = vec3(dot(uSun, normalize(vec3(1., 0., 0.))), uSun.y, 0.); float li = clamp(.55 + .45 * dot(normalize(vec3(vQ, .6)), normalize(vec3(uSun.x, uSun.y, .4))) + (n - .5) * .7, 0., 1.4); vec3 s = vC.rgb * (uSky * 1.5 + uSunCol * li * .8 + uFireCol * uFire * .5 * exp(-length(vW - vec3(0., uFireY, 0.)) * .22)); c = vec4(tone(fog(s, vW)) * a, a);
  } else if (kind == 2) {                                                                                                         // flame
    vec2 q = vec2(vQ.x, vQ.y * .5 + .5); float t = uTime * 1.25 + vS.z * 9., n = texture(uDetail, vec3(q * vec2(.16, .13) + vec2(vS.z, -t * .34), 5.)).b, n2 = texture(uDetail, vec3(q * vec2(.34, .20) + vec2(-vS.z, -t * .62), 10.)).b; float w = (1. - q.y) * (.62 + .38 * smoothstep(0., .22, q.y)) , x = q.x + (n - .5) * 1.5 * q.y + (n2 - .5) * .5 * q.y; float f = 1. - smoothstep(w * .12, w * .95 + .02, abs(x) + max(0., q.y - .45) * .5 * n2 * 2.); f *= smoothstep(0., .1, q.y) * smoothstep(1., .72, q.y + (n2 - .5) * .5); float h = f * (1.25 - q.y * .8); vec3 k = mix(vec3(.9, .10, .01), vec3(1., .46, .06), smoothstep(.12, .5, h)); k = mix(k, vec3(1., .86, .42), smoothstep(.5, .95, h)); k = mix(k, vec3(1., .98, .86), smoothstep(.95, 1.25, h)); float so = clamp(vS.y, 0., 1.); k *= mix(1., .82, so); c = vec4(k * f * vC.a * vC.rgb, clamp(f * mix(.25, 1.5, so), 0., 1.) * vC.a);
  } else if (kind == 3) { float f = 1. - d; c = vec4(mix(vC.rgb, vec3(1.), f * f * .7) * f * f * 2. * vC.a, 0.); }                       // spark
  else if (kind == 4) { float t = atan(vQ.y, vQ.x), f = (1. - smoothstep(vS.z * .5, vS.z, abs(d - 1. + vS.z))) ; c = vec4(vC.rgb * f * vC.a, f * vC.a * (.2 + vS.y)); }                                                                 // ring on the ground
  else if (kind == 5) { float f = pow(max(0., 1. - abs(vQ.x)), 2.) * smoothstep(1., -.6, vQ.y) * smoothstep(-1., -1. + (vS.z > 0. ? vS.z : .1), vQ.y); c = vec4(vC.rgb * f * vC.a, 0.); }                                                              // beam
  else if (kind == 6) { float a = smoothstep(1., .75, d) * vC.a; c = vec4(tone(vC.rgb) * a, a); }                                    // small dot
  else { float a = (1. - d) * (1. - d) * vC.a; c = vec4(vC.rgb * a, a); }                                                             // 7: soft patch on the ground
  o = c;
}`, SNOW_V = `
uniform vec4 uBox; out vec2 vQ; out float vA; float h1(float n) { return fract(sin(n) * 43758.5453); } uniform vec3 uRt, uUp;
void main() {                                       // falling snow: every flake is only a formula of time
  float i = float(gl_InstanceID); vec3 s = vec3(h1(i * 1.37 + 1.), h1(i * 2.71 + 5.), h1(i * 3.93 + 9.)); vec3 size = vec3(uBox.w * 2., uBox.w * 1.1, uBox.w * 2.); float sp = .8 + s.x * .7; vec3 v = vec3(uWind.x, 0., uWind.y) * (.9 + s.y * .5) * (1. + uStorm * 5.5) + vec3(sin(uTime * (.7 + s.z) + i) * .25, -(1.25 + s.z * .9) * (1. + uStorm * 1.8), cos(uTime * (.6 + s.x) + i * 2.) * .25);
  vec3 p = mod(s * size + v * vec3(1.) * uTime * sp, size) - size * .5 + uBox.xyz + vec3(0., size.y * .32, 0.); vec2 q = vec2(float(gl_VertexID & 1), float(gl_VertexID >> 1)) * 2. - 1.; vQ = q; vec4 c = VP * vec4(p, 1.); float px = mix(.0155, .034, s.x * s.x) * (uBox.w / 16. * .35 + .65) * (1. + uStorm * .4); vec3 dir = normalize(v); vec3 w = p + (uRt * q.x + uUp * q.y) * px * 1.6 + dir * q.y * uStorm * .34 * (1. + s.y); gl_Position = VP * vec4(w, 1.);
  vec3 e = abs((p - uBox.xyz) / size); vA = smoothstep(.5, .36, max(e.x, e.z)) * smoothstep(1.2, 3.5, length(p - uCam)) * (.55 + .45 * s.y);
}`, SNOW_F = `
in vec2 vQ; in float vA; out vec4 o; void main() { float d = length(vQ); float a = smoothstep(1., .25, d) * vA; vec3 c = mix(vec3(.80, .87, 1.), vec3(1.), .4) * (.62 + .38 * (1. - uNight)); o = vec4(c * a, a * .25); }`, SIGN_V = `
uniform highp sampler2D uData; uniform int uBase; out vec2 vUv; out vec4 vC; vec4 data(int i) { return texelFetch(uData, ivec2(i & 255, i >> 8), 0); }
void main() {                                       // a: place, size in points; b: piece of the sheet; c: shift x y, strength, white
  int b = uBase + gl_InstanceID * 3; vec4 a = data(b), u = data(b + 1), s = data(b + 2); vec2 q = vec2(float(gl_VertexID & 1), float(gl_VertexID >> 1)); vUv = vec2(mix(u.x, u.z, q.x), mix(u.w, u.y, q.y)); vC = s; vec4 p = VP * vec4(a.xyz, 1.); vec2 px = (q * 2. - 1.) * vec2(a.w * (u.z - u.x) / max(1e-5, u.w - u.y) * uSheetAsp, a.w) + s.xy; p.xy += px * uDpr * 2. / uRes * p.w; p.z = -p.w; gl_Position = p;
}`, SIGN_F = `
in vec2 vUv; in vec4 vC; uniform sampler2D uSheet; out vec4 o; void main() { vec4 c = texture(uSheet, vUv); c.rgb = mix(c.rgb, vec3(c.a), vC.w); o = c * vC.z; }`, LAST_F = `
in vec2 vQ; out vec4 o; uniform sampler2D uSheet; vec3 at(vec2 q) { return textureLod(uSheet, q, 0.).rgb; } float lum(vec3 c) { return dot(c, vec3(.299, .587, .114)); }
void main() {                                       // finds edges, softens them along their direction; everything else becomes a little sharper
  vec2 q = vQ * .5 + .5, p = 1. / uRes; vec3 m = at(q), a = at(q + vec2(-p.x, p.y) * .75), b = at(q + p * .75), c = at(q - p * .75), d = at(q + vec2(p.x, -p.y) * .75); float la = lum(a), lb = lum(b), lc = lum(c), ld = lum(d), lm = lum(m), lo = min(lm, min(min(la, lb), min(lc, ld))), hi = max(lm, max(max(la, lb), max(lc, ld)));
  vec2 s = vec2((lc + ld) - (la + lb), (la + lc) - (lb + ld)); float k = 1. / (min(abs(s.x), abs(s.y)) + max((la + lb + lc + ld) * .03, .008)); s = clamp(s * k, vec2(-6.), vec2(6.)) * p; vec3 e1 = .5 * (at(q - s * .1667) + at(q + s * .1667)), e2 = e1 * .5 + .25 * (at(q - s * .5) + at(q + s * .5)); float l2 = lum(e2); vec3 e = l2 < lo || l2 > hi ? e1 : e2;
  vec3 sharp = clamp(m + (m - (a + b + c + d) * .25) * .7, min(m, min(min(a, b), min(c, d))), max(m, max(max(a, b), max(c, d)))); o = vec4(mix(sharp, e, smoothstep(.06, .16, (hi - lo) / max(.12, hi))), 1.);
}`;

  const P = {}, par = gl.getExtension('KHR_parallel_shader_compile'); let fresh = [], vao, landVao, none, ubo, data, dataW = 256, dataH = 0, dataBuf, shade, shadeFb, shadeN = 0, tex = {}, keep = {}, Wide = 1, High = 1, dpr = 1, CW = 1, CH = 1, room = null, lens = null, landN = 0, landBuf = []; const table = [];
  const compile = (name, v, f, def = '') => {
    const d = `#define QUALITY ${q}\n${def}`, p = gl.createProgram(), src = [[gl.VERTEX_SHADER, COMMON + d + v], [gl.FRAGMENT_SHADER, COMMON + d + f]]; for (const [t, s] of src) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); }
    gl.linkProgram(p); P[name] = { p }; fresh.push(name);
  };
  /* The browser makes all programs at the same time, beside the page. Asking about one before it is finished would stop everything, so this comes last */
  const settle = name => {
    const { p } = P[name]; if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { if (!gl.isContextLost()) console.warn('painter ' + name, gl.getProgramInfoLog(p), ...gl.getAttachedShaders(p).map(s => gl.getShaderInfoLog(s))); return false; }
    const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); } gl.useProgram(p); gl.uniformBlockBinding(p, gl.getUniformBlockIndex(p, 'Frame'), 0);
    [['uShade', 1], ['uDetail', 2], ['uGround', 3], ['uPolar', 4], ['uData', 0], ['uSheet', 5], ['uPeaks', 7]].forEach(([n, i]) => u[n] && gl.uniform1i(u[n], i)); P[name].u = u; return true;
  };
  const programs = () => {
    fresh = []; compile('thing', THING_V, LIGHT + THING_F); compile('being', THING_V, LIGHT + THING_F, '#define BONED\n'); compile('land', LAND_V, LIGHT + LAND_F); compile('sky', SKY_V, LIGHT + SKY_F); compile('fx', FX_V, LIGHT + FX_F); compile('snow', SNOW_V, SNOW_F); compile('sign', SIGN_V.replace('uniform int uBase;', 'uniform int uBase; uniform float uSheetAsp;'), SIGN_F);
    compile('thingS', THING_V, 'void main(){}', '#define SHADOW\n'); compile('beingS', THING_V, 'void main(){}', '#define SHADOW\n#define BONED\n'); if (pre) { compile('thingD', THING_V, 'void main(){}', '#define DEPTH\n'); compile('beingD', THING_V, 'void main(){}', '#define DEPTH\n#define BONED\n'); } if (soft) compile('last', SKY_V, LAST_F);
  };
  /* 1 = can draw, 0 = not yet, -1 = this browser cannot do it */
  const ready = wait => { if (fresh.length && !wait && par && fresh.some(k => !gl.getProgramParameter(P[k].p, par.COMPLETION_STATUS_KHR)) && !gl.isContextLost()) return 0; return fresh.splice(0).every(settle) ? 1 : -1; };
  const texture = (unit, target = gl.TEXTURE_2D, f = {}) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(target, t); const s = { WRAP_S: gl.CLAMP_TO_EDGE, WRAP_T: gl.CLAMP_TO_EDGE, MIN_FILTER: gl.LINEAR, MAG_FILTER: gl.LINEAR, ...f }; for (const k in s) gl.texParameteri(target, gl['TEXTURE_' + k], s[k]); return t; };
  const makeShade = n => {
    shadeN = n; if (shade) gl.deleteTexture(shade); shade = texture(1, gl.TEXTURE_2D, { COMPARE_MODE: gl.COMPARE_REF_TO_TEXTURE, COMPARE_FUNC: gl.LEQUAL }); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, n, n); shadeFb ||= gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, shadeFb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shade, 0); gl.drawBuffers([gl.NONE]); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  };
  const makeRoom = (old, w, h) => {                   // a picture that is not shown directly
    if (old) { gl.deleteTexture(old.t); gl.deleteRenderbuffer(old.z); gl.deleteFramebuffer(old.f); } const t = texture(6), f = gl.createFramebuffer(), z = gl.createRenderbuffer(); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); gl.bindRenderbuffer(gl.RENDERBUFFER, z); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, z); gl.bindFramebuffer(gl.FRAMEBUFFER, null); return { t, f, z, w, h };
  };
  const makeData = rows => { dataH = rows; if (data) data.forEach(t => gl.deleteTexture(t)); data = [0, 1, 2].map(() => { const t = texture(0, gl.TEXTURE_2D, { MIN_FILTER: gl.NEAREST, MAG_FILTER: gl.NEAREST }); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, dataW, rows); return t; }); dataBuf = new Float32Array(dataW * rows * 4); };
  const feed = {                                      // what the world is made of; kept, so that it can be sent to the chip again
    meshes(m) {
      vao = gl.createVertexArray(); gl.bindVertexArray(vao); const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, m.v, gl.STATIC_DRAW);
      [[0, 3, gl.SHORT, 0, 0], [2, 3, gl.BYTE, 1, 8], [4, 4, gl.UNSIGNED_BYTE, 1, 12]].forEach(([i, n, t, no, o]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, !!no, 20, o); }); gl.enableVertexAttribArray(5); gl.vertexAttribPointer(5, 2, gl.SHORT, false, 20, 16); gl.enableVertexAttribArray(1); gl.vertexAttribIPointer(1, 2, gl.UNSIGNED_BYTE, 20, 6); gl.enableVertexAttribArray(3); gl.vertexAttribIPointer(3, 1, gl.UNSIGNED_BYTE, 20, 11);
      const ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.i, gl.STATIC_DRAW); gl.bindVertexArray(null); table.length = 0; for (let k = 0; k < m.t.length; k += 3) table.push([m.t[k], m.t[k + 1], m.t[k + 2]]);
    },
    land(m) { if (landVao && gl.isVertexArray(landVao)) { gl.deleteVertexArray(landVao); landBuf.forEach(b => gl.deleteBuffer(b)); } landVao = gl.createVertexArray(); gl.bindVertexArray(landVao); const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, m.v, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 28, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 28, 12); const ib = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.i, gl.STATIC_DRAW); gl.bindVertexArray(null); landN = m.i.length; landBuf = [vb, ib]; },
    detail(m) { if (tex.detail) gl.deleteTexture(tex.detail); tex.detail = texture(2, gl.TEXTURE_2D_ARRAY, { WRAP_S: gl.REPEAT, WRAP_T: gl.REPEAT, MIN_FILTER: gl.LINEAR_MIPMAP_LINEAR }); gl.texImage3D(gl.TEXTURE_2D_ARRAY, 0, gl.RGBA8, m.n, m.n, m.d, 0, gl.RGBA, gl.UNSIGNED_BYTE, m.a); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); const x = gl.getExtension('EXT_texture_filter_anisotropic'); if (x && q > 1) gl.texParameterf(gl.TEXTURE_2D_ARRAY, x.TEXTURE_MAX_ANISOTROPY_EXT, 4); },
    peaks(m) { if (tex.peaks) gl.deleteTexture(tex.peaks); tex.peaks = texture(7, gl.TEXTURE_2D, { WRAP_S: gl.REPEAT, MIN_FILTER: gl.LINEAR_MIPMAP_LINEAR }); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, m.w, m.h, 0, gl.RGBA, gl.UNSIGNED_BYTE, m.a); gl.generateMipmap(gl.TEXTURE_2D); const x = gl.getExtension('EXT_texture_filter_anisotropic'); if (x && q > 1) gl.texParameterf(gl.TEXTURE_2D, x.TEXTURE_MAX_ANISOTROPY_EXT, 4); },
    ground(m) { if (!tex.ground) tex.ground = texture(3); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, tex.ground); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, m.n, m.n, 0, gl.RGBA, gl.UNSIGNED_BYTE, m.a); },
    polar(m) { if (!tex.polar) tex.polar = texture(4, gl.TEXTURE_2D, { WRAP_S: gl.REPEAT }); gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, tex.polar); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R16F, m.w, m.h, 0, gl.RED, gl.FLOAT, m.a); },
    sheet(m) { if (!tex.sheet) tex.sheet = texture(5, gl.TEXTURE_2D, { MIN_FILTER: gl.LINEAR_MIPMAP_LINEAR }); gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, tex.sheet); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, m.img); gl.generateMipmap(gl.TEXTURE_2D); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); P.asp = m.w / m.h; },
  };
  const make = () => {
    marks.length = 0; data = shade = shadeFb = room = ask = lens = null; tex = {}; clock = gl.getExtension('EXT_disjoint_timer_query_webgl2'); programs(); none = gl.createVertexArray(); ubo = gl.createBuffer(); gl.bindBuffer(gl.UNIFORM_BUFFER, ubo); gl.bufferData(gl.UNIFORM_BUFFER, 4 * (96 + 48), gl.DYNAMIC_DRAW); gl.bindBufferBase(gl.UNIFORM_BUFFER, 0, ubo);
    gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.depthFunc(gl.LEQUAL); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); makeShade(n); if (soft) room = makeRoom(null, Wide, High); makeData(dataH || 64); for (const k in keep) feed[k](keep[k]);
  };
  // ---- small matrix kit (column by column) ----
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const view = (e, t) => { const f = unit([t[0] - e[0], t[1] - e[1], t[2] - e[2]]), s = unit(cross(f, Math.abs(f[1]) > .999 ? [0, 0, -1] : [0, 1, 0])), u = cross(s, f); return { f, s, u, m: [s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, -dot(s, e), -dot(u, e), dot(f, e), 1] }; };
  const mul = (a, b) => { const o = new Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
  let turnD = 0, clock = null, ask = null, asked = 0; const marks = [], block = new Float32Array(96 + 48), costs = [];
  make();
  return {
    kind: 'gl', lost: () => gl.isContextLost(), make, ready,
    size(w, h, d, W, H) { costs.length = 0; Wide = w; High = h; dpr = d || 1; CW = soft && W || w; CH = soft && H || h; if (canvas.width !== CW || canvas.height !== CH || !soft) { canvas.width = CW; canvas.height = CH; } if (soft) room = makeRoom(room, w, h); },
    /* takes a picture that is not shown; developed() has it a few moments later, so nobody has to wait for the chip */
    photo(f, w, h) { if (!lens || lens.w !== w || lens.h !== h) { if (lens) gl.deleteBuffer(lens.b); lens = makeRoom(lens, w, h); lens.b = gl.createBuffer(); } this.draw(f, lens); gl.bindFramebuffer(gl.FRAMEBUFFER, lens.f); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, lens.b); gl.bufferData(gl.PIXEL_PACK_BUFFER, w * h * 4, gl.STREAM_READ); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); gl.bindFramebuffer(gl.FRAMEBUFFER, null); lens.s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); },
    developed() { if (!lens || !lens.s || gl.getSyncParameter(lens.s, gl.SYNC_STATUS) !== gl.SIGNALED) return null; gl.deleteSync(lens.s); lens.s = null; const a = new Uint8Array(lens.w * lens.h * 4); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, lens.b); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, a); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); return a; },
    /* waits until everything is really drawn, for measuring */
    finish() { gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); },
    load(k, m) { keep[k] = m; feed[k](m); },
    /* rows y to y + h of the ground map */
    strip(y, h, a) { const g = keep.ground; if (!g || !tex.ground) return; if (a !== g.a) g.a.set(a, y * g.n * 4); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, tex.ground); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, g.n, h, gl.RGBA, gl.UNSIGNED_BYTE, a === g.a ? a.subarray(y * g.n * 4, (y + h) * g.n * 4) : a); },
    /* milliseconds the chip needs for one picture (middle of the last five measurements), 0 = this browser does not tell */
    cost() { if (ask && ask.done && gl.getQueryParameter(ask.k, gl.QUERY_RESULT_AVAILABLE)) { const v = gl.getQueryParameter(ask.k, gl.QUERY_RESULT) / 1e6; gl.deleteQuery(ask.k); ask = null; if (!gl.getParameter(clock.GPU_DISJOINT_EXT) && v > .05 && v < 400) { costs.push(v); if (costs.length > 5) costs.shift(); } } return costs.length > 4 ? [...costs].sort((a, b) => a - b)[2] : 0; },
    /* how many finished lists the graphics chip has not drawn yet */
    behind() { while (marks.length && gl.getSyncParameter(marks[0], gl.SYNC_STATUS) === gl.SIGNALED) gl.deleteSync(marks.shift()); return marks.length; },
    /* f: header, then the parts whose places the header names: 72 batches, 73 their number, 74 things, 75 their number, 76 poses, 77 their number, 78 effects, 79 number, 80 signs, 81 number, 82 end; 84-87 snow box, 88 flakes, 89 near, 90 far, 92-93 shift of the lens */
    draw(f, to = null) {
      if (fresh.length && ready(1) < 0) return;
      const W = to ? to.w : Wide, H = to ? to.h : High, last = soft && !to; if (clock && !to && !ask && ++asked % 8 === 0) { ask = { k: gl.createQuery() }; gl.beginQuery(clock.TIME_ELAPSED_EXT, ask.k); }
      const end = f[82], st = f[74], rows = Math.ceil((end - st) / 4 / dataW) || 1; if (rows > dataH) makeData(Math.max(rows, dataH * 2)); turnD = (turnD + 1) % 3; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, data[turnD]); dataBuf.set(f.subarray(st, end)); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, dataW, rows, gl.RGBA, gl.FLOAT, dataBuf, 0);
      const at = i => (f[i] - st) / 4, e = [f[0], f[1], f[2]], v = view(e, [f[4], f[5], f[6]]), asp = W / H, t = Math.tan(f[3] / 2), nr = f[89] || 1, fr = f[90] || 700, pr = [1 / (t * asp), 0, 0, 0, 0, 1 / t, 0, 0, -(f[92] || 0), -(f[93] || 0), -(fr + nr) / (fr - nr), -1, 0, 0, -2 * fr * nr / (fr - nr), 0], vp = mul(pr, v.m);
      // sun view: a box around what can be seen, moved in whole shadow dots so that edges do not crawl
      const S = f[59], sd = unit([f[8], f[9], f[10]]), sv = view([sd[0], sd[1], sd[2]], [0, 0, 0]), px = 2 * S / shadeN, c = [f[56], f[57], f[58]], cx = Math.round(dot(sv.s, c) / px) * px, cy = Math.round(dot(sv.u, c) / px) * px, cz = dot(sv.f, c), D = 90; const so = [1 / S, 0, 0, 0, 0, 1 / S, 0, 0, 0, 0, -1 / D, 0, 0, 0, 0, 1], sm = mul(so, [sv.s[0], sv.u[0], -sv.f[0], 0, sv.s[1], sv.u[1], -sv.f[1], 0, sv.s[2], sv.u[2], -sv.f[2], 0, -cx, -cy, cz, 1]);
      block.set(f.subarray(0, 96)); block.set(vp, 96); block.set(sm, 112); block.set([W, H, dpr, 0, px * 1.6, 1 / shadeN, .0012, 0], 128); gl.bindBuffer(gl.UNIFORM_BUFFER, ubo); gl.bufferSubData(gl.UNIFORM_BUFFER, 0, block);
      const B = f[72], nB = f[73], pose = at(76), things = (prog, boned, sh) => { gl.useProgram(prog.p); if (prog.u.uPose) gl.uniform1i(prog.u.uPose, pose); for (let i = 0; i < nB; i++) { const o = B + i * 6, n = f[o + (sh ? 4 : 2)]; if (!n || !!f[o + 5] !== boned) continue; const m = table[f[o]]; gl.uniform1f(prog.u.uK, m[2]); gl.uniform1i(prog.u.uBase, at(74) + f[o + (sh ? 3 : 1)] * 3); gl.drawElementsInstanced(gl.TRIANGLES, m[1], gl.UNSIGNED_INT, m[0] * 4, n); } };
      gl.disable(gl.BLEND); gl.depthMask(true); gl.bindVertexArray(vao); if (f[11] > 0) { gl.bindFramebuffer(gl.FRAMEBUFFER, shadeFb); gl.viewport(0, 0, shadeN, shadeN); gl.clear(gl.DEPTH_BUFFER_BIT); gl.disable(gl.CULL_FACE); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.6, 3); things(P.thingS, false, true); things(P.beingS, true, true); gl.disable(gl.POLYGON_OFFSET_FILL); }
      gl.bindFramebuffer(gl.FRAMEBUFFER, to ? to.f : soft ? room.f : null); gl.viewport(0, 0, W, H); gl.clear(gl.DEPTH_BUFFER_BIT | gl.COLOR_BUFFER_BIT); gl.disable(gl.CULL_FACE); if (pre) { gl.colorMask(false, false, false, false); things(P.thingD, false, false); things(P.beingD, true, false); gl.colorMask(true, true, true, true); } things(P.thing, false, false); things(P.being, true, false);
      gl.useProgram(P.land.p); gl.bindVertexArray(landVao); if (landN && !to) gl.drawElements(gl.TRIANGLES, landN, gl.UNSIGNED_INT, 0);
      const rt = v.s, up = v.u, axes = (q, k = 1, a = 1) => { gl.uniform3f(q.u.uRt, rt[0] * k * a, rt[1] * k * a, rt[2] * k * a); gl.uniform3f(q.u.uUp, up[0] * k, up[1] * k, up[2] * k); };
      gl.bindVertexArray(none); gl.useProgram(P.sky.p); axes(P.sky, t, asp); const ox = -(f[92] || 0) * t * asp, oy = -(f[93] || 0) * t; gl.uniform3f(P.sky.u.uFw, v.f[0] + rt[0] * ox + up[0] * oy, v.f[1] + rt[1] * ox + up[1] * oy, v.f[2] + rt[2] * ox + up[2] * oy); gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.enable(gl.BLEND); gl.depthMask(false); if (f[79]) { gl.useProgram(P.fx.p); axes(P.fx); gl.uniform1i(P.fx.u.uBase, at(78)); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, f[79]); }
      if (f[88] > 0) { gl.useProgram(P.snow.p); axes(P.snow); gl.uniform4f(P.snow.u.uBox, f[84], f[85], f[86], f[87]); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, f[88]); }
      if (f[81] && tex.sheet) { gl.disable(gl.DEPTH_TEST); gl.useProgram(P.sign.p); gl.uniform1f(P.sign.u.uSheetAsp, P.asp); gl.uniform1i(P.sign.u.uBase, at(80)); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, f[81]); gl.enable(gl.DEPTH_TEST); }
      gl.depthMask(true); if (last) { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, CW, CH); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.useProgram(P.last.p); gl.uniform1i(P.last.u.uSheet, 6); gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, room.t); gl.bindVertexArray(none); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.enable(gl.DEPTH_TEST); }
      if (to) return; if (ask && !ask.done) { gl.endQuery(clock.TIME_ELAPSED_EXT); ask.done = 1; } if (marks.length < 6) { const k = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); if (k) marks.push(k); } gl.flush();
    },
  };
}
