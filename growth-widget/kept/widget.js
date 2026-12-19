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

// Bảng trắng, bút lông xanh/đỏ/lá, luôn sáng cả khi iPhone bật chế độ tối.
const P = c => ({ light: c, dark: c }), LEFT = { maxWidth: "infinity", frameAlign: "leading" }, BOARD = "#FBFBF8", CHALK = "#1F2A44", HOT = "#2A5CC9", DIM = "#1F2A44A6", MISS = "#D6392F", GRN = "#1E8E4E", COLS = [MISS, GRN, HOT];
const { t, second, root } = system({ ground: P(BOARD), well: P("#EEF0F4"), ink: P(CHALK), gray: P(DIM), accent: P(HOT), muted: P(DIM) });
// Kế hoạch: mỗi mục một dòng, mỗi tuần một chữ. Tuần nào để null là chưa lên kế hoạch.
const ITEMS = [
  { id: "yt", name: "YouTube", plan: ["Cày Manga", "Cày Manga", "Cày Manga", "Cày Manga", null, null, null, null, null, null, null, null] },
  { id: "etf", name: "ETF", plan: ["250k", "250k", "250k", "250k", null, null, null, null, null, null, null, null] },
  { id: "od", name: "Đơn", goal: 25, plan: ["25 đơn", "25 đơn", "25 đơn", "25 đơn", null, null, null, null, null, null, null, null] },   // đơn: bấm +1 mỗi đơn trong ngày, đủ 25 đơn cả tuần thì tự đạt
];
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
const GL = {" ":{"w":10,"s":[]},"+":{"w":26,"s":[[13,-18,13,0],[4,-9,22,-9]]},",":{"w":8,"s":[[5,-4,4,-3,3,-4,4,-5,5,-4,5,-2,3,0]]},"-":{"w":26,"s":[[4,-9,22,-9]]},".":{"w":8,"s":[[4,-5,3,-4,4,-3,5,-4,4,-5]]},"/":{"w":22,"s":[[20,-25,2,7]]},"0":{"w":20,"s":[[9,-21,6,-20,4,-17,3,-9,4,-4,6,-1,11,0,14,-1,16,-4,17,-12,16,-17,14,-20,9,-21]]},"1":{"w":20,"s":[[6,-17,11,-21,11,0]]},"2":{"w":20,"s":[[4,-16,6,-20,8,-21,12,-21,15,-19,16,-15,13,-10,3,0,17,0]]},"3":{"w":20,"s":[[5,-21,16,-21,10,-13,13,-13,15,-12,16,-11,17,-6,16,-3,14,-1,11,0,5,-1,3,-4]]},"4":{"w":20,"s":[[13,-21,3,-7,18,-7],[13,-21,13,0]]},"5":{"w":20,"s":[[15,-21,5,-21,4,-12,8,-14,14,-13,16,-11,17,-8,16,-3,14,-1,8,0,5,-1,3,-4]]},"6":{"w":20,"s":[[16,-18,15,-20,12,-21,7,-20,5,-17,4,-12,4,-7,5,-3,7,-1,10,0,14,-1,16,-3,17,-6,16,-10,14,-12,11,-13,7,-12,5,-10,4,-7]]},"7":{"w":20,"s":[[17,-21,7,0],[3,-21,17,-21]]},"8":{"w":20,"s":[[8,-21,5,-20,4,-18,5,-14,14,-11,17,-7,17,-4,15,-1,12,0,8,0,4,-2,3,-4,3,-7,6,-11,13,-13,15,-14,16,-16,15,-20,12,-21,8,-21]]},"9":{"w":20,"s":[[16,-14,15,-11,13,-9,10,-8,6,-9,4,-11,3,-14,4,-18,6,-20,10,-21,13,-20,15,-18,16,-14,16,-9,15,-4,13,-1,8,0,5,-1,4,-3]]},"C":{"w":21,"s":[[18,-16,15,-20,13,-21,9,-21,5,-18,3,-13,3,-8,5,-3,7,-1,9,0,13,0,15,-1,18,-5]]},"E":{"w":19,"s":[[4,-21,4,0],[4,-21,17,-21],[4,-11,12,-11],[4,0,17,0]]},"F":{"w":18,"s":[[4,-21,4,0],[4,-21,17,-21],[4,-11,12,-11]]},"H":{"w":22,"s":[[4,-21,4,0],[18,-21,18,0],[4,-11,18,-11]]},"M":{"w":24,"s":[[4,-21,4,0],[4,-21,12,0],[20,-21,12,0],[20,-21,20,0]]},"P":{"w":21,"s":[[4,-21,4,0],[4,-21,13,-21,16,-20,18,-17,18,-14,16,-11,13,-10,4,-10]]},"T":{"w":16,"s":[[8,-21,8,0],[1,-21,15,-21]]},"X":{"w":20,"s":[[3,-21,17,0],[17,-21,3,0]]},"Y":{"w":18,"s":[[1,-21,9,-11,9,0],[17,-21,9,-11]]},"a":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3]]},"b":{"w":19,"s":[[4,-21,4,0],[4,-11,8,-14,11,-14,15,-11,16,-8,15,-3,11,0,8,0,4,-3]]},"c":{"w":18,"s":[[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3]]},"e":{"w":18,"s":[[3,-8,15,-8,14,-12,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3]]},"g":{"w":19,"s":[[15,-14,15,2,14,5,11,7,8,7,6,6],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3]]},"h":{"w":19,"s":[[4,-21,4,0],[4,-10,9,-14,12,-14,14,-13,15,-10,15,0]]},"i":{"w":8,"s":[[3,-21,4,-20,5,-21,4,-22,3,-21],[4,-14,4,0]]},"k":{"w":17,"s":[[4,-21,4,0],[14,-14,4,-4],[8,-8,15,0]]},"m":{"w":30,"s":[[4,-14,4,0],[4,-10,9,-14,12,-14,14,-13,15,-10,15,0],[15,-10,20,-14,23,-14,25,-13,26,-10,26,0]]},"n":{"w":19,"s":[[4,-14,4,0],[4,-10,9,-14,12,-14,14,-13,15,-10,15,0]]},"o":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14]]},"r":{"w":13,"s":[[4,-14,4,0],[4,-8,5,-11,7,-13,9,-14,12,-14]]},"t":{"w":12,"s":[[5,-21,5,-4,6,-1,10,0],[2,-14,9,-14]]},"u":{"w":19,"s":[[4,-14,4,-4,5,-1,7,0,10,0,15,-4],[15,-14,15,0]]},"y":{"w":16,"s":[[2,-14,8,0],[14,-14,6,4,4,6,1,7]]},"à":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[5.0,-23,9.0,-19]]},"á":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[11.0,-23,7.0,-19]]},"ê":{"w":18,"s":[[3,-8,15,-8,14,-12,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[6.0,-17,9.0,-21,12.0,-17]]},"ò":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14],[5.5,-23,9.5,-19]]},"ô":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14],[6.5,-17,9.5,-21,12.5,-17]]},"Đ":{"w":21,"s":[[4,-21,4,0],[4,-21,11,-21,14,-20,16,-18,18,-13,18,-8,16,-3,14,-1,11,0,4,0],[2,-6,20,-6]]},"đ":{"w":19,"s":[[15,-21,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[1,-12,17,-12]]},"ơ":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14],[16,-12,19,-14,19,-11]]},"ạ":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[9.0,3,9.3,3.3]]},"ầ":{"w":19,"s":[[15,-14,15,0],[15,-11,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[6.0,-17,9.0,-21,12.0,-17],[9.0,-29,13.0,-25]]},"ể":{"w":18,"s":[[3,-8,15,-8,14,-12,11,-14,8,-14,4,-11,3,-8,4,-3,8,0,11,0,15,-3],[6.0,-17,9.0,-21,12.0,-17],[8.0,-29,11.0,-30,12.0,-27,9.0,-26,9.0,-25]]},"ổ":{"w":19,"s":[[8,-14,4,-11,3,-6,4,-3,6,-1,8,0,11,0,15,-3,16,-8,15,-11,13,-13,11,-14,8,-14],[6.5,-17,9.5,-21,12.5,-17],[8.5,-29,11.5,-30,12.5,-27,9.5,-26,9.5,-25]]},"ụ":{"w":19,"s":[[4,-14,4,-4,5,-1,7,0,10,0,15,-4],[15,-14,15,0],[9.5,3,9.8,3.3]]},"ừ":{"w":19,"s":[[4,-14,4,-4,5,-1,7,0,10,0,15,-4],[15,-14,15,0],[15,-12,18,-14,18,-11],[5.5,-23,9.5,-19]]}};
const jit = (n, k) => Math.sin(n * 12.9898 + k * 78.233) * 43758.5453 % 1;
const HAND = new Map();
const hand = (str, size, color, o = {}) => {
  str = String(str); const key = str + "|" + size + "|" + o.bold, hit = HAND.get(key);
  const u = size * 0.75 / 21, YT = -27, YB = 6, SQ = 0.76, SL = 0.2, strokes = []; let x = 0, n = 0;
  for (const ch of str) { const g = GL[ch] || GL[" "]; for (const sk of g.s) { const pts = []; for (let k = 0; k < sk.length; k += 2) { n++; const y = sk[k + 1]; pts.push([(x + sk[k]) * SQ - y * SL + jit(n, 1) * 0.35, y + jit(n, 2) * 0.35]); } strokes.push(pts); } x += g.w; } x *= SQ;
  const w = x + 2, kids = [], steps = [];
  const cut = list => kids.push(Path({ d: list, stroke: color, lineWidth: o.bold ? size * 0.16 : Math.max(1.3, size * 0.1), lineCap: "round", ...FULL }));
  let cur = []; for (const pts of strokes) { if (cur.length + pts.length > 190) { cut(cur); cur = []; } pts.forEach((p, i) => cur.push([i ? "L" : "M", Math.round((p[0] + 1) / w * 1000) / 1000, Math.round((p[1] - YT) / (YB - YT) * 1000) / 1000])); if (pts.length === 1) cur.push(["L", (pts[0][0] + 1.02) / w, (pts[0][1] - YT) / (YB - YT)]); }
  if (cur.length) cut(cur);
  return ZStack({ width: Math.ceil(w * u), height: Math.ceil((YB - YT) * u), label: str, ...o.frame }, ...kids);
};
const wob = (k, amp = 0.35) => [["M", 0, 0.5 + jit(k, 3) * amp * 0.5], ["Q", 0.3, 0.5 + jit(k, 4) * amp, 0.6, 0.5 + jit(k, 5) * amp * 0.5], ["Q", 0.8, 0.5 + jit(k, 6) * amp, 1, 0.5 + jit(k, 7) * amp * 0.5]];
const line = (k = 1) => Path({ d: wob(k), stroke: P(CHALK), lineWidth: 2, lineCap: "round", maxWidth: "infinity", height: 6 });
const mark = (st, size = 16) => { const c = st === "done" ? GRN : st === "miss" ? MISS : st === "now" ? HOT : DIM, lw = st === "done" || st === "miss" || st === "now" ? 2.6 : 1.4;
  const d = st === "done" ? [["M", 0.1, 0.55], ["L", 0.38, 0.88], ["L", 0.93, 0.1]] : st === "miss" ? [["M", 0.12, 0.1], ["L", 0.9, 0.92], ["M", 0.9, 0.1], ["L", 0.1, 0.9]] : [["A", 0.5, 0.5, 0.44, 25, 375]];
  return Path({ d, stroke: P(c), lineWidth: lw, lineCap: "round", width: size, height: size, label: st === "done" ? "Đã đạt" : st === "miss" ? "Hụt" : st === "now" ? "Tuần này" : "Chưa tới" }); };
const cellText = (st, txt) => hand(txt, 13, P(st === "miss" ? MISS : st === "done" ? GRN : st === "now" ? CHALK : DIM), { bold: st === "now" });
const table = (I, rows, rh, W, goals) => {
  const wc = 50, cw = Math.floor((W - wc) / ITEMS.length), c = (child, w) => HStack({ width: w, height: rh, spacing: 2 }, Spacer({ minLength: 0 }), child, Spacer({ minLength: 0 })), lw = (child, w) => HStack({ width: w, height: rh }, child, Spacer({ minLength: 0 })), Wt = wc + cw * ITEMS.length;
  const head = HStack({ spacing: 0, height: rh }, lw(hand("Tuần", 13, P(DIM)), wc), ...ITEMS.map((it, i) => c(hand(it.name, 15, P(COLS[i]), { bold: true }), cw)));
  const goalRow = HStack({ spacing: 0, height: rh }, lw(hand("Mục tiêu", 13, P(DIM)), wc), ...["Cày Manga", "250k/tuần", "25/tuần"].map(g => c(hand(g, 13, P(DIM)), cw)));
  const sum = [I.sumYt + "/" + I.wk, I.sumEtf, I.sumOd + " đơn"], totalRow = HStack({ spacing: 0, height: rh }, lw(hand("Tổng", 13, P(CHALK), { bold: true }), wc), ...sum.map((v, i) => c(hand(v, 13, P(COLS[i]), { bold: true }), cw)));
  const body = VStack({ spacing: 0, ...LEFT }, head, ...(goals ? [goalRow] : []), line(1), ...rows.map(w => { const cur = w === I.wk;
    return HStack({ spacing: 0, height: rh, background: cur ? P("#FFE98A99") : undefined, cornerRadius: 6 }, lw(hand(String(w), 13, P(cur ? CHALK : DIM), { bold: cur }), wc),
      ...ITEMS.map((it, i) => { const st = I.state(i, w), txt = it.goal && w <= I.wk ? I.weekOrders(w) + "/" + it.goal : it.plan[w - 1]; return st === "none" ? c(hand(".", 13, P(DIM)), cw) : c(HStack({ spacing: 2 }, mark(st, 12), cellText(st, txt)), cw); })); }), ...(rows.length > 1 ? [line(2), totalRow] : []));
  const vert = (x, k) => [["M", x + jit(k, 1) * 0.004, 0], ["Q", x + jit(k, 2) * 0.012, 0.5, x + jit(k, 3) * 0.004, 1]];
  return ZStack({ ...LEFT }, body, Path({ d: [...vert((wc - 5) / Wt, 11), ...vert((wc + cw) / Wt, 12), ...vert((wc + cw * 2) / Wt, 13)], stroke: P(CHALK), lineWidth: 1.6, lineCap: "round", opacity: 0.8, ...FULL })); };
const tickBtn = (it, i, I) => { const st = I.state(i, I.wk), on = I.active && st !== "none" && I.wk <= WEEKS;
  return Button({ action: "tick", args: { i, w: I.wk }, hidden: !on, label: (st === "done" ? "Bỏ tích " : "Tích ") + it.name }, HStack({ spacing: 4, clip: "capsule", height: 36, maxWidth: "infinity", background: st === "done" ? P(GRN) : undefined, border: st === "done" ? undefined : { color: { color: CHALK, opacity: 0.55 }, width: 1.5 } },
    Spacer({ minLength: 0 }), Icon("check", { font: 13, weight: "bold", color: P(st === "done" ? BOARD : CHALK) }), t(it.name, 15, "semibold", { color: P(st === "done" ? BOARD : CHALK), minScale: 0.7 }), Spacer({ minLength: 0 }))); };
const orderOn = I => I.active && I.planned(I.od, I.wk);
const addOrderBtn = I => Button({ action: "addOrder", hidden: !orderOn(I), label: "Thêm một đơn" }, HStack({ spacing: 4, clip: "capsule", height: 36, maxWidth: "infinity", background: P(HOT) }, Spacer({ minLength: 0 }), Icon("plus", { font: 15, weight: "bold", color: P(BOARD) }), t(I.active ? I.weekN + "/25" : "Đơn", 15, "bold", { color: P(BOARD), minScale: 0.7, contentTransition: "numericText" }), Spacer({ minLength: 0 })));
const undoOrder = I => Button({ action: "undoOrder", hidden: !orderOn(I) || I.todayN === 0 }, Icon("arrow-bend-up-left", { label: "Bớt một đơn", font: 17, color: P(DIM), width: 36, height: 36 }));
const ticks = I => HStack({ spacing: 6, maxWidth: "infinity" }, ...ITEMS.map((it, i) => it.goal ? addOrderBtn(I) : tickBtn(it, i, I)), undoOrder(I));
const status = I => I.raw < 1 ? "Từ 21/12" : I.raw > WEEKS ? "Xong 12 tuần" : "Tuần " + I.wk + "/" + WEEKS;

widget = {
  layout: 2,
  initialState: { done: {}, orders: {} },
  refreshMinutes: 720,
  timeline(ctx) { const d = new Date(ctx.now); return [0, 1].map(k => ({ at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + k + 1).getTime() + 2000, state: {} })); },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width - 40, col = { ...root, align: "leading", spacing: 8 };
    const title = HStack({ ...LEFT }, hand("Phát triển 12 tuần", 17, P(CHALK), { bold: true }), Spacer({ minLength: 0 })), tag = hand(status(I), 15, P(HOT), { bold: true });
    if (f === "small") return VStack({ ...col, padding: { horizontal: 4, vertical: 0 }, spacing: 0 }, HStack({ ...LEFT, height: 24 }, hand(status(I), 17, P(HOT), { bold: true }), Spacer({ minLength: 0 })),
      ...ITEMS.map((it, i) => { const st = I.state(i, I.wk), on = I.active && st !== "none";
        if (it.goal) return HStack({ maxWidth: "infinity", spacing: 6, height: 34 }, Button({ action: "addOrder", hidden: !on, label: "Thêm một đơn" }, ZStack({ width: 32, height: 32 }, Icon("plus-circle", { font: 24, style: "fill", color: P(HOT) }))), HStack({ ...LEFT }, hand(I.active ? "Đơn " + I.weekN + "/25" : "Đơn", 15, P(HOT), { bold: true }), Spacer({ minLength: 0 })));
        return HStack({ maxWidth: "infinity", spacing: 6, height: 34 }, Button({ action: "tick", args: { i, w: I.wk }, hidden: !on, label: "Tích " + it.name }, ZStack({ width: 32, height: 32 }, mark(on ? st : "later", 24))), HStack({ ...LEFT }, hand(it.name, 15, P(COLS[i]), { bold: true }), Spacer({ minLength: 0 }))); }));
    if (f === "medium") return VStack({ ...col, spacing: 6 }, HStack({ maxWidth: "infinity" }, hand("Phát triển 12 tuần", 15, P(CHALK), { bold: true }), Spacer({ minLength: 0 }), tag), table(I, [Math.max(I.wk, 1)], 22, W), Spacer({ minLength: 0 }), ticks(I));
    const all = Array.from({ length: WEEKS }, (_, i) => i + 1), rh = f === "large" ? 16 : 25;
    const foot = second(I.active ? "Hôm nay " + I.todayN + " đơn · cả tuần " + I.weekN + "/25" : "Đạt " + I.got + "/" + I.due, 13, { minScale: 0.7, ...LEFT });
    if (f === "extraWide") return HStack({ ...col, spacing: 32, align: "top" }, VStack({ align: "leading", spacing: 8, width: (W - 32) / 2 }, title, tag, foot, Spacer({ minLength: 0 }), ticks(I)), VStack({ spacing: 8, width: (W - 32) / 2 }, table(I, all, 20, (W - 32) / 2), Spacer({ minLength: 0 })));
    return VStack({ ...col, spacing: f === "large" ? 6 : 12 }, HStack({ maxWidth: "infinity" }, title, tag), table(I, all, rh, W, f !== "large"), ...(f === "large" ? [] : [hand(I.active ? "Hôm nay " + I.todayN + " đơn · tuần " + I.weekN + "/25" : "Đạt " + I.got + "/" + I.due, 15, P(DIM))]), Spacer({ minLength: 0 }), ticks(I));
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
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
