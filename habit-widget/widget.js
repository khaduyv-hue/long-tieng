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
const PAPER = "#F8F7F4", INK = "#141416";   // luôn giữ giao diện sáng, kể cả khi iPhone bật chế độ tối
const SEAL = "#B3261E", RED = "#B3261E";   // SEAL: ô hôm nay (chữ trắng); RED: bỏ lỡ
const ink = INK, accent = SEAL, gray = "#6B6A66";
const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o });
const pill = (label, color, o) => HStack({ clip: "capsule", ...o }, t(label, 15, "semibold", { color }));
const main = (label, action, o = {}) => Button({ action, args: action === "toggle" ? { reset: true } : undefined }, pill(label, PAPER, { height: 40, padding: { horizontal: 16 }, background: ink, ...o }));
const root = { containerBackground: { linear: [PAPER, PAPER] }, tint: accent, color: INK, lineGap: 3, padding: 4, ...FULL };
const LEFT = { maxWidth: "infinity", frameAlign: "leading" }, FAINT = { color: ink, opacity: 0.12 };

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
const pop = v => ({ transition: "scale", animation: { curve: "bouncy", duration: 0.45, value: v } });
const gcell = (ctx, i, d, cw, h, size, inv) => {
  const H = HABITS[i], td = todayOf(ctx), box = o => ({ width: cw, height: h, ...o });
  if (d > td) return ZStack(box(), Circle({ fill: { color: ink, opacity: 0.2 }, width: 4, height: 4 }));
  const s = cellState(ctx, i, d), word = s === 1 ? (H.okWord ?? "Xong") : s === 2 ? (H.missWord ?? "Bỏ lỡ") : "Chưa", seed = i * 7 + (d % 7) + 1, open = d === td || (d === td - 1 && !H.optional);
  const face = s === 1 ? (inv ? tickP(size * 0.56, PAPER, seed) : ZStack({ width: size, height: size }, Ink([blob(size / 2, size / 2, size / 2 - 0.8, seed)], size, size, ink), tickP(size * 0.54, PAPER, seed)))
    : s === 2 ? crossP(size * 0.6, inv ? PAPER : RED, seed)
    : open ? Circle({ stroke: { color: ink, opacity: H.optional ? 0.35 : d === td ? 0.9 : 0.4 }, lineWidth: 1.4, width: size - 3, height: size - 3 })
    : Circle({ fill: { color: ink, opacity: 0.28 }, width: 6, height: 6 });
  return Button({ action: "toggle", args: { i, k: keyOf(i, d) } }, ZStack(box({ label: H.name + ", " + wdName(d) + ", " + word }), ZStack({ width: size, height: size, id: "c" + s, ...pop(s) }, face)));
};

const widths = (cols, W, nameW) => cols.length === 8 ? [34, 34, ...Array(6).fill((W - nameW - 68) / 6)] : Array(7).fill((W - nameW) / 7);
const stampBox = (w, h) => { const r = rng(5), j = () => (r() - 0.5) * 1.1; return Ink([[[1, 1], [w / 3, 0.6], [w * 0.7, 1], [w - 1, 0.8], [w - 0.8, h / 2], [w - 1, h - 1], [w * 0.6, h - 0.7], [w * 0.3, h - 1], [1, h - 0.8], [0.8, h / 2]].map(([x, y]) => [x + j(), y + j()])], w, h, accent); };
const gridHead = (ctx, left, W, nameW, h, cols) => { const td = todayOf(ctx), cws = widths(cols, W, nameW);
  return HStack({ spacing: 0, height: h, width: W }, HStack({ width: nameW, height: h }, HStack({ ...LEFT, padding: { leading: nameW < 72 ? 4 : 0 } }, left)),
    cols.map((d, idx) => ZStack({ width: cws[idx], height: h }, d === td ? stampBox(26, Math.min(h, 22)) : null,
      t(wdName(d), 13, d === td ? "bold" : d < td ? "semibold" : "regular", { color: d === td ? "#FFFFFF" : d < td ? ink : gray })))); };

// ngày nào làm đủ N việc bắt buộc thì cả cột ngày đó thành một thanh mực đen liền, ô và dấu tích đảo sang màu giấy
const fullDay = (ctx, d, v = 1) => { for (let i = 0; i < N; i++) if (cellState(ctx, i, d) !== v) return false; return true; };   // v = 1: đủ cả N việc; v = 2: bỏ lỡ cả N việc
// lưới: cột hôm nay có nền mờ, cột đủ N việc là một vệt cọ đen, chuỗi 2+ ngày bỏ lỡ có nét đỏ gạch xuyên các dấu X
const grid = (ctx, W, rowH, size0, headH, left, only, nameW = 72) => { const td = todayOf(ctx), cols = colsOf(ctx), cws = widths(cols, W, nameW), size = Math.min(size0, 28), idxs = only ?? HABITS.map((_, i) => i), H = headH + idxs.length * rowH, back = cols.length === 8;
  const cx = k => nameW + cws.slice(0, k).reduce((a, b) => a + b, 0) + cws[k] / 2, cy = r => headH + rowH * (r + 0.5), kinds = cols.map(d => d > td ? 0 : fullDay(ctx, d) ? 1 : fullDay(ctx, d, 2) ? 2 : 0), y0 = cy(0) - size / 2 - 2, y1 = cy(N - 1) + size / 2 + 2;
  const under = [], now = cols.indexOf(td);
  if (!kinds[now]) under.push(RoundedRectangle({ radius: 10, fill: { color: ink, opacity: 0.05 }, width: cws[now] - 2, height: idxs.length * rowH, offset: { x: cx(now) - W / 2, y: headH / 2 } }));
  kinds.forEach((k, c) => k && under.push(Ink([brush([[cx(c) - 0.6, y0], [cx(c) + 0.6, (y0 + y1) / 2], [cx(c), y1]], size + 3, { seed: c + 20, a: 0.88, b: 0.82, rough: 0.05, n: 40, peak: 0.25 })], W, H, k === 2 ? SEAL : ink, { label: (k === 2 ? "Bỏ lỡ cả ngày " : "Đủ thói quen ngày ") + wdName(cols[c]), transition: "opacity" })));
  const runs = [];
  idxs.forEach((i, r) => { for (let c = 0; c < cols.length; c++) { let e = c; while (e < cols.length && cols[e] <= td && cellState(ctx, i, cols[e]) === 2) e++; if (e - c >= 2) { const a = cx(c) - 13, b = Math.min(W, cx(e - 1) + 13); runs.push(brush([[a, cy(r) + 1], [(a + b) / 2, cy(r) - 0.8], [b, cy(r) + 0.6]], 4.2, { seed: i * 9 + c + 1, a: 0.5, b: 0.3, rough: 0.12, n: 16 })); } c = Math.max(c, e - 1); } });
  if (runs.length) under.push(Ink(runs, W, H, RED, { label: "Bỏ lỡ nhiều ngày liền", transition: "opacity" }));
  if (back) under.push(Path({ d: [["M", (nameW + cws[0]) / W, (headH + 2) / H], ["L", (nameW + cws[0]) / W, 1]], stroke: { color: ink, opacity: 0.35 }, lineWidth: 1.5, dash: [3, 4], lineCap: "round", width: W, height: H }));
  return ZStack({ width: W, height: H }, ...under, VStack({ spacing: 0, width: W }, gridHead(ctx, left, W, nameW, headH, cols),
    idxs.map(i => HStack({ spacing: 0, height: rowH, width: W }, t(HABITS[i].short, nameW < 72 ? 13 : 15, "semibold", { color: HABITS[i].optional ? gray : ink, width: nameW, frameAlign: "leading", padding: { leading: nameW < 72 ? 4 : 0 } }),
      cols.map((d, c) => gcell(ctx, i, d, cws[c], rowH, size, kinds[c] && i < N)))))); };

const history = (ctx, columns, w, h) => { const td = todayOf(ctx);
  return Dots({ data: daysFrom(td - SPAN + 1, SPAN).map(d => { const c = bits(maskOf(ctx, d)); return c ? 0.35 + 0.65 * c / N : 0; }), columns, gap: 0.3, color: ink, today: SPAN - 1, width: w, height: h }); };

// lời nhắc theo tiến độ hôm nay
const nudge = n => (n >= N ? "Tới đỉnh rồi" : n === 0 ? "Bước đầu tiên" : "Còn " + (N - n) + " bước nữa");
// số viết bằng cọ
const DG = { 0: [[[10, 2], [4, 6], [2, 16], [4, 26], [10, 29], [16, 25], [18, 15], [15, 5], [9, 2]]], 1: [[[4, 8], [11, 1.5], [11, 15], [10.5, 30]]], 2: [[[2, 8], [5, 2.5], [11, 1.5], [16, 5], [16, 11], [10, 19], [2, 28], [10, 27.4], [19, 28]]], 3: [[[3, 5], [9, 1.5], [15, 4], [14, 9.5], [8, 13.5], [15, 16], [16.5, 22], [12, 27.5], [6, 28.5], [1.5, 25]]], 4: [[[12, 1], [7, 10], [1.5, 20], [10, 19.3], [20, 19]], [[14.5, 10], [14, 20], [13.5, 31]]], "/": [[[14, 0], [8, 16], [2, 32]]] };
const count = (n, k = 1.2) => { let x = 3; const ps = []; for (const [i, ch] of [...(n + "/" + N)].entries()) { DG[ch].forEach((s, j) => ps.push(brush((s.length > 5 ? soft(s) : s).map(([a, b]) => [(a + x) * k, (b + 2) * k]), (ch === "/" ? 3 : 5) * k, { seed: i * 7 + j + 3, a: 0.75, b: 0.45, n: 22, rough: 0.05 }))); x += ch === "/" ? 19 : 23; }
  return ZStack({ width: x * k, height: 36 * k, label: "Hôm nay " + n + " trên " + N }, Ink(ps, x * k, 36 * k, ink, { id: "n" + n, transition: "scale", animation: { curve: "bouncy", duration: 0.45, value: n } })); };
// cảnh nền: sườn núi mực, mặt trời son mọc dần và người đội nón leo lên theo số việc xong (khung tham chiếu 358 x 150)
const MAN = "140 130 290 20 340 61 430 140 385 149 351 153 282 155 211 147 140 130|250 130 330 130 330 190 307 198 296 200 273 198 250 190 250 130|240 180 340 180 346 190 359 220 368 265 370 313 365 400 320 380 290 420 250 390 210 425 190 380 140 410 150 360 129 366 70 370 93 348 123 316 208 208 227 189 240 180|200 370 250 380 210 450 200 505 150 510 170 460 200 370|290 370 350 370 380 420 370 460 410 510 410 475 335 478 340 430 290 370|10 389 111 347 264 288 315 270 369 257 371 263 322 287 167 342 63 376 10 391|352 246 351 265 343 281 331 295 329 295 330 276 335 258 348 244".split("|").map(s => s.split(" ").reduce((a, v, i) => (i % 2 ? a[a.length - 1].push(v / 10) : a.push([v / 10]), a), []));   // người đội nón, khung 44 x 52, chân ở (28, 46)
const ridge = x => { const q = Math.max(0, (x - 116) / 242); return 154 - 143 * q ** 0.92 - 4 * Math.sin(q * 5.2); };
const scene = (n, w) => { const k = w / 358, h = 150 * k, S = p => p.map(([x, y]) => [x * k, y * k]), r = rng(4), top = [], dry = [[], []], spots = [];
  for (let x = 108; x < 358; x += 2.6) top.push([x, ridge(x) + (r() - 0.5) * 1.8 + 1.1 * Math.sin(x / 6.1)]);
  for (let i = 0; i < 34; i++) { const x = 140 + r() * 205, y = ridge(x) + 6 + r() * 80, L = 14 + r() * 34; if (y < 150) dry[i % 2].push(brush([[x - L / 2, y + L * 0.25], [x, y + r() - 0.5], [x + L / 2, y - L * 0.25]], 1 + r() * 2.4, { seed: i + 1, a: 0.2, b: 0.1, rough: 0.5, n: 5, peak: 0.5 })); }
  for (let i = 0; i < 24; i++) { const x = 200 + r() * 150, q = 0.35 + r() * 0.6, y = ridge(x) - 2 - r() * r() * 14; spots.push([[x - q, y], [x, y - q], [x + q, y], [x, y + q]]); }
  const c = Math.min(n, N), mx = [158, 186, 214, 248, 300][c], sun = [108, 94, 80, 66, 52][c], z = 0.95 * k, mw = 44 * z, mh = 52 * z;
  return ZStack({ width: w, height: h, align: "topLeading", label: "Đường leo hôm nay " + n + " trên " + N },
    Ink([blob(28 * k, 28 * k, 26 * k, 12, 48)], 56 * k, 56 * k, accent, { offset: { x: 232 * k, y: (sun - 28) * k }, animation: { curve: "smooth", duration: 0.8, value: n } }),
    Ink([S([[108, 150], ...top, [358, ridge(358)], [358, 150]])], w, h, { linear: ["#2C2C2E", "#0B0B0C"] }),
    Ink(dry[0].map(S), w, h, "#454548", { opacity: 0.7 }), Ink(dry[1].map(S), w, h, "#050506", { opacity: 0.8 }), Ink(spots.map(S), w, h, ink),
    Ink(MAN.map(p => p.map(q => q.map(v => v * z))), mw, mh, ink, { offset: { x: mx * k - 28 * z, y: (ridge(mx) + 1.5) * k - 46 * z }, animation: { curve: "spring", duration: 0.8, value: n } })); };

const streakShort = ctx => { const s = fullStreak(ctx); return s ? "Chuỗi " + s : "Tuần này"; };
const headLeft = ctx => t(streakShort(ctx), 13, "regular", { color: gray });
const small = (ctx, n, m) => {
  const all = bits(m | X(ctx)) >= N, next = nextIdx(m, X(ctx));
  return VStack({ ...root, align: "leading", spacing: 0 },
    HStack({ height: 40, ...LEFT }, count(n, 1.05), Spacer()),
    t(all ? "Đủ rồi" : HABITS[next].short, 20, "bold", { padding: { top: 8 } }),
    Spacer({ minLength: 6 }),
    HStack({ spacing: 8, margin: { horizontal: -4, bottom: -4 } },
      main(all ? "Làm lại" : "Xong", all ? "toggle" : "next", { height: 36, maxWidth: "infinity", padding: { horizontal: 8 } }),
      Button({ action: "undo", hidden: n === 0 }, Icon("arrow-bend-up-left", { label: "Hoàn tác", font: 17, weight: "semibold", color: ink, width: 36, height: 36, border: { color: { color: ink, opacity: 0.4 }, width: 1 }, clip: "circle" }))));
};
// medium: n/4 + cả tuần (ô 32pt dễ chạm). Cảnh leo núi chỉ vừa ở Large trở lên
const medium = (ctx, n) => VStack({ ...root, fullBleed: true, padding: { horizontal: 14, top: 8, bottom: 8 }, spacing: 0 },
  grid(ctx, ctx.width - 28, 32, 26, 18, t(n + "/" + N, 15, "bold", { contentTransition: "numericText", accentable: true }), [0, 1, 2, 3], 68));
const foot = n => VStack({ align: "leading", spacing: 4 }, count(n, 1.2), t(nudge(n), 15, "semibold"));
const over = (ctx, n, pad, ...kids) => ZStack({ ...root, padding: 0, fullBleed: true, align: "bottom" }, scene(n, ctx.width),
  VStack({ align: "leading", spacing: 0, padding: { horizontal: pad, top: 16, bottom: 22 }, ...FULL }, ...kids, Spacer({ minLength: 0 }), HStack({ ...LEFT }, foot(n), Spacer())));
const large = (ctx, n) => over(ctx, n, 18, grid(ctx, ctx.width - 36, Math.min(34, (ctx.height - 158) / 5), 26, 34, headLeft(ctx)));
const extraLarge = (ctx, n) => over(ctx, n, 20, grid(ctx, ctx.width - 40, 50, 28, 36, headLeft(ctx)), t("6 tuần qua", 15, "semibold", { padding: { top: 14, bottom: 8 } }), history(ctx, 21, ctx.width - 40, 30));
const extraWide = (ctx, n) => { const w = (ctx.width - 72) / 2;
  return ZStack({ ...root, padding: 0, fullBleed: true, align: "bottomTrailing" }, scene(n, w + 32),
    HStack({ spacing: 32, align: "top", padding: { horizontal: 20, top: 20, bottom: 26 }, ...FULL }, grid(ctx, w, 44, 28, 36, headLeft(ctx)),
      VStack({ align: "leading", spacing: 0, width: w, maxHeight: "infinity" }, t("6 tuần qua", 15, "semibold", { padding: { bottom: 8 } }), history(ctx, 14, w, 70), Spacer(), foot(n)))); };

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
 
