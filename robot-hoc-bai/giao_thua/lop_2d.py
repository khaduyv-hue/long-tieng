"""Lớp hiệu ứng 2D cho cảnh giao thừa: tuyết, kim đồng hồ, pháo hoa, pháo bông cầm tay, khói bếp.

Ảnh vào/ra: float32 BGR 0..1. Mọi thứ chỉ phụ thuộc t (giây) nên khung nào cũng tính thẳng được, không cần khung trước.
Mặc định trả ảnh mới, không đụng ảnh gốc; tai_cho=True thì vẽ đè lên f cho nhanh.
Thử: python lop_2d.py thu ra.png tuyet|kim|phao|bong|khoi|tat_ca t1,t2,... [nền.png]"""
import math, os, sys
from functools import lru_cache
import cv2
import numpy as np

F = np.float32


def _bam(a, b, c=0):
    """Băm số nguyên -> [0,1), chạy được cả mảng."""
    with np.errstate(over="ignore"):
        z = (np.asarray(a, np.int64).astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15)
             + np.asarray(b, np.int64).astype(np.uint64) * np.uint64(0xC2B2AE3D27D4EB4F) + np.uint64(c * 7919 + 1))
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        z ^= z >> np.uint64(31)
    return (z >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def _muot(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- tuyết
#        số bông, bán kính px, tốc độ rơi px/s, độ đục, độ mềm, biên lắc px
LOP_TUYET = [(290, 1.5, 2.7, 42, 72, .40, .75, .55, 9),
             (120, 2.9, 4.5, 78, 122, .55, .85, .55, 15),
             (24, 5.2, 7.5, 128, 175, .32, .50, .80, 22),
             (7, 15., 32., 215, 310, .09, .17, 1.0, 34)]
MAU_TUYET = np.array([1.0, .955, .91], F)


@lru_cache(4096)
def _bong(r4, mem, ix, iy, n):
    """Mặt nạ một bông tuyết: đĩa mềm, tâm lệch (ix,iy)/n px. r4 = bán kính * 4."""
    r = r4 / 4
    w = r * (.35 + .9 * mem) + .5
    k = int(math.ceil(r + w)) + 1
    y, x = np.mgrid[-k:k + 2, -k:k + 2].astype(F)
    d = np.hypot(x - ix / n, y - iy / n)
    return (1 - _muot(d, r - w, r + w)).astype(F)[..., None], k


@lru_cache(32)
def _hat_tuyet(hat, li, n):
    i = np.arange(n)
    return i, [_bam(i, hat * 101 + li, c) for c in range(12)]


def tuyet(f, t, hat=1, manh=1.0, tranh=None, co=1.0, tai_cho=False):
    """Tuyết rơi 4 lớp xa->gần. tranh: [(cx,cy,rx,ry)] vùng né (nhân vật). co: phóng cỡ bông (giữ nguyên trong một cảnh)."""
    if not tai_cho: f = f.copy()
    H, W = f.shape[:2]
    s = H / 1080 * co
    for li, (n, r0, r1, v0, v1, a0, a1, mem, lac) in enumerate(LOP_TUYET):
        n = max(3, int(round(n * co ** -.8)))
        i, h = _hat_tuyet(hat, li, n)
        r = (r0 + (r1 - r0) * h[0] ** 1.4) * s
        v = (v0 + (v1 - v0) * (.35 * h[1] + .65 * h[0])) * s
        le = r1 * 2.2 * s + 4
        Hh = H + 2 * le
        q = h[2] + v * t / Hh + .012 * np.sin(t * (.3 + .4 * h[3]) + 6.28 * h[4])
        vong = np.floor(q).astype(np.int64)                                  # mỗi lượt rơi lại đổi chỗ, nên không bao giờ lặp
        p = q - vong
        A = lac * s
        troi = (.10 + .10 * h[5]) * Hh                                        # gió nhẹ sang phải
        gio = A * (1.6 * math.sin(.11 * t + li) + .9 * math.sin(.067 * t + 2.1 + li))
        le_x = le + 4.2 * A
        x = -le_x - troi + _bam(i, vong, hat * 13 + li + 50) * (W + 2 * le_x + troi) + troi * p + gio
        x += A * (.7 * np.sin(t * (.45 + .6 * h[6]) + 6.28 * h[7]) + .4 * np.sin(t * (1.1 + .9 * h[8]) + 6.28 * h[9]))
        y = p * Hh - le
        a = (a0 + (a1 - a0) * h[10]) * manh * (.88 + .12 * np.sin(t * (.8 + 1.4 * h[11]) + 6.28 * h[3]))
        for cx, cy, rx, ry in tranh or ():
            d = np.hypot((x - cx) / rx, (y - cy) / ry)
            a = a * (_muot(d, .82, 1.22) if li < 3 else .5 + .5 * _muot(d, .6, 1.3))
        m = 8 if li < 2 else 4                                               # số nấc lệch dưới một pixel
        X, Y = np.round(x * m).astype(int), np.round(y * m).astype(int)
        r4 = np.maximum(3, np.round(r * 4)).astype(int)
        if li == 3: r4 = r4 // 4 * 4
        ok = (a > .004) & (x > -le) & (x < W + le)
        for X_, Y_, r_, a_ in zip(X[ok].tolist(), Y[ok].tolist(), r4[ok].tolist(), a[ok].tolist()):
            sp, k = _bong(r_, mem, X_ % m, Y_ % m, m)
            xa, ya = X_ // m - k, Y_ // m - k
            L = sp.shape[0]
            if xa >= W or ya >= H or xa + L <= 0 or ya + L <= 0: continue
            if xa < 0 or ya < 0 or xa + L > W or ya + L > H:
                u0, v0_ = max(0, -xa), max(0, -ya)
                sp = sp[v0_:H - ya, u0:W - xa]
                xa += u0; ya += v0_
            R = f[ya:ya + sp.shape[0], xa:xa + sp.shape[1]]
            R += (sp * F(a_)) * (MAU_TUYET - R)
    return f


# ---------------------------------------------------------------- kim đồng hồ
def _kim(dai, day, duoi):
    """Kim thon kiểu lá: nửa đường viền (dọc, ngang) theo đơn vị bán kính mặt số."""
    n = [(-duoi, day * .55), (-duoi * .55, day * .75), (0, day * .60), (dai * .30, day * .62), (dai * .60, day),
         (dai * .72, day * .82), (dai * .88, day * .34), (dai, day * .10)]
    return np.array(n + [(a, -b) for a, b in n[::-1]])


KIM = [(_kim(.52, .040, .11), 12.), (_kim(.80, .028, .15), 1.)]


def kim_dong_ho(f, gio, C, X, Z, mask=None, mo=1.0, tai_cho=False):
    """Vẽ kim giờ/phút. gio kiểu 23.75; C tâm; X, Z vectơ px tới số 3 và số 12 (đúng bán kính mặt số)."""
    if not tai_cho: f = f.copy()
    H, W = f.shape[:2]
    C, X, Z = (np.asarray(q, float) for q in (C, X, Z))
    D = []
    for hinh, chia in KIM:
        g = 2 * math.pi * (gio / chia % 1.0)
        D.append(np.stack([hinh[:, 0] * math.sin(g) + hinh[:, 1] * math.cos(g), hinh[:, 0] * math.cos(g) - hinh[:, 1] * math.sin(g)], 1))
    g = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    D.append(np.stack([np.cos(g), np.sin(g)], 1) * .058)
    D = [C + P[:, :1] * X + P[:, 1:] * Z for P in D]
    tat, le = np.concatenate(D), 3 * mo + 4 + .06 * float(np.hypot(*Z))
    x0, y0 = np.maximum(0, np.floor(tat.min(0) - le)).astype(int); x1, y1 = np.minimum((W, H), np.ceil(tat.max(0) + le)).astype(int)
    if x1 <= x0 or y1 <= y0: return f
    w, h = int(x1 - x0), int(y1 - y0)
    n = 4 if max(w, h) <= 420 else 2 if max(w, h) <= 900 else 1
    A = np.zeros((h * n, w * n), np.uint8)

    for P in D: cv2.fillPoly(A, [np.round((((P + .5 - (x0, y0)) * n - .5) * 16)).astype(np.int32)], 255, cv2.LINE_AA, 4)
    A = cv2.resize(A, (w, h), interpolation=cv2.INTER_AREA).astype(F) / 255
    if mo > 0: A = cv2.GaussianBlur(A, (0, 0), mo)
    r = float(np.hypot(*Z))
    B = cv2.warpAffine(cv2.GaussianBlur(A, (0, 0), max(.8, r * .014)), F([[1, 0, r * .016], [0, 1, r * .022]]), (w, h))   # bóng mỏng dưới kim
    if mask is not None: A, B = A * mask[y0:y1, x0:x1], B * mask[y0:y1, x0:x1]
    R = f[y0:y1, x0:x1]
    R *= 1 - .22 * B[..., None]
    R += A[..., None] * (np.array([.055, .075, .125], F) - R)
    return f


# ---------------------------------------------------------------- ánh sáng cộng dồn
def _rai(ds, H, W):
    """Rải các hạt (x, y, năng lượng BGR) vào ảnh, nội suy 2 chiều. ds: [(x,y,(n,3))]."""
    E = np.zeros((H, W, 3), F)
    if not ds: return E
    x = np.concatenate([d[0].ravel() for d in ds]).astype(F); y = np.concatenate([d[1].ravel() for d in ds]).astype(F)
    c = np.concatenate([d[2].reshape(-1, 3) for d in ds]).astype(F)
    ok = (x >= 0) & (y >= 0) & (x < W - 1) & (y < H - 1) & (c.max(1) > .002)
    x, y, c = x[ok], y[ok], c[ok]
    if not len(x): return E
    ix, iy = x.astype(np.int32), y.astype(np.int32)
    u, v = x - ix, y - iy
    g = iy * W + ix
    g = np.concatenate([g, g + 1, g + W, g + W + 1])
    w = np.concatenate([(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v])
    for k in range(3):
        E[..., k] = np.bincount(g, w * np.tile(c[:, k], 4), H * W).reshape(H, W)
    return E


def _quang(E, them=None, r=1.0):
    """Quầng sáng nhiều cỡ, tính ở ảnh 1/4 và 1/16. them: năng lượng cộng sẵn ở cỡ 1/4."""
    H, W = E.shape[:2]
    q = cv2.resize(E, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    n = cv2.resize(q, (W // 16, H // 16), interpolation=cv2.INTER_AREA)
    a = cv2.GaussianBlur(q, (0, 0), 1.6 * r) * .85 + cv2.GaussianBlur(q, (0, 0), 5 * r) * .55
    if them is not None: a += them
    return a + cv2.resize(cv2.GaussianBlur(n, (0, 0), 4.5 * r), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC) * .55


# ---------------------------------------------------------------- pháo hoa
MAU = {"vang": (.05, .60, 1.0), "do": (.07, .09, 1.05), "xanh": (1.0, .36, .10), "tim": (1.0, .17, .62),
       "luc": (.24, 1.0, .16), "bac": (.95, .86, .80)}
CAP = {"vang": "do", "do": "vang", "xanh": "bac", "tim": "xanh", "luc": "tim", "bac": "xanh"}      # màu đi kèm
KIM_TUYEN = np.array([.13, .64, 1.0])
SONG = {"cuc": 2.7, "lieu": 4.0, "vong": 2.5, "doi_mau": 2.9}
RONG = 1920


def _cau(r, n, day=.06):
    """n hướng rải đều trên mặt cầu (xoắn vàng, xê dịch nhẹ), chiếu xuống 2D."""
    i = np.arange(n) + r.uniform(0, 1)
    z = 1 - 2 * i / n
    g = i * 2.39996 + r.uniform(0, 6.28)
    p = np.stack([np.sqrt(np.maximum(0, 1 - z * z)) * np.cos(g), np.sqrt(np.maximum(0, 1 - z * z)) * np.sin(g), z], 1)
    p = p + r.normal(0, .07, p.shape)
    p /= np.linalg.norm(p, axis=1, keepdims=True)
    a, b = r.uniform(-.7, .7, 2)
    y, z = p[:, 1] * math.cos(a) - p[:, 2] * math.sin(a), p[:, 1] * math.sin(a) + p[:, 2] * math.cos(a)
    return np.stack([p[:, 0] * math.cos(b) - z * math.sin(b), y], 1) * (1 + r.normal(0, day, n))[:, None]


@lru_cache(512)
def _qua(b):
    """Dựng sẵn một quả pháo: các nhóm sao. Kết quả cố định theo chính thông số của quả đó."""
    tb, tn, x, y, co, mau, kieu = b
    r = np.random.default_rng([int(tn * 1000) + 10 ** 6, int(x * 1000), int(y * 1000)])
    c1, c2, T = np.array(MAU[mau]), np.array(MAU[CAP[mau]]), SONG[kieu]
    N = []

    def nhom(huong, R, c, song, duoi, sang, k=2.3, g=60, c_=None, doi=9., dau=1.0, duoi_mau=None):
        n = len(huong)
        N.append(dict(v=huong * R * co * RONG * k, k=k, g=g, c=np.asarray(c), c2=np.asarray(c if c_ is None else c_), doi=doi + r.normal(0, .05, n),
                      song=song * r.uniform(.78, 1.0, n), duoi=duoi, sang=sang * r.uniform(.7, 1.15, n), dau=dau,
                      dm=np.asarray(c if duoi_mau is None else duoi_mau), w=r.uniform(22, 48, n), ph=r.uniform(0, 6.28, n)))
    if kieu == "cuc":
        nhom(_cau(r, 230), .86, c1, T, .62, 1.0, duoi_mau=c1 * .75 + KIM_TUYEN * .25)
        nhom(_cau(r, 80), .42, c2, T * .8, .30, .9, dau=1.2)
    elif kieu == "lieu":
        g = KIM_TUYEN if mau in ("vang", "do", "luc") else KIM_TUYEN * .55 + c1 * .45
        nhom(_cau(r, 125, .12), .80, g, T, 1.55, .62, k=1.75, g=92, dau=.55, duoi_mau=np.array([.04, .52, 1.0]))
    elif kieu == "vong":
        g = np.linspace(0, 6.283, 85)[:-1]
        a, e = r.uniform(-.6, .6), r.uniform(.34, .75)
        q = np.stack([np.cos(g), np.sin(g) * e], 1) @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        nhom(q + r.normal(0, .012, q.shape), .95, c1, T, .30, 1.35, dau=1.5)
        nhom(_cau(r, 120), .47, c2, T * .85, .38, .9)
    else:
        nhom(_cau(r, 210, .05), .86, c1, T, .34, 1.0, c_=c2, doi=.95, dau=1.5)
        nhom(_cau(r, 60), .36, c2, T * .85, .25, .9, c_=c1, doi=.8, dau=1.2)
    no = None
    if kieu == "lieu" or (kieu in ("cuc", "doi_mau") and r.random() < .6):     # lép bép ở cuối đời
        n = 420 if kieu != "lieu" else 260
        j = r.integers(0, len(N[0]["song"]), n)
        no = dict(j=j, t=N[0]["song"][j] * r.uniform(.62, 1.05, n), d=r.normal(0, 9, (n, 2)), s=r.uniform(.5, 1.6, n))
    m = 90
    len_ = dict(lx=r.uniform(-.035, .035) * RONG, w=r.uniform(-1, 1), t=r.uniform(0, 1, m), v=r.normal(0, 1, (m, 2)) * (13, 9), s=r.uniform(.4, 1, m))
    return N, no, len_, int(r.integers(0, 4)), r.uniform(0, 360)


def _di(v, k, g, t):
    """Vị trí có cản gió và trọng lực, công thức kín. t: (n,K)."""
    e = (1 - np.exp(-k * t)) / k
    return v[:, :1] * e, v[:, 1:] * e + g / k * (t - e) * 1.6


@lru_cache(8)
def _mu(i, n=96):
    """Một cụm khói mềm, có vân."""
    r = np.random.default_rng(900 + i)
    a = sum(cv2.resize(r.uniform(0, 1, (m, m)).astype(F), (n, n), interpolation=cv2.INTER_CUBIC) * w for m, w in ((4, .5), (8, .3), (17, .2)))
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j].astype(F)
    return np.clip((a - .22) * 1.9, 0, 1.3) * _muot(-np.hypot(x, y), -.96, -.05).astype(F)


def _dat(E, sp, x, y, r, goc, c):
    """Cộng cụm khói vào ảnh (đã thu nhỏ) tại (x,y) bán kính r, xoay goc độ."""
    n = sp.shape[0]
    M = cv2.getRotationMatrix2D(((n - 1) / 2, (n - 1) / 2), goc, 2 * r / n)
    x0, y0, x1, y1 = max(0, int(x - r * 1.45)), max(0, int(y - r * 1.45)), min(E.shape[1], int(x + r * 1.45) + 2), min(E.shape[0], int(y + r * 1.45) + 2)
    if x1 <= x0 or y1 <= y0: return
    M[:, 2] += (x - x0 - (n - 1) / 2, y - y0 - (n - 1) / 2)
    a = cv2.warpAffine(sp, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    E[y0:y1, x0:x1] += a[..., None] * np.asarray(c, F) if E.ndim == 3 else a * F(c)


def anh_sang(t, L):
    """Màu và độ sáng (BGR 0..~1) mà pháo đang nổ hắt xuống cảnh: lên nhanh, tắt trong khoảng 0,8 s."""
    s = np.zeros(3)
    for b in L:
        d = t - b[1]
        if 0 < d < 6:
            c = np.array(MAU[b[5]])
            if b[6] == "doi_mau": c = c + (np.array(MAU[CAP[b[5]]]) - c) * _muot(d, .75, 1.15)
            if b[6] == "lieu": c = c * .4 + KIM_TUYEN * .6
            s += (c * .8 + .2) * b[4] / .15 * .62 * (1 - math.exp(-(d / .07) ** 2)) * math.exp(-d / (1.2 if b[6] == "lieu" else .8)) * _muot(-d, -6, -4)
    return (1 - np.exp(-s)).astype(F)


def phao_hoa(f, t, L, mask, phan_chieu=True, tai_cho=False):
    """Pháo hoa cộng sáng lên trời. mask 1 = trời. phan_chieu: quầng rộng và ánh màu hắt rất nhẹ lên tiền cảnh."""
    song = [b for b in L if b[0] < t < b[1] + 7]
    if not song: return f if tai_cho else f.copy()
    H0, W = f.shape[:2]
    if not tai_cho: f = f.copy()
    hang = np.nonzero(cv2.reduce(mask, 1, cv2.REDUCE_MAX).ravel() > .003)[0]
    if not len(hang): return f
    H, Hb = min(H0, (int(hang[-1]) // 16 + 1) * 16), H0                       # chỉ dựng tới hàng cuối cùng còn thấy trời
    s = W / RONG
    duoi, dau = [], []
    q4 = np.zeros((H // 4, W // 4, 3), F)
    nen = anh_sang(t, L)
    for b in song:
        tb, tn, bx, by, co, mau, kieu = b
        N, no, lt, isp, goc = _qua(b)
        px, py, d = bx * W, by * Hb, t - tn
        c1 = np.array(MAU[mau])
        # --- đuôi lúc bay lên
        if d < .5:
            def bay(u):
                return px + (1 - u) ** 1.5 * lt["lx"] * s + lt["w"] * 5 * s * np.sin(u * 9) * (1 - u), .80 * Hb + (py - .80 * Hb) * (1 - (1 - u) ** 1.9)
            K = 170
            tau = np.linspace(0, .5, K)
            u = (t - tau - tb) / (tn - tb)
            ok = (u > 0) & (u < 1)
            if ok.any():
                x, y = bay(u[ok]); ta = tau[ok]
                w = np.exp(-ta / .13) * np.abs(np.gradient(y) if len(y) > 1 else 1) / s * (.35 + .65 * _bam(np.round((t - ta) * 400).astype(int), int(tn * 1000)))
                duoi.append((x, y + 25 * s * ta, w[:, None] * (KIM_TUYEN * .75 + .1) * 2.2))
                if d < 0: dau.append((x[:1], y[:1], np.array([[.6, .85, 1.0]]) * 18))
            te = tb + lt["t"] * (tn - tb); ta = t - te                       # tàn lửa rơi lả tả
            ok = (ta > 0) & (ta < .55)
            if ok.any():
                x, y = bay(lt["t"][ok]); ta = ta[ok]
                duoi.append((x + lt["v"][ok, 0] * ta * 2 * s, y + (lt["v"][ok, 1] * ta * 2 + 55 * ta ** 2) * s, (lt["s"][ok] * 4 * (1 - ta / .55) ** 2)[:, None] * KIM_TUYEN))
        if d <= 0: continue
        # --- chớp lúc nổ + khói được soi sáng
        r = co * W / 4
        if d < .6:
            e = 1.5 * (1 - math.exp(-(d / .012) ** 2)) * math.exp(-d / .085)
            yy, xx = np.ogrid[:H // 4, :W // 4]
            rr = ((xx - px / 4) ** 2 + (yy - py / 4) ** 2).astype(F)
            q4 += (e * np.exp(-rr / (2 * (r * .13) ** 2)))[..., None] * F(c1 * .35 + .65) * F(2.2) + (e * .30 * np.exp(-rr / (2 * (r * .55) ** 2)))[..., None] * F(c1)
        if d < 7:
            a = (1 - math.exp(-d / .25)) * _muot(-d, -7, -.8)
            c = (c1 * .8 + .2) * .15 * math.exp(-d / .7) + nen * .045 + np.array([.016, .012, .011])
            _dat(q4, _mu(isp), (px + 9 * s * d) / 4, (py + 6 * s * d) / 4, r * (.45 + .55 * (1 - math.exp(-d * 1.6)) + .05 * d), goc + 2 * d, c * a)
        # --- các sao
        for q in N:
            con = d < q["song"] + q["duoi"]
            if not con.any(): continue
            v, sg = q["v"][con], q["song"][con]
            Td = min(q["duoi"], d)
            tr = np.hypot(*v.T).max() * s
            dai = tr * (math.exp(-q["k"] * (d - Td)) - math.exp(-q["k"] * d)) / q["k"] + q["g"] * s * Td * .7
            K = int(np.clip(dai / 1.5, 6, 190))
            tau = (np.linspace(0, 1, K) ** 1.15 * Td)[None]
            te = d - tau
            x, y = _di(v * s, q["k"], q["g"] * s, te)
            ds_ = np.hypot(np.diff(x, axis=1), np.diff(y, axis=1)); ds_ = np.concatenate([ds_, ds_[:, -1:]], 1) / s
            tuoi = te / sg[:, None]
            I = q["sang"][con][:, None] * (tuoi < 1) * (1 - _muot(tuoi, .55, 1.0)) * (.55 + .8 * np.exp(-te / .35))
            nhay = 1 + (.25 + .75 * _muot(d / sg, .45, .8)) * np.sin(q["w"][con] * d + q["ph"][con]) * .85      # lấp lánh khi sắp tàn
            tl = tau / q["duoi"]
            w = I * (1 - tl) ** 1.7 * ds_
            if kieu == "lieu": w = w * (.45 + 1.1 * _bam(np.arange(len(sg))[:, None], np.round(te * 90).astype(int)))   # đuôi liễu lấm tấm
            m = _muot(te, q["doi"][con][:, None] - .12, q["doi"][con][:, None] + .12)[..., None]
            c = q["c"] + (q["c2"] - q["c"]) * m
            nong = (np.exp(-te / .28) * np.exp(-tau / .10))[..., None]                                             # lõi trắng nóng lúc mới nổ
            cd = c + (q["dm"] - c) * np.minimum(1, tl * 1.6)[..., None] * (1 - m)
            duoi.append((px + x, py + y + 14 * s * tau ** 2, w[..., None] * (cd + (1 - cd) * nong * .75) * 2.7))
            dau.append((px + x[:, 0], py + y[:, 0], (I[:, 0] * nhay * q["dau"])[:, None] * (c[:, 0] * .82 + .18 + .5 * nong[:, 0]) * 17))
        if no is not None:
            ta = d - no["t"]
            ok = (ta > 0) & (ta < .16)
            if ok.any():
                q = N[0]; j = no["j"][ok]
                x, y = _di(q["v"][j] * s, q["k"], q["g"] * s, no["t"][ok][:, None])
                dau.append((px + x[:, 0] + no["d"][ok, 0] * s, py + y[:, 0] + no["d"][ok, 1] * s, (no["s"][ok] * np.exp(-ta[ok] / .045) * 26)[:, None] * np.array([.62, .86, 1.0])))
    A = cv2.GaussianBlur(_rai(duoi, H, W), (0, 0), .95 * max(s, .7))
    B = cv2.GaussianBlur(_rai(dau, H, W), (0, 0), 1.55 * max(s, .7))
    A += B
    q = _quang(A, q4)
    A += cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
    # nén theo kênh sáng nhất để chỗ gắt vẫn giữ màu, lõi gắt nhất ngả trắng nóng
    m = cv2.max(cv2.max(A[..., 0], A[..., 1]), A[..., 2])
    A *= (1 / (1 + m / F(5.0)))[..., None]
    m *= m
    A += (m / (m + F(90)))[..., None] * F([1.0, 1.35, 1.6])
    M = mask[:H, :, None]
    A *= M
    if phan_chieu:
        w = np.zeros((Hb // 16, W // 16, 3), F)
        n = cv2.resize(q, (W // 16, H // 16), interpolation=cv2.INTER_AREA)
        w[:len(n)] = n[:len(w)]
        ro = cv2.resize(cv2.GaussianBlur(w, (0, 0), 6, borderType=cv2.BORDER_CONSTANT), (W, Hb)) * F(.16)
        ro += f * (nen * F(.16))
        A += ro[:H] * (1 - M)
        if H < Hb: f[H:] += ro[H:] * (1 - f[H:])
    # trộn kiểu screen với đường cong 1-e^-E: sáng mấy cũng không bẹt trắng
    np.negative(A, A); np.exp(A, A)
    R = f[:H]
    A *= 1 - R
    np.subtract(1, A, out=R)
    return f


# ---------------------------------------------------------------- pháo bông cầm tay
def phao_bong(f, t, x, y, co=1.0, manh=1.0, tai_cho=False):
    """Pháo bông que ở (x,y): tia vàng nổ lách tách, đầu tia toé nhánh sao, lõi nóng, vài tàn lửa rơi."""
    if not tai_cho: f = f.copy()
    H, W = f.shape[:2]
    if manh <= 0: return f
    R = 110 * co
    b = int(R * 1.85) // 8 * 8 + 8
    X0, Y0 = int(x) - b, int(y) - b
    n = 2 * b
    cx, cy = x - X0, y - Y0
    P, D = [], []
    o, nn = .04, max(8, int(R * .2))                                          # nn: số hạt trên một nhánh
    for k in range(int(t // o) - 7, int(t // o) + 1):                         # mỗi ô 0,04 s sinh một mớ tia riêng
        r = np.random.default_rng([k + 10 ** 7, 77])
        m = 15
        ta = t - (k + r.uniform(0, 1, m)) * o; song = r.uniform(.09, .24, m)
        g = r.uniform(0, 6.283, m); dai = R * r.uniform(.35, 1.0, m) ** .8 * r.uniform(.8, 1.12, m); sg = r.uniform(.5, 1.2, m)
        nh = r.uniform(0, 6.283, (m, 6)); nd = r.uniform(.10, .26, (m, 6)) * R; co_nh = r.random(m) < .72
        for i in np.nonzero((ta > 0) & (ta < song))[0]:
            u = ta[i] / song[i]
            d1 = dai[i] * (1 - (1 - min(1, u / .55)) ** 2.2); d0 = dai[i] * max(0, (u - .12) / .88) ** 1.3 * .93
            l = np.linspace(d0, d1, max(2, int((d1 - d0) / 1.2))) + R * .03
            w = sg[i] * (1 - u) ** .6 * np.linspace(.15, 1, len(l)) ** 1.3
            P.append((cx + np.cos(g[i]) * l, cy + np.sin(g[i]) * l + 5 * co * u * u, w[:, None] * np.array([.20, .60, 1.0]) * 2.3))
            if co_nh[i] and u > .42:                                         # nhánh sao ở đầu tia
                z = (u - .42) / .58
                e1 = nd[i] * (1 - (1 - z) ** 2.5); q = np.linspace(.35 * z, 1, nn)[None] * e1[:, None]
                w = np.broadcast_to(sg[i] * (1 - z) ** .8 * np.linspace(.2, 1, nn)[None] * (e1[:, None] / nn / 1.1 + 2 / nn), q.shape)
                P.append((cx + math.cos(g[i]) * dai[i] + np.cos(nh[i])[:, None] * q, cy + math.sin(g[i]) * dai[i] + np.sin(nh[i])[:, None] * q, w[..., None] * np.array([.38, .76, 1.0]) * 2.6))
                D.append((np.array([cx + math.cos(g[i]) * dai[i]]), np.array([cy + math.sin(g[i]) * dai[i]]), np.array([[.6, .85, 1.0]]) * 5 * (1 - z) ** 2))
    for k in range(int(t // .16) - 7, int(t // .16) + 1):                      # tàn lửa rơi
        r = np.random.default_rng([k + 10 ** 7, 78])
        ta = t - (k + r.uniform()) * .16; T = r.uniform(.55, .95)
        if 0 < ta < T:
            q = ta - np.linspace(0, .05, 12); q = q[q > 0]
            vx, vy = r.normal(0, 55) * co, r.uniform(-70, 25) * co
            P.append((cx + vx * q, cy + vy * q + 190 * co * q * q, np.full((len(q), 1), 1.5 * (1 - ta / T) ** 1.2) * np.array([.07, .36, 1.0])))
    E = cv2.GaussianBlur(_rai(P, n, n), (0, 0), max(.65, .7 * co ** .5)) + cv2.GaussianBlur(_rai(D, n, n), (0, 0), 1.2 * co ** .5)
    k = t * 24
    ch = .82 + .30 * (_bam(int(k // 1), 5) * (1 - k % 1) + _bam(int(k // 1) + 1, 5) * (k % 1))          # lõi chập chờn
    yy, xx = np.ogrid[:n // 4, :n // 4]
    rr = ((xx * 4 + 1.5 - cx) ** 2 + (yy * 4 + 1.5 - cy) ** 2).astype(F)
    q = _quang(E, None, co ** .5)
    for s, a, c in ((.045, 5., (.7, .9, 1.)), (.13, .8, (.30, .68, 1.)), (.46, .20, (.13, .45, 1.))):
        q += (np.exp(-rr / (2 * (s * R) ** 2)) * a * ch)[..., None] * np.array(c, F)
    q *= (1 - _muot(np.sqrt(rr), b * .70, b * .985)).astype(F)[..., None]                                 # mép vùng vẽ tắt hẳn, không lộ khung
    E += cv2.resize(q, (n, n), interpolation=cv2.INTER_LINEAR)
    x0, y0, x1, y1 = max(0, X0), max(0, Y0), min(W, X0 + n), min(H, Y0 + n)
    if x1 <= x0 or y1 <= y0: return f
    V = f[y0:y1, x0:x1]
    V[...] = 1 - (1 - V) * np.exp(-F(manh) * E[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0])
    return f


# ---------------------------------------------------------------- khói bếp
def khoi(f, t, x, y, co=1.0, manh=1.0, tai_cho=False):
    """Khói ống khói mỏng, bốc từ (x,y) lên chừng 230*co px. Tính ở ảnh 1/4 rồi phóng lên."""
    if not tai_cho: f = f.copy()
    H, W = f.shape[:2]
    w, h = int(56 * co) + 8, int(76 * co) + 8
    A = np.zeros((h, w), F)
    X0, Y0 = int(x) - w * 4 // 3, int(y) - h * 4 + int(24 * co)
    T, buoc = 6.5, .42
    for k in range(int((t - T) // buoc), int(t // buoc) + 1):
        a = [float(_bam(k, 31, c)) for c in range(6)]
        u = (t - (k + a[0] * .6) * buoc) / T
        if not 0 < u < 1: continue
        px = x + co * (75 * u ** 1.5 + 13 * u * math.sin(.5 * t + 3 * u) + 15 * (a[1] - .5) * u); py = y - co * 205 * u ** .85
        _dat(A, _mu(k % 5), (px - X0) / 4, (py - Y0) / 4, co * (3.2 + 11 * u ** .8) * (.8 + .4 * a[2]), a[3] * 360 + 40 * u * (a[4] - .5), .13 * _muot(u, 0, .12) * (1 - u) ** 1.3)
    A = cv2.resize(A, (w * 4, h * 4), interpolation=cv2.INTER_CUBIC)
    x0, y0, x1, y1 = max(0, X0), max(0, Y0), min(W, X0 + w * 4), min(H, Y0 + h * 4)
    if x1 <= x0 or y1 <= y0: return f
    R = f[y0:y1, x0:x1]
    R += np.clip(A[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0, None], 0, .5) * F(manh) * (np.array([.66, .56, .52], F) - R)
    return f


# ---------------------------------------------------------------- thử nhanh
def _nen_thu(p=None):
    """Nền duyệt phóng lên 1080p + mặt nạ trời thô (xanh đậm, phía trên) + tham số mặt đồng hồ."""
    p = p or os.path.join(os.path.dirname(os.path.abspath(__file__)), "../canh-duyet/giao-thua/2_boi_canh_luc_hoc.png")
    f = cv2.resize(cv2.imread(p), (1920, 1080), interpolation=cv2.INTER_CUBIC).astype(F) / 255
    m = np.zeros((1080, 1920), np.uint8)
    cv2.fillPoly(m, [np.array([[455, 0], [1385, 0], [1345, 90], [1350, 560], [1240, 520], [1120, 590], [1030, 475], [960, 560], [800, 490], [610, 490], [590, 560], [440, 530], [440, 140]])], 255)
    cv2.fillPoly(m, [np.array([[1700, 0], [1919, 0], [1919, 500], [1760, 520], [1660, 540], [1640, 90]])], 255)
    cv2.rectangle(m, (1728, 60), (1762, 800), 0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 1.5).astype(F) / 255
    sach = cv2.GaussianBlur(cv2.morphologyEx(f, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))), (0, 0), 6)
    tuyet_san = m * _muot(f.min(2) - sach.min(2), .03, .10) * (np.hypot(*(np.mgrid[:1080, :1920] - np.array([112, 617])[:, None, None])) > 75)
    am = cv2.dilate((f[..., 2] > f[..., 0] + .02).astype(F), np.ones((3, 3)))                # bóng đèn dây: đồ tiền cảnh
    am[:135] = 0; am[290:] = 0; am[:, :440] = 0; am[:190, 520:720] = 0
    m = m * (1 - am); tuyet_san *= 1 - am; tuyet_san[465:, 810:950] = 0; m[475:, 825:940] = 0
    tuyet_san = cv2.dilate(tuyet_san.astype(F), np.ones((5, 5)))[..., None]                  # nền duyệt có tuyết dính sẵn: xoá bớt trên trời
    return f + tuyet_san * (sach - f), m


def _thu(ra, kieu, ts, nen=None):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lich_phao import lich
    f0, mask = _nen_thu(nen)
    L = lich(60)
    ds = []
    for t in ts:
        f = f0.copy()
        if kieu in ("khoi", "tat_ca"): khoi(f, t, 712, 480, tai_cho=True)
        if kieu in ("phao", "tat_ca"): f = phao_hoa(f, t, L, mask, tai_cho=True)
        if kieu in ("kim", "tat_ca"): kim_dong_ho(f, 22 + t / 60 if kieu == "kim" else 24 + t / 3600, (1536, 170), (109, 0), (0, -109), tai_cho=True)
        if kieu in ("bong", "tat_ca"): phao_bong(f, t, 1180, 700, tai_cho=True)
        if kieu in ("tuyet", "tat_ca"): tuyet(f, t, tranh=[(920, 690, 200, 260)], tai_cho=True)
        ds.append(cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA) if len(ts) > 1 else f)
    c = 1 if len(ds) == 1 else 2 if len(ds) < 9 else 3
    while len(ds) % c: ds.append(np.zeros_like(ds[0]))
    cv2.imwrite(ra, (np.vstack([np.hstack(ds[i:i + c]) for i in range(0, len(ds), c)]).clip(0, 1) * 255 + .5).astype(np.uint8))


if __name__ == "__main__":
    if len(sys.argv) < 5 or sys.argv[1] != "thu": sys.exit(__doc__)
    cv2.setNumThreads(1)
    _thu(sys.argv[2], sys.argv[3], [float(q) for q in sys.argv[4].split(",")], *sys.argv[5:6])
