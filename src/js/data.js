/* ============================================================
   THE NUMBERS AND WORDS OF THE RULES
   ============================================================ */
const RES = ['wood', 'coal', 'iron', 'food', 'sun'], RES_NAME = { wood: 'Wood', coal: 'Coal', iron: 'Iron', food: 'Food', sun: 'Sunstone' };
const DAY_SEC = 120, START_HOUR = 7.4;

/* places: ring 1 to 3 around the Furnace, fixed places at the edge. a = angle, r = distance */
const PADS = [
  ...[0, 60, 120, 180, 240, 300].map((a, i) => ({ id: 'a' + i, a, r: 12.6, ring: 1 })),
  ...[18, 54, 126, 162, 198, 234, 306, 342].map((a, i) => ({ id: 'b' + i, a, r: 21.8, ring: 2 })),
  ...[2, 33, 147, 178, 205, 335, 253, 287].map((a, i) => ({ id: 'c' + i, a, r: 30.6, ring: 3 })),
  { id: 'coal', a: 222, r: 36.5, only: 'coalmine' }, { id: 'iron', a: 318, r: 36.5, only: 'ironmine' }, { id: 'lake', x: 25, z: 26.5, face: [.55, .83], only: 'fishery' },
  { id: 'west', a: 112, r: 32, only: 'watchtower' }, { id: 'east', a: 69, r: 32, only: 'watchtower' }, { id: 'hill', x: 0, z: -47, face: [0, 1], only: 'beacon' },
].map(p => { const a = (p.a || 0) * Math.PI / 180, x = p.x ?? Math.cos(a) * p.r, z = p.z ?? Math.sin(a) * p.r, f = p.face || [-Math.cos(a), -Math.sin(a)]; return { ...p, x, z, r: Math.hypot(x, z), yaw: Math.atan2(f[0], f[1]) }; });
const PAD = Object.fromEntries(PADS.map(p => [p.id, p])), RING_NEEDS = { 1: 1, 2: 2, 3: 4 };

/* the Furnace: six levels */
const FURNACE = [null,
  { heat: 2, ring: 15.5, cost: null }, { heat: 3, ring: 19.5, cost: { wood: 80 }, hours: 6 }, { heat: 4, ring: 24, cost: { wood: 150, coal: 40 }, hours: 9 },
  { heat: 5, ring: 28.5, cost: { wood: 210, coal: 90, iron: 45 }, hours: 12 }, { heat: 6, ring: 33, cost: { wood: 280, coal: 140, iron: 110, sun: 1 }, hours: 15 }, { heat: 7, ring: 39, cost: { wood: 340, coal: 200, iron: 180, sun: 3 }, hours: 18 }];
const HEAT_DEG = 9, BURN = .74, COAL_HEAT = 2.5;

/* buildings. out = yield per worker and hour, slots = workers, need = Furnace level for each stage, warm = degrees kept inside */
const BUILD = {
  shelter: { name: 'Shelter', max: 8, beds: [4, 6, 9], warm: [5, 12, 19], cost: [{ wood: 30 }, { wood: 70, iron: 6 }, { wood: 130, iron: 34 }], hours: [5, 9, 13], need: [1, 3, 5], text: 'A warm place to sleep. People without a bed freeze by the fire.', up: ['', 'Log walls and a chimney: more beds, much warmer.', 'A real stone house for a big family.'] },
  sawmill: { name: 'Sawmill', max: 2, res: 'wood', out: 1.4, slots: [3, 4, 5], warm: [2, 7, 12], cost: [{ wood: 20 }, { wood: 80, iron: 12 }, { wood: 150, iron: 45 }], hours: [4, 9, 13], need: [1, 3, 5], text: 'Turns the forest into planks and fuel.', up: ['', 'A steam saw cuts half again as much.', 'A great saw and a crane for whole trunks.'] },
  hunter: { name: "Hunter's Lodge", max: 2, res: 'food', out: .45, outside: true, slots: [3, 4, 5], warm: [2, 7, 12], cost: [{ wood: 25 }, { wood: 75, iron: 10 }, { wood: 140, iron: 40 }], hours: [4, 9, 13], need: [1, 3, 5], text: 'Hunters follow the tracks and bring food home. They cannot hunt in a blizzard.', up: ['', 'Better bows and a smokehouse.', 'The best hunters of the valley.'] },
  cookhouse: { name: 'Cookhouse', max: 1, slots: [1, 2, 2], warm: [3, 9, 14], cost: [{ wood: 45 }, { wood: 90, iron: 14 }, { wood: 160, iron: 45 }], hours: [6, 10, 14], need: [1, 3, 5], text: 'Hot soup: every ration feeds more people, and full bellies lift the spirit.', up: ['', 'An oven for fresh bread.', 'A dining hall for everybody.'] },
  storehouse: { name: 'Storehouse', max: 1, slots: [0, 0, 0], warm: [0, 0, 0], cap: [220, 480, 900], cost: [{ wood: 50 }, { wood: 110, iron: 16 }, { wood: 190, iron: 55 }], hours: [6, 10, 14], need: [1, 3, 5], text: 'Room for more supplies. What does not fit is lost in the snow.', up: ['', 'A dry barn with a hoist.', 'A silo that lasts a whole winter.'] },
  coalmine: { name: 'Coal Mine', max: 1, res: 'coal', out: .86, slots: [3, 4, 6], warm: [6, 10, 14], cost: [{ wood: 60 }, { wood: 110, iron: 22 }, { wood: 190, iron: 70 }], hours: [7, 11, 15], need: [2, 3, 5], text: 'Coal burns far longer than wood.', up: ['', 'A winding tower reaches deeper seams.', 'A steam engine does the lifting.'] },
  ironmine: { name: 'Iron Mine', max: 1, res: 'iron', out: .82, slots: [3, 4, 5], warm: [6, 10, 14], cost: [{ wood: 90, coal: 20 }, { wood: 140, iron: 35 }, { wood: 220, iron: 90 }], hours: [8, 12, 16], need: [3, 4, 5], text: 'Iron for better buildings, tools and the Furnace itself.', up: ['', 'A crane lifts the heavy ore.', 'A smelter that never sleeps.'] },
  fishery: { name: 'Fishing Hut', max: 1, res: 'food', out: .48, slots: [2, 3, 4], warm: [3, 8, 13], cost: [{ wood: 55 }, { wood: 95, iron: 14 }, { wood: 160, iron: 45 }], hours: [6, 10, 14], need: [2, 3, 5], text: 'Fish from under the ice. Steady food, even in most storms.', up: ['', 'More holes, more hooks.', 'Nets, a boat and a big smokehouse.'] },
  infirmary: { name: 'Infirmary', max: 1, beds2: [3, 6, 10], slots: [1, 2, 3], warm: [10, 18, 26], cost: [{ wood: 60 }, { wood: 100, iron: 18 }, { wood: 180, iron: 55 }], hours: [7, 11, 15], need: [2, 3, 5], text: 'The sick get well three times faster here.', up: ['', 'Clean rooms and herb beds.', 'A hospital with a glass garden.'] },
  hall: { name: 'Hearth Hall', max: 1, slots: [0, 0, 0], warm: [6, 14, 22], spirit: [7, 13, 20], cost: [{ wood: 60 }, { wood: 130, iron: 20 }, { wood: 230, iron: 65 }], hours: [6, 12, 16], need: [2, 3, 5], text: 'Songs and stories around the fire. Lifts the spirit every evening.', up: ['', 'A longhouse with carved beams.', 'A great hall with a bell.'] },
  workshop: { name: 'Workshop', max: 1, slots: [2, 3, 4], warm: [4, 10, 15], cost: [{ wood: 70 }, { wood: 130, iron: 28 }, { wood: 220, iron: 80, sun: 1 }], hours: [7, 12, 16], need: [2, 3, 5], text: 'Clever people work on inventions that change everything.', up: ['', 'Lathes and gears: second row of inventions.', 'A brass dome with an eye to the stars: third row.'] },
  watchtower: { name: 'Watchtower', max: 2, slots: [1, 2, 2], warm: [4, 8, 12], guard: [2, 4, 7], cost: [{ wood: 55 }, { wood: 100, iron: 22 }, { wood: 170, iron: 65 }], hours: [6, 10, 14], need: [2, 3, 5], text: 'Watches over the night. Shoots at wolves and raiders.', up: ['', 'A stronger bow on stone feet.', 'A stone tower with a fire bowl.'] },
  scout: { name: 'Scout Camp', max: 1, slots: [0, 0, 0], teams: [1, 2, 2], warm: [3, 8, 13], cost: [{ wood: 75 }, { wood: 130, iron: 26 }, { wood: 210, iron: 75, sun: 1 }], hours: [7, 11, 15], need: [3, 3, 5], text: 'Sends scouts into the frozen lands. They bring back people, supplies and secrets.', up: ['', 'Sled dogs and a second team.', 'A balloon that sees beyond the mountains.'] },
  greenhouse: { name: 'Greenhouse', max: 2, res: 'food', out: .74, needsHeat: true, slots: [2, 3, 4], warm: [8, 15, 22], cost: [{ wood: 120, iron: 40 }, { wood: 170, iron: 75 }, { wood: 250, iron: 120, sun: 1 }], hours: [9, 13, 17], need: [4, 4, 5], text: 'Green leaves in the middle of winter. Works in every weather, but only inside the ring of warmth.', up: ['', 'A big glass house.', 'A palace of glass and light.'] },
  beacon: { name: 'Aurora Beacon', max: 1, slots: [0, 0, 0, 0], warm: [0, 0, 0, 0], cost: [{ wood: 220, iron: 60 }, { wood: 260, iron: 120, coal: 60 }, { wood: 200, iron: 180, sun: 2 }, { iron: 120, coal: 120, sun: 4 }], hours: [8, 10, 12, 14], need: [4, 5, 5, 5], shards: [0, 0, 2, 4], text: 'A light that can be seen across the whole frozen world.', up: ['', 'The tower rises.', 'The golden frame for the great lens. Needs 2 lens shards.', 'The heart of the Beacon. Needs all 4 lens shards.'] },
};
const YIELD = [1, 1.55, 2.2], BUILD_ORDER = ['shelter', 'sawmill', 'hunter', 'cookhouse', 'storehouse', 'infirmary', 'hall', 'workshop', 'scout', 'greenhouse'];

/* inventions: four paths */
const TECH = {
  h1: { path: 0, row: 1, name: 'Fine Grates', text: 'The Furnace burns 15% less fuel.', cost: { wood: 50 }, hours: 10 },
  h2: { path: 0, row: 1, name: 'Brick Lining', text: 'Inside the ring it is 3 degrees warmer.', cost: { wood: 40, coal: 40 }, hours: 14, after: 'h1' },
  h3: { path: 0, row: 2, name: 'Safety Valve', text: 'Overdrive builds up pressure half as fast.', cost: { coal: 50, iron: 30 }, hours: 18, after: 'h2' },
  h4: { path: 0, row: 2, name: 'Long Pipes', text: 'The ring of warmth reaches 4 meters further.', cost: { wood: 100, iron: 55 }, hours: 24, after: 'h3' },
  h5: { path: 0, row: 3, name: 'Sunstone Core', text: 'The Furnace burns a further 25% less fuel.', cost: { coal: 100, iron: 90, sun: 2 }, hours: 32, after: 'h4' },
  c1: { path: 1, row: 1, name: 'Double Walls', text: 'All shelters are 4 degrees warmer.', cost: { wood: 60 }, hours: 11 },
  c2: { path: 1, row: 1, name: 'Bunk Beds', text: 'One more bed in every shelter.', cost: { wood: 70 }, hours: 14, after: 'c1' },
  c3: { path: 1, row: 2, name: 'Herb Lore', text: 'The sick recover 50% faster.', cost: { wood: 60, iron: 20 }, hours: 18, after: 'c2' },
  c4: { path: 1, row: 2, name: 'Wool Coats', text: 'People lose warmth 30% slower outside.', cost: { wood: 80, iron: 30 }, hours: 24, after: 'c3' },
  c5: { path: 1, row: 3, name: 'Heated Floors', text: 'All shelters are another 7 degrees warmer.', cost: { wood: 140, iron: 100, sun: 1 }, hours: 32, after: 'c4' },
  w1: { path: 2, row: 1, name: 'Sharp Saws', text: 'Sawmills cut 25% more wood.', cost: { wood: 50 }, hours: 10 },
  w2: { path: 2, row: 1, name: 'Smoked Meat', text: 'Hunters and fishers bring 20% more food.', cost: { wood: 60 }, hours: 14, after: 'w1' },
  w3: { path: 2, row: 2, name: 'Ore Carts', text: 'Mines yield 25% more.', cost: { wood: 90, iron: 25 }, hours: 18, after: 'w2' },
  w4: { path: 2, row: 2, name: 'Steam Hammers', text: 'Building goes 40% faster.', cost: { coal: 60, iron: 60 }, hours: 24, after: 'w3' },
  w5: { path: 2, row: 3, name: 'Night Shift Lamps', text: 'All workplaces yield 15% more.', cost: { coal: 100, iron: 90, sun: 1 }, hours: 32, after: 'w4' },
  f1: { path: 3, row: 1, name: 'Weather Glass', text: 'The forecast sees 3 days further and is always right.', cost: { wood: 40 }, hours: 10 },
  f2: { path: 3, row: 1, name: 'Snow Shoes', text: 'Scouts are 35% faster. Hunters keep going at half speed in a blizzard.', cost: { wood: 60 }, hours: 14, after: 'f1' },
  f3: { path: 3, row: 2, name: 'Fire Bolts', text: 'Watchtowers hit twice as hard.', cost: { wood: 60, coal: 40, iron: 25 }, hours: 18, after: 'f2' },
  f4: { path: 3, row: 2, name: 'Palisade', text: 'A strong fence. Attackers steal and hurt half as much.', cost: { wood: 180, iron: 30 }, hours: 24, after: 'f3' },
  f5: { path: 3, row: 3, name: 'Star Charts', text: 'Scouts find twice as many supplies.', cost: { iron: 80, sun: 2 }, hours: 32, after: 'f4' },
};
const PATHS = ['Furnace', 'Homes', 'Work', 'Frontier'];

/* oaths: every three days the people ask for a promise. One of two, forever. */
const OATHS = [
  { day: 3, title: 'How shall we work?', say: 'The people gather around the Furnace. They want to know what their days will look like.', pick: [
    { id: 'long', name: 'Long Days', text: 'We work until the lamps burn low.', good: 'Work 2 hours longer', bad: 'Spirit -7' }, { id: 'evenings', name: 'Fireside Evenings', text: 'When the bell rings, we come home.', good: 'Spirit +9', bad: 'Work ends 1 hour earlier' }] },
  { day: 6, title: 'What is in the pot?', say: 'The cooks ask how the supplies should be shared.', pick: [
    { id: 'thin', name: 'Soup for All', text: 'Thinner soup, but nobody goes without.', good: 'People eat 25% less', bad: 'Spirit -5, the sick recover slower' }, { id: 'hearty', name: 'Hearty Meals', text: 'A full bowl keeps the cold away.', good: 'Spirit +6, people stay warm longer', bad: 'People eat 20% more' }] },
  { day: 9, title: 'Who may come in?', say: 'Lights in the snow. More and more wanderers follow the smoke of our Furnace.', pick: [
    { id: 'open', name: 'Open Gates', text: 'Nobody is turned away. Not here.', good: 'Many more people arrive, Spirit +4', bad: 'Newcomers often arrive sick' }, { id: 'proven', name: 'Proven Hands', text: 'We take in those who can carry their weight.', good: 'Work +10%', bad: 'Fewer people arrive, Spirit -3' }] },
  { day: 12, title: 'The nights grow dangerous', say: 'Eyes glow at the edge of the forest. The people want to know how we protect ourselves.', pick: [
    { id: 'watch', name: 'Night Watch', text: 'Torches on every path.', good: 'Attackers are half as dangerous', bad: 'Uses 6 extra coal every night' }, { id: 'lock', name: 'Locked Doors', text: 'At night, everybody stays inside.', good: 'Nobody is hurt in attacks', bad: 'Attackers steal more' }] },
  { day: 15, title: 'What keeps us going?', say: 'The Great Frost is close. The people need something to hold on to.', pick: [
    { id: 'stories', name: 'Keepers of Stories', text: 'We remember who we were.', good: 'Spirit +12', bad: 'Inventions take 20% longer' }, { id: 'makers', name: 'Circle of Makers', text: 'We build who we will be.', good: 'Inventions 40% faster, building 15% faster', bad: 'Spirit -4' }] },
  { day: 18, title: 'The last promise', say: 'Two more sunrises until the Great Frost. All eyes are on you.', pick: [
    { id: 'together', name: 'All Under One Roof', text: 'We share every room and every blanket.', good: 'All homes +7 degrees during the Great Frost', bad: 'Illness spreads faster' }, { id: 'furnacefirst', name: 'The Furnace First', text: 'The fire must not die, whatever it takes.', good: 'Overdrive is safe, 20% less fuel', bad: 'Spirit -8' }] },
];

/* what kind of person someone is */
const TRAITS = {
  strong: { name: 'Strong', text: 'Carries twice as much. 20% more wood, coal and iron.' }, tracker: { name: 'Tracker', text: 'Reads every footprint. 30% more food from hunting.' }, tinkerer: { name: 'Tinkerer', text: 'Always has a screw in the pocket. Inventions go faster.' },
  healer: { name: 'Healer', text: 'Knows every herb. The sick recover faster.' }, hardy: { name: 'Hardy', text: 'Hardly feels the cold.' }, cheerful: { name: 'Cheerful', text: 'Laughs even in a storm. Lifts the spirit.' }, cook: { name: 'Good Cook', text: 'Makes a feast out of a turnip.' },
  brave: { name: 'Brave', text: 'First out of the door when wolves howl. A better guard and scout.' }, dreamer: { name: 'Dreamer', text: 'Looks at the sky a lot. Works a little slower, lifts the spirit.' }, frail: { name: 'Frail', text: 'Feels the cold more than others.' }, dogfriend: { name: 'Friend of Dogs', text: 'Ash follows them everywhere.' }, singer: { name: 'Singer', text: 'Knows all the old songs. Lifts the spirit.' }, early: { name: 'Early Bird', text: 'Up before the sun. Works 10% more.' }, quiet: { name: 'Quiet', text: 'Says little, sees everything.' },
};
const NAMES = 'Mira Tovi Ansel Runa Bao Ilse Kofi Freya Otto Leila Sven Nadia Amaru Greta Hugo Yuki Tomas Ada Emil Zora Lars Ines Bodil Rafi Petra Olin Suri Magnus Aiko Dario Elsa Jonah Marit Tariq Vera Nils Amina Bruno Signe Kenji Rosa Aksel Noor Edda Mateo Liv Oskar Priya Stellan Hana Felix Dagny Imani Gustav Lena Idris Solveig Marco Thea Viktor Anouk Eino Sofia Halvar Meera Kasper Ylva Samir Britta Joao Astrid Luka Femi Ragna Pavel Naima Torben Celia Arvid Mina Elio Sunniva Abel Karin Odin Tala Fritjof Beatriz Hakon Selma Ravi Ingrid Milo Aurora Bjorn Paloma Stig Yara Leif Dunya Remy Tuva Casper Nia Holger Esra Finn Lucia Ivar Safiya Alma Knut Zuri Edvin Maja Omar Siri Theo'.split(' ');

/* the weather plan of the campaign: day -> [degrees, storm hours start, storm length]; the seed shifts it a little */
const WINTER = { temp: [-10, -11, -12, -14, -16, -24, -30, -20, -21, -23, -25, -40, -36, -27, -30, -46, -42, -33, -35, -38, -52, -66, -74, -70, -40, -14], storms: [[6, 15, 11], [11, 13, 15], [15, 10, 14]], frost: [20.6, 24.25] };
const DIFF = [
  { id: 0, name: 'Gentle', text: 'For the story and the lights in the windows.', cold: -9, burn: .8, eat: .85, ill: .55, raid: .6, gift: 1.4 },
  { id: 1, name: 'Winter', text: 'The way it is meant to be played.', cold: 0, burn: 1, eat: 1, ill: 1, raid: 1, gift: 1 },
  { id: 2, name: 'Iron Winter', text: 'Colder, hungrier, without mercy.', cold: 5, burn: 1.1, eat: 1.1, ill: 1.3, raid: 1.35, gift: .9 }];

/* lasting gifts: bought with embers, which every settlement leaves behind. They help all later settlements. */
const PERKS = {
  pack: { name: 'Full Sleds', icon: 'sled', max: 3, cost: 8, text: 'Start with 40 more wood and 15 more food.' }, hands: { name: 'One More Friend', icon: 'people2', max: 2, cost: 16, text: 'One more person comes along from the start.' },
  coat: { name: "Grandmother's Coats", icon: 'coat', max: 3, cost: 10, text: 'People lose warmth 8% slower.' }, stoker: { name: 'Old Stoker Tricks', icon: 'fire', max: 3, cost: 12, text: 'The Furnace burns 5% less fuel.' },
  nose: { name: 'Fine Nose', icon: 'paw', max: 3, cost: 8, text: 'Ash finds things in the snow more often.' }, map: { name: 'Marked Paths', icon: 'map', max: 3, cost: 9, text: 'Scouts are 10% faster.' },
  heart: { name: 'Stubborn Hope', icon: 'heart', max: 2, cost: 10, text: 'The settlement starts with 6 more Spirit.' }, sun: { name: 'A Piece of Summer', icon: 'sun', max: 2, cost: 18, text: 'Start with a sunstone.' },
};
const TECH_ICON = { h1: 't_h1', h2: 't_h2', h3: 't_h3', h4: 't_h4', h5: 't_h5', c1: 't_c1', c2: 'bed', c3: 't_c3', c4: 'coat', c5: 't_c5', w1: 't_w1', w2: 't_w2', w3: 't_w3', w4: 't_w4', w5: 't_w5', f1: 't_f1', f2: 't_f2', f3: 't_f3', f4: 't_f4', f5: 't_f5' };
const OATH_ICON = { long: 'clock', evenings: 'mug', thin: 'bowl', hearty: 'food', open: 'people', proven: 'hammer', watch: 't_f3', lock: 'lock', stories: 'book', makers: 'gear', together: 'bed', furnacefirst: 'fire' };
const MEDAL_ICON = { spark: 'fire', roof: 'bed', storm: 'w_storm', frost: 'w_frost', beacon: 'star', nobody: 'heart', iron: 'iron', full: 'people2', maker: 'idea', map: 'map', gooddog: 'paw', spirit: 'heart', pack: 'good', stone: 'sun', green: 't_c3', rich: 'gift', endless: 'w_moon', endless2: 'w_sun' };
