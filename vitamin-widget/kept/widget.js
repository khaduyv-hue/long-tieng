// Sắt và vitamin D: nhắc đúng giờ, tick là đã uống. Đổi giờ và ghi chú ở DOSES.
const DOSES = [
  { id: "iron", name: "Sắt", note: "bụng rỗng, xa cà phê", at: 9 * 60 + 30 },
  { id: "d", name: "Vitamin D", note: "sau bữa trưa", at: 13 * 60 },
];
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
// Luôn nền sáng, cả khi iPhone bật chế độ tối.
const P = light => ({ light, dark: light }), LEFT = { maxWidth: "infinity", frameAlign: "leading" }, RED = "#B5261E", PAPER = "#F2EFE8", INK = "#151515";
const { t, second, round, root } = system({ ground: P(PAPER), well: P("#E7E1D3"), ink: P(INK), gray: P("#5A5750"), accent: P(RED), muted: P("#5A5750") });
const DAY = 86400000;
const dayAt = (year, month, day) => Date.UTC(year, month - 1, day) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => { const date = new Date(when), p = {}; for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value; return dayAt(p.year, p.month, p.day); };
const partsOf = day => { const d = new Date(day * DAY); return { weekday: d.getUTCDay() }; };
const weekOf = (day, first = 1) => Array.from({ length: 7 }, (_, i) => day - (partsOf(day).weekday - first + 7) % 7 + i);
const streak = (markOf, today) => { if (markOf(today) === false) return 0; let n = 0; for (let day = markOf(today) ? today : today - 1; markOf(day) && n < 3660; day--) n++; return n; };
const minutesNow = ctx => { let h = 0, m = 0; for (const { type, value } of formatOf("en-US", { timeZone: ctx.timeZone, hour: "numeric", minute: "numeric", hour12: false }).formatToParts(new Date(ctx.now))) { if (type === "hour") h = +value % 24; if (type === "minute") m = +value; } return h * 60 + m; };
const hhmm = at => String(Math.floor(at / 60)).padStart(2, "0") + ":" + String(at % 60).padStart(2, "0");
const info = ctx => {
  const today = dayOf(ctx.now, ctx.timeZone), taken = ctx.state.taken || {}, got = taken[today] || [], now = minutesNow(ctx);
  const doses = DOSES.map(d => ({ ...d, state: got.includes(d.id) ? "done" : now >= d.at ? "due" : "todo", time: hhmm(d.at) }));
  const next = doses.find(d => d.state !== "done"), count = doses.filter(d => d.state === "done").length;
  const full = day => { const g = taken[day] || []; return DOSES.every(d => g.includes(d.id)) ? true : day < today ? false : undefined; };
  const got2 = day => taken[day] || [];
  return { today, doses, next, count, full, got: got2, streak: streak(full, today), week: weekOf(today), all: count === DOSES.length };
};
// Vòng tick: rỗng là chưa uống, đỏ là đến giờ, đen có dấu tích là đã uống.
const tick = d => Button({ action: "toggle", args: { id: d.id }, label: (d.state === "done" ? "Đã uống " : "Đánh dấu đã uống ") + d.name }, ZStack({ width: 32, height: 32 },
  Circle({ width: 28, height: 28, ...(d.state === "done" ? { fill: INK } : d.state === "due" ? { stroke: RED, lineWidth: 2.6 } : { stroke: { color: INK, opacity: 0.4 }, lineWidth: 1.6 }) }),
  d.state === "done" ? Icon("check", { font: 13, weight: "bold", color: PAPER }) : null));
const capsule = (on, w = 26) => ZStack({ width: w + 4, height: w + 4 }, Capsule({ width: w, height: w * 0.46, rotation: -40, ...(on ? { fill: INK } : { stroke: INK, lineWidth: 1.6 }) }));
// Mỗi ngày là một viên thuốc đứng: nửa trên là sắt, nửa dưới là vitamin D, uống rồi thì đen đặc.
const half = on => Rectangle({ fill: on ? INK : PAPER, maxWidth: "infinity", maxHeight: "infinity", animation: { curve: "bouncy", value: on ? 1 : 0 } });
const dayPill = (I, day, w, h) => { const g = I.got(day), t0 = day === I.today;
  if (!t0 && g.length === 0) return ZStack({ width: w, height: h, label: "Ngày trước, chưa uống" }, Circle({ width: 6, height: 6, fill: { color: INK, opacity: 0.3 } }));
  return ZStack({ width: w, height: h, label: (t0 ? "Hôm nay" : "Ngày trước") + ", sắt " + (g.includes("iron") ? "đã uống" : "chưa") + ", vitamin D " + (g.includes("d") ? "đã uống" : "chưa") },
    VStack({ spacing: 0, width: w, height: h, clip: "capsule", opacity: !t0 && g.length === 0 ? 0.4 : 1 }, half(g.includes("iron")), Rectangle({ fill: INK, height: 1.5, maxWidth: "infinity" }), half(g.includes("d"))),
    Capsule({ width: w, height: h, stroke: t0 ? RED : INK, lineWidth: t0 ? 2.2 : 1.6 })); };
const days7 = I => Array.from({ length: 7 }, (_, i) => I.today - 6 + i);
const WD = ["CN", "T2", "T3", "T4", "T5", "T6", "T7"];
const weekPills = (I, w, h, labelSize = 13, extra = null) => HStack({ spacing: 0, maxWidth: "infinity" }, ...days7(I).map(day => VStack({ spacing: 2, maxWidth: "infinity", frameAlign: "center" }, dayPill(I, day, w, h), second(WD[partsOf(day).weekday], labelSize, { textAlign: "center", color: day === I.today ? INK : undefined }))), extra);
const wk = I => HStack({ spacing: 8, maxWidth: "infinity" }, ...["T2", "T3", "T4", "T5", "T6", "T7", "CN"].map((n, i) => { const day = I.week[i], m = I.full(day);
  return VStack({ spacing: 4, ...LEFT, frameAlign: "center", label: n + (m ? ", đã uống đủ" : "") }, ZStack({ width: 22, height: 22 }, Circle({ width: 22, height: 22, ...(m ? { fill: INK } : day === I.today ? { stroke: RED, lineWidth: 2.4 } : { stroke: { color: INK, opacity: 0.3 }, lineWidth: 1.5 }) }), m ? Icon("check", { font: 13, weight: "bold", color: PAPER }) : null), second(n, 13, { textAlign: "center" })); }));

widget = {
  layout: 2,
  initialState: { taken: {} },
  refreshMinutes: 720,
  timeline(ctx) { const d = new Date(ctx.now), out = []; for (let k = 0; k < 2; k++) for (const x of DOSES) { const at = new Date(d.getFullYear(), d.getMonth(), d.getDate() + k, Math.floor(x.at / 60), x.at % 60, 5).getTime(); if (at > ctx.now) out.push({ at, state: {} }); }
    out.push({ at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + 1).getTime() + 5000, state: {} }); return out.sort((a, b) => a.at - b.at); },
  relevantNow(ctx) { return info(ctx).doses.some(d => d.state === "due"); },
  render(ctx) {
    const f = ctx.family, I = info(ctx), W = ctx.width - 40, H = ctx.height - 40, n = DOSES.length;
    const head = (size = 15) => t(I.all ? "Đã uống đủ hôm nay" : "Hôm nay " + I.count + "/" + n + " đã uống", size, "regular", { color: P("#5A5750"), privacy: true, ...LEFT });
    const row = (d, h) => HStack({ spacing: 12, height: h, maxWidth: "infinity" }, tick(d),
      VStack({ align: "leading", spacing: 8, ...LEFT }, t(d.name, 15, "semibold", { privacy: true, color: d.state === "done" ? { light: "#5A5750", dark: "#5A5750" } : INK }), second(d.state === "due" ? d.time + " · " + d.note : d.note, 13, { privacy: true, lineLimit: 1, minScale: 0.8 })),
      t(d.state === "due" ? "Đến giờ" : d.time, 15, d.state === "due" ? "bold" : "semibold", { color: d.state === "due" ? RED : d.state === "done" ? { light: "#5A5750", dark: "#5A5750" } : INK, privacy: true, minWidth: 60, textAlign: "trailing" }));
    const rows = h => I.doses.map(d => row(d, h));
    const tip = VStack({ align: "leading", spacing: 0, padding: 12, background: P("#E7E1D3"), cornerRadius: 14, maxWidth: "infinity" }, second("Sắt lúc bụng rỗng, cách cà phê 1 giờ. Vitamin D sau bữa trưa.", 13, { lineLimit: 3, ...LEFT }));
    const undoBtn = round("arrow-bend-up-left", "Hoàn tác", "undo", {}, { hidden: I.count === 0 });
    const col = { ...root, align: "leading", spacing: 0 };
    const caps = HStack({ spacing: 0 }, ...I.doses.map(d => capsule(d.state === "done")));
    const streakBox = VStack({ align: "trailing", spacing: 0 }, second("Chuỗi", 15), t(I.streak + " ngày", 20, "bold", { privacy: true }));
    if (f === "small") {
      const d = I.next, bottom = HStack({ spacing: 4, height: 36, maxWidth: "infinity" }, d ? Button({ action: "toggle", args: { id: d.id } }, t("Đã uống", 15, "semibold", { color: PAPER, background: INK, clip: "capsule", height: 36, padding: { horizontal: 6 }, textAlign: "center", maxWidth: "infinity", minScale: 0.8 })) : second("Chuỗi " + I.streak + " ngày", 13, { ...LEFT, privacy: true }), d ? null : Spacer({ minLength: 0 }), undoBtn);
      if (!d) return VStack({ ...col, spacing: 4 }, HStack({ maxWidth: "infinity", align: "top" }, VStack({ align: "leading", spacing: 4, ...LEFT }, t("Hôm nay", 15, "regular", { color: P("#5A5750") }), t("Đã uống đủ", 20, "bold", { minScale: 0.7 }))), Spacer({ minLength: 0 }), bottom);
      return VStack({ ...col, spacing: 4 }, HStack({ maxWidth: "infinity", align: "top" }, VStack({ align: "leading", spacing: 4, ...LEFT }, t(d.state === "due" ? "Đến giờ" : "Tiếp theo", 15, "bold", { color: d.state === "due" ? RED : P("#5A5750") }), t(d.name, 20, "bold", { privacy: true, minScale: 0.7, padding: { bottom: 2 } }), second(d.time, 15, { privacy: true })), capsule(false, 30)), Spacer({ minLength: 0 }), bottom);
    }
    if (f === "medium") {
      const mrow = d => HStack({ spacing: 12, height: 36, maxWidth: "infinity" }, tick(d), t(d.name, 15, "semibold", { privacy: true, color: d.state === "done" ? { light: "#5A5750", dark: "#5A5750" } : INK, ...LEFT }), t(d.state === "due" ? "Đến giờ" : d.time, 15, d.state === "due" ? "bold" : "semibold", { color: d.state === "due" ? RED : d.state === "done" ? { light: "#5A5750", dark: "#5A5750" } : INK, privacy: true, minWidth: 60, textAlign: "trailing", transition: "opacity" }));
      return VStack({ ...col, padding: { horizontal: 4, vertical: 0 }, spacing: 0 }, HStack({ maxWidth: "infinity", height: 16 }, t("Hôm nay " + I.count + "/" + n + " đã uống", 15, "regular", { color: P("#5A5750"), privacy: true, contentTransition: "numericText", ...LEFT })), ...I.doses.map(mrow), Spacer({ minLength: 0 }), weekPills(I, 14, 22, 13, undoBtn));
    }
    const top = HStack({ maxWidth: "infinity", align: "center" }, VStack({ align: "leading", spacing: 8, ...LEFT }, t("Sắt và vitamin D", 17, "bold"), head(15)), caps, undoBtn);
    if (f === "extraWide") { const cw = (W - 32) / 2; return HStack({ ...col, spacing: 32, align: "top" }, VStack({ align: "leading", spacing: 12, width: cw, height: H - 8 }, top, ...rows(48), tip, Spacer({ minLength: 0 }), HStack({ maxWidth: "infinity" }, Spacer({ minLength: 0 }), undoBtn)), VStack({ align: "leading", spacing: 12, width: cw, height: H - 8 }, second("Tuần này", 15), wk(I), Spacer({ minLength: 0 }), streakBox)); }
    const base = [top, VStack({ spacing: 0, maxWidth: "infinity" }, ...rows(58))];
    const foot = HStack({ maxWidth: "infinity", align: "bottom", spacing: 12 }, VStack({ align: "leading", spacing: 6, ...LEFT }, second("Trên: sắt. Dưới: vitamin D", 13, LEFT), weekPills(I, 18, 36)), streakBox);
    if (f === "large") return VStack({ ...col, spacing: 12 }, ...base, Spacer({ minLength: 0 }), foot);
    const days14 = Array.from({ length: 14 }, (_, i) => { const day = I.today - 13 + i, m = I.full(day); return m === true ? 1 : 0; });
    return VStack({ ...col, spacing: 12 }, ...base, second("14 ngày gần nhất", 15, LEFT), Dots({ data: days14, columns: 7, gap: 0.3, color: INK, today: 13, maxWidth: "infinity", height: 110, privacy: true }), Spacer({ minLength: 0 }), foot);
  },
  lockScreen: {
    circular: ctx => { const I = info(ctx); return Gauge({ value: I.count, min: 0, max: DOSES.length, valueLabel: I.count + "/" + DOSES.length, label: "Uống", style: "circularCapacity" }); },
    rectangular: ctx => { const I = info(ctx), d = I.next; return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" }, Text("Sắt và vitamin D", { font: 15, weight: "semibold", lineLimit: 1 }), Text(d ? d.name + " " + d.time : "Đã uống đủ", { font: 15, lineLimit: 1, minScale: 0.8, privacy: true }), Progress({ value: I.count, total: DOSES.length })); },
    inline: ctx => { const I = info(ctx), d = I.next; return Text(d ? d.name + " " + d.time : "Đã uống đủ", { lineLimit: 1, privacy: true }); },
  },
  control: ctx => { const I = info(ctx); return { title: "Đã uống", value: I.count + "/" + DOSES.length + " hôm nay", icon: "pill", action: "next", privacy: true }; },
  extraWide: ctx => widget.render(ctx),
  actions: {
    async toggle(ctx, args) { const I = info(ctx), taken = ctx.state.taken || {}, g = (taken[I.today] || []).slice(), i = g.indexOf(args.id); if (i >= 0) g.splice(i, 1); else g.push(args.id); taken[I.today] = g;
      for (const k of Object.keys(taken)) if (+k < I.today - 60) delete taken[k]; ctx.state.taken = taken; },
    async next(ctx) { const I = info(ctx); if (!I.next) return; const taken = ctx.state.taken || {}; taken[I.today] = [...(taken[I.today] || []), I.next.id]; ctx.state.taken = taken; },
    async undo(ctx) { const I = info(ctx), taken = ctx.state.taken || {}, g = (taken[I.today] || []).slice(); g.pop(); taken[I.today] = g; ctx.state.taken = taken; },
  },
};
