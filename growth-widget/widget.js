// Phát triển trong 12 tuần: ghi kế hoạch trước, tick là đạt. Kế hoạch ở PLAN, ngày bắt đầu ở START.
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, well = { light: "#F4F4F4", dark: "#2C2C2C" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o }), pill = (label, color, { icon, font = 15, ...o }) => HStack({ spacing: 6, clip: "capsule", ...o }, icon ? Icon(icon, { font: 17, weight: "semibold", color }) : null, t(label, font, "semibold", { color, padding: { trailing: icon ? 4 : 0 } }));
  return { ground, well, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    main: (label, action, args, o = {}) => Button({ action, args }, pill(label, ground, { height: 40, padding: { horizontal: 16 }, background: ink, ...o })),
    quiet: (label, action, args, o = {}) => Button({ action, args }, pill(label, ink, { height: 32, padding: { horizontal: 12 }, border: { color: { color: ink, opacity: 0.2 }, width: 1 }, ...o })),
    round: (icon, label, action, args, o = {}) => Button({ action, args }, Icon(icon, { label, font: 17, color: gray, width: 32, height: 32, ...o })),
    hero: (label, value, font = 34, o = {}) => VStack({ align: "leading", spacing: 2 }, t(label, 15, "regular", { color: gray }), t(value, font, "bold", { contentTransition: "numericText", accentable: true, ...o })),
    chip: (value, font = 15, o = {}) => t(value, font, "bold", { color: ground, background: accent, cornerRadius: 10, height: 36, padding: { horizontal: 8 }, ...o }),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };
const DAY = 86400000;
const dayAt = (year, month, day) => Date.UTC(year, month - 1, day) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => { const date = new Date(when), p = {}; for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value; return dayAt(p.year, p.month, p.day); };
const partsOf = day => { const d = new Date(day * DAY); return { weekday: d.getUTCDay() }; };
const weekOf = (day, first = 1) => Array.from({ length: 7 }, (_, i) => day - (partsOf(day).weekday - first + 7) % 7 + i);

// Giấy trắng, mực đen, dấu son: cùng bộ với widget Thói quen và Nhân vật. Luôn sáng cả khi iPhone bật chế độ tối.
const P = c => ({ light: c, dark: c }), LEFT = { maxWidth: "infinity", frameAlign: "leading" }, PAPER = "#F8F7F4", INK = "#141416", RED = "#B3261E";
let BOARD, CHALK, DIM, MISS;
const theme = sun => { BOARD = sun ? RED : PAPER; CHALK = sun ? PAPER : INK; DIM = sun ? "#F2DAD7" : "#6A6966"; MISS = sun ? PAPER : RED; };
theme(false);
const { t, second, root } = system({ ground: P(PAPER), well: P("#EEF0F4"), ink: P(INK), gray: P("#6A6966"), accent: P(INK), muted: P("#6A6966") });
// Kế hoạch: mỗi mục một dòng, mỗi tuần một chữ. Tuần nào để null là chưa lên kế hoạch.
const ITEMS = [
  { id: "yt", name: "YouTube", plan: ["Cày Manga", "Cày Manga", "Cày Manga", "Cày Manga", null, null, null, null, null, null, null, null] },
  { id: "etf", name: "ETF", plan: ["250k", "250k", "250k", "250k", null, null, null, null, null, null, null, null] },
  { id: "od", name: "Đơn", goal: 25, plan: ["25 đơn", "25 đơn", "25 đơn", "25 đơn", null, null, null, null, null, null, null, null] },   // đơn: bấm +1 mỗi đơn trong ngày, đủ 25 đơn cả tuần thì tự đạt
];
// ---- Bộ nét cọ dùng chung: mọi hình vẽ là đa giác tính từ điểm, đơn vị pt trong khung w x h
const rng = s => { let a = (s * 2654435761) >>> 0 || 1; return () => { a = (a + 0x6D2B79F5) >>> 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x ^= x + Math.imul(x ^ (x >>> 7), 61 | x); return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; };
const u01 = v => Math.round(Math.min(1, Math.max(0, v)) * 1000) / 1000;
const poly = (p, w, h) => [...p.map(([x, y], i) => [i ? "L" : "M", u01(x / w), u01(y / h)]), ["Z"]];
const resample = (p, n) => { const L = [0]; for (let i = 1; i < p.length; i++) L.push(L[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); let j = 0;
  return Array.from({ length: n }, (_, i) => { const s = L[L.length - 1] * i / (n - 1); while (j < L.length - 2 && L[j + 1] < s) j++; const q = (s - L[j]) / (L[j + 1] - L[j] || 1); return [p[j][0] + (p[j + 1][0] - p[j][0]) * q, p[j][1] + (p[j + 1][1] - p[j][1]) * q]; }); };
const soft = p => { for (let k = 0; k < 2; k++) p = [p[0], ...p.slice(1).flatMap((q, i) => [0.25, 0.75].map(f => [p[i][0] + (q[0] - p[i][0]) * f, p[i][1] + (q[1] - p[i][1]) * f])), p[p.length - 1]]; return p; };   // bo tròn góc
// nét cọ: a, b = bề rộng ở đầu và đuôi (so với chỗ đậm nhất tại peak), rough = độ xơ mép
const brush = (pts, W, { seed = 1, a = 0.7, b = 0.3, rough = 0.06, n = 12, peak = 0.35 } = {}) => { const r = rng(seed), p = resample(pts, n), A = [], B = [];
  p.forEach(([x, y], i) => { const t = i / (n - 1), [x0, y0] = p[Math.max(0, i - 1)], [x1, y1] = p[Math.min(n - 1, i + 1)], L = Math.hypot(x1 - x0, y1 - y0) || 1, nx = -(y1 - y0) / L, ny = (x1 - x0) / L;
    const k = (t < peak ? a + (1 - a) * Math.sin(t / peak * Math.PI / 2) : b + (1 - b) * Math.cos((t - peak) / (1 - peak) * Math.PI / 2)) * (i === 0 || i === n - 1 ? 0.45 : 1) * W / 2, h1 = k * (1 + rough * (2 * r() - 1)), h2 = k * (1 + rough * (2 * r() - 1));
    A.push([x + nx * h1, y + ny * h1]); B.push([x - nx * h2, y - ny * h2]); }); return [...A, ...B.reverse()]; };
const blob = (cx, cy, R, seed, n = 30) => { const r = rng(seed), hs = [2, 3, 4, 5, 6].map(k => [k, (0.006 + 0.026 * r()) / k ** 0.35, r() * 6.3]); return Array.from({ length: n }, (_, i) => { const a = i * 2 * Math.PI / n, q = R * (1 + hs.reduce((s, [k, m, f]) => s + m * Math.sin(k * a + f), 0)); return [cx + q * Math.cos(a), cy + q * Math.sin(a)]; }); };
const Ink = (polys, w, h, fill, o = {}) => { const parts = [[]];   // một Path tối đa 200 bước: dài hơn thì chia ra nhiều Path chồng nhau
  for (const p of polys) { const q = poly(p, w, h); if (parts[parts.length - 1].length + q.length > 195) parts.push([]); parts[parts.length - 1].push(...q); }
  return parts.length === 1 ? Path({ d: parts[0], fill, width: w, height: h, ...o }) : ZStack({ width: w, height: h, ...o }, ...parts.map(d => Path({ d, fill, width: w, height: h }))); };
const tickP = (s, c, seed = 1, o = {}) => { const k = s / 14; return Ink([brush([[1.6, 7.6], [5.3, 11.4], [12.6, 2.4]].map(p => p.map(v => v * k)), 2.7 * k, { seed, a: 0.8, b: 0.4, peak: 0.4, n: 14, rough: 0.05 })], s, s, c, o); };
const crossP = (s, c, seed = 1, o = {}) => { const k = s / 16, S = p => p.map(q => q.map(v => v * k)); return Ink([brush(S([[1.8, 1.8], [8, 7.4], [14.2, 13.8]]), 3.3 * k, { seed, a: 0.9, b: 0.6, n: 9 }), brush(S([[14.2, 2], [8.4, 8], [1.8, 14.4]]), 3.1 * k, { seed: seed + 9, a: 0.9, b: 0.5, n: 9 })], s, s, c, o); };

const START = dayAt(2026, 12, 21);   // thứ Hai 21/12/2026 là ngày đầu của tuần 1
const WEEKS = 12;
const info = ctx => {
  const today = dayOf(ctx.now, ctx.timeZone), raw = Math.floor((today - START) / 7) + 1, wk = Math.min(Math.max(raw, 0), WEEKS), done = ctx.state.done || {}, orders = ctx.state.orders || {};
  const planned = (i, w) => ITEMS[i].plan[w - 1] != null;
  const weekOrders = w => { let n = 0; for (let d = 0; d < 7; d++) n += orders[START + (w - 1) * 7 + d] || 0; return n; };
  const ok = (i, w) => ITEMS[i].goal ? weekOrders(w) >= ITEMS[i].goal : !!done[ITEMS[i].id + "-" + w];
  let got = 0, due = 0; for (let w = 1; w <= WEEKS; w++) for (let i = 0; i < ITEMS.length; i++) if (planned(i, w)) { if (ok(i, w)) got++; if (w <= wk) due++; }
  const left = ITEMS.map((it, i) => ({ it, i })).filter(({ i }) => wk >= 1 && planned(i, wk) && !ok(i, wk) && !ITEMS[i].goal);
  let sumYt = 0, sumEtf = 0, sumOd = 0; for (let w = 1; w <= WEEKS; w++) { if (ok(0, w)) sumYt++; if (ok(1, w)) sumEtf += 250; sumOd += weekOrders(w); }
  const od = ITEMS.findIndex(x => x.goal), active = wk >= 1 && raw <= WEEKS;
  return { sumYt, sumEtf: sumEtf >= 1000 ? sumEtf / 1000 + "tr" : sumEtf + "k", sumOd, today, raw, wk, planned, ok, got, due, left, active, od, weekN: weekOrders(wk >= 1 ? wk : 1), todayN: orders[today] || 0, weekOrders, orders, state: (i, w) => !planned(i, w) ? "none" : ok(i, w) ? "done" : w < wk || raw > WEEKS ? "miss" : w === wk ? "now" : "later" };
};
// Chữ viết tay: nét bút vẽ bằng Path (không có font chữ tay), nghiêng nhẹ và run nhẹ như bút lông.
const GL = {" ":{"w":10,"s":[]},"+":{"w":26,"s":[[13,-18,13,0],[4,-9,22,-9]]},",":{"w":8,"s":[[5,-4,4,-3,3,-4,4,-5,5,-4,5,-2,3,0]]},"-":{"w":26,"s":[[4,-9,22,-9]]},".":{"w":8,"s":[[4,-5,3,-4,4,-3,5,-4,4,-5]]},"/":{"w":22,"s":[[20,-25,2,7]]},"0":{"w":20,"s":[[9,-21,6,-20,4,-17,3,-9,4,-4,6,-1,11,0,14,-1,16,-4,17,-12,16,-17,14,-20,9,-21]]},"1":{"w":20,"s":[[6,-17,11,-21,11,0]]},"2":{"w":20,"s":[[4,-16,6,-20,8,-21,12,-21,15,-19,16,-15,13,-10,3,0,17,0]]},"3":{"w":20,"s":[[5,-21,16,-21,10,-13,13,-13,15,-12,16,-11,17,-6,16,-3,14,-1,11,0,5,-1,3,-4]]},"4":{"w":20,"s":[[13,-21,3,-7,18,-7],[13,-21,13,0]]},"5":{"w":20,"s":[[15,-21,5,-21,4,-12,8,-14,14,-13,16,-11,17,-8,16,-3,14,-1,8,0,5,-1,3,-4]]},"6":{"w":20,"s":[[16,-18,15,-20,12,-21,7,-20,5,-17,4,-12,4,-7,5,-3,7,-1,10,0,14,-1,16,-3,17,-6,16,-10,14,-12,11,-13,7,-12,5,-10,4,-7]]},"7":{"w":20,"s":[[17,-21,7,0],[3,-21,17,-21]]},"8":{"w":20,"s":[[8,-21,5,-20,4,-18,5,-14,14,-11,17,-7,17,-4,15,-1,12,0,8,0,4,-2,3,-4,3,-7,6,-11,13,-13,15,-14,16,-16,15,-20,12,-21,8,-21]]},"9":{"w":20,"s":[[16,-14,15,-11,13,-9,10,-8,6,-9,4,-11,3,-14,4,-18,6,-20,10,-21,13,-20,15,-18,16,-14,16,-9,15,-4,13,-1,8,0,5,-1,4,-3]]},"C":{"w":21,"s":[[18,-16,15,-20,13,-21,9,-21,5,-18,3,-13,3,-8,5,-3,7,-1,9,0,13,0,15,-1,18,-5]]},"E":{"w":19,"s":[[4,-21,4,0],[4,-21,17,-21],[4,-11,12,-11],[4,0,17,0]]},"F":{"w":18,"s":[[4,-21,4,0],[4,-21,17,-21],[4,-11,12,-11]]},"H":{"w":22,"s":[[4,-21,4,0],[18,-21,18,0],[4,-11,18,-11]]},"M":{"w":24,"s":[[4,-21,4,0],[4,-21,12,0],[20,-21,12,0],[20,-21,20,0]]},"P":{"w":21,"s":[[4,-21,4,0],[4,-21,13,-21,16,-20,18,-17,18,-14,16,-11,13,-10,4,-10]]},"T":{"w":16,"s":[[8,-21,8,0],[1,-21,15,-21]]},"X":{"w":20,"s":[[3,-21,17,0],[17,-21,3,0]]},"Y":{"w":18,"s":[[1,-21,9,-11,9,0],[17,-21,9,-11]]},"a":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3]]},"b":{"w":19,"s":[[4,-21,4,0],[4,-11,8,-14,11,-14,15,-11,16,-8,15,-3,11,0,8,0,4,-3]]},"c":{"w":18,"s":[[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3]]},"e":{"w":18,"s":[[3,-8,15,-8,14,-12,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3]]},"g":{"w":19,"s":[[15,-14,15,2,14,5,11,7,8,7,6,6],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3]]},"h":{"w":19,"s":[[4,-21,4,0],[4,-10,9,-14,12,-14,14,-13,15,-10,15,0]]},"i":{"w":8,"s":[[3,-21,4,-20,5,-21,4,-22,3,-21],[4,-14,4,0]]},"k":{"w":17,"s":[[4,-21,4,0],[14,-14,4,-4],[8,-8,15,0]]},"m":{"w":30,"s":[[4,-14,4,0],[4,-10,9,-14,12,-14,14,-13,15,-10,15,0],[15,-10,20,-14,23,-14,25,-13,26,-10,26,0]]},"n":{"w":19,"s":[[4,-14,4,0],[4,-10,9,-14,12,-14,14,-13,15,-10,15,0]]},"o":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14]]},"r":{"w":13,"s":[[4,-14,4,0],[4,-8,5,-11,7,-13,9,-14,12,-14]]},"t":{"w":12,"s":[[5,-21,5,-4,6,-1,10,0],[2,-14,9,-14]]},"u":{"w":19,"s":[[4,-14,4,-4,5,-1,7,0,10,0,15,-4],[15,-14,15,0]]},"y":{"w":16,"s":[[2,-14,8,0],[14,-14,6,4,4,6,1,7]]},"à":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[5.0,-23,9.0,-19]]},"á":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[11.0,-23,7.0,-19]]},"ê":{"w":18,"s":[[3,-8,15,-8,14,-12,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[6.0,-17,9.0,-21,12.0,-17]]},"ò":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14],[5.5,-23,9.5,-19]]},"ô":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14],[6.5,-17,9.5,-21,12.5,-17]]},"Đ":{"w":21,"s":[[4,-21,4,0],[4,-21,11,-21,14,-20,16,-18,18,-13,18,-8,16,-3,14,-1,11,0,4,0],[-1,-11,9,-11]]},"đ":{"w":19,"s":[[15,-21,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[9,-17.5,20,-17.5]]},"ơ":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14],[16,-12,19,-14,19,-11]]},"ạ":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[9.0,3,9.3,3.3]]},"ầ":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[6.0,-17,9.0,-21,12.0,-17],[9.0,-29,13.0,-25]]},"ể":{"w":18,"s":[[3,-8,15,-8,14,-12,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[6.0,-17,9.0,-21,12.0,-17],[8.0,-29,11.0,-30,12.0,-27,9.0,-26,9.0,-25]]},"ổ":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14],[6.5,-17,9.5,-21,12.5,-17],[8.5,-29,11.5,-30,12.5,-27,9.5,-26,9.5,-25]]},"ụ":{"w":19,"s":[[4,-14,4,-4,5,-1,7,0,10,0,15,-4],[15,-14,15,0],[9.5,3,9.8,3.3]]},"ừ":{"w":19,"s":[[4,-14,4,-4,5,-1,7,0,10,0,15,-4],[15,-14,15,0],[15,-12,18,-14,18,-11],[5.5,-23,9.5,-19]]}};
Object.assign(GL, {
  G: { w: 22, s: [[18, -16, 15, -20, 13, -21, 9, -21, 5, -18, 3, -13, 3, -8, 5, -3, 7, -1, 9, 0, 13, 0, 17, -3, 18, -9, 11, -9]] },
  Q: { w: 22, s: [[9, -21, 5, -18, 3, -13, 3, -8, 5, -3, 9, 0, 13, 0, 17, -3, 19, -8, 19, -13, 17, -18, 13, -21, 9, -21], [12, -5, 19, 2]] },
  S: { w: 20, s: [[16, -18, 13, -21, 8, -21, 4, -18, 4, -14, 7, -12, 14, -10, 16, -7, 16, -3, 13, 0, 8, 0, 4, -3]] },
  B: { w: 20, s: [[4, -21, 4, 0], [4, -21, 13, -21, 16, -18, 16, -14, 13, -11, 4, -11], [13, -11, 16, -9, 17, -5, 15, -1, 12, 0, 4, 0]] },
  A: { w: 20, s: [[2, 0, 10, -21, 18, 0], [5, -7, 15, -7]] },
  U: { w: 21, s: [[4, -21, 4, -6, 6, -2, 9, 0, 13, 0, 16, -2, 18, -6, 18, -21]] },
  N: { w: 22, s: [[4, 0, 4, -21, 18, 0, 18, -21]] },
  V: { w: 19, s: [[2, -21, 9, 0, 16, -21]] },
  l: { w: 8, s: [[4, -21, 4, 0]] },
  p: { w: 19, s: [[4, -14, 4, 7], [4, -11, 8, -14, 11, -14, 15, -11, 16, -7, 15, -3, 11, 0, 8, 0, 4, -3]] },
  d: { w: 19, s: [[15, -21, 15, 0], [15, -11, 11, -14, 8, -14, 4, -11, 3, -8, 4, -3, 8, 0, 11, 0, 15, -3]] },
  s: { w: 17, s: [[13, -12, 10, -14, 6, -14, 4, -11, 6, -8, 11, -6, 13, -3, 10, 0, 6, 0, 3, -2]] },
  "!": { w: 9, s: [[5, -21, 5, -6], [5, -1, 4.6, 0]] },
  "·": { w: 10, s: [[5, -9, 4, -8, 5, -7, 6, -8, 5, -9]] },
});
const glyph = ch => { if (GL[ch]) return GL[ch];
  const [base, ...marks] = ch.normalize("NFD"), g = GL[base]; if (!g) return GL[" "];
  const low = base === base.toLowerCase() && !"bdhklt".includes(base), m = g.w / 2 - (base === "d" ? 0 : 0.5), sk = [...g.s]; let y = low ? -17 : -24, hat = 0;
  for (const k of marks.sort((a, b) => (a === "\u0302" || a === "\u0306" ? 0 : 1) - (b === "\u0302" || b === "\u0306" ? 0 : 1))) {
    if (k === "\u0323") sk.push([m, 3, m + 0.3, 3.3]);
    else if (k === "\u031B") sk.push([g.w - 3, low ? -12 : -19, g.w, low ? -14 : -21, g.w, low ? -11 : -18]);
    else if (k === "\u0302") { sk.push([m - 3.5, y, m, y - 4, m + 3.5, y]); hat = 1; y -= 6; }
    else if (k === "\u0306") { sk.push([m - 3.5, y - 3, m - 1.5, y, m + 1.5, y, m + 3.5, y - 3]); hat = 1; y -= 6; }
    else { const t = y - (hat || !low ? 0 : 2), x = m + (hat ? 1 : 0);
      sk.push(k === "\u0301" ? [x - 1.5, t, x + 2.5, t - 4] : k === "\u0300" ? [x - 2.5, t - 4, x + 1.5, t] : k === "\u0309" ? [x - 1.5, t - 4, x + 1.5, t - 5, x + 2.5, t - 2.5, x, t - 1, x, t] : [x - 4, t, x - 2, t - 2.5, x + 1, t - 1, x + 3.5, t - 3]); } }
  return GL[ch] = { w: g.w, s: sk };
};
const jit = (n, k) => Math.sin(n * 12.9898 + k * 78.233) * 43758.5453 % 1;
const HAND = new Map();
const hand = (str, size, color, o = {}) => {
  str = String(str); const key = str + "|" + size + "|" + o.bold, hit = HAND.get(key);
  const u = size * 0.75 / 21, YT = -27, YB = 6, SQ = 0.76, SL = 0.2, strokes = []; let x = 0, n = 0;
  for (const ch of str) { const g = glyph(ch); for (const sk of g.s) { const pts = []; for (let k = 0; k < sk.length; k += 2) { n++; const y = sk[k + 1]; pts.push([(x + sk[k]) * SQ - y * SL + jit(n, 1) * 0.35, y + jit(n, 2) * 0.35]); } strokes.push(pts); } x += g.w; } x *= SQ;
  const w = x + 2, kids = [], steps = [];
  let kids0; const cut = list => { kids0 = { d: list, stroke: color, lineWidth: o.bold ? size * 0.135 : Math.max(1.3, size * 0.095), lineCap: "round" }; kids.push(Path({ ...kids0, ...FULL })); };
  let cur = []; for (const pts of strokes) { if (cur.length + pts.length > 190) { cut(cur); cur = []; } pts.forEach((p, i) => cur.push([i ? "L" : "M", Math.round((p[0] + 1) / w * 1000) / 1000, Math.round((p[1] - YT) / (YB - YT) * 1000) / 1000])); if (pts.length === 1) cur.push(["L", (pts[0][0] + 1.02) / w, (pts[0][1] - YT) / (YB - YT)]); }
  if (cur.length) cut(cur);
  const box = { width: Math.ceil(w * u), height: Math.ceil((YB - YT) * u), label: str, ...o.frame };
  return kids.length === 1 ? Path({ ...kids0, ...box }) : ZStack(box, ...kids);
};
const lineP = (w, seed, W = 2.6) => Ink([brush([[0, 3], [w * 0.5, 2.4], [w, 3.2]], W, { seed, a: 0.7, b: 0.35, n: 30, rough: 0.12, peak: 0.2 })], w, 6, CHALK);
// dấu trạng thái: đạt = dấu tick cọ, hụt = X đỏ, tuần này = vòng, chưa tới = chấm nhỏ
const mark = (st, s = 14, seed = 1) => ZStack({ width: s, height: s, label: st === "done" ? "Đã đạt" : st === "miss" ? "Hụt" : st === "now" ? "Tuần này" : "Chưa tới" },
  st === "done" ? tickP(s, CHALK, seed) : st === "miss" ? crossP(s * 0.9, MISS, seed) : st === "now" ? Circle({ stroke: CHALK, lineWidth: 1.5, width: s - 2, height: s - 2 }) : Circle({ fill: { color: CHALK, opacity: 0.25 }, width: 4, height: 4 }));
const cellText = (st, txt) => hand(txt, 13, P(st === "miss" ? MISS : st === "done" || st === "now" ? CHALK : DIM), { bold: st === "now" });
const table = (I, rows, rh, W, goals) => {
  const wc = 50, cw = Math.floor((W - wc) / ITEMS.length), c = (child, w) => ZStack({ width: w, height: rh }, child), lw = (child, w) => HStack({ width: w, height: rh }, child, Spacer({ minLength: 0 })), Wt = wc + cw * ITEMS.length;
  const head = HStack({ spacing: 0, height: rh }, lw(hand("Tuần", 13, P(DIM)), wc), ...ITEMS.map((it, i) => c(hand(it.name, 15, P(CHALK), { bold: true }), cw)));
  const goalRow = HStack({ spacing: 0, height: rh }, lw(hand("Mục tiêu", 13, P(DIM)), wc), ...["Cày Manga", "250k/tuần", "25/tuần"].map(g => c(hand(g, 13, P(DIM)), cw)));
  const sum = [I.sumYt + "/" + I.wk, I.sumEtf, I.sumOd + " đơn"], totalRow = HStack({ spacing: 0, height: rh }, lw(hand("Tổng", 13, P(CHALK), { bold: true }), wc), ...sum.map((v, i) => c(hand(v, 13, P(CHALK), { bold: true }), cw)));
  const body = VStack({ spacing: 0, ...LEFT }, head, ...(goals ? [goalRow] : []), lineP(Wt, 1), ...rows.map(w => { const cur = w === I.wk;
    const row = HStack({ spacing: 0, width: Wt, height: rh }, lw(hand(String(w), 13, P(cur ? CHALK : DIM), { bold: cur }), wc),
      ...ITEMS.map((it, i) => { const st = I.state(i, w), txt = it.goal && w <= I.wk ? I.weekOrders(w) + "/" + it.goal : it.plan[w - 1]; return st === "none" ? c(Circle({ fill: { color: CHALK, opacity: 0.25 }, width: 3, height: 3 }), cw) : c(HStack({ spacing: 2 }, mark(st, 12, w * 3 + i), cellText(st, txt)), cw); })); return cur ? ZStack({ width: Wt, height: rh }, RoundedRectangle({ radius: 6, fill: { color: CHALK, opacity: 0.07 }, width: Wt, height: rh }), row) : row; }), ...(rows.length > 1 ? [lineP(Wt, 2), totalRow] : []));
  const vert = (x, k) => [["M", x + jit(k, 1) * 0.004, 0], ["Q", x + jit(k, 2) * 0.012, 0.5, x + jit(k, 3) * 0.004, 1]];
  return ZStack({ ...LEFT }, body, Path({ d: [...vert((wc - 5) / Wt, 11), ...vert((wc + cw) / Wt, 12), ...vert((wc + cw * 2) / Wt, 13)], stroke: P(CHALK), lineWidth: 1.2, lineCap: "round", opacity: 0.45, ...FULL })); };
// con dấu của một mục: YouTube / ETF bấm là đạt tuần này; Đơn bấm +1, vòng mực đầy dần tới 25
const pop = v => ({ transition: "scale", animation: { curve: "bouncy", duration: 0.45, value: v } });
const orderOn = I => I.active && I.planned(I.od, I.wk);
const ringTo = (q, s) => { const R = s * 0.43, c = s / 2, n = Math.max(5, Math.round(46 * q)); return brush(Array.from({ length: n }, (_, k) => { const a = -Math.PI / 2 + 2 * Math.PI * q * k / (n - 1); return [c + R * Math.cos(a), c + R * Math.sin(a)]; }), s * 0.13, { seed: 5, a: 0.7, b: 0.45, n, rough: 0.07, peak: 0.25 }); };
const seal = (it, i, I, s) => { const st = I.wk >= 1 ? I.state(i, I.wk) : "later", z = s * 0.92;
  if (it.goal) { const q = Math.min(1, I.weekN / it.goal), full = q >= 1; return ZStack({ width: s, height: s }, Circle({ stroke: { color: CHALK, opacity: 0.18 }, lineWidth: 1.2, width: s * 0.86, height: s * 0.86 }),
    full ? Ink([blob(z / 2, z / 2, z / 2 - 0.6, 7)], z, z, CHALK, { id: "full", ...pop(1) }) : q > 0 ? Ink([ringTo(q, s)], s, s, CHALK, { id: "q" + I.weekN, transition: "opacity" }) : null, Icon("plus", { font: 17, weight: "bold", color: full ? BOARD : CHALK, effect: { value: I.weekN } })); }
  const on = st === "done", miss = st === "miss"; return ZStack({ width: s, height: s }, ZStack({ width: s, height: s, id: st, ...pop(on ? 1 : 0) }, on ? Ink([blob(z / 2, z / 2, z / 2 - 0.6, i + 3)], z, z, CHALK) : Circle({ stroke: miss ? MISS : CHALK, lineWidth: 1.5, width: s * 0.86, height: s * 0.86 }),
    on ? tickP(s * 0.5, BOARD, i + 2) : miss ? crossP(s * 0.4, MISS, i + 2) : null)); };
const valueOf = (it, i, I) => !I.active ? "." : it.goal ? I.weekN + "/" + it.goal : it.plan[I.wk - 1] ?? "chưa có";
const act = (it, i, I) => it.goal ? { action: "addOrder", label: "Thêm một đơn, đang " + I.weekN + " trên " + it.goal } : { action: "tick", args: { i, w: I.wk }, label: (I.active && I.state(i, I.wk) === "done" ? "Bỏ tích " : "Tích ") + it.name };
const usable = (it, i, I) => it.goal ? orderOn(I) : I.active && I.state(i, I.wk) !== "none";
const stampCol = (it, i, I, w, s) => Button({ ...act(it, i, I), hidden: !usable(it, i, I) }, VStack({ width: w, spacing: 4 }, seal(it, i, I, s), hand(it.name, 15, P(CHALK), { bold: true }), hand(valueOf(it, i, I), 13, P(DIM))));
const undoOrder = I => Button({ action: "undoOrder", hidden: !orderOn(I) || I.todayN === 0 }, Icon("arrow-bend-up-left", { label: "Bớt một đơn", font: 17, color: P(CHALK), width: 32, height: 32 }));
// ba con dấu, ngăn bằng nét bút; nút hoàn tác đơn nằm cạnh cột Đơn
const stamps = (I, W, s = 38) => { const cw = Math.floor((W - 32) / 3), h = s + 46, bar = k => Path({ d: [["M", 0.5 + jit(k, 1) * 0.1, 0.04], ["Q", 0.5 + jit(k, 2) * 0.5, 0.5, 0.5 + jit(k, 3) * 0.1, 0.96]], stroke: P(CHALK), lineWidth: 1.2, opacity: 0.35, lineCap: "round", width: 4, height: h - 6, offset: { x: 0, y: 0 } });
  return HStack({ width: W, spacing: 0, align: "center" }, stampCol(ITEMS[0], 0, I, cw - 2, s), bar(11), stampCol(ITEMS[1], 1, I, cw - 2, s), bar(12), stampCol(ITEMS[2], 2, I, cw - 4, s), undoOrder(I)); };
// 12 nét cọ = 12 tuần: đen khi đạt đủ, đỏ khi hụt, tuần này viền, chưa tới mờ
const strip = (I, W, h = 10) => { const g = 5, w = (W - g * (WEEKS - 1)) / WEEKS; return HStack({ width: W, height: h, spacing: g, label: status(I) }, ...Array.from({ length: WEEKS }, (_, k) => { const wk = k + 1, sts = ITEMS.map((_, i) => I.state(i, wk)), got = sts.filter(x => x === "done").length, all = got === ITEMS.length, past = I.wk > wk || I.raw > WEEKS, cur = I.active && wk === I.wk;
  const stroke = (q, c, o) => Ink([brush([[0, h / 2 + 0.4], [w * q / 2, h / 2 - 0.4], [w * q, h / 2]], h * 0.62, { seed: wk, a: 0.85, b: 0.7, n: 9, rough: 0.1 })], w, h, c, o);
  return ZStack({ width: w, height: h }, stroke(1, past && !all && sts.includes("miss") ? MISS : CHALK, all ? {} : { opacity: past && sts.includes("miss") ? 1 : cur ? 0.28 : 0.12 }), cur && got > 0 && !all ? stroke(got / ITEMS.length, CHALK, { id: "g" + got, transition: "opacity" }) : null); })); };
const quick = (I, W) => HStack({ width: W, spacing: 4 }, ...ITEMS.map((it, i) => Button({ ...act(it, i, I), hidden: !usable(it, i, I) }, HStack({ spacing: 5, maxWidth: "infinity", height: 36 }, seal(it, i, I, 32), hand(it.goal ? I.weekN + "/" + it.goal : it.name, 13, P(CHALK), { bold: true })))), undoOrder(I));
// ---- cơ đồ: 3 dấu lên 1 cấp, từ gánh hàng rong tới tòa thành
const NM = ["Gánh hàng rong", "Trải chiếu", "Sạp tre", "Xe hàng", "Quán lá", "Tiệm ngói", "Tiệm hai tầng", "Hiệu buôn lớn", "Thương hội", "Phủ đệ", "Bảo tháp", "Thành chủ"];
const levelOf = I => Math.min(11, Math.floor(I.got / 3));
const area = p => p.reduce((s, a, i) => { const q = p[(i + 1) % p.length]; return s + a[0] * q[1] - q[0] * a[1]; }, 0);
const house = (L, w, h, sun) => {
  const layers = [], D = (polys, col) => { const last = layers[layers.length - 1]; if (last && last[0] === col) last[1].push(...polys); else layers.push([col, [...polys]]); return ""; };
  const INK = CHALK, PA = BOARD, RED = sun ? "#7E1711" : "#B3261E", STONE = sun ? "#D9A09B" : "#77767A", G = 150;
  const R = (x, y, a, c) => [[x, y], [x + a, y], [x + a, y + c], [x, y + c]], C = (x, y, r, s = 1) => blob(x, y, r, s, r > 20 ? 40 : 12), ln = (p, wd, o = {}) => brush(p, wd, { a: 0.85, b: 0.7, n: 8, ...o });
  // mái ngói cong hai đầu
  const roof=(cx,y,W,h,col=INK)=>{const t=[[cx-W/2-9,y-5],[cx-W/2+1,y-4],[cx-W*.3,y-h*.6],[cx-W*.2,y-h],[cx+W*.2,y-h],[cx+W*.3,y-h*.6],[cx+W/2-1,y-4],[cx+W/2+9,y-5],[cx+W/2+3,y+1],[cx-W/2-3,y+1]];const g=[];for(let i=-3;i<=3;i++)g.push(ln([[cx+i*W*.055,y-h+2],[cx+i*W*.125,y-2]],1,{n:6}));return D([t],col)+D(g,PA)+D([ln([[cx-W*.22,y-h],[cx+W*.22,y-h]],3)],col)};
  // tầng nhà: tường mực, cửa giấy
  const floor=(cx,y,W,h,n,door)=>{let o=D([R(cx-W/2,y-h,W,h)],INK);const g=[];const cw=W/n;for(let i=0;i<n;i++){const x=cx-W/2+i*cw+cw*.2,isD=door&&i==(n>>1);g.push(isD?R(x-1,y-h*.82,cw*.6+2,h*.82):R(x,y-h*.76,cw*.6,h*.48))}o+=D(g,PA);const bars=[];for(let i=0;i<n;i++){const x=cx-W/2+i*cw+cw*.5;if(!(door&&i==(n>>1)))bars.push(R(x-.6,y-h*.76,1.2,h*.48),R(x-cw*.3,y-h*.53,cw*.6,1.1))}return o+D(bars,INK)};
  const lantern=(x,y,s=1)=>D([ln([[x,y-7*s],[x,y]],1)],INK)+D([C(x,y+5*s,5.4*s,3)],RED)+D([R(x-3*s,y-.6,6*s,1.8*s),R(x-3*s,y+9.4*s,6*s,1.8*s)],INK);
  const flag=(x,y,h,s=1)=>D([ln([[x,y],[x,y-h]],1.8)],INK)+D([[[x+.5,y-h],[x+15*s,y-h+2],[x+12*s,y-h+9*s],[x+16*s,y-h+17*s],[x+.5,y-h+19*s]]],RED);
  const goods=(x,y,n,s=1)=>{const g=[];for(let i=0;i<n;i++)g.push(C(x+i*9*s,y-4*s,4.6*s,i+2));return D(g,INK)};
  const basket=(x,y)=>D([[[x-13,y-13],[x+13,y-13],[x+9,y],[x-9,y]],C(x-5,y-15,5,4),C(x+5,y-15,5,7),C(x,y-19,4.6,9)],INK)+D([ln([[x-11,y-9],[x+11,y-9]],1.2),ln([[x-10,y-4.5],[x+10,y-4.5]],1.2)],PA);
  const B=[
   ()=>basket(228,G)+basket(280,G)+D([ln([[228,G-20],[254,G-40],[280,G-20]],3,{a:.8,b:.8})],INK)+D([ln([[228,G-18],[228,G-25]],1),ln([[280,G-18],[280,G-25]],1)],INK),
   ()=>D([[[206,G],[222,G-9],[310,G-9],[296,G]]],INK)+D([ln([[218,G-4],[298,G-5]],1.2)],PA)+goods(232,G-8,7)+D([ln([[292,G-8],[280,G-60]],2.6)],INK)+D([soft([[244,G-48],[256,G-68],[280,G-76],[302,G-66],[314,G-46]]).concat([[297,G-52],[280,G-47],[262,G-52]])],RED),
   ()=>D([R(214,G-24,86,6),R(220,G-18,5,18),R(289,G-18,5,18)],INK)+goods(226,G-24,8)+D([ln([[218,G],[216,G-62]],3.4),ln([[296,G],[300,G-66]],3.4)],INK)+D([[[204,G-56],[222,G-74],[304,G-78],[312,G-62],[292,G-66],[274,G-59],[256,G-65],[238,G-57],[222,G-62]]],INK)+D([ln([[222,G-68],[304,G-72]],1.3)],PA)+lantern(216,G-52,.8),
   ()=>D([R(210,G-40,96,26)],INK)+D([R(217,G-34,40,13),R(263,G-34,36,13)],PA)+goods(222,G-22,4,.85)+goods(268,G-22,4,.85)+D([C(232,G-11,12,3),C(286,G-11,12,5)],INK)+D([C(232,G-11,4.6,2),C(286,G-11,4.6,2)],PA)+D([ln([[212,G-40],[212,G-72]],2.4),ln([[304,G-40],[304,G-72]],2.4),ln([[306,G-30],[332,G-40]],3)],INK)+roof(258,G-70,96,22)+lantern(222,G-62,.8)+lantern(294,G-62,.8),
   ()=>D([R(214,G-44,6,44),R(246,G-44,4,44),R(296,G-44,6,44),R(214,G-18,88,18)],INK)+D([ln([[220,G-9],[296,G-9]],1.2)],PA)+goods(254,G-18,5)+D([[[198,G-40],[224,G-66],[258,G-86],[292,G-66],[318,G-40],[300,G-45],[282,G-40],[266,G-46],[250,G-40],[234,G-46],[216,G-40]]],INK)+D([-2,-1,0,1,2].map(i=>ln([[258+i*6,G-80],[258+i*20,G-48]],1.2)),PA)+lantern(228,G-36),
   ()=>floor(258,G,100,44,3,1)+roof(258,G-44,112,28)+D([R(236,G-58,44,12)],RED)+D([ln([[243,G-52],[251,G-52]],2),ln([[255,G-52],[262,G-52]],2),ln([[266,G-52],[273,G-52]],2)],PA)+lantern(212,G-38)+lantern(304,G-38),
   ()=>floor(258,G,110,40,3,1)+roof(258,G-40,126,16)+floor(258,G-56,82,30,3)+roof(258,G-86,100,28)+lantern(206,G-34)+lantern(310,G-34),
   ()=>floor(258,G,140,42,5,1)+roof(258,G-42,156,16)+floor(258,G-58,108,32,5)+roof(258,G-90,128,28)+flag(178,G,78)+flag(330,G,78)+lantern(210,G-36)+lantern(306,G-36),
   ()=>floor(258,G,132,36,5,1)+roof(258,G-36,148,13)+floor(258,G-49,104,28,3)+roof(258,G-77,122,13)+floor(258,G-90,74,24,3)+roof(258,G-114,92,26)+lantern(198,G-30)+lantern(318,G-30)+lantern(226,G-72,.7)+lantern(290,G-72,.7),
   ()=>D([R(172,G-36,172,36)],INK)+D([ln([[174,G-24],[342,G-24]],1.2),ln([[174,G-12],[342,G-12]],1.2)],PA)+roof(194,G-36,40,12)+roof(322,G-36,40,12)+floor(258,G,84,58,3,1)+roof(258,G-58,100,18)+floor(258,G-76,66,28,3)+roof(258,G-104,86,28)+lantern(226,G-48)+lantern(290,G-48),
   ()=>{let o=D([[[196,G],[208,G-24],[308,G-24],[320,G]]],INK)+D([ln([[206,G-16],[310,G-16]],1.2),ln([[201,G-8],[315,G-8]],1.2),R(249,G-18,18,18)],PA);let y=G-24;for(const[wd,h,rw]of[[86,22,112],[68,19,92],[52,17,74],[36,15,56]]){o+=floor(258,y,wd,h,3)+roof(258,y-h,rw,12);y-=h+11}return o+D([ln([[258,y],[258,y-14]],2.4)],INK)+D([C(258,y-16,4.6,4)],RED)+flag(178,G,70)+flag(330,G,70)},
   ()=>{let o=D([[[164,G],[186,G-38],[330,G-38],[352,G]]],INK);const s=[];for(let j=1;j<5;j++){s.push(ln([[168+j*4.4,G-j*7.6],[348-j*4.4,G-j*7.6]],1));for(let x=182+(j%2)*9;x<338;x+=19)s.push(R(x,G-j*7.6,1,7.4))}o+=D(s,STONE)+D([[[246,G],[246,G-18],[258,G-27],[270,G-18],[270,G]]],RED);o+=floor(258,G-38,116,26,5)+roof(258,G-64,140,16)+floor(258,G-80,80,22,3)+roof(258,G-102,102,15)+floor(258,G-116,46,16,1)+roof(258,G-132,68,20);o+=flag(190,G-40,56)+flag(322,G-40,56)+flag(170,G,46,.8)+flag(344,G,46,.8);return o+D([C(258,G-156,3.6,2)],RED)}];
  D([C(258, G - 34 - L * 7, 22 + L * 2, 12)], RED);
  D([[[160, G + 14], [176, G + 2], [215, G - 2], [300, G + 1], [356, G - 2], [356, G + 12], [160, G + 12]]], INK);
  const from = layers.length; layers.push(["", []]); B[L]();
  const z = L < 4 ? 1.3 - L * 0.07 : 1, k = Math.min(w / 196, h / 178), at = (x, y, z) => [w / 2 + (258 + (x - 258) * z - 258) * k, h - (G + 14 - (G + (y - G) * z)) * k];
  return ZStack({ width: w, height: h, label: "Cấp " + (L + 1) + ", " + NM[L] }, ...layers.map(([col, polys], i) => polys.length ? Ink(polys.map(p => { const q = p.map(([x, y]) => at(x, y, i > from ? z : 1)); return area(q) < 0 ? q.reverse() : q; }), w, h, col) : null).filter(Boolean));
};
const status = I => I.raw < 1 ? "Từ 21/12" : I.raw > WEEKS ? "Xong 12 tuần" : "Tuần " + I.wk + "/" + WEEKS;

widget = {
  layout: 2,
  leftOut: { small: ["undoOrder"] },
  initialState: { done: {}, orders: {} },
  refreshMinutes: 720,
  timeline(ctx) { const d = new Date(ctx.now); return [0, 1].map(k => ({ at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + k + 1).getTime() + 2000, state: {} })); },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width - 40;
    const sunday = I.active && partsOf(I.today).weekday === 0, open = ITEMS.filter((_, i) => I.state(i, I.wk) === "now").length, sun = sunday && open > 0, closed = sunday && !open && ITEMS.some((_, i) => I.planned(i, I.wk));
    theme(sun);
    const col = { ...root, containerBackground: { linear: [P(BOARD), P(BOARD)] }, tint: P(CHALK), color: P(CHALK), align: "leading", spacing: 8 };
    const title = HStack({ ...LEFT }, hand("Phát triển 12 tuần", 17, P(CHALK), { bold: true }), Spacer({ minLength: 0 })), tag = hand(status(I), 15, P(I.active ? MISS : DIM), { bold: true });
    if (f === "small") return VStack({ ...col, padding: { horizontal: 2, vertical: 0 }, spacing: 0 }, HStack({ ...LEFT, height: 26 }, hand(status(I), 17, P(CHALK), { bold: true }), Spacer({ minLength: 0 })),
      ...ITEMS.map((it, i) => Button({ ...act(it, i, I), hidden: !usable(it, i, I) }, HStack({ maxWidth: "infinity", spacing: 8, height: 34 }, seal(it, i, I, 30), hand(it.goal ? "Đơn " + valueOf(it, i, I) : it.name, 15, P(CHALK), { bold: true }), Spacer({ minLength: 0 })))));
    if (f === "medium") { const L = levelOf(I), cw = 64, aw = W - cw * 3 - 4;
      return VStack({ ...col, spacing: 0 },
        HStack({ maxWidth: "infinity", height: 32, spacing: 4 }, hand(sun ? "CHỦ NHẬT! Chốt tuần" : "Cấp " + (L + 1) + " · " + NM[L], sun ? 17 : 15, P(CHALK), { bold: true }), Spacer({ minLength: 0 }), undoOrder(I),
          sun ? hand("Còn " + open, 15, P(CHALK), { bold: true }) : closed ? hand("Đã chốt", 15, P(RED), { bold: true }) : tag),
        strip(I, W, 8), Spacer({ minLength: 0 }),
        HStack({ width: W, spacing: 0, align: "bottom" }, ...ITEMS.map((it, i) => stampCol(it, i, I, cw, 34)), Spacer({ minLength: 0 }), house(L, aw, 82, sun))); }
    const all = Array.from({ length: WEEKS }, (_, i) => i + 1), rh = f === "large" ? 16 : 21;
    const foot = second(I.active ? "Hôm nay " + I.todayN + " đơn · cả tuần " + I.weekN + "/25" : "Đạt " + I.got + "/" + I.due, 13, { minScale: 0.7, ...LEFT });
    if (f === "extraWide") return HStack({ ...col, spacing: 32, align: "top" }, VStack({ align: "leading", spacing: 8, width: (W - 32) / 2 }, title, tag, foot, Spacer({ minLength: 0 }), strip(I, (W - 32) / 2), Spacer({ minLength: 0 }), stamps(I, (W - 32) / 2, 48)), VStack({ spacing: 8, width: (W - 32) / 2 }, table(I, all, 20, (W - 32) / 2), Spacer({ minLength: 0 })));
    return VStack({ ...col, spacing: f === "large" ? 6 : 12 }, HStack({ maxWidth: "infinity" }, title, tag), table(I, all, rh, W, f !== "large"), ...(f === "large" ? [] : [hand(I.active ? "Hôm nay " + I.todayN + " đơn · tuần " + I.weekN + "/25" : "Đạt " + I.got + "/" + I.due, 15, P(DIM))]), Spacer({ minLength: 0 }), f === "large" ? quick(I, W) : stamps(I, W, 48));
  },
  lockScreen: {
    circular: ctx => { const I = info(ctx); return Gauge({ value: Math.min(I.weekN, 25), min: 0, max: 25, valueLabel: String(I.weekN), label: "Đơn", style: "circularCapacity" }); },
    rectangular: ctx => { const I = info(ctx); return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" }, Text(status(I), { font: 15, weight: "semibold", lineLimit: 1, minScale: 0.8 }), Text(I.left.length ? "Còn " + I.left.map(x => x.it.name).join(", ") : I.active ? "Đủ tuần này" : "Chưa tới", { font: 15, lineLimit: 1, minScale: 0.7, privacy: true }), Progress({ value: I.got, total: Math.max(I.due, 1) })); },
    inline: ctx => { const I = info(ctx); return Text(status(I) + (I.left.length ? " · còn " + I.left.length : ""), { lineLimit: 1, minScale: 0.7, privacy: true }); },
  },
  control: ctx => { const I = info(ctx); return { title: "Thêm 1 đơn", value: I.weekN + "/25 tuần này", icon: "plus", action: "addOrder", privacy: true }; },
  extraWide: ctx => widget.render(ctx),
  actions: {
    async tick(ctx, a) { const I = info(ctx), key = ITEMS[a.i].id + "-" + a.w, done = ctx.state.done || {}; if (!I.active || a.w !== I.wk || !I.planned(a.i, a.w)) return; if (done[key]) delete done[key]; else done[key] = true; ctx.state.done = done; },
    async addOrder(ctx) { const I = info(ctx); if (!I.active || !I.planned(I.od, I.wk)) return; const o = ctx.state.orders || {}; o[I.today] = (o[I.today] || 0) + 1; for (const k of Object.keys(o)) if (+k < I.today - 120) delete o[k]; ctx.state.orders = o; },
    async undoOrder(ctx) { const I = info(ctx), o = ctx.state.orders || {}; if (o[I.today]) o[I.today]--; ctx.state.orders = o; },
    async next(ctx) { const I = info(ctx), nx = I.left[0]; if (!nx) return; const done = ctx.state.done || {}; done[nx.it.id + "-" + I.wk] = true; ctx.state.done = done; },
  },
};
 
