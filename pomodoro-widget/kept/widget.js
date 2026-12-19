// Pomodoro tính theo thời gian: 25 phút tập trung, 5 phút nghỉ, mục tiêu 5 tiếng mỗi ngày. Nền luôn sáng, cả khi iPhone bật chế độ tối.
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
const GOAL = 300, FOCUS = 25, REST = 5, MIN = 60000;   // mục tiêu 300 phút = 5 tiếng mỗi ngày
const fmt = m => { m = Math.max(0, Math.round(m)); const h = Math.floor(m / 60), r = m % 60; return h ? (r ? h + "g " + r : h + "g") : r + " phút"; };
// Giờ tập trung đã tính cho một ngày: phần đã chốt trong log, cộng phiên đang chạy hoặc vừa hết mà chưa chốt.
const pending = (s, now, zone) => { if (s.mode !== "focus" || !s.start) return 0; return Math.max(0, Math.min(now, s.end) - s.start) / MIN; };
const info = ctx => {
  const s = ctx.state, now = ctx.now, today = dayOf(now, ctx.timeZone), log = s.log || {}, run = s.end > now, over = s.end && !run;
  const pend = pending(s, now), startDay = s.start ? dayOf(s.start, ctx.timeZone) : today;
  const minOf = day => (log[day] || 0) + (s.mode === "focus" && startDay === day ? pend : 0);
  const total = minOf(today);
  return { s, now, today, run, over, mode: s.mode, total, left: Math.max(0, GOAL - total), done: total >= GOAL, minOf,
    days: Array.from({ length: 7 }, (_, i) => today - 6 + i), phase: run ? s.mode : over ? s.mode + "-over" : "idle" };
};
const bank = (ctx, upto) => { const s = ctx.state; if (s.mode === "focus" && s.start) { const m = Math.max(0, Math.min(upto, s.end) - s.start) / MIN, day = dayOf(s.start, ctx.timeZone), log = s.log || {}; log[day] = Math.round(((log[day] || 0) + m) * 10) / 10;
  for (const k of Object.keys(log)) if (+k < day - 60) delete log[k]; s.log = log; } s.start = 0; s.end = 0; s.mode = "idle"; };
const fmtS = m => m < 1 ? "0g" : fmt(m);
const WD = ["CN", "T2", "T3", "T4", "T5", "T6", "T7"];

// Vòng đỏ: chạy thật theo đồng hồ khi đang đếm ngược.
const ring = (I, size, face) => { const s = I.s, on = I.run, w = size - 16;
  return ZStack({ width: size, height: size, label: on ? "Đang đếm ngược" : "Đồng hồ Pomodoro" },
    on ? Progress({ timerInterval: [s.start, s.end], style: "circular", tint: P(s.mode === "focus" ? RED : INK), width: size, height: size }) : Progress({ value: I.over ? 1 : 0, total: 1, style: "circular", tint: P(RED), width: size, height: size }),
    VStack({ spacing: 0, align: "center" }, on ? Text({ timerInterval: [s.start, s.end], countsDown: true, font: face, weight: "bold", lineLimit: 1, minScale: 0.7, textAlign: "center", width: w, height: face + 6 }) : t(I.over ? "Hết giờ" : FOCUS + ":00", face, "bold", { minScale: 0.7, textAlign: "center", width: w }))); };

const bigBtn = (label, action, dark, o = {}) => Button({ action }, t(label, 15, "semibold", { color: dark ? PAPER : INK, background: dark ? INK : undefined, border: dark ? undefined : { color: { color: INK, opacity: 0.25 }, width: 1.5 }, clip: "capsule", height: 36, padding: { horizontal: 6 }, textAlign: "center", maxWidth: "infinity", minScale: 0.8, ...o }));
const buttons = (I, small) => { const p = I.phase;
  if (p === "focus") return small ? bigBtn("Dừng", "stop", false) : HStack({ spacing: 8, maxWidth: "infinity" }, bigBtn("Dừng", "stop", false), bigBtn("Nghỉ 5p", "rest", true));
  if (p === "break") return bigBtn("Bỏ nghỉ", "stop", false);
  if (p === "focus-over") return bigBtn(small ? "Nghỉ 5 phút" : "Nghỉ 5 phút", "rest", true);
  return bigBtn(small ? "Bắt đầu" : "Bắt đầu 25 phút", "start", true); };
const status = I => I.phase === "focus" ? "Đang tập trung" : I.phase === "break" ? "Đang nghỉ" : I.phase === "focus-over" ? "Xong một phiên" : I.phase === "break-over" ? "Hết giờ nghỉ" : I.done ? "Đủ 5 tiếng rồi" : "Sẵn sàng";
const statusColor = I => I.phase === "focus" || I.phase === "focus-over" ? RED : GRAYC;
const total = (I, size = 20, o = {}) => t(fmtS(I.total) + " / 5g", size, "bold", { privacy: true, contentTransition: "numericText", minScale: 0.7, ...o });
const bar = I => Progress({ value: Math.min(I.total, GOAL), total: GOAL, tint: P(RED), maxWidth: "infinity", height: 10 });
const week = (I, h) => HStack({ spacing: 0, maxWidth: "infinity", align: "bottom" }, ...I.days.map(day => { const m = I.minOf(day), ok = m >= GOAL, bh = Math.max(6, Math.round(h * Math.min(m, 360) / 360));
  return VStack({ spacing: 3, maxWidth: "infinity", frameAlign: "center", label: WD[partsOf(day).weekday] + ", " + fmt(m) },
    VStack({ height: h, maxWidth: "infinity", frameAlign: "center" }, Spacer({ minLength: 0 }), m < 1 ? Circle({ width: 6, height: 6, fill: { color: INK, opacity: 0.3 } }) : Capsule({ width: 14, height: bh, fill: day === I.today ? RED : INK, opacity: ok || day === I.today ? 1 : 0.8 })),
    second(WD[partsOf(day).weekday], 13, { textAlign: "center", color: day === I.today ? P(INK) : undefined })); }));

widget = {
  layout: 2,
  initialState: { mode: "idle", start: 0, end: 0, log: {} },
  refreshMinutes: 15,
  timeline(ctx) { const s = ctx.state, out = []; if (s.end > ctx.now) out.push({ at: s.end + 1000, state: {} }); const d = new Date(ctx.now); out.push({ at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1).getTime() + 2000, state: {} }); return out; },
  relevantNow(ctx) { return ctx.state.end > ctx.now; },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width - 40, col = { ...root, align: "leading", spacing: 0 };
    if (f === "small") return VStack({ ...col, padding: { horizontal: 4, vertical: 0 }, spacing: 4 }, t(I.run || I.over ? (I.mode === "focus" ? "Tập trung" : "Nghỉ") : fmtS(I.total) + " / 5g", 15, "semibold", { color: P(I.run || I.over ? statusColor(I) : GRAYC), privacy: true, ...LEFT }), HStack({ maxWidth: "infinity" }, Spacer({ minLength: 0 }), ring(I, 64, 15), Spacer({ minLength: 0 })), Spacer({ minLength: 0 }), buttons(I, true));
    if (f === "medium") return HStack({ ...col, spacing: 16 }, ring(I, 100, 20), VStack({ align: "leading", spacing: 4, ...LEFT }, t(status(I), 15, "semibold", { color: P(statusColor(I)), minScale: 0.8 }), total(I, 20, LEFT), bar(I), Spacer({ minLength: 0 }), buttons(I, false)));
    const head = HStack({ maxWidth: "infinity", align: "top" }, VStack({ align: "leading", spacing: 8, ...LEFT }, t("Pomodoro", 17, "bold", LEFT), second("Mục tiêu 5g mỗi ngày", 15, { minScale: 0.8 })), VStack({ align: "trailing", spacing: 2 }, second(status(I), 15, { color: P(statusColor(I)), minScale: 0.8 }), total(I, 17)));
    const wkTitle = second("Giờ tập trung 7 ngày, đỏ là hôm nay", 13, { minScale: 0.8, ...LEFT });
    if (f === "extraWide") { const cw = (W - 32) / 2; return HStack({ ...col, spacing: 32, align: "top" }, VStack({ align: "leading", spacing: 12, width: cw }, head, HStack({ maxWidth: "infinity" }, Spacer({ minLength: 0 }), ring(I, 120, 28), Spacer({ minLength: 0 })), buttons(I, false)), VStack({ align: "leading", spacing: 12, width: cw }, wkTitle, bar(I), Spacer({ minLength: 0 }), week(I, 120))); }
    const ringSize = f === "large" ? 100 : 170;
    return VStack({ ...col, spacing: f === "large" ? 8 : 12 }, head, HStack({ maxWidth: "infinity" }, Spacer({ minLength: 0 }), ring(I, ringSize, f === "large" ? 28 : 34), Spacer({ minLength: 0 })), buttons(I, false), bar(I), Spacer({ minLength: 0 }), wkTitle, week(I, f === "large" ? 34 : 90));
  },
  lockScreen: {
    circular: ctx => { const I = info(ctx); return Gauge({ value: Math.min(I.total, GOAL), min: 0, max: GOAL, valueLabel: fmt(I.total).replace(" phút", "p"), label: "Hôm nay", style: "circularCapacity" }); },
    rectangular: ctx => { const I = info(ctx); return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" }, Text("Pomodoro", { font: 15, weight: "semibold", lineLimit: 1 }), Text(fmt(I.total) + " / 5g", { font: 15, lineLimit: 1, minScale: 0.8, privacy: true }), Progress({ value: Math.min(I.total, GOAL), total: GOAL })); },
    inline: ctx => { const I = info(ctx); return Text("Tập trung " + fmt(I.total) + " / 5g", { lineLimit: 1, minScale: 0.7, privacy: true }); },
  },
  control: ctx => { const I = info(ctx); return { title: I.run ? "Dừng" : "Bắt đầu", value: fmt(I.total) + " / 5g", icon: I.run ? "stop" : "play", action: "toggle", privacy: true }; },
  extraWide: ctx => widget.render(ctx),
  actions: {
    async start(ctx) { const s = ctx.state; bank(ctx, ctx.now); s.mode = "focus"; s.start = ctx.now; s.end = ctx.now + FOCUS * MIN; },
    async rest(ctx) { const s = ctx.state; bank(ctx, ctx.now); s.mode = "break"; s.start = ctx.now; s.end = ctx.now + REST * MIN; },
    async stop(ctx) { bank(ctx, ctx.now); },
    async toggle(ctx) { const s = ctx.state; const on = s.end > ctx.now; bank(ctx, ctx.now); if (!on) { s.mode = "focus"; s.start = ctx.now; s.end = ctx.now + FOCUS * MIN; } },
  },
};
 
 
