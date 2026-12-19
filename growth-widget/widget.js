// Phát triển trong 12 tuần: bảng phấn ba mục, YouTube, đơn, ETF. Đổi mục tiêu ở ITEMS.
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

// Bảng phấn đen, vạch trắng, luôn tối cả khi iPhone bật chế độ sáng.
const P = c => ({ light: c, dark: c }), LEFT = { maxWidth: "infinity", frameAlign: "leading" }, BOARD = "#171A19", CHALK = "#EDEAE0", FAINT = "#EDEAE047", HOT = "#F0B92E", DIM = "#EDEAE0B3";
const { t, second, root } = system({ ground: P(BOARD), well: P("#232826"), ink: P(CHALK), gray: P(DIM), accent: P(HOT), muted: P(DIM) });
// Ba mục. goal để null là chưa đặt mục tiêu: bảng chỉ ghi số, không có thanh tiến độ. Muốn đặt mục tiêu thì đổi null thành số.
// yt tính bằng nghìn đồng (100 = 100k), od là số đơn, etf là số triệu.
const ITEMS = [
  { id: "yt", name: "YouTube", goal: null, step: 100, label: "+100k", show: k => (k / 1000).toFixed(1).replace(".", ",").replace(",0", "") + (k ? "tr" : "") },
  { id: "od", name: "Đơn", goal: 150, step: 1, label: "+1 đơn", show: k => String(k) },
  { id: "etf", name: "ETF", goal: null, step: 1, label: "+1tr", show: k => k + (k ? "tr" : "") },
];
const WEEKS = 12;
const info = ctx => {
  const s = ctx.state, today = dayOf(ctx.now, ctx.timeZone), start = s.start || weekOf(today, 1)[0], log = s.log || {};
  const raw = Math.floor((today - start) / 7) + 1, wk = Math.min(Math.max(raw, 1), WEEKS);
  const add = (id, w) => (log[id] || {})[w] || 0, cum = (id, w) => { let n = 0; for (let i = 1; i <= w; i++) n += add(id, i); return n; };
  return { s, today, start, wk, raw, add, cum, total: id => cum(id, WEEKS), last: s.last || null };
};
const cell = (txt, w, h, o = {}) => t(txt, o.font || 13, o.weight || "regular", { color: P(o.color || CHALK), width: w, height: h, textAlign: "center", lineLimit: 1, minScale: 0.7, privacy: true, ...o.more });
const line = (h = 1) => Rectangle({ fill: P(CHALK), opacity: 0.8, maxWidth: "infinity", height: h });
const table = (I, rows, rh, W, withGoal) => {
  const wc = 50, cw = Math.floor((W - wc) / ITEMS.length), head = HStack({ spacing: 0, height: rh }, cell("Wk", wc, rh, { color: DIM, more: { textAlign: "leading" } }), ...ITEMS.map(i => cell(i.name, cw, rh, { weight: "bold" })));
  const goal = HStack({ spacing: 0, height: rh }, cell("Đích", wc, rh, { color: HOT, font: 13, more: { textAlign: "leading" } }), ...ITEMS.map(i => cell(i.goal == null ? "—" : i.show(i.goal), cw, rh, { color: i.goal == null ? DIM : HOT, weight: "bold" })));
  return VStack({ spacing: 0, ...LEFT }, head, line(), withGoal ? goal : null, withGoal ? line() : null,
    ...rows.map(w => { const cur = w === I.wk, future = w > I.wk;
      return HStack({ spacing: 0, height: rh, background: cur ? P("#F0B92E24") : undefined, cornerRadius: 6 }, cell("Wk " + w, wc, rh, { color: cur ? HOT : DIM, weight: cur ? "bold" : "regular", more: { textAlign: "leading" } }),
        ...ITEMS.map(i => cell(future ? "·" : i.show(I.cum(i.id, w)), cw, rh, { color: future ? DIM : CHALK, weight: cur ? "bold" : "regular" }))); })); };
const addBtn = (i, first, o = {}) => Button({ action: "add", args: { id: i.id } }, t(i.label, 15, "semibold", { color: P(first ? BOARD : CHALK), background: first ? P(CHALK) : undefined, border: first ? undefined : { color: { color: CHALK, opacity: 0.55 }, width: 1.5 }, clip: "capsule", height: 36, textAlign: "center", maxWidth: "infinity", minScale: 0.8, ...o }));
const undoBtn = I => Button({ action: "undo", hidden: !I.last }, Icon("arrow-bend-up-left", { label: "Hoàn tác", font: 17, color: P(DIM), width: 36, height: 36 }));
const adds = I => HStack({ spacing: 8, maxWidth: "infinity" }, ...ITEMS.map((i, n) => addBtn(i, n === 1)), undoBtn(I));

widget = {
  layout: 2,
  initialState: { start: 0, log: {}, last: null },
  refreshMinutes: 720,
  timeline(ctx) { const d = new Date(ctx.now); return [0, 1, 2].map(k => ({ at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + k + 1).getTime() + 2000, state: {} })); },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width - 40, col = { ...root, align: "leading", spacing: 8 };
    const title = t("Phát triển trong 12 tuần", 17, "bold", LEFT), wkTag = t(I.raw > WEEKS ? "Xong" : "Tuần " + I.wk + "/" + WEEKS, 15, "bold", { color: P(HOT) });
    if (f === "small") return VStack({ ...col, padding: { horizontal: 4, vertical: 0 }, spacing: 4 },
      ...ITEMS.map(i => HStack({ maxWidth: "infinity", spacing: 4 }, second(i.name, 15, LEFT), t(i.show(I.total(i.id)) + (i.goal ? "/" + i.goal : ""), 15, "bold", { privacy: true, minScale: 0.7, contentTransition: "numericText" }))),
      Spacer({ minLength: 0 }), HStack({ spacing: 4, maxWidth: "infinity" }, addBtn(ITEMS[1], true), undoBtn(I)));
    if (f === "medium") { const rows = [I.wk];
      return VStack({ ...col, spacing: 6 }, HStack({ maxWidth: "infinity" }, t("Phát triển 12 tuần", 15, "bold", LEFT), wkTag), table(I, rows, 18, W, false), Spacer({ minLength: 0 }), adds(I)); }
    const all = Array.from({ length: WEEKS }, (_, i) => i + 1), rh = f === "large" ? 16 : 26;
    if (f === "extraWide") return HStack({ ...col, spacing: 32, align: "top" }, VStack({ align: "leading", spacing: 8, width: (W - 32) / 2 }, title, wkTag, Spacer({ minLength: 0 }), adds(I)), VStack({ spacing: 8, width: (W - 32) / 2 }, table(I, all, 22, (W - 32) / 2, true), Spacer({ minLength: 0 })));
    return VStack({ ...col, spacing: f === "large" ? 6 : 12 }, HStack({ maxWidth: "infinity" }, title, wkTag), table(I, all, rh, W, true), Spacer({ minLength: 0 }), adds(I));
  },
  lockScreen: {
    circular: ctx => { const I = info(ctx); return Gauge({ value: Math.min(I.total("od"), 150), min: 0, max: 150, valueLabel: String(I.total("od")), label: "Đơn", style: "circularCapacity" }); },
    rectangular: ctx => { const I = info(ctx); return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" }, Text("Tuần " + I.wk + "/12", { font: 15, weight: "semibold", lineLimit: 1 }), Text(I.total("od") + " đơn · " + ITEMS[0].show(I.total("yt")), { font: 15, lineLimit: 1, minScale: 0.8, privacy: true }), Progress({ value: Math.min(I.total("od"), 150), total: 150 })); },
    inline: ctx => { const I = info(ctx); return Text("Tuần " + I.wk + "/12 · " + I.total("od") + " đơn", { lineLimit: 1, minScale: 0.7, privacy: true }); },
  },
  control: ctx => { const I = info(ctx); return { title: "Thêm 1 đơn", value: I.total("od") + " đơn", icon: "plus", action: "addOrder", privacy: true }; },
  extraWide: ctx => widget.render(ctx),
  actions: {
    async add(ctx, a) { const s = ctx.state, I = info(ctx), item = ITEMS.find(i => i.id === a.id), log = s.log || {}; if (!s.start) s.start = I.start;
      log[a.id] = log[a.id] || {}; log[a.id][I.wk] = (log[a.id][I.wk] || 0) + item.step; s.log = log; s.last = { id: a.id, wk: I.wk, n: item.step }; },
    async addOrder(ctx) { const s = ctx.state, I = info(ctx), log = s.log || {}; if (!s.start) s.start = I.start; log.od = log.od || {}; log.od[I.wk] = (log.od[I.wk] || 0) + 1; s.log = log; s.last = { id: "od", wk: I.wk, n: 1 }; },
    async undo(ctx) { const s = ctx.state, l = s.last; if (!l) return; const log = s.log || {}; if (log[l.id]) log[l.id][l.wk] = Math.max(0, (log[l.id][l.wk] || 0) - l.n); s.log = log; s.last = null; },
  },
};
 
 
