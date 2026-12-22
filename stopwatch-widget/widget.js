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
const adj = (label, m, w = 56) => Button({ action: "adjust", args: { m }, label: (m < 0 ? "Bớt " : "Thêm ") + Math.abs(m) + " phút" }, t(label, 15, "semibold", { color: P(PAPER), background: P(INK), border: { color: { color: PAPER, opacity: 0.5 }, width: 1.5 }, clip: "capsule", height: 36, width: w, textAlign: "center", minScale: 0.8 }));
const rst = I => Button({ action: "reset", hidden: I.total === 0 }, Icon("arrow-counter-clockwise", { label: "Làm lại", font: 17, color: P(PAPER), width: 36, height: 36, background: P(INK), border: { color: { color: PAPER, opacity: 0.5 }, width: 1.5 }, clip: "circle" }));
const status = I => I.run ? (I.done ? "Đủ 5 tiếng rồi" : "Đang chạy") : I.done ? "Đủ 5 tiếng rồi" : I.total > 0 ? "Tạm dừng" : "Sẵn sàng";
const week = (I, h) => HStack({ spacing: 0, maxWidth: "infinity", align: "bottom" }, ...I.days.map(day => { const m = I.msOf(day) / MIN, bh = Math.max(6, Math.round(h * Math.min(m, 360) / 360));
  return VStack({ spacing: 3, maxWidth: "infinity", frameAlign: "center", label: WD[partsOf(day).weekday] + ", " + fmt(m * MIN) },
    VStack({ height: h, maxWidth: "infinity", frameAlign: "center" }, Spacer({ minLength: 0 }), m < 1 ? Circle({ width: 6, height: 6, fill: { color: PAPER, opacity: 0.35 } }) : Capsule({ width: 14, height: bh, fill: day === I.today ? P(RED) : P(PAPER), opacity: day === I.today ? 1 : 0.85 })),
    t(WD[partsOf(day).weekday], 13, "regular", { color: { color: PAPER, opacity: day === I.today ? 1 : 0.7 }, textAlign: "center" })); }));

const MAN = { poly: [[["M", 8.44, -49.31], ["C", 12.49, -47.11, 11.66, -40.59, 9.52, -34.96], ["L", 6.29, -25.48], ["L", -4.29, -28.52], ["C", -2.84, -35.38, 0.12, -43.9, 4.8, -49.32], ["Z"]], [["M", -3.5, -30], ["C", -10, -30, -16, -26.5, -21, -20], ["C", -15, -22, -10, -22.5, -4, -23.5], ["Z"]], [["M", -3, -27.5], ["L", 7.5, -27.5], ["C", 12.5, -25, 16, -21, 17.5, -15], ["L", 19, -5], ["L", 11, -4], ["L", 9, -13], ["C", 5, -15, 1, -18, -3, -27.5], ["Z"]], [["M", -3.5, -27.5], ["L", 3.5, -26.5], ["C", 1, -18, -1, -9, -3, -2], ["L", -12, -1.5], ["C", -10.5, -11, -8, -20, -3.5, -27.5], ["Z"]], [["M", 19, -5.5], ["L", 19.5, -2], ["C", 22, -1.8, 23.5, -0.5, 23.5, 0.8], ["L", 12, 0.8], ["L", 11, -4], ["Z"]], [["M", -3, -2], ["L", -12.5, -1.5], ["L", -13.5, 1.5], ["C", -16, 2, -19, 1.5, -20, 0.5], ["C", -19, -0.5, -16, -1.5, -12.5, -2.5], ["Z"]], [["M", 8.37, -50.89], ["L", 13.52, -48.9], ["L", 11.94, -45.19], ["L", 6.79, -47.19], ["Z"]], [["M", 10.64, -56.28], ["C", 9.74, -60.38, 6.27, -61.69, 3.79, -60.32], ["C", 6.25, -59.82, 7.65, -58.17, 8.75, -55.47], ["Z"]]], head: [12.18, -52.92, 3.4], strokes: [[3.4, [["M", 7.95, -45.81], ["C", 11.45, -41.69, 13.1, -36.54, 10.0, -31.18]]], [2.6, [["M", 3.5, -29.5], ["L", -24, -20.5]]]], cuts: [[1.2, [["M", -5, -27.5], ["L", 7, -27.5]], 0.95], [0.8, [["M", 13, -19], ["L", 15, -6]], 0.5], [0.8, [["M", -5, -22], ["L", -8, -6]], 0.5]] };
const scene = (w, h, y0, y1, p, scale = 1) => {
  const pad = 0.17, X = f => pad + f * (1 - 2 * pad), Y = x => y0 + (y1 - y0) * x, n = (x, y) => [x / w, y / h];
  const dot = (x, y, color, size, o = {}) => Path({ d: [["M", x, y], ["L", x + 0.0005, y]], stroke: color, lineWidth: size, lineCap: "round", ...o, ...FULL });
  const kids = [Path({ d: [["M", 0, 1], ["L", 0, y0], ["L", 1, y1], ["L", 1, 1], ["Z"]], fill: P(INK), ...FULL }),
    Path({ d: [["M", X(0), Y(X(0))], ["L", X(p), Y(X(p))]], stroke: P(RED), lineWidth: 3, lineCap: "round", ...FULL })];
  for (let k = 1; k < 5; k++) { const x = X(k / 5), y = Y(x) + 9 / h; kids.push(dot(x, y, p >= k / 5 ? P(RED) : { color: PAPER, opacity: 0.5 }, 5)); }
  const sx = X(1), sy = Y(sx) - 34 / h, sr = 9 / Math.min(w, h);
  kids.push(Path({ d: [["A", sx, sy, sr, 0, 360]], stroke: P(RED), lineWidth: 2, ...FULL }));
  if (p >= 1) kids.push(Path({ d: [["A", sx, sy, sr, 0, 360], ["Z"]], fill: P(RED), ...FULL }));
  const mx = X(p) * w, my = Y(X(p)) * h - 1;
  // Người leo dốc: dáng cao mảnh, nghiêng về trước, tóc búi, vạt áo bay sau lưng, kiếm đeo hông. Gốc toạ độ ở bàn chân, cao khoảng 62 đơn vị.
  const ink = P(INK), S = scale, m = (x, y) => n(mx + x * S, my + y * S);
  const conv = cmds => cmds.map(c => c[0] === "Z" ? ["Z"] : c[0] === "C" ? ["C", ...m(c[1], c[2]), ...m(c[3], c[4]), ...m(c[5], c[6])] : [c[0], ...m(c[1], c[2])]);
  for (const poly of MAN.poly) kids.push(Path({ d: conv(poly), fill: ink, ...FULL }));
  kids.push(dot(...m(MAN.head[0], MAN.head[1]), ink, MAN.head[2] * 2 * S));
  // đủ 5 tiếng: tay giơ lên, rút kiếm chĩa về phía mặt trời
  const WIN = [[3.4, [["M", 7.95, -45.81], ["C", 12, -49, 15.5, -54, 19, -62]]], [1.9, [["M", 19, -62], ["L", 37, -75]]], [2, [["M", 16.2, -63.8], ["L", 21.8, -60.2]]]];
  MAN.strokes.forEach(([w, pts], k) => { if (p >= 1 && k === 0) return; kids.push(Path({ d: conv(pts), stroke: ink, lineWidth: w * S, lineCap: "round", lineJoin: "round", ...FULL })); });
  if (p >= 1) { for (const [w, pts] of WIN) kids.push(Path({ d: conv(pts), stroke: ink, lineWidth: w * S, lineCap: "round", lineJoin: "round", ...FULL }));
    kids.push(Path({ d: conv([["M", 25, -66], ["L", 35, -74]]), stroke: P(PAPER), lineWidth: 0.7 * S, lineCap: "round", opacity: 0.7, ...FULL })); }
  for (const [w, pts, op] of MAN.cuts) kids.push(Path({ d: conv(pts), stroke: P(PAPER), lineWidth: w * S, lineCap: "round", opacity: op, ...FULL }));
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
    const stage = (y0, y1) => scene(W + 16, H + 16, y0, y1, p, f === "small" ? 0.7 : f === "medium" ? 0.7 : f === "large" ? 1.1 : 1.4);
    const over = (...kids) => ZStack({ ...FULL, containerBackground: { linear: [P(PAPER), P(PAPER)] }, tint: P(RED), align: "topLeading" }, ZStack({ width: W + 16, height: H + 16, margin: { top: -24, leading: -24, trailing: -40, bottom: -40 } }, stage(...(f === "small" ? [0.66, 0.40] : f === "medium" ? [0.92, 0.50] : [0.68, 0.24]))), VStack({ ...root, align: "leading", spacing: 0, padding: { horizontal: 4, vertical: 0 } }, ...kids));
    const top = (size, withSub) => [t(line, 15, "semibold", { color: lc, ...LEFT }), face(I, size, LEFT), withSub ? second(fmtS(I.total) + " / 5g · " + left, 15, { minScale: 0.7, privacy: true, ...LEFT }) : null];
    if (f === "small") return over(...top(20, false), Spacer({ minLength: 0 }), HStack({ spacing: 6, maxWidth: "infinity" }, Button({ action: "toggle" }, t(I.run ? "Dừng" : I.total > 0 ? "Tiếp" : "Bắt đầu", 15, "semibold", { color: P(INK), background: P(PAPER), clip: "capsule", height: 36, textAlign: "center", maxWidth: "infinity", minScale: 0.8 })), rst(I)));
    const act = HStack({ spacing: 6, maxWidth: "infinity" }, Spacer({ minLength: 0 }), rst(I), Button({ action: "toggle" }, t(I.run ? "Dừng" : I.total > 0 ? "Tiếp" : "Bắt đầu", 15, "semibold", { color: P(INK), background: P(PAPER), clip: "capsule", height: 36, width: 120, textAlign: "center" })));
    if (f === "medium") return over(t(line + " · " + fmtS(I.total) + " / 5g", 15, "semibold", { color: lc, minScale: 0.7, privacy: true, ...LEFT }), face(I, 28, LEFT), Spacer({ minLength: 0 }), act);
    return over(HStack({ maxWidth: "infinity" }, t("Leo lên đỉnh 5 tiếng", 17, "bold", { padding: { bottom: 8 }, ...LEFT }), I.done ? Spacer({ minLength: 0 }) : t(fmtS(I.total) + " / 5g", 17, "bold", { privacy: true, minScale: 0.7 })), t(line + " · " + left, 15, "semibold", { color: lc, minScale: 0.7, ...LEFT }), face(I, 48, LEFT), Spacer({ minLength: 0 }), HStack({ spacing: 6, maxWidth: "infinity" }, adj("−15", -15), adj("+15", 15), adj("+30", 30), adj("+1g", 60), Spacer({ minLength: 0 })), act);
  },
  lockScreen: {
    circular: ctx => { const I = info(ctx); return Gauge({ value: Math.min(I.total, GOAL) / MIN, min: 0, max: 300, valueLabel: fmtS(I.total).replace(" phút", "p"), label: "Hôm nay", style: "circularCapacity" }); },
    rectangular: ctx => { const I = info(ctx); return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" }, Text("Đếm giờ", { font: 15, weight: "semibold", lineLimit: 1 }), Text(fmtS(I.total) + " / 5g", { font: 15, lineLimit: 1, minScale: 0.8, privacy: true }), Progress({ value: Math.min(I.total, GOAL), total: GOAL })); },
    inline: ctx => { const I = info(ctx); return Text("Hôm nay " + fmtS(I.total) + " / 5g", { lineLimit: 1, minScale: 0.7, privacy: true }); },
  },
  leftOut: { small: ["adjust"], medium: ["adjust"] },
  control: ctx => { const I = info(ctx); return { title: I.run ? "Tạm dừng" : "Chạy", value: fmtS(I.total) + " / 5g", icon: I.run ? "pause" : "play", action: "toggle", privacy: true }; },
  extraWide: ctx => widget.render(ctx),
  actions: {
    async toggle(ctx) { const s = ctx.state; if (s.since) bank(ctx); else s.since = ctx.now; },
    async adjust(ctx, a) { const s = ctx.state, day = dayOf(ctx.now, ctx.timeZone), log = s.log || {}, next = (log[day] || 0) + a.m * MIN;
      if (next >= 0) log[day] = next; else { log[day] = 0; if (s.since) s.since = Math.min(ctx.now, s.since - next); }
      s.log = log; },
    async reset(ctx) { const s = ctx.state, day = dayOf(ctx.now, ctx.timeZone), log = s.log || {}; log[day] = 0; s.log = log; s.since = 0; },
  },
};
 
 
 
 
 
 
