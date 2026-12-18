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
const P = (light, dark) => ({ light, dark }), PINK = "#FFC9E1", LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const { t, second, hero, main, quiet, round, chip, root } = system({ ground: P("#6B2AA0", "#451B69"), well: P("#571F84", "#331150"), ink: P("#FFFFFF", "#FFFFFF"), gray: P("#FFFFFFC7", "#FFFFFFB8"), accent: P(PINK, PINK), muted: P("#FFFFFFBF", "#FFFFFF9E") });
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });

const fmt = v => String(Math.round(v / 1e5) / 10).replace(".", ",") + "tr";
const info = ctx => {
  const log = ctx.state.log || [], tot = log.reduce((a, e) => a + e.a, 0), d = new Date(ctx.now);
  const need = q => Math.max(0, Math.ceil((GOAL * q - tot) / MONTHLY));
  const when = q => { const e = new Date(d.getFullYear(), d.getMonth() + need(q), 1); return "T" + (e.getMonth() + 1) + "/" + e.getFullYear(); };
  return { tot, left: Math.max(0, GOAL - tot), pct: Math.min(1, tot / GOAL), count: log.length, need, when };
};
const PRIV = { privacy: true };
// Bậc thang: 10 bậc, mỗi bậc là 10% mục tiêu, bậc đang lên sáng một phần.
const steps = (w, h, pct, n = 10) => HStack({ spacing: 4, align: "bottom", width: w, height: h, label: "Đã đạt " + Math.round(pct * 100) + "% mục tiêu" }, Array.from({ length: n }, (_, i) => {
  const v = Math.min(1, Math.max(0, pct * n - i));
  return Capsule({ fill: v > 0 ? { color: PINK, opacity: v >= 1 ? 1 : 0.5 + v * 0.3 } : { color: "#FFFFFF", opacity: 0.25 }, width: (w - 4 * (n - 1)) / n, height: h * (0.25 + 0.75 * (i + 1) / n), privacy: true });
}));

widget = {
  layout: 2,
  initialState: { log: [] },
  refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width - 40, H = ctx.height - 40, wide = f === "extraWide";
    const add = (o = {}) => main("+" + fmt(MONTHLY), "add", {}, o);
    const undo = () => quiet("Hoàn tác", "undo", {}, { icon: "arrow-bend-up-left", hidden: !I.count });
    const undoIcon = () => round("arrow-bend-up-left", "Hoàn tác", "undo", {}, { hidden: !I.count });
    const head = (font = 34) => hero("Đã góp vào ETF", fmt(I.tot), font, { ...PRIV, minScale: 0.8 });
    const line = (size = 15) => second(I.pct >= 1 ? "Đã đạt mục tiêu" : "Còn " + fmt(I.left), size, PRIV);
    const stat = (label, value) => VStack({ align: "leading", spacing: 2, ...LEFT }, second(label, 13), t(value, 15, "semibold", PRIV));
    const stats = HStack({ spacing: 8, maxWidth: "infinity" }, stat("Mỗi lần", fmt(MONTHLY)), stat("Số lần", I.count), stat("Đạt mục tiêu", I.pct >= 1 ? "Xong" : I.when(1)));
    const rows = [0.25, 0.5, 0.75, 1].map(q => HStack({ spacing: 8, height: 32, maxWidth: "infinity" },
      t(Math.round(q * 100) + "%", 15, "semibold", { width: 44 }), second(fmt(GOAL * q), 15, { width: 64, ...PRIV }),
      I.pct >= q ? HStack({ spacing: 4, ...LEFT, frameAlign: "trailing" }, Icon("check", { font: 17, color: PINK, weight: "semibold" }), t("Đã đạt", 15, "semibold", { color: PINK })) : second("~ " + I.when(q), 15, { maxWidth: "infinity", frameAlign: "trailing", ...PRIV })));
    const col = { ...root, align: "leading", spacing: 0 };
    if (f === "small") return VStack({ ...col, spacing: 4 }, head(28), Spacer({ minLength: 0 }), steps(W, 22, I.pct), Spacer({ minLength: 0 }),
      HStack({ spacing: 4, maxWidth: "infinity" }, add({ height: 36, maxWidth: "infinity" }), undoIcon()));
    if (f === "medium") return HStack({ ...col, spacing: 16, align: "top" },
      VStack({ align: "leading", spacing: 4, width: 112 }, hero("Đã góp ETF", fmt(I.tot), 34, { ...PRIV, minScale: 0.6 }), line(), Spacer({ minLength: 0 }), HStack({ spacing: 4, maxWidth: "infinity" }, add({ height: 36, maxWidth: "infinity" }), undoIcon())),
      steps(W - 128, 118, I.pct, 5));
    const pctChip = chip(Math.round(I.pct * 100) + "%", 20, { ...PRIV, minWidth: 64 });
    const top = HStack({ spacing: 12, align: "top", maxWidth: "infinity" }, VStack({ align: "leading", spacing: 4, ...LEFT }, head(), line()), pctChip);
    const buttons = HStack({ spacing: 8, maxWidth: "infinity" }, add({ maxWidth: "infinity" }), undo());
    const block = (h, w = W) => [top, steps(w, h, I.pct), stats];
    if (wide) {
      const cw = (W - 32) / 2;
      return HStack({ ...col, spacing: 32, align: "top" },
        VStack({ align: "leading", spacing: 14, width: cw, height: H - 8 }, head(), line(), steps(cw, H - 8 - 61 - 18 - 40 - 28 - 42, I.pct), Spacer({ minLength: 0 }), buttons),
        VStack({ align: "leading", spacing: 14, width: cw, height: H - 8 }, pctChip, stats, second("Các mốc", 15, LEFT), ...rows));
    }
    if (f === "large") return VStack({ ...col, spacing: 14 }, top, steps(W, H - 8 - 80 - 38 - 40 - 42, I.pct), stats, Spacer({ minLength: 0 }), buttons);
    return VStack({ ...col, spacing: 14 }, top, steps(W, H - 8 - 80 - 38 - 40 - 42 - 235, I.pct), stats, second("Các mốc", 15, LEFT), ...rows, Spacer({ minLength: 0 }), buttons);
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
