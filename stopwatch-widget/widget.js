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
const btn = (label, action, dark, o = {}, hidden = false) => Button({ action, hidden }, t(label, 15, "semibold", { color: P(INK), background: P(PAPER), border: undefined, clip: "capsule", height: 36, padding: { horizontal: 6 }, textAlign: "center", maxWidth: "infinity", minScale: 0.8, ...o }));
const main = I => btn(I.run ? "Dừng" : I.total > 0 ? "Tiếp" : "Bắt đầu", "toggle", true);
const rst = I => Button({ action: "reset", hidden: I.total === 0 }, Icon("arrow-counter-clockwise", { label: "Làm lại", font: 17, color: P(PAPER), width: 36, height: 36, background: P(INK), border: { color: { color: PAPER, opacity: 0.5 }, width: 1.5 }, clip: "circle" }));
const status = I => I.run ? (I.done ? "Đủ 5 tiếng rồi" : "Đang chạy") : I.done ? "Đủ 5 tiếng rồi" : I.total > 0 ? "Tạm dừng" : "Sẵn sàng";
const week = (I, h) => HStack({ spacing: 0, maxWidth: "infinity", align: "bottom" }, ...I.days.map(day => { const m = I.msOf(day) / MIN, bh = Math.max(6, Math.round(h * Math.min(m, 360) / 360));
  return VStack({ spacing: 3, maxWidth: "infinity", frameAlign: "center", label: WD[partsOf(day).weekday] + ", " + fmt(m * MIN) },
    VStack({ height: h, maxWidth: "infinity", frameAlign: "center" }, Spacer({ minLength: 0 }), m < 1 ? Circle({ width: 6, height: 6, fill: { color: PAPER, opacity: 0.35 } }) : Capsule({ width: 14, height: bh, fill: day === I.today ? P(RED) : P(PAPER), opacity: day === I.today ? 1 : 0.85 })),
    t(WD[partsOf(day).weekday], 13, "regular", { color: { color: PAPER, opacity: day === I.today ? 1 : 0.7 }, textAlign: "center" })); }));

const scene = (w, h, y0, y1, p) => {
  const pad = 0.1, X = f => pad + f * (1 - 2 * pad), Y = x => y0 + (y1 - y0) * x, n = (x, y) => [x / w, y / h];
  const dot = (x, y, color, size, o = {}) => Path({ d: [["M", x, y], ["L", x + 0.0005, y]], stroke: color, lineWidth: size, lineCap: "round", ...o, ...FULL });
  const kids = [Path({ d: [["M", 0, 1], ["L", 0, y0], ["L", 1, y1], ["L", 1, 1], ["Z"]], fill: P(INK), ...FULL }),
    Path({ d: [["M", X(0), Y(X(0))], ["L", X(p), Y(X(p))]], stroke: P(RED), lineWidth: 3, lineCap: "round", ...FULL })];
  for (let k = 1; k < 5; k++) { const x = X(k / 5), y = Y(x) + 9 / h; kids.push(dot(x, y, p >= k / 5 ? P(RED) : { color: PAPER, opacity: 0.5 }, 5)); }
  const sx = X(1), sy = Y(sx) - 34 / h, sr = 9 / Math.min(w, h);
  kids.push(Path({ d: [["A", sx, sy, sr, 0, 360]], stroke: P(RED), lineWidth: 2, ...FULL }));
  if (p >= 1) kids.push(Path({ d: [["A", sx, sy, sr, 0, 360], ["Z"]], fill: P(RED), ...FULL }));
  const mx = X(p) * w, my = Y(X(p)) * h - 1, ink = P(INK), m = (x, y) => n(mx + x, my + y);
  kids.push(Path({ d: [["M", ...m(-9, -22)], ["L", ...m(0, -31)], ["L", ...m(9, -22)], ["Z"]], fill: ink, ...FULL }),
    dot(...m(0, -19), ink, 7),
    Path({ d: [["M", ...m(-5, -15)], ["L", ...m(5, -15)], ["L", ...m(7, -3)], ["L", ...m(-7, -3)], ["Z"]], fill: ink, ...FULL }),
    Path({ d: [["M", ...m(-6, -3)], ["L", ...m(-9, 6)], ["M", ...m(2, -3)], ["L", ...m(9, 6)]], stroke: ink, lineWidth: 3, lineCap: "round", ...FULL }),
    Path({ d: [["M", ...m(-10, 4)], ["L", ...m(-14, -22)]], stroke: ink, lineWidth: 1.8, lineCap: "round", ...FULL }));
  return ZStack({ width: w, height: h, label: "Dốc leo, đã được " + Math.round(p * 100) + " phần trăm tới đỉnh 5 tiếng" }, kids);
};

widget = {
  layout: 2,
  initialState: { since: 0, log: {} },
  refreshMinutes: 15,
  timeline(ctx) { const I = info(ctx), out = []; if (I.run && !I.done) out.push({ at: ctx.now + I.left + 1000, state: {} }); const d = new Date(ctx.now); out.push({ at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1).getTime() + 2000, state: {} }); return out; },
  relevantNow(ctx) { return !!ctx.state.since; },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width, H = ctx.height, p = Math.min(I.total / GOAL, 1);
    const left = I.done ? "đủ rồi" : "còn " + fmt(I.left), line = I.done ? "Lên tới đỉnh" : I.run ? "Đang leo" : I.total > 0 ? "Tạm dừng" : "Sẵn sàng";
    const lc = P(I.run || I.done ? RED : GRAYC), pad = { padding: 20 };
    const stage = (y0, y1) => scene(W, H, y0, y1, p);
    const over = (...kids) => ZStack({ ...FULL, containerBackground: { linear: [P(PAPER), P(PAPER)] }, tint: P(RED), align: "topLeading" }, ZStack({ width: W, height: H, margin: { top: -24, bottom: -24, leading: -24, trailing: -24 } }, stage(...(f === "small" ? [0.66, 0.40] : f === "medium" ? [0.88, 0.34] : [0.78, 0.27]))), VStack({ ...root, align: "leading", spacing: 0, padding: { horizontal: 4, vertical: 0 } }, ...kids));
    const top = (size, withSub) => [t(line, 15, "semibold", { color: lc, ...LEFT }), face(I, size, LEFT), withSub ? second(fmtS(I.total) + " / 5g · " + left, 15, { minScale: 0.7, privacy: true, ...LEFT }) : null];
    if (f === "small") return over(...top(20, false), Spacer({ minLength: 0 }), HStack({ spacing: 6, maxWidth: "infinity" }, Button({ action: "toggle" }, t(I.run ? "Dừng" : I.total > 0 ? "Tiếp" : "Bắt đầu", 15, "semibold", { color: P(INK), background: P(PAPER), clip: "capsule", height: 36, textAlign: "center", maxWidth: "infinity", minScale: 0.8 })), rst(I)));
    const act = HStack({ spacing: 8, maxWidth: "infinity" }, Spacer({ minLength: 0 }), rst(I), Button({ action: "toggle" }, t(I.run ? "Dừng" : I.total > 0 ? "Tiếp" : "Bắt đầu", 15, "semibold", { color: P(INK), background: P(PAPER), clip: "capsule", height: 36, width: 120, textAlign: "center" })));
    if (f === "medium") return over(...top(34, true), Spacer({ minLength: 0 }), act);
    return over(t("Leo lên đỉnh 5 tiếng", 17, "bold", { padding: { bottom: 8 }, ...LEFT }), ...top(48, true), Spacer({ minLength: 0 }), act, Spacer({ minLength: 0 }), week(I, f === "large" ? 34 : 80));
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
