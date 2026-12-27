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
const GOLD = "#F0B92E", GOLD2 = "#C58A1C", GOLD3 = "#FFE08A", ONGOLD = "#151515";
const { t, second, hero, quiet, round, root } = system({ ground: P("#F2EFE8", "#1C1A15"), well: P("#E7E1D3", "#2A261D"), ink: P("#151515", "#F5EBD3"), gray: P("#5A5750", "#BDB195"), accent: P("#C58A1C", "#F0B92E"), muted: P("#5A5750", "#BDB195") });
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });

const fmt = v => String(Math.round(v / 1e5) / 10).replace(".", ",") + "tr";
const info = ctx => {
  const log = ctx.state.log || [], tot = log.reduce((a, e) => a + e.a, 0), d = new Date(ctx.now);
  const need = q => Math.max(0, Math.ceil((GOAL * q - tot) / MONTHLY));
  const when = q => { const e = new Date(d.getFullYear(), d.getMonth() + need(q), 1); return "T" + (e.getMonth() + 1) + "/" + e.getFullYear(); };
  return { tot, left: Math.max(0, GOAL - tot), pct: Math.min(1, tot / GOAL), count: log.length, need, when };
};
const PRIV = { privacy: true };
// Cột xu: 10 đồng xu, mỗi đồng là 10% mục tiêu, thỏi vàng trên đỉnh sáng lên khi đủ.
const K = 0.5523;
const stack = (w, h, pct) => {
  const rx = w / 2, ry = Math.max(4, rx * 0.27), bar = Math.max(8, rx * 0.55), th = (h - 2 * ry - bar) / 10, cx = rx, kids = [];
  const X = x => x / w, Y = y => y / h, pt = (x, y) => [X(x), Y(y)];
  const ell = (cy, ex = rx, ey = ry) => [["M", ...pt(cx + ex, cy)], ["C", ...pt(cx + ex, cy + K * ey), ...pt(cx + K * ex, cy + ey), ...pt(cx, cy + ey)], ["C", ...pt(cx - K * ex, cy + ey), ...pt(cx - ex, cy + K * ey), ...pt(cx - ex, cy)], ["C", ...pt(cx - ex, cy - K * ey), ...pt(cx - K * ex, cy - ey), ...pt(cx, cy - ey)], ["C", ...pt(cx + K * ex, cy - ey), ...pt(cx + ex, cy - K * ey), ...pt(cx + ex, cy)], ["Z"]];
  const body = cy => [["M", ...pt(cx - rx, cy)], ["L", ...pt(cx - rx, cy + th)], ["C", ...pt(cx - rx, cy + th + K * ry), ...pt(cx - K * rx, cy + th + ry), ...pt(cx, cy + th + ry)], ["C", ...pt(cx + K * rx, cy + th + ry), ...pt(cx + rx, cy + th + K * ry), ...pt(cx + rx, cy + th)], ["L", ...pt(cx + rx, cy)], ["Z"]];
  for (let i = 0; i < 10; i++) {
    const v = Math.min(1, Math.max(0, pct * 10 - i)), cy = bar + ry + (9 - i) * th;
    const side = v >= 1 ? GOLD2 : v > 0 ? P("#B8923A", "#8A6A22") : P("#D9CBA2", "#4A3E1E"), top = v >= 1 ? GOLD : v > 0 ? P("#E6C468", "#B58A22") : P("#E7DBB6", "#5A4A22");
    const rim = v > 0 ? "#8A5E10" : P("#BFAF80", "#6A5A2E");
    kids.push(Path({ fill: side, d: body(cy), ...FULL }), Path({ stroke: rim, lineWidth: 1.2, d: [["M", ...pt(cx - rx, cy + th)], ...body(cy).slice(2, 4)], ...FULL }), Path({ fill: top, d: ell(cy), ...FULL }), Path({ stroke: rim, lineWidth: 1, d: ell(cy), ...FULL }));
  }
  const done = pct >= 1, ty = bar + ry * 0.7, bw = w * 0.39, bt = bar * 0.7;   // thỏi vàng trên đỉnh
  const trap = (y0, y1, a0, a1) => [["M", ...pt(cx - a0, y0)], ["L", ...pt(cx + a0, y0)], ["L", ...pt(cx + a1, y1)], ["L", ...pt(cx - a1, y1)], ["Z"]];
  kids.push(Path({ fill: done ? GOLD2 : P("#D9CBA2", "#4A3E1E"), d: trap(ty - bt * 0.7, ty + bt * 0.3, bw * 0.8, bw), ...FULL }), Path({ fill: done ? GOLD3 : P("#E7DBB6", "#5A4A22"), d: trap(ty - bt, ty - bt * 0.7, bw * 0.6, bw * 0.8), ...FULL }));
  return ZStack({ align: "topLeading", width: w, height: h, privacy: true, label: "Đã đạt " + Math.round(pct * 100) + "% mục tiêu" }, kids);
};

widget = {
  layout: 2,
  initialState: { log: [] },
  refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width - 40, H = ctx.height - 40, pctN = Math.round(I.pct * 100);
    const add = (o = {}) => Button({ action: "add" }, HStack({ clip: "capsule", height: 40, padding: { horizontal: 16 }, background: GOLD, ...o }, Text("+" + fmt(MONTHLY), { font: 15, weight: "semibold", color: ONGOLD, lineLimit: 1 })));
    const undo = () => quiet("Hoàn tác", "undo", {}, { icon: "arrow-bend-up-left", hidden: !I.count });
    const undoIcon = () => round("arrow-bend-up-left", "Hoàn tác", "undo", {}, { hidden: !I.count });
    const head = (font = 34, label = "Đã góp ETF") => hero(label, fmt(I.tot), font, { ...PRIV, minScale: 0.6 });
    const line = (size = 15) => second(I.pct >= 1 ? "Đã đạt mục tiêu" : "Còn " + fmt(I.left) + " · mục tiêu " + fmt(GOAL), size, { ...PRIV, minScale: 0.8 });
    const stat = (label, value) => VStack({ align: "leading", spacing: 2, ...LEFT }, second(label, 13), t(value, 15, "semibold", PRIV));
    const stats = [stat("Mỗi lần", fmt(MONTHLY)), stat("Số lần", I.count), stat("Đạt mục tiêu", I.pct >= 1 ? "Xong" : I.when(1))];
    const rows = [0.25, 0.5, 0.75, 1].map(q => HStack({ spacing: 8, height: 32, maxWidth: "infinity" },
      t(Math.round(q * 100) + "%", 15, "semibold", { width: 44 }), second(fmt(GOAL * q), 15, { width: 64, ...PRIV }),
      I.pct >= q ? HStack({ spacing: 4, ...LEFT, frameAlign: "trailing" }, Icon("check", { font: 17, color: GOLD2, weight: "semibold" }), t("Đã đạt", 15, "semibold", { color: GOLD2 })) : second("~ " + I.when(q), 15, { maxWidth: "infinity", frameAlign: "trailing", ...PRIV })));
    const col = { ...root, align: "leading", spacing: 0 };
    const buttons = HStack({ spacing: 8, maxWidth: "infinity" }, add({ minWidth: 92 }), undo(), Spacer({ minLength: 0 }));
    if (f === "small") return HStack({ ...col, spacing: 4, align: "top" },
      VStack({ align: "leading", spacing: 4, ...FULL }, hero("Đã góp", fmt(I.tot), 28, { ...PRIV, minScale: 0.6 }), Spacer({ minLength: 0 }), HStack({ spacing: 4, maxWidth: "infinity" }, add({ height: 36, padding: { horizontal: 8 } }), undoIcon())),
      stack(24, H - 8, I.pct));
    if (f === "medium") return HStack({ ...col, spacing: 16, align: "top" },
      VStack({ align: "leading", spacing: 4, ...FULL }, head(), line(), Spacer({ minLength: 0 }), HStack({ spacing: 8, maxWidth: "infinity" }, add({ height: 36, minWidth: 68 }), undo())),
      stack(80, H - 4, I.pct));
    if (f === "extraWide") {
      const cw = (W - 32) / 2;
      return HStack({ ...col, spacing: 32, align: "top" },
        VStack({ align: "leading", spacing: 14, width: cw, height: H - 8 }, head(48), line(), HStack({ spacing: 8, maxWidth: "infinity" }, ...stats), Spacer({ minLength: 0 }), buttons),
        HStack({ spacing: 16, width: cw, height: H - 8, align: "center" }, stack(96, H - 16, I.pct), VStack({ spacing: 0, align: "leading", ...LEFT }, second("Các mốc", 15, LEFT), ...rows)));
    }
    const sh = f === "large" ? H - 8 - 40 - 14 : H - 8 - 40 - 14 - 182 - 14;
    const body = HStack({ spacing: 12, align: "bottom", maxWidth: "infinity", height: sh },
      VStack({ align: "leading", spacing: 14, ...LEFT, maxHeight: "infinity" }, head(48), line(), Spacer({ minLength: 0 }), ...stats.map(x => x)), stack(f === "large" ? 100 : 112, sh, I.pct));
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
