/* ============================================================
   THE MUSIC OF EMBERHOLD, written as text.
   One theme runs through everything: a4 d5 | c5 a4 | bb4 c5 d5 | c5.
   A tune has parts (chords and melodies, one | for every bar, note:length in eighths, r = rest)
   and a form: which part comes next and who plays what. A line of the form is "instrument what how loudness options":
     mel NAME      plays a melody of the part       arp 0.2.3.   walks over the notes of the chord
     pad 3 57      holds a chord, 3 notes around 57  bass 0..5    the lowest line (0 root, 5 fifth, 8 octave)
     hit x..o      drums (x strong, o soft)
   Options: v loudness, t shift in half tones, g from which size of the settlement on (0 to 4), e only every e-th bar, lo lowest note, pan
   ============================================================ */
const THEME = { ch: 'Dm F/C Bb F/A Gm Dm/F C A Dm F Bb C Bb F/A Gm7/C F', m: 'a4:4 d5:2 | c5:4 a4:2 | bb4:2 c5:2 d5:2 | c5:6 | bb4:4 a4:2 | a4:4 f4:2 | g4:2 f4:2 e4:2 | e4:6 | a4:4 d5:2 | f5:4 e5:2 | d5:2 e5:2 f5:2 | g5:6 | f5:4 d5:2 | c5:4 a4:2 | bb4:2 a4:2 g4:2 | a4:6', h: 'f4:6 | f4:6 | d4:6 | a3:6 | d4:6 | d4:6 | c4:6 | c#4:6 | d4:6 | c4:6 | d4:6 | e4:6 | d4:6 | c4:6 | bb3:6 | a3:6' };
const RISE = { ch: 'Bb C Dm Dm/C Gm F/A Bb A Bb C Dm F Bb Gm C Dm', m: 'd5:3 c5:1 bb4:2 | e5:3 d5:1 c5:2 | f5:3 e5:1 d5:2 | a5:6 | g5:3 f5:1 d5:2 | f5:3 c5:1 a4:2 | bb4:2 d5:2 f5:2 | e5:4 c#5:2 | d5:3 c5:1 bb4:2 | e5:3 d5:1 c5:2 | f5:3 g5:1 a5:2 | c6:6 | bb5:2 a5:2 f5:2 | g5:2 f5:2 d5:2 | e5:2 f5:2 g5:2 | d5:6', h: 'f4:6 | g4:6 | a4:6 | f4:6 | d4:6 | c4:6 | d4:6 | e4:6 | f4:6 | g4:6 | a4:6 | a4:6 | d4:6 | d4:6 | c4:6 | f4:6' };
const SONGS = {
  title: { bpm: 78, bar: 6, parts: { I: { ch: 'Dm Bb F C' }, A: THEME, B: RISE }, form: [
    ['I', 'harp arp 012343 v=.8 lo=50', 'strings pad 3 57 v=.6', 'ice arp 4..... v=.5 e=2 lo=69'],
    ['A', 'cello mel m t=-12', 'harp arp 012343 v=.8 lo=50', 'strings pad 3 57 v=.7', 'bass bass 0..... v=.7'],
    ['B', 'violin mel m', 'cello mel h t=-12 v=.7', 'harp arp 012343 v=.8 lo=50', 'strings pad 4 60 v=.9', 'choir pad 3 60 v=.6', 'bass bass 0...5.', 'drum hit x..... v=.6', 'sleigh hit x..... v=.5 e=2'],
    ['A', 'flute mel m', 'celesta mel m t=12 v=.35', 'horn mel h v=.7 t=-12', 'harp arp 012343 lo=50 v=.8', 'strings pad 4 57 v=.8', 'bass bass 0...5.', 'tom hit x.o.o. v=.45'],
    ['I', 'harp arp 012343 v=.7 lo=50', 'choir pad 3 57 v=.6', 'strings pad 2 50 v=.6']] },
  intro: { bpm: 63, bar: 6, parts: { I: { ch: 'Dm Dm Bb Bb' }, A: { ch: 'Dm F/C Bb F/A Gm Dm/F C A', m: THEME.m.split('|').slice(0, 8).join('|') } }, form: [
    ['I', 'strings pad 2 45 v=.8', 'ice arp ..4..5 v=.45 lo=69 e=2', 'deep hit x..... v=.4 e=4', 'choir pad 2 50 v=.4'],
    ['A', 'celesta mel m v=.7', 'strings pad 3 52 v=.8', 'cello mel m t=-12 v=.55', 'harp arp 0.2.3. v=.5 lo=50']] },

  /* ---------- days: three tunes that take turns, with pauses in which only the valley is heard ---------- */
  day1: { bpm: 96, bar: 8, parts: {
    A: { ch: 'F Dm7 Bb C F Am7 Gm7/C F', m: 'c5:2 f5:3 e5:1 c5:2 | d5:3 e5:1 f5:2 a4:2 | bb4:1 d5:1 f5:3 d5:1 bb4:2 | c5:3 d5:1 e5:2 g4:2 | a4:1 c5:1 f5:3 g5:1 a5:2 | g5:3 e5:1 c5:4 | bb4:1 d5:1 g5:3 f5:1 d5:2 | f5:6 r:2' },
    B: { ch: 'Dm Am Bb F Dm C Bb C', m: 'a4:1 d5:1 a5:3 g5:1 f5:2 | e5:3 f5:1 e5:2 c5:2 | d5:2 f5:3 g5:1 f5:2 | c5:5 r:1 a4:2 | a4:1 d5:1 a5:3 bb5:1 a5:2 | g5:3 a5:1 g5:2 e5:2 | f5:2 d5:2 bb4:2 d5:2 | c5:4 e5:2 g5:2', h: 'f4:8 | e4:8 | d4:8 | c4:8 | f4:8 | e4:8 | d4:8 | e4:8' },
    C: { ch: 'Bb F/A Gm7 F Bb F/A C C', m: 'd4:6 c4:2 | a3:6 c4:2 | bb3:4 d4:4 | c4:8 | d4:6 f4:2 | c4:4 a3:4 | g3:4 c4:4 | e4:8', s: 'r:2 f5:1 bb5:1 d6:2 r:2 | r:2 c5:1 f5:1 a5:2 r:2 | r:2 d5:1 g5:1 bb5:2 r:2 | r:2 c5:1 f5:1 a5:2 r:2 | r:2 f5:1 bb5:1 d6:2 r:2 | r:2 c5:1 f5:1 a5:2 r:2 | r:2 e5:1 g5:1 c6:2 r:2 | r:8' } },
    form: [
      ['A', 'cither arp 02314231 lo=53', 'bass bass 0.....5. v=.8', 'strings pad 3 57 v=.45 g=2'],
      ['A', 'flute mel m', 'cither arp 02314231 lo=53', 'bass bass 0..0..5.', 'tom hit x..o..o. v=.6', 'shaker hit o.x.o.x. v=.7', 'strings pad 3 57 v=.5 g=1', 'anvil hit ....x... e=2 g=3'],
      ['B', 'violin mel m', 'flute mel h g=2 v=.6', 'harp arp 01234321 lo=50', 'bass bass 0..0..5.', 'tom hit x..o.oo. v=.7', 'shaker hit o.x.o.x. v=.8', 'strings pad 3 57 v=.6', 'horn mel h v=.55 t=-12 g=3'],
      ['C', 'cello mel m', 'celesta mel s v=.7', 'harp arp 0.2.3.2. lo=50 v=.8', 'strings pad 3 58 v=.6'],
      ['A', 'flute mel m', 'violin mel m t=-12 v=.6 g=2', 'cither arp 02314231 lo=53', 'pizz arp 2.3.2.3. lo=57 v=.6 g=1', 'bass bass 0..0..5.', 'tom hit x..o..o. v=.7', 'shaker hit oxxxoxxx v=.6', 'strings pad 3 57 v=.6', 'anvil hit ....x... e=2 g=3', 'sleigh hit x...x... v=.6 g=4'],
      ['r', 10]] },
  day2: { bpm: 104, bar: 6, vol: .82, parts: {
    A: { ch: 'Am F C G Am F G C', m: 'e5:2 a5:3 b5:1 | c6:2 a5:2 f5:2 | g5:2 e5:3 d5:1 | d5:6 | e5:2 a5:3 b5:1 | c6:3 b5:1 a5:2 | b5:2 g5:2 d5:2 | e5:6', h: 'c4:6 | c4:6 | e4:6 | d4:6 | c4:6 | c4:6 | b3:6 | c4:6' },
    B: { ch: 'F C/E Dm G F C/E Dm7 G', m: 'a5:3 g5:1 f5:2 | g5:3 f5:1 e5:2 | f5:2 a5:2 d5:2 | g5:4 d5:2 | a5:3 b5:1 c6:2 | c6:2 g5:2 e5:2 | f5:2 e5:2 d5:2 | b4:2 d5:2 g5:2', h: 'a3:6 | g3:6 | f3:6 | g3:6 | a3:6 | g3:6 | f3:6 | g3:6' } },
    form: [
      ['A', 'harp arp 0.2.3. lo=48', 'strings pad 3 55 v=.45 g=1', 'celesta mel m t=0 v=.8'],
      ['A', 'flute mel m t=-12', 'harp arp 012321 lo=48', 'bass bass 0.....', 'tom hit x...o. v=.5', 'sleigh hit x..... v=.5', 'strings pad 3 55 v=.55'],
      ['B', 'violin mel m t=-12', 'cello mel h v=.8', 'harp arp 012321 lo=48', 'bass bass 0...5.', 'tom hit x.o.o. v=.55', 'sleigh hit x..... v=.6', 'strings pad 3 57 v=.6', 'celesta arp ..4.5. lo=60 v=.4 g=2'],
      ['A', 'flute mel m t=-12', 'celesta mel m v=.4', 'horn mel h v=.5 g=3', 'cello mel h t=-12 v=.6 g=1', 'pizz arp ..1.2. lo=55 v=.8', 'bass bass 0.....', 'tom hit x.o.o. v=.6', 'sleigh hit x..... v=.7', 'strings pad 3 55 v=.65'],
      ['B', 'cello mel h', 'harp arp 0.2.3. lo=48 v=.8', 'celesta mel m v=.55', 'strings pad 3 55 v=.5'],
      ['r', 12]] },
  day3: { bpm: 100, bar: 6, tr: 2, vol: .84, parts: { A: THEME, B: RISE }, form: [
      ['A', 'cither arp 012343 lo=50 v=.9', 'flute mel m', 'bass bass 0.....', 'tom hit x...o. v=.5', 'shaker hit o.x.x. v=.5', 'strings pad 3 57 v=.45 g=1'],
      ['B', 'violin mel m', 'harp arp 012343 lo=50', 'cello mel h t=-12 v=.7', 'bass bass 0...5.', 'tom hit x.o.o. v=.65', 'shaker hit o.x.x. v=.7', 'strings pad 3 58 v=.6', 'anvil hit ....x. e=2 g=3', 'horn mel h t=-12 v=.4 g=4'],
      ['A', 'piano mel m v=.9', 'harp arp 0.2.3. lo=50 v=.8', 'cello mel h t=-12 v=.6', 'strings pad 3 55 v=.5'],
      ['r', 13]] },

  night: { bpm: 62, bar: 8, vol: 1.1, parts: {
    A: { ch: 'Fmaj7 Dm7 Bbmaj7 C F/A Dm7 Gm7 Csus', m: 'c5:6 a4:2 | a4:8 | bb4:4 c5:2 d5:2 | c5:6 r:2 | c5:4 f5:4 | e5:2 d5:2 a4:4 | bb4:4 a4:2 g4:2 | g4:8' },
    B: { ch: 'Bbmaj7 F/A Gm7 Dm Bbmaj7 F/A Gm7 C', m: 'd5:4 f5:4 | c5:8 | bb4:4 d5:4 | a4:8 | d5:4 f5:2 g5:2 | a5:6 f5:2 | d5:4 c5:2 bb4:2 | c5:8' } }, form: [
      ['A', 'piano arp 0.2.4.3. lo=46', 'strings pad 3 55 v=.45'],
      ['A', 'celesta mel m', 'piano arp 0.2.4.3. lo=46', 'strings pad 3 55 v=.5', 'cello bass 0....... v=.45'],
      ['B', 'cello mel m t=-12', 'harp arp 0.2.3.4. lo=48 v=.8', 'strings pad 3 57 v=.55', 'choir pad 3 57 v=.45 g=1', 'ice arp ....5... lo=69 v=.35 e=2'],
      ['A', 'flute mel m v=.7', 'piano arp 0.2.4.3. lo=46 v=.9', 'strings pad 3 55 v=.5', 'cello bass 0....... v=.45'],
      ['r', 9]] },

  storm: { bpm: 108, bar: 8, vol: 1.1, tight: .42, parts: {
    A: { ch: 'Dm Dm Bb C Dm Dm Gm A', m: 'a3:4 d4:4 | c4:4 a3:4 | bb3:2 c4:2 d4:4 | c4:8 | a3:4 d4:4 | f4:4 e4:4 | d4:4 bb3:4 | a3:4 c#4:4' },
    B: { ch: 'Bb C Dm F Gm Dm/F Eb A', m: 'd5:8 | e5:8 | f5:6 e5:2 | c5:8 | d5:8 | d5:4 a4:4 | bb4:8 | a4:4 c#5:4', h: 'bb3:8 | c4:8 | d4:8 | a3:8 | bb3:8 | a3:8 | g3:8 | a3:8' } }, form: [
      ['A', 'stab arp 00203021 lo=50', 'strings bass 0....... v=.9', 'drum hit x.....o. v=.6', 'tom hit x.oox.oo v=.4', 'shiver pad 2 69 v=.35'],
      ['A', 'horn mel m', 'stab arp 00203021 lo=50', 'strings bass 0....... v=.9', 'drum hit x.....o. v=.7', 'tom hit xooxooxo v=.5', 'shiver pad 2 69 v=.45'],
      ['B', 'choir mel m v=1.1', 'violin mel m v=.55', 'horn mel h v=.8', 'stab arp 02320232 lo=50', 'strings pad 3 52 v=.7', 'bass bass 0..0..0.', 'drum hit x...o.o. v=.8', 'tom hit xooxooxo v=.55'],
      ['A', 'cello mel m v=1.1', 'horn mel m v=.6', 'stab arp 0.2.3.2. lo=50 v=.8', 'strings pad 3 50 v=.6', 'drum hit x....... v=.7', 'shiver pad 2 69 v=.4'],
      ['r', 3]] },
  frost: { bpm: 56, bar: 8, parts: { A: { ch: 'Dm Bbm Dm Bbm Gm Eb A A', m: 'a3:6 f3:2 | f3:8 | a3:6 d4:2 | db4:8 | bb3:6 a3:2 | g3:8 | a3:6 g3:2 | e3:8' } }, form: [
      ['A', 'strings pad 3 45', 'deep hit x....... e=2', 'ice arp ..4...5. lo=69 v=.8', 'choir pad 2 50 v=.6', 'shiver pad 1 74 v=.35'],
      ['A', 'cello mel m', 'strings pad 3 45', 'deep hit x....... e=2', 'drum hit ....o... v=.5', 'ice arp ....5..6 lo=69 v=.6', 'choir pad 3 57 v=.8', 'shiver pad 2 69 v=.45'],
      ['A', 'horn mel m v=.6', 'piano arp 0.....3. lo=45 v=.9', 'strings pad 2 45 v=.8', 'deep hit x....... e=2 v=.8', 'choir pad 2 50 v=.6']] },
  danger: { bpm: 138, bar: 8, vol: .8, tight: .20, parts: {
    A: { ch: 'Dm Dm F C Dm Dm Bb A', m: 'd4:3 d4:1 f4:4 | e4:3 d4:1 a3:4 | c4:3 c4:1 f4:4 | g4:6 e4:2 | a4:3 g4:1 f4:4 | e4:3 f4:1 d4:4 | bb3:4 d4:4 | c#4:4 e4:4' },
    B: { ch: 'Gm Dm Bb F Gm Dm Eb A', m: 'd5:2 g5:4 bb5:2 | a5:6 f5:2 | d5:2 f5:4 bb5:2 | a5:8 | bb5:4 g5:4 | a5:4 f5:4 | g5:4 bb5:4 | a5:8', h: 'bb3:8 | a3:8 | bb3:8 | c4:8 | d4:8 | d4:8 | bb3:8 | c#4:8' } }, form: [
      ['A', 'stab arp 0.000.000.003.2. lo=50', 'bass bass 0.0.0.0.', 'drum hit x..xx.x. ', 'tom hit x.xxx.xxx.xxx.xx v=.6', 'shiver pad 2 69 v=.4'],
      ['A', 'horn mel m v=1.1', 'stab arp 0.000.000.003.2. lo=50', 'bass bass 0.0.0.0.', 'drum hit x..xx.x. ', 'tom hit x.xxx.xxx.xxx.xx v=.7', 'anvil hit ..x...x. v=1.2', 'shiver pad 2 69 v=.45'],
      ['B', 'violin mel m', 'horn mel h v=.9', 'stab arp 0.202.203.203.20 lo=50', 'strings pad 3 55 v=.6', 'bass bass 0.0.0.0.', 'drum hit x..xx.xx', 'tom hit x.xxx.xxx.xxx.xx v=.7', 'anvil hit ..x...x. v=1.2', 'choir pad 3 60 v=.6']] },

  low: { bpm: 58, bar: 6, parts: { A: { ch: 'Dm F/C Bb F/A Gm Dm/F C A Dm F Bb C Bb F/A A Dm', m: THEME.m.split('|').slice(0, 14).join('|') + '| a4:2 g4:2 e4:2 | a4:6' } }, form: [
      ['A', 'piano mel m', 'piano arp 0..2.. lo=45 v=.7', 'strings pad 2 50 v=.4'],
      ['A', 'cello mel m t=-12', 'piano arp 0.23.2 lo=45 v=.7', 'strings pad 3 55 v=.5'],
      ['r', 9]] },
  sad: { bpm: 52, bar: 6, parts: { A: { ch: 'Dm F/C Bb F/A Gm Dm/F C A Dm F Bb C Bb F/A A Dm', m: THEME.m.split('|').slice(0, 14).join('|') + '| a4:2 g4:2 e4:2 | a4:6' } }, form: [
      ['A', 'cello mel m t=-12 v=1.1', 'strings pad 3 52 v=.55', 'choir pad 2 57 v=.4'],
      ['A', 'violin mel m v=.8', 'cello mel m t=-12 v=.5', 'strings pad 3 55 v=.6', 'choir pad 3 57 v=.5', 'harp arp 0.2.3. lo=50 v=.6'],
      ['r', 4]] },
  finale: { bpm: 80, bar: 6, parts: { I: { ch: 'F F/A Bb C', m: 'c4:6 | f4:6 | f4:6 | g4:6' }, A: { ch: 'F Am/C Bb F/A Gm7 Dm C C7 F Dm Bb C Bb F/A Gm7/C F', m: THEME.m, h: 'c4:6 | c4:6 | d4:6 | c4:6 | bb3:6 | a3:6 | c4:6 | bb3:6 | c4:6 | a3:6 | bb3:6 | c4:6 | d4:6 | c4:6 | bb3:6 | a3:6' }, B: { ...RISE, ch: 'Bb C Dm F/C Gm F/A Bb C Bb C Dm F Bb Gm C F', m: RISE.m.replace('e5:4 c#5:2', 'e5:4 g5:2').replace(/d5:6$/, 'f5:6') } }, form: [
      ['I', 'strings pad 3 57 v=.8', 'harp arp 012343 lo=53', 'horn mel m t=0 v=.6', 'choir pad 2 57 v=.4', 'swell hit x..... e=4 v=.6'],
      ['A', 'violin mel m v=.9', 'cello mel m t=-12 v=.8', 'harp arp 012343 lo=53', 'strings pad 4 58', 'choir pad 3 60 v=.6', 'bass bass 0.....', 'sleigh hit x..... v=.5', 'drum hit x..... v=.6 e=2'],
      ['B', 'violin mel m', 'flute mel m v=.8', 'horn mel h v=.9', 'harp arp 012343 lo=53', 'strings pad 4 60 v=1.1', 'choir pad 4 62', 'bass bass 0...5.', 'drum hit x...o.', 'tom hit x.o.o. v=.5', 'sleigh hit x.x.x. v=.5', 'swell hit x..... e=8 v=.7', 'bell hit x..... e=8 v=.5'],
      ['A', 'violin mel m', 'choir mel m v=1.1', 'horn mel h', 'celesta mel m t=12 v=.4', 'harp arp 012343 lo=53', 'strings pad 4 58 v=1.1', 'bass bass 0...5.', 'drum hit x...o. v=.9', 'tom hit x.o.o. v=.5', 'sleigh hit x.x.x. v=.5'],
      ['I', 'harp arp 012343 lo=53', 'strings pad 3 57 v=.8', 'choir pad 3 57 v=.6', 'celesta arp ..4.5. lo=65 v=.5']] },
};
if (typeof module !== 'undefined') module.exports = { SONGS };
