// Quỹ ETF: số tiền đã góp so với mục tiêu. Đổi GOAL, MONTHLY ở đây (hoặc nhờ Claude đổi).
const GOAL = 100000000, MONTHLY = 1000000;   // mục tiêu, số tiền mỗi lần góp (đồng)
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
// Luôn nền sáng, cả khi iPhone bật chế độ tối: màu tối trùng màu sáng.
const P = light => ({ light, dark: light }), LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const PAPER = "#F8F7F4", INK = "#141416", RED = "#B3261E";   // cùng bộ nét cọ với các widget khác
const { t, second, hero, quiet, round, root } = system({ ground: P(PAPER), well: P("#EDECE8"), ink: P(INK), gray: P("#6A6966"), accent: P(RED), muted: P("#6A6966") });
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });

const fmt = v => String(Math.round(v / 1e5) / 10).replace(".", ",") + "tr";
const info = ctx => {
  const log = ctx.state.log || [], tot = log.reduce((a, e) => a + e.a, 0), d = new Date(ctx.now);
  const need = q => Math.max(0, Math.ceil((GOAL * q - tot) / MONTHLY));
  const when = q => { const e = new Date(d.getFullYear(), d.getMonth() + need(q), 1); return "T" + (e.getMonth() + 1) + "/" + e.getFullYear(); };
  return { tot, left: Math.max(0, GOAL - tot), pct: Math.min(1, tot / GOAL), count: log.length, need, when };
};
const PRIV = { privacy: true };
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

// số viết bằng cọ (khung 20 x 30)
const DG = { 0: [[[10, 2], [4, 6], [2, 16], [4, 26], [10, 29], [16, 25], [18, 15], [15, 5], [9, 2]]], 1: [[[4, 8], [11, 1.5], [11, 15], [10.5, 30]]], 2: [[[2, 8], [5, 2.5], [11, 1.5], [16, 5], [16, 11], [10, 19], [2, 28], [10, 27.4], [19, 28]]], 3: [[[3, 5], [9, 1.5], [15, 4], [14, 9.5], [8, 13.5], [15, 16], [16.5, 22], [12, 27.5], [6, 28.5], [1.5, 25]]], 4: [[[12, 1], [7, 10], [1.5, 20], [10, 19.3], [20, 19]], [[14.5, 10], [14, 20], [13.5, 31]]],
  5: [[[5, 2], [4.5, 7], [4, 13], [10, 11], [16, 14], [17, 21], [12, 28], [6, 29], [2, 26]], [[5, 2.5], [11, 2], [17, 1.6]]], 6: [[[14, 1.5], [7, 7], [3, 16], [3.5, 25], [9, 29], [15, 26], [16.5, 20], [12, 15], [6, 17], [3.5, 21]]], 7: [[[2, 3], [10, 2.6], [18, 2]], [[17.5, 2.5], [12, 13], [8, 22], [6.5, 31]]], 8: [[[14, 5], [9, 1.5], [4, 5], [6, 11], [13, 16], [16, 22], [12, 28.5], [5, 28], [2.5, 22], [6, 16], [13, 10], [14.5, 5]]], 9: [[[15, 6], [9, 2], [3, 6], [3, 13], [8, 16], [14, 12], [15.5, 6]], [[15.5, 6], [15, 18], [12.5, 30]]], ",": [[[4, 27], [4.5, 30], [2, 35]]] };
const money = (v, h) => { const str = String(Math.round(v / 1e5) / 10).replace(".", ","), k = h / 34; let x = 2; const ps = [];
  [...str].forEach((ch, i) => { DG[ch].forEach((s, j) => ps.push(brush((s.length > 5 ? soft(soft(s)) : s).map(([a, b]) => [(a + x) * k, (b + 1) * k]), 5 * k, { seed: i * 7 + j + 3, a: 0.75, b: 0.45, n: 34, rough: 0.03 }))); x += ch === "," ? 10 : 23; });
  return HStack({ spacing: 3, align: "bottom", privacy: true, label: "Đã góp " + fmt(v) }, Ink(ps, x * k, 37 * k, INK, { id: "m" + str, transition: "scale", animation: { curve: "bouncy", duration: 0.45, value: v } }), t("tr", h > 40 ? 28 : 20, "bold")); };
// Cột xu: 10 đồng xu nét cọ, mỗi đồng là 10% mục tiêu; đồng đang góp đầy dần từ trái qua. Mặt trời son trên đỉnh là đích, đủ mục tiêu thì tô đặc.
const stack = (w, h, pct) => { const sr = Math.min(w * 0.3, h * 0.085), top = sr * 2 + 5, th = (h - top) / 10, slab = th * 0.8, full = [], part = [], ghost = [], shine = [];
  for (let i = 0; i < 10; i++) { const v = Math.min(1, Math.max(0, pct * 10 - i)), y = h - (i + 0.5) * th, dx = [0, 1.2, -0.8, 0.6, -1.2, 0.9, -0.4, 1.1, -0.9, 0.3][i] * w / 60, x0 = w * 0.04 + dx, x1 = w * 0.96 + dx, o = { seed: i + 2, a: 0.8, b: 0.66, rough: 0.05, n: 26, peak: 0.3 }, bow = slab * 0.12;
    const coin = q => brush([[x0, y - bow], [x0 + (x1 - x0) * q / 2, y + bow], [x0 + (x1 - x0) * q, y - bow * (2 * q - 1)]], slab, o);
    if (v < 1) ghost.push(coin(1)); if (v >= 1) { full.push(coin(1)); shine.push(brush([[x0 + w * 0.12, y - slab * 0.2], [w * 0.45, y - slab * 0.1], [w * 0.72, y - slab * 0.16]], Math.max(0.8, slab * 0.09), { seed: i, a: 0.3, b: 0.2, n: 6 })); } else if (v > 0) part.push(coin(Math.max(0.12, v))); }
  const sun = { width: sr * 2, height: sr * 2, offset: { x: w / 2 - sr, y: 0 } };
  return ZStack({ align: "topLeading", width: w, height: h, privacy: true, label: "Đã đạt " + Math.round(pct * 100) + "% mục tiêu" }, pct >= 1 ? Ink([blob(sr, sr, sr * 0.95, 12, 40)], sr * 2, sr * 2, RED, { ...sun, transition: "scale" }) : Circle({ stroke: RED, lineWidth: 1.6, ...sun }),
    ghost.length ? Ink(ghost, w, h, { color: INK, opacity: 0.11 }) : null, full.length ? Ink(full, w, h, INK) : null, shine.length ? Ink(shine, w, h, { color: PAPER, opacity: 0.45 }) : null, part.length ? Ink(part, w, h, INK, { id: "p" + Math.round(pct * 1000), transition: "opacity", animation: { curve: "smooth", duration: 0.5 } }) : null); };

widget = {
  layout: 2,
  initialState: { log: [] },
  refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width - 40, H = ctx.height - 40, pctN = Math.round(I.pct * 100);
    const add = (o = {}) => Button({ action: "add" }, HStack({ clip: "capsule", height: 40, padding: { horizontal: 16 }, background: INK, ...o }, Text("+" + fmt(MONTHLY), { font: 15, weight: "semibold", color: PAPER, lineLimit: 1 })));
    const undo = () => quiet("Hoàn tác", "undo", {}, { icon: "arrow-bend-up-left", hidden: !I.count });
    const undoIcon = () => round("arrow-bend-up-left", "Hoàn tác", "undo", {}, { hidden: !I.count });
    const head = (h = 34, label = "Đã góp ETF") => VStack({ align: "leading", spacing: 6 }, second(label, 15), money(I.tot, h));
    const line = (size = 15) => second(I.pct >= 1 ? "Đã đạt mục tiêu" : "Còn " + fmt(I.left) + " · mục tiêu " + fmt(GOAL), size, { ...PRIV, minScale: 0.8 });
    const stat = (label, value) => VStack({ align: "leading", spacing: 2, ...LEFT }, second(label, 13), t(value, 15, "semibold", PRIV));
    const stats = [stat("Mỗi lần", fmt(MONTHLY)), stat("Số lần", I.count), stat("Đạt mục tiêu", I.pct >= 1 ? "Xong" : I.when(1))];
    const rows = [0.25, 0.5, 0.75, 1].map(q => HStack({ spacing: 8, height: 32, maxWidth: "infinity" },
      t(Math.round(q * 100) + "%", 15, "semibold", { width: 44 }), second(fmt(GOAL * q), 15, { width: 64, ...PRIV }),
      I.pct >= q ? HStack({ spacing: 4, ...LEFT, frameAlign: "trailing" }, Icon("check", { font: 17, color: INK, weight: "semibold" }), t("Đã đạt", 15, "semibold", { color: INK })) : second("~ " + I.when(q), 15, { maxWidth: "infinity", frameAlign: "trailing", ...PRIV })));
    const col = { ...root, align: "leading", spacing: 0 };
    const buttons = HStack({ spacing: 8, maxWidth: "infinity" }, add({ minWidth: 92 }), undo(), Spacer({ minLength: 0 }));
    if (f === "small") return HStack({ ...col, spacing: 4, align: "top" },
      VStack({ align: "leading", spacing: 4, ...FULL }, head(27, "Đã góp"), Spacer({ minLength: 0 }), HStack({ spacing: 4, maxWidth: "infinity" }, add({ height: 36, padding: { horizontal: 8 } }), undoIcon())),
      stack(34, H - 4, I.pct));
    if (f === "medium") return HStack({ ...col, spacing: 16, align: "top" },
      VStack({ align: "leading", spacing: 4, ...FULL }, head(), line(), Spacer({ minLength: 0 }), HStack({ spacing: 8, maxWidth: "infinity" }, add({ height: 36, minWidth: 68 }), undo())),
      stack(80, H - 4, I.pct));
    if (f === "extraWide") {
      const cw = (W - 32) / 2;
      return HStack({ ...col, spacing: 32, align: "top" },
        VStack({ align: "leading", spacing: 14, width: cw, height: H - 8 }, head(46), line(), HStack({ spacing: 8, maxWidth: "infinity" }, ...stats), Spacer({ minLength: 0 }), buttons),
        HStack({ spacing: 16, width: cw, height: H - 8, align: "center" }, stack(96, H - 16, I.pct), VStack({ spacing: 0, align: "leading", ...LEFT }, second("Các mốc", 15, LEFT), ...rows)));
    }
    const sh = f === "large" ? H - 8 - 40 - 14 : H - 8 - 40 - 14 - 182 - 14;
    const body = HStack({ spacing: 12, align: "bottom", maxWidth: "infinity", height: sh },
      VStack({ align: "leading", spacing: 10, ...LEFT, maxHeight: "infinity" }, head(46), line(), Spacer({ minLength: 0 }), ...stats.map(x => x)), stack(f === "large" ? 100 : 112, sh, I.pct));
    if (f === "large") return VStack({ ...col, spacing: 14 }, body, buttons);
    return VStack({ ...col, spacing: 14 }, body, VStack({ spacing: 0, align: "leading", ...LEFT }, second("Các mốc", 15, { ...LEFT, padding: { bottom: 6 } }), ...rows), Spacer({ minLength: 0 }), buttons);
  },
  lockScreen: {
    circular: ctx => { const I = info(ctx); return Gauge({ value: I.pct, min: 0, max: 1, valueLabel: Math.round(I.pct * 100) + "%", label: "ETF", style: "circularCapacity" }); },
    rectangular: ctx => { const I = info(ctx); return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" },
      Text("Quỹ ETF", { font: 15, weight: "semibold", lineLimit: 1 }), Text(fmt(I.tot) + " / " + fmt(GOAL), { font: 15, lineLimit: 1, privacy: true }), Progress({ value: I.pct, total: 1 })); },
    inline: ctx => { const I = info(ctx); return Text("ETF " + Math.round(I.pct * 100) + "% · " + fmt(I.tot), { lineLimit: 1 }); },
  },
  control: ctx => ({ title: "Góp vào ETF", value: Math.round(info(ctx).pct * 100) + "% mục tiêu", icon: "coins", action: "add", privacy: true }),
  extraWide: ctx => widget.render(ctx),
  actions: {
    async add(ctx) { const log = ctx.state.log || []; log.push({ a: MONTHLY, t: ctx.now }); ctx.state.log = log.slice(-300); },
    async undo(ctx) { const log = ctx.state.log || []; log.pop(); ctx.state.log = log; },
  },
};
 
