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
const prune = (log, td, keep) => { for (const k of Object.keys(log)) if (Number(k) < td - 70) { keep?.(log[k], Number(k)); delete log[k]; } };
const setMiss = (ctx, k, m) => { const log = (ctx.state.miss4 ??= { ...SEED_MISS }); log[k] = m; prune(log, todayOf(ctx)); };
const setMask = (ctx, k, m) => { const log = (ctx.state.log4 ??= { ...SEED }); log[k] = m; prune(log, todayOf(ctx), (old, day) => { ctx.state.xpOld = (ctx.state.xpOld ?? 0) + bits(old); const a = (ctx.state.arch ??= {}); for (let i = 0; i < N; i++) if ((old >> i) & 1) addMonth(a, monthOf(HABITS[i].back ? day - 1 : day), i); }); };

// ô (thói quen i, ngày d): các việc "back" lưu đêm d vào ngày d+1
const keyOf = (i, d) => (HABITS[i].back ? d + 1 : d);
const lastOf = ctx => todayOf(ctx);   // hôm nay cũng chạm được (việc "back" được chấm trước, ghi vào ngày mai)
const cellState = (ctx, i, d) => { const k = keyOf(i, d); return (rawMask(ctx, k) >> i) & 1 ? 1 : (missOf(ctx, k) >> i) & 1 ? 2 : 0; };   // 0 chưa, 1 xong, 2 bỏ lỡ

// xong = chấm mực đặc có dấu tick; bỏ lỡ = vòng son có dấu x; chưa = chấm mờ
const wdName = d => DAYS[d - monday(d)];
// các cột của bảng: T2 đến CN; sáng thứ Hai thêm cột CN của tuần trước ở bên trái để còn tích bù cho hôm qua
const colsOf = ctx => { const td = todayOf(ctx), mo = monday(td); return td === mo ? [td - 1, ...daysFrom(mo, 7)] : daysFrom(mo, 7); };
const pop = v => ({ transition: "scale", animation: { curve: "bouncy", duration: 0.45, value: v } });
// Mục tiêu tuần này = việc bị bỏ bê nhất TUẦN TRƯỚC (T2-CN, quên chấm cũng là lỡ). Được lỡ tối đa 2 ngày (0 TD: LIMIT lần).
// Trả về số thứ tự thói quen; -1 = không việc nào vượt mức; -2 = tuần trước chưa có dữ liệu. Cảnh đứng yên cả tuần.
const focusOf = ctx => { const mo = monday(todayOf(ctx)), week = daysFrom(mo - 7, 7); let top = -1, most = 0, late = 0, seen = false;
  for (let i = 0; i < N; i++) { let miss = 0, last = 0; for (const d of week) { const c = cellState(ctx, i, d); if (c) seen = true; if (c !== 1) { miss++; last = d; } }
    if (miss > (i === TI ? LIMIT : 2) && (miss > most || (miss === most && last > late))) { top = i; most = miss; late = last; } }
  return seen ? top : -2; };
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
const grid = (ctx, W, rowH, size0, headH, left, only, nameW = 72) => { const focus = focusOf(ctx), td = todayOf(ctx), cols = colsOf(ctx), cws = widths(cols, W, nameW), size = Math.min(size0, 28), idxs = only ?? HABITS.map((_, i) => i), H = headH + idxs.length * rowH, back = cols.length === 8;
  const cx = k => nameW + cws.slice(0, k).reduce((a, b) => a + b, 0) + cws[k] / 2, cy = r => headH + rowH * (r + 0.5), kinds = cols.map(d => d > td ? 0 : fullDay(ctx, d) ? 1 : fullDay(ctx, d, 2) ? 2 : 0), y0 = cy(0) - size / 2 - 2, y1 = cy(N - 1) + size / 2 + 2;
  const under = [], now = cols.indexOf(td);
  if (!kinds[now]) under.push(RoundedRectangle({ radius: 10, fill: { color: ink, opacity: 0.05 }, width: cws[now] - 2, height: idxs.length * rowH, offset: { x: cx(now) - W / 2, y: headH / 2 } }));
  kinds.forEach((k, c) => k && under.push(Ink([brush([[cx(c) - 0.6, y0], [cx(c) + 0.6, (y0 + y1) / 2], [cx(c), y1]], size + 3, { seed: c + 20, a: 0.88, b: 0.82, rough: 0.05, n: 40, peak: 0.25 })], W, H, k === 2 ? SEAL : ink, { label: (k === 2 ? "Bỏ lỡ cả ngày " : "Đủ thói quen ngày ") + wdName(cols[c]), transition: "opacity" })));
  const runs = [];
  idxs.forEach((i, r) => { for (let c = 0; c < cols.length; c++) { let e = c; while (e < cols.length && cols[e] <= td && cellState(ctx, i, cols[e]) === 2) e++; if (e - c >= 2) { const a = cx(c) - 13, b = Math.min(W, cx(e - 1) + 13); runs.push(brush([[a, cy(r) + 1], [(a + b) / 2, cy(r) - 0.8], [b, cy(r) + 0.6]], 4.2, { seed: i * 9 + c + 1, a: 0.5, b: 0.3, rough: 0.12, n: 16 })); } c = Math.max(c, e - 1); } });
  if (runs.length) under.push(Ink(runs, W, H, RED, { label: "Bỏ lỡ nhiều ngày liền", transition: "opacity" }));
  if (back) under.push(Path({ d: [["M", (nameW + cws[0]) / W, (headH + 2) / H], ["L", (nameW + cws[0]) / W, 1]], stroke: { color: ink, opacity: 0.35 }, lineWidth: 1.5, dash: [3, 4], lineCap: "round", width: W, height: H }));
  return ZStack({ width: W, height: H }, ...under, VStack({ spacing: 0, width: W }, gridHead(ctx, left, W, nameW, headH, cols),
    idxs.map(i => HStack({ spacing: 0, height: rowH, width: W }, t(HABITS[i].short, nameW < 72 ? 13 : 15, "semibold", { color: i === focus ? RED : HABITS[i].optional ? gray : ink, width: nameW, frameAlign: "leading", padding: { leading: nameW < 72 ? 4 : 0 } }),
      cols.map((d, c) => gcell(ctx, i, d, cws[c], rowH, size, kinds[c] && i < N)))))); };

const history = (ctx, columns, w, h) => { const td = todayOf(ctx);
  return Dots({ data: daysFrom(td - SPAN + 1, SPAN).map(d => { const c = bits(maskOf(ctx, d)); return c ? 0.35 + 0.65 * c / N : 0; }), columns, gap: 0.3, color: ink, today: SPAN - 1, width: w, height: h }); };

// số viết bằng cọ
const DG = { 0: [[[10, 2], [4, 6], [2, 16], [4, 26], [10, 29], [16, 25], [18, 15], [15, 5], [9, 2]]], 1: [[[4, 8], [11, 1.5], [11, 15], [10.5, 30]]], 2: [[[2, 8], [5, 2.5], [11, 1.5], [16, 5], [16, 11], [10, 19], [2, 28], [10, 27.4], [19, 28]]], 3: [[[3, 5], [9, 1.5], [15, 4], [14, 9.5], [8, 13.5], [15, 16], [16.5, 22], [12, 27.5], [6, 28.5], [1.5, 25]]], 4: [[[12, 1], [7, 10], [1.5, 20], [10, 19.3], [20, 19]], [[14.5, 10], [14, 20], [13.5, 31]]], "/": [[[14, 0], [8, 16], [2, 32]]] };
const count = (n, k = 1.2) => { let x = 3; const ps = []; for (const [i, ch] of [...(n + "/" + N)].entries()) { DG[ch].forEach((s, j) => ps.push(brush((s.length > 5 ? soft(s) : s).map(([a, b]) => [(a + x) * k, (b + 2) * k]), (ch === "/" ? 3 : 5) * k, { seed: i * 7 + j + 3, a: 0.75, b: 0.45, n: 22, rough: 0.05 }))); x += ch === "/" ? 19 : 23; }
  return ZStack({ width: x * k, height: 36 * k, label: "Hôm nay " + n + " trên " + N }, Ink(ps, x * k, 36 * k, ink, { id: "n" + n, transition: "scale", animation: { curve: "bouncy", duration: 0.45, value: n } })); };
// ---- Cấp độ: 4 dấu tick = 1 cấp (không tính việc tùy ý), tối đa 100. Cứ 10 cấp đổi nhân vật, đoàn người và vùng đất
const NAMES = ["Lữ khách", "Bền chân", "Giữ lửa", "Phong sương", "Học kiếm", "Kiếm khách", "Song kiếm", "Võ sĩ", "Võ tướng", "Thống lĩnh", "Hóa rồng"];
const xpOf = ctx => (ctx.state.xpOld ?? 0) + Object.values(ctx.state.log4 ?? SEED).reduce((s, m) => s + bits(m), 0);
const levelOf = ctx => Math.min(100, 1 + Math.floor(xpOf(ctx) / 4));
const tierOf = ctx => Math.floor(levelOf(ctx) / 10);
// cảnh nền: dốc mực, mặt trời son, vùng đất phía sau, nhân vật chính và đoàn người đi theo
const PA = PAPER;
const P = (ps, f, o = 1) => ({ ps, f, o });
const b=(pts,w,o={})=>brush(pts.length>2?soft(pts):pts,w,{n:18,a:.7,b:.4,...o});
const CL=p=>{for(let k=0;k<2;k++)p=p.flatMap((a,i)=>{const c=p[(i+1)%p.length];return[[a[0]*.8+c[0]*.2,a[1]*.8+c[1]*.2],[a[0]*.2+c[0]*.8,a[1]*.2+c[1]*.8]]});return p};
const rot=(L,d,cx=56,cy=88)=>{const c=Math.cos(d*Math.PI/180),q=Math.sin(d*Math.PI/180);return L.map(([f,ps])=>[f,ps.map(p=>p.map(([x,y])=>[cx+(x-cx)*c-(y-cy)*q,cy+(x-cx)*q+(y-cy)*c]))])};
const FIG=T=>{let L=[];const add=(c,...ps)=>L.push([c,ps]),l=(pts,w,q={})=>b(pts,w,{a:.6,b:.25,rough:.05,...q}),ev=(pts,w)=>b(pts,w,{a:.9,b:.8,rough:.03});
 const armor=T>=7;
 // cờ lưng (cấp 90)
 const back=[],B=(c,...p)=>back.push([c,p]);
 if(T==9){B(INK,b([[36,96],[30,40],[25,-18]],2.6,{a:1,b:.8}),b([[25,-17],[2,-15]],2.2,{a:1,b:.8,n:8}));B(PA,[[26.5,-17],[1,-15.5],[-1.6,0],[1.4,14],[-3,33],[9,28.6],[16,34],[31.5,29]]);B(RED,[[24,-15],[3,-13],[1,0],[4,14],[0,30],[9,26],[16,31],[29,27],[27,8]]);B(PA,b([[7,8],[13,14],[23,-2]],3.8,{a:.9,b:.5,rough:.05}))}
 // chân
 add(INK,b([[47,84],[41,108],[25,133]],12.5+(armor?1.5:0),{a:1,b:.42,rough:.04,n:22}),CL([[20,129],[26,130],[34,140],[33,143.5],[27,143],[20,135]]));
 add(INK,b([[56,80],[77,97],[71,122]],13.5+(armor?1.5:0),{a:1,b:.42,rough:.04,peak:.35,n:22}),CL([[67,119.5],[73,119],[84,122.5],[85.5,126],[67,126.5]]));
 if(armor)add(PA,l([[79,103],[75.5,117]],1.4),l([[75,103],[72,117]],1.2),l([[70.5,101],[80.5,102.5]],1.5),l([[39,115],[30,130]],1.4),l([[35,113],[43,116.5]],1.5));
 else add(PA,l([[70,107],[77,109.5]],1.2),l([[69,112],[75.5,114.5]],1.2),l([[32,117],[38.5,120]],1.2),l([[29,122],[35,125]],1.2));
 const legs=L;L=[];
 // áo
 const H={short:[[64,86],[57,81],[51,90],[45,83],[38,93],[32,84],[24,88],[31,66]],std:[[63,97],[57,94],[50,103],[43,97],[34,108],[30,100],[17,107],[20,96],[10,94],[23,80],[33,62]],big:[[63,97],[56,94],[49,104],[40,99],[29,110],[23,102],[6,110],[10,99],[-10,99],[2,89],[-14,82],[12,75],[28,60]],
  huge:[[60,100],[50,97],[44,112],[34,104],[20,120],[17,108],[-4,118],[2,104],[-24,108],[-10,94],[-34,90],[-14,82],[-30,70],[0,68],[26,56]]};
 const front=[[45,46],[52,42],[66,44],[73,53],[75,66],[73,80],[70,91]];
 if(T==10){add(PA,[[46,45],[60,44],[62,90],...H.huge].map(([x,y])=>[40+(x-40)*1.06-1,84+(y-84)*1.07]));add(RED,[[46,45],[60,44],[62,90],...H.huge]);add(INK,[[46,45],[60,44],[62,94],[52,92],[44,103],[38,95],[24,106],[24,95],[4,100],[12,88],[-8,84],[10,75],[30,58]]);add(PA,l([[44,58],[30,76],[12,92]],1.5),l([[50,60],[42,78],[36,98]],1.5))}
 else{const h=T==0?H.short:T==8||T==9?H.big:H.std;if(T!=7)add(INK,[...front,...h]);
  if(T==0)add(PA,l([[62,52],[60,68],[63,82]],1.6),l([[46,60],[41,72],[38,84]],1.4),ev([[48,66],[55,65]],1),ev([[48,66],[49,73]],1),ev([[55,65],[56,72]],1),ev([[49,73],[56,72]],1));
  else if(T==3){const st=[];for(let i=0;i<15;i++){const t=i/14,x=8+58*t,y=112-14*t+((i*7)%5)*2;st.push(b([[44+20*t,74],[x*.5+(44+20*t)*.5,92-4*t],[x,y]],4.6,{seed:i+1,a:.9,b:.12,n:9}))}for(let i=0;i<12;i++){const t=i/11,x=14+58*t,y=82-3*t+((i*5)%4)*2;st.push(b([[47+17*t,46],[x*.55+(47+17*t)*.45,64],[x,y]],5,{seed:i+30,a:.9,b:.12,n:9}))}add(INK,...st);
   const w=[];for(let i=0;i<7;i++){const t=i/6;w.push(l([[48+16*t,52],[33+32*t,70],[23+43*t,79]],1.2));w.push(l([[42+22*t,86],[30+32*t,98]],1.1))}add(PA,...w)}
  else if(!armor)add(PA,l([[65,50],[62,68],[65,88]],1.7),l([[53,56],[46,74],[43,90]],1.5),l([[44,60],[35,76],[26,90]],1.4));
  else if(T>7)add(PA,l([[42,62],[26,78],[6,88]],1.5),l([[44,68],[34,86],[24,102]],1.5))}
 if(armor){add(PA,[[43,45],[52,41],[68,43],[76.5,53],[78,67],[75,83],[44,85],[41,66]]);add(INK,[[45,46],[52,42.5],[66,44],[74.5,53.5],[76,66],[73.5,81],[46,83],[43.5,66]]);
  add(PA,l([[61,58],[75,59]],1.2,{a:.9,b:.8}),l([[61,64],[75.5,65]],1.2,{a:.9,b:.8}),l([[60,70],[75,71]],1.2,{a:.9,b:.8}));
  for(const p of [[[43,81],[58,81],[57,99],[38,101]],[[59.5,81],[74,80],[81,96],[63,99]]]){add(PA,p.map(([x,y])=>[x+(x>55&&x<61?0:x<55?-1.4:1.4),y+(y>90?1.4:-1)]));add(INK,p);const m=k=>[[p[0][0]+(p[3][0]-p[0][0])*k+1.5,p[0][1]+(p[3][1]-p[0][1])*k],[p[1][0]+(p[2][0]-p[1][0])*k-1.5,p[1][1]+(p[2][1]-p[1][1])*k]];add(PA,ev(m(.36),1.1),ev(m(.68),1.1));add(RED,ev(m(.04),2.2))}}
 // đồ mang lưng
 if(T==0){add(INK,b([[84,64],[50,42],[14,20]],2.8,{a:.9,b:.8,rough:.1}));add(INK,CL([[4,26],[14,19],[24,26],[27,38],[19,47],[7,46],[0,37]]),CL([[13,21],[8,12],[14,15],[21,11],[17,21]]));add(PA,l([[13,24],[9,33],[10,42]],1.4),l([[16,24],[20,33],[18,42]],1.4))}
 if(T==1||T==2){add(PA,CL([[18,52],[30,45],[44,47],[48,60],[45,78],[33,83],[20,79],[15,66]]));add(INK,CL([[20,54],[30,49],[43,50],[46,61],[43,76],[33,80.5],[22,77],[17.5,66]]));add(PA,l([[19,66],[31,69],[45,65]],1.6,{a:.9,b:.8}),l([[31,50],[32,66],[31,79]],1.6,{a:.9,b:.8}));add(PA,blob(30,46,9.6,3));add(INK,blob(30,46,7.8,3));add(PA,l([[30,46],[32.6,45],[31,42.4],[27,43.6],[26,47.5],[29.5,50.6],[34,49]],1.2),l([[45,49],[56,53],[65,64]],2,{a:.8,b:.8}))}
 if(T==4){add(PA,b([[66,86],[42,58],[9,15]],8,{a:1,b:1}));add(INK,b([[66,86],[42,58],[29,42]],5,{a:1,b:1}),b([[31,44],[9,15]],4.4,{a:1,b:1,n:7}),b([[16,33],[26,25.5]],3,{a:1,b:1,n:5}));add(PA,l([[47,68],[52,64]],1.4),l([[42,62],[47,58]],1.4),l([[37,56],[42,52]],1.4))}
 // kiếm hông
 const kat=(k,hd,gd)=>{add(PA,b(k,8,{a:1,b:.8,rough:.02}));add(INK,b(k,5,{a:1,b:.75,rough:.02}),b(hd,4.4,{a:1,b:.95,n:8,rough:.03}),b(gd,3.2,{a:1,b:1,n:5}))};
 if(T==6)kat([[70,78],[42,82],[10,81],[-20,76]],[[72,78],[90,76]],[[70.5,72],[71.5,84]]);
 if(T>=5&&T<=8){kat([[72,69],[46,80],[16,95],[-14,104]],[[73,68.5],[93,58]],[[69.5,63],[75.5,75]]);add(RED,b([[52,77.5],[54.5,82]],4,{a:1,b:1,n:4}))}
 // tay
 const staff=[];const S=(c,...p)=>staff.push([c,p]);
 if(T>=1&&T<=3)S(INK,b([[93,T==1?14:0],[89,60],[85,122]],2.9,{a:.8,b:.7,rough:.12,n:22}));
 if(T==2||T==3){S(INK,b([[92.5,3],[100,-2],[107,4]],2.4,{a:1,b:.7}),b([[107,4],[107,11]],1.2,{a:1,b:1,n:4}),[[101,10],[113,10],[112,14],[102,14]],[[102,30],[112,30],[111,34],[103,34]]);S(RED,CL([[102,14],[112,14],[116,22],[112,30],[102,30],[98,22]]));S(PA,l([[101,19],[113,19]],1,{a:.9,b:.8}),l([[101,25],[113,25]],1,{a:.9,b:.8}))}
 if(T==9){S(INK,b([[99,-6],[91,60],[85,124]],3.1,{a:1,b:.9,rough:.04,n:18}),CL([[97,-4],[96,-16],[101,-32],[105,-36],[106,-24],[102,-4]]));S(RED,b([[95,-1],[89,8],[91,16]],3,{a:1,b:.2}),b([[96,0],[95,9],[97,17]],2.6,{a:1,b:.2}))}
 if(T==10){S(PA,b([[88,62],[108,38],[122,2]],6.4,{a:1,b:.4,rough:.02}));S(INK,b([[91,58],[109,35],[121,2]],4.2,{a:1,b:.25,rough:.02,n:20}),b([[92,58],[83,69]],4.4,{a:1,b:1,n:6}),b([[87,54],[96,62]],3.2,{a:1,b:1,n:5}));S(PA,l([[95,55],[108,37],[117,14]],1))}
 if(T>=5&&T<=8){add(PA,b([[64,54],[67,68],[74,69]],10.5,{a:1,b:.75}));add(INK,b([[64,53],[67,68],[75,68]],8.6,{a:1,b:.6}))}
 else if(T==0){add(PA,b([[65,55],[74,70],[82,64]],10.6,{a:1,b:.5}));add(INK,b([[64,54],[74,70],[84,62]],8.4,{a:1,b:.5,n:18}))}
 else if(T==4){add(PA,b([[64,55],[68,72],[84,75]],10.6,{a:1,b:.6}));add(INK,b([[64,54],[68,72],[86,74]],8.8,{a:1,b:.55,n:18}))}
 else{add(PA,b([[65,55],[74,67],[86,61]],10.6,{a:1,b:.5}));add(INK,b([[64,54],[74,67],[89.5,59]],8.8+(armor?1:0),{a:1,b:.42,n:18}))}
 if(armor||T==6){const p=T==6?[[53,44],[68,46],[70,58],[52,58]]:[[51,43],[70,45],[74,64],[50,65]];add(PA,p.map(([x,y])=>[x+(x>60?1.6:-1.6),y+(y>50?1.6:-1.4)]));add(INK,p);const k=T==6?[.35,.68]:[.25,.5,.75];add(PA,...k.map(q=>ev([[p[0][0]+(p[3][0]-p[0][0])*q+1.2,p[0][1]+(p[3][1]-p[0][1])*q],[p[1][0]+(p[2][0]-p[1][0])*q-1.2,p[1][1]+(p[2][1]-p[1][1])*q]],1.3)));if(armor)add(RED,ev([[51.5,63],[72.6,62]],2.4))}
 // đầu
 add(INK,CL([[54,27],[73,29],[73,33],[75.6,37],[73,38.5],[72,41],[56,41]]));
 if(T==0||T==4){add(INK,CL([[52,38],[50,27],[54,18],[63,15],[71,18],[73.5,27],[73,32],[58,40]]),CL(T==0?[[57,19],[52,20],[47,16],[47,10],[53,8],[59,12]]:[[57,19],[51,19],[48,14],[52,10],[59,13]]));
  if(T==0)add(PA,l([[50,18.5],[57,17]],1.3,{a:.9,b:.8}));
  else{add(INK,b([[52,14],[38,8],[24,16],[10,12]],7,{a:.9,b:.15,rough:.1,n:18}),b([[52,16],[38,14],[26,23]],5,{a:.9,b:.1,rough:.1}));add(RED,b([[52.5,10.5],[55,18]],2.6,{a:1,b:1,n:4}))}
  add(PA,l([[62,31.4],[72.5,31]],1.3))}
 // khăn
 if(T>=2&&T!=10){add(PA,b([[51,46],[34,37],[18,42],[2,33]],9.4,{a:.8,b:.5,rough:.04,n:20}));add(RED,b([[52,45],[34,37],[18,42],[2,33]],6.6,{a:.9,b:.35,rough:.08,n:20}),b([[52,46],[38,43],[26,49],[14,46]],4.6,{a:.9,b:.3,rough:.08,n:18}));}
 if(T>=2){add(RED,CL([[49,40],[60,44],[73,42],[74,48],[63,52],[49,49]]));add(PA,l([[52,44],[62,48],[72,45.5]],1.1))}
 if([1,2,3,5,6].includes(T)){add(PA,[[33,33],[38,30],[54,34],[52,36]]);add(INK,[[33.5,28],[46,18],[57,6],[61,3],[65,5],[77,17],[91,30.5],[87,32.4],[75,33],[60,32.4],[45,31]]);add(PA,l([[59.5,8],[51,18],[42,26.5]],1),l([[62,8],[62.5,18],[62,29]],1),l([[64.5,9],[73,19],[81,29]],1),l([[57,35.4],[66,36],[72,35.6]],1.1))}
 if(armor){ // mũ trụ
  if(T==10)add(INK,...[[[52,22],[34,16],[14,26],[-4,18]],[[50,28],[34,26],[18,36],[4,32]],[[50,34],[38,34],[26,44],[14,43]]].map((p,i)=>b(p,7,{seed:i+2,a:.9,b:.1,rough:.1,n:18})));
  add(PA,[[51,18],[37,31],[33,43.5],[51,45],[60,40],[60,24]]);add(INK,[[52,20],[40,31],[34.5,42],[51,44],[58,39],[60,26]]);add(PA,ev([[45,29],[58,33]],1.1),ev([[41,34.5],[56,38]],1.1));
  add(INK,CL([[50,28],[51,16],[58,8],[66,8],[74,14],[77,26],[64,28]]),[[72,22],[87,28.5],[84,30.5],[72,29.5]]);add(PA,l([[63,10],[58,17],[57,25]],1.1),l([[66,10],[67,18],[66,26]],1.1),ev([[52,28.6],[74,29.2]],1.1));
  add(T==10?RED:PA,l([[67,33.6],[74,32.6]],T==10?2.6:1.3,{a:.9}));
  if(T==7)add(RED,b([[72,19],[76,10],[75,1]],4,{a:1,b:.15,n:10}));
  if(T==8)add(INK,b([[74,19],[86,10],[89,-8]],4.4,{a:1,b:.1,n:16}),b([[72,16],[67,2],[74,-14]],4.4,{a:1,b:.1,n:16})),add(RED,blob(74.5,17.5,3.6,2,14));
  if(T==9)add(INK,b([[73,17],[82,2],[80,-20]],4.8,{a:1,b:.1,n:16}),b([[81,1],[91,-6],[93,-15]],3,{a:1,b:.1,n:10}),b([[68,13],[58,0],[62,-20]],4.8,{a:1,b:.1,n:16}),b([[59,-1],[50,-7],[49,-15]],3,{a:1,b:.1,n:10})),add(RED,blob(73.5,17,3.8,2,14));
  if(T==10)add(PA,b([[70,14],[56,-4],[32,-10],[12,-28]],8,{a:1,b:.3}),b([[74,17],[72,-2],[52,-20],[42,-36]],8,{a:1,b:.3})),add(RED,b([[70,14],[56,-4],[32,-10],[12,-28]],5.6,{a:1,b:.1,n:22}),b([[44,-8],[36,-18],[34,-26]],3.4,{a:1,b:.1,n:9}),b([[74,17],[72,-2],[52,-20],[42,-36]],5.6,{a:1,b:.1,n:22}),b([[64,-11],[66,-22],[62,-30]],3.4,{a:1,b:.1,n:9})),add(INK,b([[75,37],[88,40],[92,52],[102,50]],1.6,{a:1,b:.2}),b([[74,39],[84,45],[83,56]],1.5,{a:1,b:.2}));
 }
 const d=T==0?6:T>=7?-4:0;return [...back,...legs,...staff,...rot(L,d)];};

const FO=k=>{const I=[],W=[],R=[],e=(p,w,o={})=>b(p,w,{n:8,a:1,b:.8,rough:.04,...o}),ar=k>=3;
 I.push(b([[47,82],[41,108],[25,133]],14,{a:1,b:.5,n:9}),[[19,129],[27,130],[35,141],[33,144],[25,142]],b([[56,80],[77,97],[71,122]],15,{a:1,b:.5,n:10}),[[67,119],[74,119],[86,124],[85,127],[66,127]]);
 I.push(k==0?[[45,46],[53,41],[67,44],[74,56],[73,84],[56,82],[44,86],[32,84],[34,62]]:ar?[[44,45],[53,41],[68,43],[76,54],[75,80],[82,97],[62,100],[57,92],[55,101],[37,102],[43,80],[41,64]]:[[45,46],[53,41],[67,44],[75,58],[72,92],[56,94],[48,103],[42,97],[30,106],[29,99],[14,102],[24,80],[34,60]]);
 if(k==0)I.push(e([[86,62],[50,42],[12,22]],3.6),CL([[2,28],[13,20],[24,28],[25,40],[14,48],[3,42]]));
 if(k==1)I.push(e([[93,16],[89,60],[85,124]],3.6),CL([[18,50],[31,43],[44,48],[45,74],[32,82],[18,76]])),W.push(e([[46,50],[48,64],[44,80]],2.2),e([[19,64],[31,67],[44,63]],1.8));
 if(k==2)I.push(e([[92,58],[48,79],[8,96]],5.4,{n:10})),W.push(e([[70,64],[46,75],[24,84.5]],2));
 if(ar)I.push(e([[100,-14],[92,60],[86,126]],3.6),[[97,-12],[98,-26],[103,-38],[106,-24],[103,-11]]);
 I.push(e([[65,54],[74,68],[90,60]],9.5,{b:.5}));
 if(ar)W.push(e([[47,82],[74,81]],2.6,{n:5}),e([[42,90],[56,90]],1.8,{n:5}),e([[62,90],[78,89]],1.8,{n:5}),e([[52,51],[70,52]],1.8,{n:5}),e([[52,58],[71,59]],1.8,{n:5}));
 else W.push(e([[54,56],[46,74],[44,88]],1.9,{b:.4}));
 I.push(CL([[53,26],[72,26],[76,36],[71,42],[56,42]]));
 if(k==0)I.push(CL([[52,36],[50,24],[58,15],[70,17],[74,28],[60,38]]),CL([[46,21],[46,8],[59,8],[60,22]]));
 if(k==1||k==2)I.push([[32,29],[46,18],[61,3],[77,17],[92,31],[75,34],[46,33]]);
 if(k==3)I.push([[36,29],[48,17],[62,11],[77,17],[90,29],[75,32],[48,32]]);
 if(k>=4)I.push([[50,28],[51,16],[59,8],[68,9],[76,20],[88,29],[72,30],[60,30],[53,45],[34,42],[41,30]],b([[73,17],[84,8],[86,-9]],5,{a:1,b:.15,n:7}),b([[70,14],[65,2],[71,-14]],5,{a:1,b:.15,n:7})),W.push(e([[45,32],[58,36]],1.7,{n:5}));
 if(k>=1)R.push(CL([[50,40],[61,44],[73,41],[73,48],[61,52],[50,49]]));
 if(k==2||k==4||k==5)R.push(b([[52,45],[34,38],[18,43],[3,35]],7,{a:.9,b:.3,n:9}));
 if(k==5){I.push(e([[37,90],[32,40],[29,-34]],3.2));R.push([[28,-33],[2,-31],[4,-14],[0,4],[10,0],[18,6],[30,2]])}
 return[I,W,R]};
const RK=[0,0,0,1,1,2,2,3,3,4,4];
const CREW=(T,mx)=>{const o=[];for(let i=0;i<T;i++){const back=T>5&&i%2==1,j=T>5?i>>1:i;const x=T>5?mx-(T<8?48:44)-j*(T<8?31:26)-(back?(T<8?16:14):0):mx-(T>=5?46:42)-i*28;let k=RK[T];if(T%2==1&&T>2&&i>=Math.ceil(T/2))k--;if(T==9&&i==4)k=5;if(T==10&&(i==2||i==5||i==8))k=5;o.push({x,k,back,z:back?.33:.37})}return o};
const rid=x=>{const q=Math.max(0,(x-104)/254);return 152-60*q**.92-2.5*Math.sin(q*5.2)};
const SZ=[.54,.56,.57,.58,.58,.6,.6,.62,.62,.6,.62];
const dragon=()=>{const c=soft([[290,24],[280,9],[254,10],[226,26],[220,52],[206,72],[184,70],[172,50],[176,28],[158,18]]),n=64,p=resample(c,n),w=t=>t<.12?2+t*60:t<.7?9.5+4*Math.sin(t*4):12-(t-.7)*9,A=[],B=[],sp=[],belly=[];
 p.forEach(([x,y],i)=>{const t=i/(n-1),[a,c1]=p[Math.max(0,i-1)],[d,e]=p[Math.min(n-1,i+1)],L=Math.hypot(d-a,e-c1),nx=-(e-c1)/L,ny=(d-a)/L,h=w(t)/2;A.push([x+nx*h,y+ny*h]);B.push([x-nx*h,y-ny*h]);
  if(i>3&&i<n-3&&i%2==0){const tx=(d-a)/L,ty=(e-c1)/L;sp.push([[x+nx*(h-1)+tx*2,y+ny*(h-1)+ty*2],[x+nx*(h+4)-tx*3,y+ny*(h+4)-ty*3],[x+nx*(h-1)-tx*2,y+ny*(h-1)-ty*2]])}
  if(i>5&&i<n-2)belly.push(brush([[x-nx*h*.95,y-ny*h*.95],[x+nx*h*.05,y+ny*h*.05]],.9,{n:4,a:.9,b:.3,seed:i}))});
 const leg=(x,y,f)=>[b([[x,y],[x+7*f,y+7],[x+3*f,y+14]],4,{a:1,b:.6,n:10}),...[-5,0,5].map(d=>b([[x+3*f,y+13],[x+3*f+d*.6,y+17],[x+3*f+d,y+20]],1.7,{a:1,b:.1,n:6}))];
 const H=[[164,12],[154,7],[146,9],[141,14],[131,16],[125,20],[126,25],[133,25],[139,24],[132,29],[136,32],[146,31],[154,31],[162,28],[167,21]];
 const hd=[soft(H),b([[153,9],[163,1],[176,-1]],2.6,{a:1,b:.2}),b([[158,11],[169,6],[180,8]],2.3,{a:1,b:.2}),...[[160,28,170,38],[156,30,162,41],[164,24,176,32],[152,31,153,42]].map(([a,q,d,e],i)=>b([[a,q],[(a+d)/2+2,(q+e)/2-1],[d,e]],2.8,{a:1,b:.1,seed:i,n:8})),b([[128,18],[116,14],[112,24],[104,22]],1.3,{a:1,b:.2}),b([[129,24],[118,30],[118,40]],1.3,{a:1,b:.2})];
 return [P([[...A,...B.reverse()],...sp,...leg(216,58,-1),...leg(238,20,1)],INK), P(belly,PA,.75), P(hd,INK), P([[[143,16],[149,14],[147,18]],b([[127,25.5],[139,24],[150,25]],1,{a:.4,b:.6,n:6})],PA), P([[[145,15.2],[147.6,15],[146.4,17]]],RED)]};

const F1="#E4E3DE",F2="#D3D2CC",F3="#C2C1BB";
const hill=(pts,base=152)=>{const p=soft([[pts[0][0]-14,base],[pts[0][0]+4,(pts[0][1]+base)/2+4],...pts.slice(1)]);return[...p,[p[p.length-1][0],base],[p[0][0],base]]};
const jag=(pts,sd,base=152)=>{const q=rng(sd),p=resample([[pts[0][0]-8,base],...pts],50).map(([x,y])=>[x+(q()-.5)*3,y+(q()-.5)*4]);return[...p,[p[p.length-1][0],base],[p[0][0],base]]};
const cloud=(x,y,w,sd)=>{const q=rng(sd),o=[];for(let i=0;i<5;i++){const t=(i+.5)/5,R=w*(.1+.09*Math.sin(t*3.14)+.03*q());o.push(blob(x+w*t,y-R*.55,R,sd+i,18))}o.push(b([[x-w*.12,y],[x+w*.5,y+1],[x+w*1.15,y]],w*.13,{a:.3,b:.2,seed:sd,rough:.1}));return o};
const BG=T=>{const q=rng(T+3),o=[];
 if(T==0){o.push(P([hill([[112,128],[150,96],[190,104],[235,78],[290,92],[358,60]])],F1));
  for(const[x,z]of[[152,1.15],[206,.95]]){const y=rid(x)+3,m=p=>p.map(([a,c])=>[x+a*z,y+c*z]);o.push(P([m([[-17,2],[-17,-20],[17,-20],[17,2]])],F2),P([m([[-27,-15],[-20,-24],[-9,-41],[9,-41],[20,-24],[27,-15],[12,-18],[-12,-18]])],F3),P([m([[-5,1],[-5,-13],[5,-13],[5,1]])],PA))}
  o.push(P([b([[158,82],[152,66],[163,52],[156,36],[166,24]],4,{a:.4,b:.2,n:20})],F2))}
 if(T==1){const A=[],B=[],L=[];for(let i=0;i<15;i++){const x=126+i*16+q()*8,w=3+q()*4,y0=10+q()*16,lean=(q()-.5)*8,ar=i%2?A:B;let y=rid(x)+4;const H=y-y0;for(let k=0;k<6;k++){const a=y-H/6*k,c=y-H/6*(k+1)+1.6,u=t=>x+lean*(y-t)/H;ar.push([[u(a)-w/2,a],[u(a)+w/2,a],[u(c)+w/2,c],[u(c)-w/2,c]])}
   for(let k=0;k<4;k++){const yy=y0+4+q()*46,d=q()<.5?-1:1;L.push(b([[x+lean,yy],[x+lean+d*9,yy+3],[x+lean+d*17,yy+10]],3.6,{n:7,a:.4,b:.1,seed:i*5+k}))}}o.push(P(A,F1),P(B,F2),P(L,F3))}
 if(T==2){o.push(P([hill([[118,92],[160,74],[205,86],[250,64],[310,80],[358,66]],96)],F1));const w=[];for(let i=0;i<15;i++){const x=122+q()*215,y=99+q()*32,L=10+q()*20;w.push(b([[x-L,y],[x,y-1.5],[x+L,y]],2,{n:8,a:.2,b:.2,seed:i}))}o.push(P(w,F2));
  const m=p=>p.map(([a,c])=>[172+a*1.15,104+c*1.15]);o.push(P([m([[-30,-6],[-20,-2],[20,-2],[33,-9],[24,7],[-20,7]]),m([[-1,-2],[1.4,-2],[1.4,-62],[-1,-62]])],F3),P([m([[3,-60],[25,-50],[28,-28],[24,-9],[3,-10]]),m([[-3,-54],[-20,-42],[-23,-14],[-3,-12]])],F2),P([28,40,52].map(y=>b([m([[3,-y+6]])[0],m([[27,-y+10]])[0]],1.4,{n:5,a:1,b:1})),PA))}
 if(T==3){o.push(P([jag([[116,112],[150,58],[172,78],[205,26],[238,66],[285,36],[320,58],[358,18]],3)],F1),P([jag([[116,136],[146,98],[176,112],[212,76],[250,104],[300,78],[358,60]],5)],F2));const w=[];for(let i=0;i<34;i++){const x=130+q()*235,y=12+q()*96,L=9+q()*13;w.push(b([[x,y],[x-L*.45,y+L]],1.3,{n:5,a:.4,b:.2,seed:i}))}o.push(P(w,"#A5A49F"))}
 if(T==4){o.push(P([hill([[112,120],[160,84],[215,92],[270,60],[358,48]])],F1));const l=142,r2=202,t=38,C="#DDA9A3";o.push(P([b([[l+3,t+5],[l,rid(l)+4]],8,{a:.85,b:1}),b([[r2-3,t+5],[r2,rid(r2)+4]],8,{a:.85,b:1}),b([[l-9,t+22],[r2+9,t+22]],6,{a:.9,b:.9}),b([[172,t+4],[172,t+22]],5,{a:1,b:1,n:5})],C),P([b([[l-22,t-9],[l-7,t-1],[172,t+1],[r2+7,t-1],[r2+22,t-9]],10,{a:.8,b:.8,n:26,peak:.5})],F3))}
 if(T==5){o.push(P([hill([[112,118],[170,88],[230,98],[300,62],[358,70]])],F1));const A=[],B=[];for(let i=0;i<40;i++){const x=122+q()*240,y=rid(x)+4,h=30+q()*44,d=-9-q()*14;(i%2?A:B).push(b([[x,y],[x+d*.25,y-h*.6],[x+d,y-h]],1.7,{n:8,a:.9,b:.3,seed:i}),b([[x+d*.7,y-h*.88],[x+d,y-h],[x+d-9,y-h+3]],4.4,{n:8,a:.5,b:.15,seed:i+50}))}o.push(P(A,F2),P(B,F3))}
 if(T==6){o.push(P([jag([[116,60],[128,22],[166,14],[186,24],[222,12],[250,40],[300,30],[358,14]],8)],F2));const w=[];for(let i=0;i<7;i++)w.push(b([[168+i*5.6,20+q()*5],[167+i*5.8,70],[163+i*7,126]],3+q()*2.4,{seed:i+1,a:.7,b:1,n:14,rough:.1}));o.push(P(w,PA));const c=[];for(let i=0;i<9;i++){const x=[134,146,157,216,228,240,310,326,344][i],y=30+q()*20;c.push(b([[x,y],[x+(q()-.5)*8,y+30],[x+(q()-.5)*8,y+58]],2.2,{seed:i,n:8,a:.5,b:.2,rough:.3}))}o.push(P(c,F3),P(cloud(148,128,82,5),"#ECEBE7"))}
 if(T==7){o.push(P([hill([[112,122],[160,100],[230,98],[300,70],[358,58]])],F1));const m=p=>p.map(([a,c])=>[176+a*1.12,130+c*1.05]);o.push(P([m([[-44,4],[-32,-30],[32,-30],[44,4]])],F2));const W=[],Rf=[];for(const[y,w,h]of[[-30,29,18],[-54,21,16],[-76,14,14]]){W.push(m([[-w,y],[-w,y-h],[w,y-h],[w,y]]));Rf.push(m([[-w-13,y-h+3],[-w-5,y-h-3],[-w+4,y-h-10],[w-4,y-h-10],[w+5,y-h-3],[w+13,y-h+3],[w,y-h+1],[-w,y-h+1]]))}Rf.push(m([[-9,-99],[0,-109],[9,-99]]));o.push(P(W,F1),P(Rf,F3));const g=[];for(const[y,w]of[[-39,22],[-62,15],[-83,8]])for(let k=-1;k<2;k++)g.push(m([[k*w*.6-2,y],[k*w*.6+2,y],[k*w*.6+2,y-6],[k*w*.6-2,y-6]]));for(const y of[-20,-10])g.push(m([[-34-y*-.2,y],[34,y],[34,y+1.3],[-34,y+1.3]]));o.push(P(g,F3))}
 if(T==8){const L=[],R=[];for(let i=0;i<=16;i++){const u=i/16,e=(q()-.5)*1.6;L.push([170-60*u**1.35-3*u+e,14+122*u]);R.push([188+130*u**1.35+3*u+e,14+122*u])}const sn=[...L.slice(0,8).reverse(),[179,12],...R.slice(0,8),[222,58],[214,74],[203,60],[196,82],[186,62],[178,80],[168,60],[158,72],[150,62]];
  o.push(P([[...[...L].reverse(),[179,12],...R]],F2),P([sn],"#FDFDFC"),P([b([[179,12],...L.slice(0,14)],1.5,{seed:2,a:.9,b:.3,n:30}),b([[179,12],...R.slice(0,14)],1.5,{seed:3,a:.9,b:.3,n:30})],F3));const f=[];for(let i=0;i<40;i++){f.push(blob(122+q()*232,12+q()*105,.9+q()*1.1,i,8))}o.push(P(f,F3))}
 if(T==9){o.push(P([b([[150,100],[138,76],[160,56],[146,34],[168,14]],17,{a:.4,b:.5,n:22,rough:.12}),b([[232,86],[222,60],[242,42],[230,16]],15,{a:.4,b:.5,n:20,rough:.12}),b([[330,70],[322,48],[340,30],[334,12]],13,{a:.4,b:.5,n:20,rough:.12})],F1));const A=[],B=[];for(let i=0;i<14;i++){const x=124+i*17+q()*7,y=rid(x)+4,h=46+q()*30;A.push(b([[x,y],[x+1,y-h]],1.7,{n:5,a:1,b:.9}));B.push([[x+1,y-h],[x-10,y-h+1],[x-9,y-h+13],[x-11,y-h+25],[x-5,y-h+22],[x+.6,y-h+25]])}o.push(P(B,F2),P(A,F3));o.push(P([[[126,142],[146,110],[166,138]],[[196,130],[214,104],[234,124]]],F3))}
 if(T==10){o.push(...dragon().map(l=>P(l.ps.map(p=>p.map(([x,y])=>[14+x*.86,13+y*.86])),l.f===PA?PA:F3)));o.push(P(cloud(120,100,74,3),F1),P([...cloud(292,60,76,9),...cloud(196,112,70,14)],F1),P([...cloud(118,128,56,21),...cloud(170,126,80,27)],F2))}
 return o};
const GR=T=>{const q=rng(T+40),o=[],tuft=(n,h)=>{const g=[];for(let i=0;i<n;i++){const x=128+q()*228,y=rid(x)+3;for(const d of[-3,0,3])g.push(b([[x,y],[x+d-2,y-h*(.6+q()*.6)]],1.3,{n:4,a:1,b:.2}))}return P(g,INK)};
 if(T==0)o.push(tuft(10,6));if(T==1)o.push(tuft(8,9));if(T==5)o.push(tuft(26,13));if(T==7||T==4){const g=[];for(let i=0;i<20;i++){const x=150+q()*200,y=rid(x)+7+q()*q()*48,w=3+q()*5;if(y<146)g.push([[x-w,y+.6],[x-w*.5,y-1.8],[x+w*.6,y-2.6],[x+w,y-1.2],[x+w*.4,y+.8]])}o.push(P(g,"#5A5A5E"))}
 if(T==3||T==6){const g=[];for(let i=0;i<9;i++){const x=126+q()*226,y=rid(x)+3,w=5+q()*9;g.push([[x-w,y+1],[x-w*.6,y-w*.6],[x,y-w*.8],[x+w*.7,y-w*.45],[x+w,y]])}o.push(P(g,INK))}
 if(T==8){const u=[],d=[];for(let x=98;x<=360;x+=4){u.push([x,rid(x)-1.5]);d.push([x,rid(x)+5+5*Math.abs(Math.sin(x/9))+q()*4])}o.push(P([[...u,...d.reverse()]],"#F1F0EC"),P([b(u.filter((p,i)=>i%6==0&&p[0]>118),1.3,{n:40,a:.8,b:.8})],"#8B8A87"))}
 if(T==9){const g=[],f=[];for(const x of[140,190,226,330,344]){const y=rid(x)+3,d=-6-q()*4;g.push(b([[x,y],[x+d,y-19]],1.5,{n:4,a:1,b:1}));for(const k of[0,3.4])f.push(b([[x+d*.8-3,y-19-k+3],[x+d*.9,y-16-k+1],[x+d*.8+3.4,y-18-k+2]],1.4,{n:5,a:.8,b:.8}))}o.push(P(g,INK),P(f,RED))}
 if(T==10)o.push(P([...cloud(262,146,60,31),...cloud(150,152,60,33),...cloud(318,128,44,37)],"#EDECE8"));
 return o};
// ---- vẽ các lớp mực: toạ độ khung cảnh 358 x 166 (y lệch 16 cho sừng, cán giáo nhô cao)
const oriented = p => { let a = 0; for (let i = 0; i < p.length; i++) { const u = p[i], v = p[(i + 1) % p.length]; a += u[0] * v[1] - v[0] * u[1]; } return a < 0 ? [...p].reverse() : p; };
const merge = layers => layers.reduce((o, l) => { const q = o[o.length - 1]; if (!l.ps.length) return o; if (q && q.f === l.f && q.o === l.o) q.ps.push(...l.ps); else o.push({ ps: [...l.ps], f: l.f, o: l.o }); return o; }, []);
const paint = (layers, w, h, k, x0, y0) => merge(layers).map(l => Ink(l.ps.map(p => oriented(p).map(([x, y]) => [(x - x0) * k, (y - y0) * k])), w, h, l.f, l.o < 1 ? { opacity: l.o } : {}));
// nhóm di chuyển được: vẽ trong khung riêng vừa khít rồi đặt vào chỗ, để trượt mượt theo dốc khi chạm
const figure = (layers, X, Y, k, n, o = {}) => { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const l of layers) for (const p of l.ps) for (const [x, y] of p) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  const w = (x1 - x0) * k, h = (y1 - y0) * k;
  return ZStack({ width: w, height: h, align: "topLeading", offset: { x: (X + x0) * k, y: (Y + y0 + 16) * k }, animation: { curve: "spring", duration: 0.8, value: n }, ...o }, ...paint(layers, w, h, k, x0, y0)); };
const sized = (ps, z) => ps.map(p => p.map(([a, c]) => [a * z, c * z]));
// chướng ngại theo mục tiêu tuần: đêm (Ngủ sớm), đá (Làm 5h), sách bám mạng nhện (Học), quỷ (0 TD); không bỏ bê gì thì trời quang, hạc bay
const oval=(x,y,a,c,n=24)=>Array.from({length:n},(_,i)=>[x+a*Math.cos(i*2*Math.PI/n),y+c*Math.sin(i*2*Math.PI/n)]);
const box=(x,y,w,h)=>[[x,y],[x+w,y],[x+w,y+h],[x,y+h]];
const crane=(x,y,s)=>{const m=p=>p.map(([a,c])=>[x+a*s,y+c*s]),o=[m([[-13,1],[-3,-3],[8,-2],[13,0],[4,3],[-5,3]]),m([[-3,-2],[-8,-13],[-19,-19],[-4,-17],[5,-2]]),m([[1,-2],[6,-14],[18,-22],[11,-11],[8,-2]]),m([[10,-1],[21,-4],[27,-3],[21,-2],[11,2]])];return[P(o,INK),P([oval(x+23*s,y-4*s,1.9*s,1.6*s,8)],RED)]};
const rays=(sy)=>{const o=[];for(let i=0;i<16;i++){const a=i*Math.PI/8,r0=47,r1=i%2?58:66;o.push(b([[266+r0*Math.cos(a),sy+r0*Math.sin(a)],[266+r1*Math.cos(a),sy+r1*Math.sin(a)]],4.2,{n:5,a:1,b:.15}))}return[P(o,RED)]};

const at=(x,y,s,p)=>p.map(([a,c])=>[x+a*s,y+c*s]);
const demon=()=>{const m=p=>at(306,66,.88,p),k=[];
 k.push(m(CL([[-40,62],[-44,20],[-36,-8],[-20,-24],[0,-28],[20,-24],[36,-8],[44,20],[42,62]])));
 k.push(m(soft([[-31,-8],[-40,-26],[-37,-46],[-24,-56],[-28,-42],[-22,-30],[-8,-24]])),m(soft([[31,-8],[40,-26],[37,-46],[24,-56],[28,-42],[22,-30],[8,-24]])));
 for(const[x,y,h]of[[-13,-24,12],[-4,-27,15],[5,-27,14],[14,-24,11]])k.push(m([[x-5,y+3],[x+1,y-h],[x+5,y+3]]));
 const claw=x=>{for(let j=0;j<4;j++){const a=x+j*9;k.push(b([[a,rid(a)-15],[a-3,rid(a)-7],[a-4,rid(a)+5]],8,{n:9,a:.95,b:.3,rough:.04}))}};
 return[P(k,"#1B1B1D"),P([m([[-25,-4],[-5,5],[-9,11],[-21,8]]),m([[25,-4],[5,5],[9,11],[21,8]])],RED),P([m([[-15,2],[-9,6],[-13,8]]),m([[15,2],[9,6],[13,8]])],PA),
  P([m([[-22,22],[-10,27],[0,25],[10,27],[22,22],[16,36],[0,40],[-16,36]])],RED),P([m([[-20,23],[-13,26],[-15,36]]),m([[20,23],[13,26],[15,36]]),m([[-9,27],[-3,26],[-6,33]]),m([[9,27],[3,26],[6,33]])],PA)]};
const night=()=>{const bl=blob(306,74,54,9,40).map(([x,y])=>[x+(x-306)*.18,y]);
  const A=[],B=[];for(let i=0;i<=22;i++){const a=(50+i*(260/22))*Math.PI/180;A.push([284+27*Math.cos(a),52+27*Math.sin(a)])}for(let i=0;i<=22;i++){const a=(290-i*(220/22))*Math.PI/180;B.push([293.5+22*Math.cos(a),52+22*Math.sin(a)])}
 const st=(x,y,r)=>Array.from({length:8},(_,i)=>{const a=i*Math.PI/4,q=i%2?r*.35:r;return[x+q*Math.cos(a),y+q*Math.sin(a)]});
 const mv=p=>p.map(([x,y])=>[x+14,y+13]);return[P([bl],"#1B1B1D"),P([mv([...A,...B])],RED),P([st(330,42,4.5),st(345,70,3.4),st(262,56,3.6),st(326,84,3),st(258,82,2.6),st(306,30,2.8)],PA)]};
const rock=()=>{const x=288,y=rid(x)+11,m=p=>at(x,y,1.12,p);return[P([m([[-44,3],[-47,-22],[-36,-46],[-14,-63],[12,-61],[33,-44],[43,-18],[41,0]])],PA),P([m([[-41,4],[-43,-20],[-33,-43],[-13,-59],[11,-57],[30,-41],[39,-17],[38,-4]])],"#1B1B1D"),
 P([m([[-33,-40],[-13,-56],[9,-54],[-4,-43],[-24,-34]])],"#77767A"),P([m([[-39,-18],[-32,-36],[-24,-31],[-27,-13]])],"#4A4A4D"),
 P([b(m([[8,-46],[2,-33],[11,-25],[5,-12],[12,-3]]),2.6,{n:14,a:.7,b:.3}),b(m([[11,-25],[22,-20],[27,-11]]),1.9,{n:8,a:.8,b:.2})],RED)]};
const books=()=>{const X=292,Y=86,o=[],m=p=>at(X,Y,1,p).map(([x,y])=>[x,y+(X-x)*.2]),K="#1B1B1D",mir=p=>p.map(([a,c])=>[-a,c]);
 const top=[[0,-27],[-10,-34],[-25,-37],[-40,-34],[-50,-30]],bot=[[-50,17],[-40,13],[-25,10],[-10,13],[0,20]],pg=[...soft(top),...soft(bot)];
 const cv=[[0,-25],[-56,-27],[-56,24],[-6,26],[0,29]],halo=[[0,-31],[-12,-40],[-26,-42],[-42,-39],[-61,-33],[-61,40],[0,40]];
 o.push(P([m(halo),m(mir(halo))],PA),P([m(cv),m(mir(cv))],K),P([m(pg),m(mir(pg))],PA));
 const ln=[];for(let q=0;q<5;q++){const y=-24+q*7.4;for(const f of[p=>p,mir])ln.push(b(m(f([[-7,y+1],[-24,y-3.5],[q==4?-30:-43,y-1]])),2,{n:8,a:1,b:.8,rough:.03}))}
 o.push(P(ln,"#8B8A87"),P([b(m(top),2.4,{n:16,a:1,b:.9,rough:.03}),b(m(mir(top)),2.4,{n:16,a:1,b:.9,rough:.03}),b(m([[0,-27],[0,20]]),2.4,{n:6,a:1,b:1})],K));
 const[cx,cy]=m([[50,-31]])[0],W=[],end=[[92,46],[113,44],[134,46],[155,44],[176,42]].map(([d,L])=>[d*Math.PI/180,L]);
 for(const[a,L]of end)W.push(b([[cx,cy],[cx+L*Math.cos(a),cy+L*Math.sin(a)]],1.7,{n:4,a:1,b:.8,rough:.01}));
 for(const f of[.3,.55,.8])for(let q=0;q<4;q++){const[a,L]=end[q],[c,M2]=end[q+1],u=[cx+L*f*Math.cos(a),cy+L*f*Math.sin(a)],v=[cx+M2*f*Math.cos(c),cy+M2*f*Math.sin(c)];W.push(b([u,[(u[0]+v[0])/2*.88+cx*.12,(u[1]+v[1])/2*.88+cy*.12],v],1.5,{n:6,a:1,b:.9,rough:.01}))}
 o.push(P(W,INK));
 const[sx,s0]=m([[-24,-37]])[0],sy=s0+27,lg=[];for(const d of[-1,1])for(let q=0;q<4;q++)lg.push(b([[sx,sy],[sx+d*(7+q*.5),sy-6+q*3],[sx+d*10.5,sy-1+q*4.2]],1.8,{n:6,a:1,b:.7,rough:.01}));
 o.push(P([b([[sx,s0],[sx,sy]],1.3,{n:4,a:1,b:1,rough:.01}),...lg,oval(sx,sy+3.6,5.6,6.8),oval(sx,sy-4,3.3,3)],INK),P([oval(sx,sy+4.6,2,2.6,8)],RED));
 return o};
const scene = (ctx, n, width) => { const M = focusOf(ctx); const T = tierOf(ctx), k = width / 358, h = 176 * k, r = rng(4), top = [], dry = [[], []], c = Math.min(n, N);
  for (let x = 98; x < 358; x += 2.6) top.push([x, rid(x) + (r() - 0.5) * 1.6 + Math.sin(x / 6.1)]);
  for (let i = 0; i < 30; i++) { const x = 150 + r() * 200, y = rid(x) + 6 + r() * 55, L = 14 + r() * 34; if (y < 150) dry[i % 2].push(brush([[x - L / 2, y + L * 0.13], [x, y + r() - 0.5], [x + L / 2, y - L * 0.13]], 1 + r() * 2.2, { seed: i + 1, a: 0.2, b: 0.1, rough: 0.5, n: 5, peak: 0.5 })); }
  const mx = (M < 0 ? [180, 208, 238, 268, 298] : [172, 181, 190, 199, 208])[c], sy = [118, 105, 92, 80, 68][c], z = SZ[T];
  const crew = CREW(T, mx).filter(p => p.x >= 128).map((p, i) => { const [I, W, R] = FO(p.k);
    return { back: p.back, node: figure([P(sized(I, p.z), p.back ? "#77767A" : INK), P(sized(W, p.z), PA), P(sized(R, p.z), p.back ? "#C4625B" : RED)], p.x - 52 * p.z, rid(p.x) + (p.back ? 0 : 1.5) - 134 * p.z, k, n, { id: "f" + T + "-" + i, }) }; });
  return ZStack({ width, height: h, align: "topLeading", label: "Cấp " + levelOf(ctx) + ", đường leo hôm nay " + n + " trên " + N + (M >= 0 ? ", tuần này sửa " + HABITS[M].name : "") },
    ...paint(BG(T), width, h, k, 0, -16),
    ...(M === -1 ? paint(rays(sy), width, h, k, 0, -16) : []),
    ...(M === 2 ? paint(night(), width, h, k, 0, -16) : [Ink([blob(40 * k, 40 * k, 39 * k, 12, 48)], 80 * k, 80 * k, accent, { offset: { x: 226 * k, y: (sy - 40 + 16) * k }, animation: { curve: "smooth", duration: 0.8, value: n } })]),
    ...(M === 1 ? paint(demon(), width, h, k, 0, -16) : M === 0 ? paint(books(), width, h, k, 0, -16) : M === -1 ? paint([...crane(150, 62, .8), ...crane(188, 44, 1), ...crane(326, 40, .65)], width, h, k, 0, -16) : []),
    ...crew.filter(p => p.back).reverse().map(p => p.node),
    Ink([oriented([[98, 162], ...top, [358, rid(358)], [358, 162]].map(([x, y]) => [x * k, (y + 16) * k]))], width, h, { linear: ["#2C2C2E", "#0B0B0C"] }),
    ...paint([P(dry[0], "#454548", 0.7), P(dry[1], "#050506", 0.8), ...GR(T)], width, h, k, 0, -16),
    ...crew.filter(p => !p.back).reverse().map(p => p.node),
    figure(FIG(T).map(([f, ps]) => P(sized(ps, z), f)), mx - 52 * z, rid(mx) + 1.5 - 134 * z, k, n, { id: "hero" + T }),
    ...(M === 3 ? paint(rock(), width, h, k, 0, -16) : [])); };

const streakShort = ctx => { const s = fullStreak(ctx); return s ? "Chuỗi " + s : "Tuần này"; };
// ---- Lịch sử một năm: mỗi hàng một tháng, ô đậm dần theo số ngày làm được
const monthOf = d => { const x = new Date(d * 86400000); return x.getUTCFullYear() * 12 + x.getUTCMonth(); };
const addMonth = (o, m, i) => { (o[m] ??= [0, 0, 0, 0])[i] += 1; };
const shade = q => { const v = Math.round(q <= 0.65 ? 238 - q / 0.65 * 88 : 96 - (q - 0.65) / 0.35 * 76).toString(16).padStart(2, "0"); return "#" + v + v + v; };   // bỏ quãng xám giữa để chữ luôn đọc được
const year = ctx => { const o = monthsOf(ctx), td = todayOf(ctx), cur = monthOf(td), first = Math.max(cur - 11, Math.min(cur, ...Object.keys(o).map(Number)));
  const need = Math.ceil((new Date(td * 86400000).getUTCDate() - 1) * 2 / 3), low = Math.min(...(o[cur] ?? [0, 0, 0, 0]));   // đỏ: mục thấp nhất tháng này, nếu dưới 2/3 số ngày đã qua (cả tháng: dưới 20)
  const W = ctx.width - 36, nameW = 38, cw = (W - nameW) / 4, rowH = Math.max(18, Math.min(40, Math.floor((ctx.height - 80) / 12)));
  return VStack({ ...root, fullBleed: true, padding: { horizontal: 18, top: 12, bottom: 10 }, spacing: 0, align: "leading" },
    HStack({ height: 34, width: W, align: "center" }, HStack({ width: 72, height: 34 }), t("Một năm thói quen", 17, "bold"), Spacer()),
    HStack({ spacing: 0, height: 22, width: W }, HStack({ width: nameW }), ["Học", "0 TD", "Ngủ", "Làm"].map(n => t(n, 13, "semibold", { width: cw, frameAlign: "center" }))),
    Array.from({ length: cur - first + 1 }, (_, k) => first + k).map(m => { const v = o[m] ?? [0, 0, 0, 0], now = m === cur;
      return HStack({ spacing: 0, height: rowH, width: W }, t("T" + (m % 12 + 1), 13, now ? "bold" : "regular", { width: nameW, frameAlign: "leading" }),
        v.map(x => { const q = Math.min(1, x / 31), red = now && x === low && low < need;
          return ZStack({ width: cw, height: rowH }, RoundedRectangle({ radius: 6, fill: red ? "#B3261E" : shade(q), width: cw - 10, height: rowH - 3, ...(red ? { border: { color: "#141416", width: 2 } } : {}) }), t(x, 13, "semibold", { color: red || q > 0.65 ? "#FFFFFF" : ink })); })); }),
    Spacer({ minLength: 0 })); };
const monthsOf = ctx => { const o = {};
  for (const [m, v] of Object.entries(ctx.state.arch ?? {})) o[m] = [...v];   // tháng của các ngày đã dọn khỏi nhật ký
  for (const [k, mask] of Object.entries(ctx.state.log4 ?? SEED)) for (let i = 0; i < N; i++) if ((mask >> i) & 1) addMonth(o, monthOf(HABITS[i].back ? k - 1 : +k), i);
  return o; };
const headLeft = ctx => HStack({ width: 72, height: 34 });
// nút mở và đóng lịch sử nằm đúng một chỗ, đè lên góc trên trái
const PAD = { large: [18, 16], extraLarge: [20, 17], extraWide: [20, 21] };
const flip = (ctx, open) => { const [x, y] = PAD[ctx.family] ?? PAD.large;
  return VStack({ ...FULL, align: "leading", spacing: 0, padding: { leading: x, top: y } }, Button({ action: "view", label: open ? "Xem lịch sử một năm" : "Quay lại" },
    HStack({ spacing: 2, height: 34, width: 72, align: "center" }, Icon(open ? "clock" : "arrow-bend-up-left", { font: 13, color: gray }), t(open ? streakShort(ctx) : "Về", 13, "regular", { color: gray, minScale: 0.7 }))), Spacer({ minLength: 0 })); };
const withFlip = (ctx, node, open) => ZStack({ ...FULL, align: "topLeading", containerBackground: root.containerBackground, fullBleed: true, padding: 0 }, node, flip(ctx, open));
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
const foot = (ctx, n) => VStack({ align: "leading", spacing: 8 }, count(n, 1.2), t("Cấp " + levelOf(ctx), 17, "bold", { padding: { top: 2 } }), t(NAMES[tierOf(ctx)], 15, "semibold", { color: tierOf(ctx) === 10 ? RED : gray }));
const over = (ctx, n, pad, ...kids) => ZStack({ ...root, padding: 0, fullBleed: true, align: "bottom" }, scene(ctx, n, ctx.width),
  VStack({ align: "leading", spacing: 0, padding: { horizontal: pad, top: 16, bottom: 22 }, ...FULL }, ...kids, Spacer({ minLength: 0 }), HStack({ ...LEFT }, foot(ctx, n), Spacer())));
const large = (ctx, n) => over(ctx, n, 18, grid(ctx, ctx.width - 36, Math.min(34, (ctx.height - 172) / 5), 26, 34, headLeft(ctx)));
const extraLarge = (ctx, n) => over(ctx, n, 20, grid(ctx, ctx.width - 40, 50, 28, 36, headLeft(ctx)), t("6 tuần qua", 15, "semibold", { padding: { top: 14, bottom: 8 } }), history(ctx, 21, ctx.width - 40, 30));
const extraWide = (ctx, n) => { const w = (ctx.width - 72) / 2;
  return ZStack({ ...root, padding: 0, fullBleed: true, align: "bottomTrailing" }, scene(ctx, n, w + 32),
    HStack({ spacing: 32, align: "top", padding: { horizontal: 20, top: 20, bottom: 26 }, ...FULL }, grid(ctx, w, 44, 28, 36, headLeft(ctx)),
      VStack({ align: "leading", spacing: 0, width: w, maxHeight: "infinity" }, t("6 tuần qua", 15, "semibold", { padding: { bottom: 8 } }), history(ctx, 14, w, 70), Spacer(), foot(ctx, n)))); };

widget = {
  layout: 2,
  initialState: { log4: SEED, miss4: SEED_MISS, xpOld: 0 }, refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now, 1); },
  leftOut: { small: ["view"], medium: ["next", "undo", "view"], large: ["next", "undo"], extraLarge: ["next", "undo"] },
  actions: {
    view(ctx) { ctx.state.hist = !ctx.state.hist; },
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
    if (ctx.state.hist) return withFlip(ctx, year(ctx), false);
    if (f === "large") return withFlip(ctx, large(ctx, n), true);
    if (f === "extraLarge") return withFlip(ctx, extraLarge(ctx, n), true);
    return withFlip(ctx, extraWide(ctx, n), true);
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
 
