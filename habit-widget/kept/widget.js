// Theo dõi thói quen: lưới tuần (T2-CN), chạm vào ô nào cũng chấm được ngày đó. Đổi HABITS để đổi thói quen (tối đa 5).
// Giao diện: giấy trắng ngà + mực đen + dấu son đỏ, hợp hình nền samurai leo dốc. Dốc mực ở large leo cao theo số việc xong hôm nay.
const HABITS = [
  { name: "Học 30p", short: "Học 30p", icon: "clock" },
  { name: "0 TD", short: "0 TD", icon: "shield-check", back: true, weekly: true, okWord: "Giữ được", missWord: "Đã làm" },   // thói quen xấu: tối đa LIMIT lần/tuần, chấm hôm nay cho hôm qua
  { name: "Ngủ trước 23h30", short: "Ngủ sớm", icon: "moon", back: true },    // back: ô của đêm d lưu ở ngày d+1
  { name: "Làm việc 5h/ngày", short: "Làm 5h", icon: "briefcase", back: true },
  { name: "Bôi nấm", short: "Bôi nấm", icon: "drop", back: true, optional: true, okWord: "Đã bôi" },   // tùy ý: không tính vào n/N, không có "bỏ lỡ"
];
const N = 4, ALL = (1 << N) - 1, SPAN = 42, TI = 1, LIMIT = 1;   // TI = vị trí thói quen xấu, LIMIT = số lần tối đa mỗi tuần
const DAYS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"];

const DAY = 86400000;
const dayAt = (year, month, day) => Date.UTC(year, month - 1, day) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => {
  if (typeof when === "string" && /^\d{4}-\d{2}-\d{2}([T ][\d:.]+)?$/.test(when)) return dayAt(+when.slice(0, 4), +when.slice(5, 7), +when.slice(8, 10));
  if (typeof when === "number" && Math.abs(when) < 1e7) return when;
  const date = new Date(typeof when === "number" && when >= 1e9 && when < 4e9 ? when * 1000 : when ?? NaN), p = {};
  if (isNaN(date)) return NaN;
  for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value;
  return dayAt(p.year, p.month, p.day);
};
// Lịch sử nhập từ ảnh (11-17/12/2026). Mỗi mục: ngày CHẤM -> bit. Ngủ sớm (bit 2) đạt các đêm 11,12,13,15; Làm 5h (bit 3) đạt các đêm 13,14. Chấm cho đêm qua nên lệch +1 ngày.
const SEED = Object.fromEntries([[12, 4], [13, 4], [14, 12], [15, 8], [16, 20]].map(([d, m]) => [dayAt(2026, 12, d), m]));
// Thói quen xấu: đêm 16/12 đã làm 1 lần (chấm ngày 17).
const SEED_MISS = { [dayAt(2026, 12, 17)]: 1 << 1 };
const daysFrom = (first, n) => Array.from({ length: n }, (_, i) => first + i);
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });
const streak = (markOf, today) => { if (markOf(today) === false) return 0; let n = 0; for (let day = markOf(today) ? today : today - 1; markOf(day) && n < 3660; day--) n++; return n; };
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
// Giấy + mực + dấu son
const PAPER = "#F4F2EC", INK = "#17181C";   // luôn giữ giao diện sáng, kể cả khi iPhone bật chế độ tối
const SEAL = "#B8332A", RED = "#B8332A";   // SEAL: ô hôm nay (chữ trắng); RED: bỏ lỡ
const ink = INK, accent = SEAL, gray = "#6B6A66";
const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o });
const second = (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o });
const hero = (label, value, font = 34, o = {}) => VStack({ align: "leading", spacing: 2 }, t(label, 15, "regular", { color: gray }), t(value, font, "bold", { contentTransition: "numericText", accentable: true, ...o }));
const pill = (label, color, o) => HStack({ clip: "capsule", ...o }, t(label, 15, "semibold", { color }));
const main = (label, action, o = {}) => Button({ action, args: action === "toggle" ? { reset: true } : undefined }, pill(label, PAPER, { height: 40, padding: { horizontal: 16 }, background: ink, ...o }));
const quiet = (label, action, o = {}) => Button({ action, args: o.args }, pill(label, ink, { height: 32, padding: { horizontal: 12 }, border: { color: { color: ink, opacity: 0.2 }, width: 1 }, ...o }));
const root = { containerBackground: { linear: [PAPER, PAPER] }, tint: accent, color: INK, lineGap: 3, padding: 4, ...FULL };
const LEFT = { maxWidth: "infinity", frameAlign: "leading" }, FAINT = { color: ink, opacity: 0.12 };

// state: log4[ngày chấm] = bitmask việc đã xong; miss4[ngày chấm] = bitmask việc bỏ lỡ / đã làm
const todayOf = ctx => dayOf(ctx.now, ctx.timeZone);
const rawMask = (ctx, day) => (ctx.state.log4 ?? SEED)[day] ?? 0;
const missOf = (ctx, day) => (ctx.state.miss4 ?? SEED_MISS)[day] ?? 0;
const X = ctx => missOf(ctx, todayOf(ctx));
const monday = d => d - ((d + 3) % 7);   // ngày 0 (1/1/1970) là thứ Năm
const weekUses = (ctx, d) => { const mo = monday(d); let c = 0; for (let k = mo; k < mo + 7; k++) c += (missOf(ctx, k + 1) >> TI) & 1; return c; };
const maskOf = (ctx, k) => rawMask(ctx, k) | ((missOf(ctx, k) >> TI) & 1 && weekUses(ctx, k - 1) <= LIMIT ? 1 << TI : 0);
const bits = m => { let c = 0; for (let i = 0; i < N; i++) c += (m >> i) & 1; return c; };
const doneToday = ctx => bits(maskOf(ctx, todayOf(ctx)));
const fullStreak = ctx => { const td = todayOf(ctx); return streak(d => ((maskOf(ctx, d) & ALL) === ALL ? true : d === td && !(missOf(ctx, d) & ~(1 << TI)) ? undefined : false), td); };
const streakText = s => (s ? "Chuỗi " + s + " ngày" : "Chưa có chuỗi");
const nextIdx = (m, x = 0) => HABITS.findIndex((H, i) => !H.optional && !((m >> i) & 1) && !((x >> i) & 1));
const prune = (log, td) => { for (const k of Object.keys(log)) if (Number(k) < td - 70) delete log[k]; };
const setMiss = (ctx, k, m) => { const log = (ctx.state.miss4 ??= { ...SEED_MISS }); log[k] = m; prune(log, todayOf(ctx)); };
const setMask = (ctx, k, m) => { const log = (ctx.state.log4 ??= { ...SEED }); log[k] = m; prune(log, todayOf(ctx)); };

// ô (thói quen i, ngày d): các việc "back" lưu đêm d vào ngày d+1
const keyOf = (i, d) => (HABITS[i].back ? d + 1 : d);
const lastOf = ctx => todayOf(ctx);   // hôm nay cũng chạm được (việc "back" được chấm trước, ghi vào ngày mai)
const cellState = (ctx, i, d) => { const k = keyOf(i, d); return (rawMask(ctx, k) >> i) & 1 ? 1 : (missOf(ctx, k) >> i) & 1 ? 2 : 0; };   // 0 chưa, 1 xong, 2 bỏ lỡ

// xong = chấm mực đặc có dấu tick; bỏ lỡ = vòng son có dấu x; chưa = chấm mờ
const wdName = d => DAYS[d - monday(d)];
// các cột của bảng: T2 đến CN; sáng thứ Hai thêm cột CN của tuần trước ở bên trái để còn tích bù cho hôm qua
const colsOf = ctx => { const td = todayOf(ctx), mo = monday(td); return td === mo ? [td - 1, ...daysFrom(mo, 7)] : daysFrom(mo, 7); };
const gcell = (ctx, i, d, cw, h, size, fs, plain, inv, pending) => {
  const H = HABITS[i];
  if (d > lastOf(ctx, i)) return ZStack({ width: cw, height: h }, Circle({ fill: { color: ink, opacity: 0.1 }, width: size / 2, height: size / 2 }));
  const s = cellState(ctx, i, d), word = s === 1 ? (H.okWord ?? "Xong") : s === 2 ? (H.missWord ?? "Bỏ lỡ") : "Chưa", wait = pending && s === 0 && !H.optional;
  // 2 ngày liền bỏ lỡ cùng một việc: nối hai vòng son bằng một gạch ngang đỏ (chuỗi ngày không đạt)
  const gap = (cw - size) / 2 + 1.5, prevMiss = s === 2 && d > colsOf(ctx)[0] && cellState(ctx, i, d - 1) === 2, nextMiss = s === 2 && d < lastOf(ctx) && cellState(ctx, i, d + 1) === 2;
  const bar = Rectangle({ fill: RED, width: gap, height: 3 }), link = (side, on) => (on ? HStack({ width: cw, height: h, spacing: 0, align: "center" }, ...(side === "leading" ? [bar, Spacer()] : [Spacer(), bar])) : null);
  const body = ZStack({ width: cw, height: h, label: H.name + ", " + wdName(d) + ", " + word },
    link("leading", prevMiss), link("trailing", nextMiss),
    s === 2 ? (inv ? Circle({ fill: PAPER, width: size, height: size }) : Circle({ stroke: RED, lineWidth: 3, width: size, height: size })) : Circle({ fill: s === 1 ? (inv ? PAPER : ink) : FAINT, width: size, height: size }),
    wait ? Circle({ stroke: RED, lineWidth: 2, dash: [4, 3.5], width: size - 2, height: size - 2 }) : null,
    s && fs ? Icon(s === 1 ? "check" : "x", { font: fs, weight: "bold", color: s === 1 ? (inv ? ink : PAPER) : RED, effect: { value: s } }) : null);
  return plain ? body : Button({ action: "toggle", args: { i, k: keyOf(i, d) } }, body);
};

const widths = (cols, W, nameW) => cols.length === 8 ? [34, 34, ...Array(6).fill((W - nameW - 68) / 6)] : Array(7).fill((W - nameW) / 7);
const gridHead = (ctx, left, W, nameW, h, cols, fullIdx = []) => { const td = todayOf(ctx), cws = widths(cols, W, nameW);
  return HStack({ spacing: 0, height: h, width: W }, ZStack({ width: nameW, height: h, align: "leading" }, left),
    cols.map((d, idx) => { const now = d === td, yest = d < td && d >= monday(td) - 1 && cols.length === 8 && idx === 0, c = now ? "#FFFFFF" : fullIdx.includes(idx) ? PAPER : yest ? SEAL : gray;
      return ZStack({ width: cws[idx], height: h }, now ? Capsule({ fill: accent, width: Math.min(cws[idx] - 4, 28), height: h }) : null,
        t(wdName(d), 13, now || yest ? "bold" : "regular", { color: c })); })); };

// ngày nào làm đủ N việc bắt buộc thì cả cột ngày đó thành một thanh mực đen liền, ô và dấu tích đảo sang màu giấy
const fullDay = (ctx, d, v = 1) => { for (let i = 0; i < N; i++) if (cellState(ctx, i, d) !== v) return false; return true; };   // v = 1: đủ cả N việc; v = 2: bỏ lỡ cả N việc
const bar = (x, hw, rx, ry) => [["M", x - hw, ry], ["Q", x - hw, 0, x, 0], ["Q", x + hw, 0, x + hw, ry], ["L", x + hw, 1 - ry], ["Q", x + hw, 1, x, 1], ["Q", x - hw, 1, x - hw, 1 - ry], ["Z"]];
const grid = (ctx, W, rowH, size0, fs, headH, left, only, nameW = 70) => { const td = todayOf(ctx), cols = colsOf(ctx), cws = widths(cols, W, nameW), size = Math.min(size0, 28), xs = cws.map((w, k) => nameW + cws.slice(0, k).reduce((a, b) => a + b, 0)), rows = only ? only.length : HABITS.length, H = headH + rows * rowH, back = cols.length === 8;
  const kindOf = d => d > td ? 0 : fullDay(ctx, d) ? 1 : fullDay(ctx, d, 2) ? 2 : 0, kinds = cols.map(kindOf), fullIdx = kinds.map((k, idx) => k ? idx : -1).filter(idx => idx >= 0);
  const bars = fullIdx.map(idx => { const hw = (size / 2 + 5) / W; return Path({ d: bar((xs[idx] + cws[idx] / 2) / W, hw, hw, hw * W / H), fill: kinds[idx] === 2 ? SEAL : ink, width: W, height: H, label: (kinds[idx] === 2 ? "Bỏ lỡ cả ngày " : "Đủ thói quen ngày ") + wdName(cols[idx]) }); });
  const sep = back ? [Path({ d: [["M", xs[1] / W, (headH + 2) / H], ["L", xs[1] / W, 1]], stroke: { color: ink, opacity: 0.35 }, lineWidth: 1.5, dash: [3, 4], lineCap: "round", width: W, height: H })] : [];
  const body = VStack({ spacing: 0, width: W },
    gridHead(ctx, left, W, nameW, headH, cols, fullIdx),
    HABITS.map((H, i) => only && !only.includes(i) ? null : HStack({ spacing: 0, height: rowH, width: W },
      HStack({ width: nameW, height: rowH }, t(H.short, 13, "semibold", { color: H.optional ? gray : ink })),
      cols.map((d, idx) => gcell(ctx, i, d, cws[idx], rowH, d > td ? size0 : size, fs, false, kinds[idx], back && idx === 0)))));
  return bars.length || sep.length ? ZStack({ width: W, height: H, align: "topLeading" }, ...bars, body, ...sep) : body; };

const history = (ctx, columns, w, h) => { const td = todayOf(ctx);
  return Dots({ data: daysFrom(td - SPAN + 1, SPAN).map(d => { const c = bits(maskOf(ctx, d)); return c ? 0.35 + 0.65 * c / N : 0; }), columns, gap: 0.3, color: ink, today: SPAN - 1, width: w, height: h }); };

// lời nhắc theo tiến độ hôm nay
const nudge = (n, all) => all ? ["Xong hôm nay.", "Mai leo tiếp."] : n === 0 ? ["Bước đầu tiên.", "Khó nhất là bắt đầu."] : ["Còn " + (N - n) + " bước nữa.", "Đừng nhìn xuống."];
// dốc mực + samurai leo lên theo số việc xong hôm nay, dấu son ở đỉnh là đích
const S = a => a.map(c => [c[0], ...c.slice(1).map(v => v / 100)]);
const SAMURAI = S([["M", 28, 24], ["L", 50, 2], ["L", 72, 24], ["Z"], ["M", 40, 24], ["L", 60, 24], ["L", 60, 36], ["L", 40, 36], ["Z"],
  ["M", 34, 36], ["L", 66, 36], ["L", 80, 76], ["L", 20, 76], ["Z"], ["M", 26, 76], ["L", 46, 76], ["L", 46, 100], ["L", 36, 100], ["Z"],
  ["M", 54, 76], ["L", 74, 76], ["L", 84, 98], ["L", 74, 100], ["Z"], ["M", 58, 50], ["L", 100, 34], ["L", 100, 40], ["L", 58, 58], ["Z"]]);
const climber = (n, w, h, pad = 0) => { const sw = 22, sh = 26, x = 4 + (0.0 + 0.8 * Math.min(n, N) / N) * (w - sw - 8), fc = (x + sw / 2) / w;
  return ZStack({ width: w, height: h + pad, align: "bottomLeading", label: "Tiến độ hôm nay " + n + " trên " + N },
    Path({ d: [["M", 0, 1], ["L", 1, 0], ["L", 1, 1], ["Z"]], fill: ink, width: w, height: h }),
    Path({ d: SAMURAI, fill: ink, width: sw, height: sh, offset: { x, y: -h * fc + 3 }, animation: { curve: "spring", value: n } }),
    Circle({ fill: accent, width: 10, height: 10, offset: { x: w - 14, y: -h - 4 } })); };

const topRow = (ctx, n) => HStack({ spacing: 8, align: "bottom", maxWidth: "infinity" }, hero("Thói quen hôm nay", n + "/" + N), Spacer({ minLength: 4 }), bits(rawMask(ctx, todayOf(ctx)) | X(ctx)) >= N ? quiet("Làm lại", "toggle", { args: { reset: true } }) : t(streakText(fullStreak(ctx)), 15, "semibold"));

const small = (ctx, n, m) => {
  const all = bits(m | X(ctx)) >= N, next = nextIdx(m, X(ctx));
  return VStack({ ...root, align: "leading", spacing: 0, design: "rounded" },
    hero("Thói quen", n + "/" + N, 34, { minScale: 0.8, ...LEFT }),
    second(all ? streakText(fullStreak(ctx)) : "Tiếp: " + HABITS[next].short, 13, { padding: { top: 4 } }),
    Spacer({ minLength: 6 }),
    HStack({ spacing: 8, margin: { horizontal: -4, bottom: -4 } },
      main(all ? "Làm lại" : "Xong", all ? "toggle" : "next", { height: 36, maxWidth: "infinity", padding: { horizontal: 8 } }),
      Button({ action: "undo", hidden: n === 0 }, Icon("arrow-bend-up-left", { label: "Hoàn tác", font: 17, weight: "semibold", color: ink, width: 36, height: 36, border: { color: { color: ink, opacity: 0.4 }, width: 1 }, clip: "circle" }))));
};

// medium: n/4 + cả tuần (ô 32pt dễ chạm). Hình dốc + samurai chỉ vừa ở Large trở lên
const medium = (ctx, n) => VStack({ ...root, fullBleed: true, padding: { horizontal: 14, top: 4, bottom: 4 }, align: "leading", spacing: 0, design: "rounded" },
  grid(ctx, ctx.width - 28, 32, 26, 17, 18, t(n + "/" + N, 15, "bold", { contentTransition: "numericText", accentable: true }), [0, 1, 2, 3]));

const footer = (ctx, n, w) => { const all = n >= N, [a, b] = nudge(n, all);
  return HStack({ spacing: 0, height: 42, width: w, align: "bottom" }, VStack({ align: "leading", spacing: 8, ...LEFT }, t(a, 15, "semibold", LEFT), second(b, 13, LEFT)), climber(n, 110, 42)); };

const large = (ctx, n) => VStack({ ...root, align: "leading", spacing: 8, design: "rounded" },
  topRow(ctx, n), grid(ctx, ctx.width - 40, 34, 26, 17, 24, t("Tuần này", 13, "regular", { color: gray })), footer(ctx, n, ctx.width - 40));

const extraLarge = (ctx, n) => VStack({ ...root, align: "leading", spacing: 12, design: "rounded" },
  topRow(ctx, n), grid(ctx, ctx.width - 40, 48, 32, 17, 24, t("Tuần này", 13, "regular", { color: gray })), footer(ctx, n, ctx.width - 40),
  t("6 tuần qua", 17, "semibold", LEFT), history(ctx, 21, ctx.width - 40, 64));

const extraWide = (ctx, n) => { const w = (ctx.width - 72) / 2;
  return HStack({ ...root, spacing: 32, align: "top", design: "rounded" },
    VStack({ align: "leading", spacing: 12, width: w }, topRow(ctx, n), footer(ctx, n, w), t("6 tuần qua", 17, "semibold", LEFT), history(ctx, 10, 300, 150)),
    VStack({ width: w, maxHeight: "infinity" }, grid(ctx, w, 44, 28, 17, 24, t("Tuần này", 13, "regular", { color: gray })))); };

widget = {
  layout: 2,
  initialState: { log4: SEED, miss4: SEED_MISS }, refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  leftOut: { medium: ["next", "undo"], large: ["next", "undo"], extraLarge: ["next", "undo"] },
  actions: {
    // chạm một ô: Chưa -> Xong -> Bỏ lỡ -> Chưa (việc tùy ý bỏ qua bước Bỏ lỡ)
    toggle(ctx, a) { if (a?.reset) { const td0 = todayOf(ctx); setMask(ctx, td0, 0); setMiss(ctx, td0, 0); return; }
      const i = a?.i ?? 0, k = a?.k ?? todayOf(ctx), b = 1 << i, m = rawMask(ctx, k), x = missOf(ctx, k);
      if (m & b) { setMask(ctx, k, m & ~b); if (!HABITS[i].optional) setMiss(ctx, k, x | b); } else if (x & b) setMiss(ctx, k, x & ~b); else setMask(ctx, k, m | b); },
    next(ctx) { const td = todayOf(ctx), m = rawMask(ctx, td), i = nextIdx(m, X(ctx)); if (i >= 0) setMask(ctx, td, m | (1 << i)); },
    undo(ctx) { const td = todayOf(ctx), m = rawMask(ctx, td), x = X(ctx);
      for (let i = HABITS.length - 1; i >= 0; i--) if ((m >> i) & 1) return setMask(ctx, td, m & ~(1 << i));
      for (let i = HABITS.length - 1; i >= 0; i--) if ((x >> i) & 1) return setMiss(ctx, td, x & ~(1 << i)); },
  },
  render(ctx) {
    const n = doneToday(ctx), m = rawMask(ctx, todayOf(ctx)), f = ctx.family;
    if (f === "small") return small(ctx, n, m);
    if (f === "medium") return medium(ctx, n);
    if (f === "large") return large(ctx, n);
    if (f === "extraLarge") return extraLarge(ctx, n);
    return extraWide(ctx, n);
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => Gauge({ value: doneToday(ctx), min: 0, max: N, valueLabel: String(doneToday(ctx)), label: "Hôm nay", style: "circularCapacity" }),
    rectangular: ctx => VStack({ align: "leading", spacing: 3, maxWidth: "infinity", frameAlign: "leading" },
      HStack({ spacing: 4 }, Icon("list-checks", { font: 14 }), Text("Thói quen", { font: 15, weight: "semibold", lineLimit: 1 })),
      Text(doneToday(ctx) + " / " + N + " hôm nay", { font: 15, lineLimit: 1 }),
      Progress({ value: doneToday(ctx), total: N })),
    inline: ctx => Text("Thói quen " + doneToday(ctx) + "/" + N, { lineLimit: 1 }),
  },
};
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
 
