// Máy đếm giờ: chạy liên tục, tạm dừng được, đủ 5 tiếng mỗi ngày là đầy. Nền luôn sáng, cả khi iPhone bật chế độ tối.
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

// Luôn nền sáng, cả khi iPhone bật chế độ tối.
const P = light => ({ light, dark: light }), LEFT = { maxWidth: "infinity", frameAlign: "leading" }, RED = "#B5261E", PAPER = "#F2EFE8", INK = "#151515", GRAYC = "#5A5750";
const { t, second, root } = system({ ground: P(PAPER), well: P("#E7E1D3"), ink: P(INK), gray: P(GRAYC), accent: P(RED), muted: P(GRAYC) });
const GOAL = 300 * 60000, MIN = 60000;   // mục tiêu 5 tiếng mỗi ngày, tính bằng mili giây
const fmt = ms => { const m = Math.max(0, Math.floor(ms / MIN)), h = Math.floor(m / 60), r = m % 60; return h ? (r ? h + "g " + r : h + "g") : m + " phút"; };
const fmtS = ms => ms < MIN ? "0g" : fmt(ms);
const clock = ms => { const s = Math.max(0, Math.floor(ms / 1000)); return Math.floor(s / 3600) + ":" + String(Math.floor(s / 60) % 60).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0"); };
const WD = ["CN", "T2", "T3", "T4", "T5", "T6", "T7"];
const info = ctx => {
  const s = ctx.state, now = ctx.now, today = dayOf(now, ctx.timeZone), log = s.log || {}, run = !!s.since, startDay = run ? dayOf(s.since, ctx.timeZone) : today;
  const msOf = day => (log[day] || 0) + (run && startDay === day ? Math.max(0, now - s.since) : 0);
  const total = msOf(today), vs = now - total;
  return { s, now, today, run, total, vs, done: total >= GOAL, left: Math.max(0, GOAL - total), msOf, days: Array.from({ length: 7 }, (_, i) => today - 6 + i) };
};
const bank = (ctx) => { const s = ctx.state; if (s.since) { const day = dayOf(s.since, ctx.timeZone), log = s.log || {}; log[day] = (log[day] || 0) + Math.max(0, ctx.now - s.since); for (const k of Object.keys(log)) if (+k < day - 60) delete log[k]; s.log = log; s.since = 0; } };

const face = (I, font, o = {}) => I.run ? Text({ date: I.vs, style: "timer", font, weight: "bold", lineLimit: 1, minScale: 0.6, fixedSize: true, privacy: true, ...o }) : t(clock(I.total), font, "bold", { minScale: 0.6, privacy: true, ...o });
const ring = (I, size, font) => ZStack({ width: size, height: size, label: "Tiến độ tới 5 tiếng, " + fmt(I.total) },
  I.run ? Progress({ timerInterval: [I.vs, I.vs + GOAL], style: "circular", tint: P(RED), width: size, height: size }) : Progress({ value: Math.min(I.total, GOAL), total: GOAL, style: "circular", tint: P(RED), width: size, height: size }),
  face(I, font, { frameAlign: "center" }));
const bar = I => I.run ? Progress({ timerInterval: [I.vs, I.vs + GOAL], tint: P(RED), maxWidth: "infinity", height: 10 }) : Progress({ value: Math.min(I.total, GOAL), total: GOAL, tint: P(RED), maxWidth: "infinity", height: 10 });
const btn = (label, action, dark, o = {}, hidden = false) => Button({ action, hidden }, t(label, 15, "semibold", { color: dark ? PAPER : INK, background: dark ? INK : undefined, border: dark ? undefined : { color: { color: INK, opacity: 0.25 }, width: 1.5 }, clip: "capsule", height: 36, padding: { horizontal: 6 }, textAlign: "center", maxWidth: "infinity", minScale: 0.8, ...o }));
const main = I => btn(I.run ? "Dừng" : I.total > 0 ? "Tiếp" : "Bắt đầu", "toggle", true);
const buttons = (I, small) => small ? HStack({ spacing: 6, maxWidth: "infinity" }, main(I), Button({ action: "reset", hidden: I.total === 0 }, Icon("arrow-counter-clockwise", { label: "Làm lại", font: 17, color: P(GRAYC), width: 36, height: 36, border: { color: { color: INK, opacity: 0.25 }, width: 1.5 }, clip: "circle" }))) : HStack({ spacing: 8, maxWidth: "infinity" }, main(I), btn("Làm lại", "reset", false, {}, I.total === 0));
const status = I => I.run ? (I.done ? "Đủ 5 tiếng rồi" : "Đang chạy") : I.done ? "Đủ 5 tiếng rồi" : I.total > 0 ? "Tạm dừng" : "Sẵn sàng";
const week = (I, h) => HStack({ spacing: 0, maxWidth: "infinity", align: "bottom" }, ...I.days.map(day => { const m = I.msOf(day) / MIN, ok = m >= 300, bh = Math.max(6, Math.round(h * Math.min(m, 360) / 360));
  return VStack({ spacing: 3, maxWidth: "infinity", frameAlign: "center", label: WD[partsOf(day).weekday] + ", " + fmt(m * MIN) },
    VStack({ height: h, maxWidth: "infinity", frameAlign: "center" }, Spacer({ minLength: 0 }), m < 1 ? Circle({ width: 6, height: 6, fill: { color: INK, opacity: 0.3 } }) : Capsule({ width: 14, height: bh, fill: day === I.today ? RED : INK, opacity: ok || day === I.today ? 1 : 0.8 })),
    second(WD[partsOf(day).weekday], 13, { textAlign: "center", color: day === I.today ? P(INK) : undefined })); }));

widget = {
  layout: 2,
  initialState: { since: 0, log: {} },
  refreshMinutes: 15,
  timeline(ctx) { const I = info(ctx), out = []; if (I.run && !I.done) out.push({ at: ctx.now + I.left + 1000, state: {} }); const d = new Date(ctx.now); out.push({ at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1).getTime() + 2000, state: {} }); return out; },
  relevantNow(ctx) { return !!ctx.state.since; },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width - 40, col = { ...root, align: "leading", spacing: 0 };
    const left = I.done ? "Đủ rồi, làm thêm cũng được" : "Còn " + fmt(I.left);
    if (f === "small") return VStack({ ...col, padding: { horizontal: 4, vertical: 0 }, spacing: 6 }, t(status(I), 15, "semibold", { color: P(I.run || I.done ? RED : GRAYC), minScale: 0.8, ...LEFT }), face(I, 28, LEFT), bar(I), Spacer({ minLength: 0 }), buttons(I, true));
    if (f === "medium") return HStack({ ...col, spacing: 16 }, ring(I, 100, 20), VStack({ align: "leading", spacing: 8, ...LEFT }, t(status(I), 15, "semibold", { color: P(I.run || I.done ? RED : GRAYC), minScale: 0.8, ...LEFT }), t(fmtS(I.total) + " / 5g", 20, "bold", { minScale: 0.7, privacy: true, contentTransition: "numericText", ...LEFT }), second(left, 15, { minScale: 0.7, ...LEFT }), Spacer({ minLength: 0 }), buttons(I, false)));
    const head = HStack({ maxWidth: "infinity", align: "top" }, VStack({ align: "leading", spacing: 8, ...LEFT }, t("Đếm giờ", 17, "bold", LEFT), second("Mục tiêu 5g mỗi ngày", 15, { minScale: 0.8 })), VStack({ align: "trailing", spacing: 2 }, second(status(I), 15, { color: P(I.run || I.done ? RED : GRAYC), minScale: 0.8 }), t(fmtS(I.total) + " / 5g", 17, "bold", { privacy: true })));
    const wkTitle = second("Giờ làm 7 ngày, đỏ là hôm nay", 13, { minScale: 0.8, ...LEFT });
    if (f === "extraWide") { const cw = (W - 32) / 2; return HStack({ ...col, spacing: 32, align: "top" }, VStack({ align: "leading", spacing: 12, width: cw }, head, HStack({ maxWidth: "infinity" }, Spacer({ minLength: 0 }), ring(I, 120, 20), Spacer({ minLength: 0 })), buttons(I, false)), VStack({ align: "leading", spacing: 12, width: cw }, wkTitle, bar(I), Spacer({ minLength: 0 }), week(I, 120))); }
    return VStack({ ...col, spacing: f === "large" ? 8 : 12 }, head, HStack({ maxWidth: "infinity" }, Spacer({ minLength: 0 }), ring(I, f === "large" ? 112 : 170, f === "large" ? 20 : 28), Spacer({ minLength: 0 })), buttons(I, false), bar(I), Spacer({ minLength: 0 }), wkTitle, week(I, f === "large" ? 34 : 90));
  },
  lockScreen: {
    circular: ctx => { const I = info(ctx); return Gauge({ value: Math.min(I.total, GOAL) / MIN, min: 0, max: 300, valueLabel: fmtS(I.total).replace(" phút", "p"), label: "Hôm nay", style: "circularCapacity" }); },
    rectangular: ctx => { const I = info(ctx); return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" }, Text("Đếm giờ", { font: 15, weight: "semibold", lineLimit: 1 }), Text(fmtS(I.total) + " / 5g", { font: 15, lineLimit: 1, minScale: 0.8, privacy: true }), Progress({ value: Math.min(I.total, GOAL), total: GOAL })); },
    inline: ctx => { const I = info(ctx); return Text("Hôm nay " + fmtS(I.total) + " / 5g", { lineLimit: 1, minScale: 0.7, privacy: true }); },
  },
  control: ctx => { const I = info(ctx); return { title: I.run ? "Tạm dừng" : "Chạy", value: fmtS(I.total) + " / 5g", icon: I.run ? "pause" : "play", action: "toggle", privacy: true }; },
  extraWide: ctx => widget.render(ctx),
  actions: {
    async toggle(ctx) { const s = ctx.state; if (s.since) bank(ctx); else s.since = ctx.now; },
    async reset(ctx) { const s = ctx.state, day = dayOf(ctx.now, ctx.timeZone), log = s.log || {}; log[day] = 0; s.log = log; s.since = 0; },
  },
};
