"""
Tata Surya di Galaksi Bima Sakti - Animasi 2D (UTS Grafika Komputer)

Semua primitif digambar sendiri per piksel:
  - Algoritma garis      : Bresenham
  - Algoritma lingkaran  : Midpoint Circle (outline + isi dengan scanline)
  - Transformasi 2D      : matriks homogen 3x3 (translasi, rotasi, scaling, refleksi)
Pygame hanya dipakai untuk window, set_at/fill (menulis piksel), event, dan clock (FPS).

Klik Matahari / planet / Bulan -> panel penjelasan materi (lihat materi.py): bola 3D bertekstur
dengan texture mapping (UV), model warna, gradient, material, dan tekstur.

Urutan Z-order (belakang -> depan):
  0 background + bintang statis -> 1 galaksi -> 2 garis orbit -> 3 sabuk asteroid
  -> 4 planet di belakang Matahari -> 5 Matahari + sinar -> 6 planet di depan Matahari
  -> 7 HUD
"""
import math
import os
import random
from functools import lru_cache, reduce

import pygame

from materi import BODIES, Panel

# ----------------------------------------------------------------- konfigurasi
W, H = 1440, 810  # ukuran kanvas (bisa di-maximize / F11 layar penuh)
FPS = 60
TILT = 0.55  # kemiringan pandangan (scaling sumbu Y) agar orbit tampak elips
BG_COLOR = (4, 4, 14)
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
USE_ORBIT_IMAGE = False  # False = orbit digambar langsung dengan Midpoint Circle (default)
HITS = {}  # area klik tiap benda langit pada frame ini: kunci -> (x, y, radius)
ASSETS = {}  # sprite hasil impor; kosong = program memakai geometric primitives

SUN_R = 52  # jari-jari Matahari di layar
MOON_R, MOON_ORBIT = 5, 27

PLANETS = [
    # nama, jari-jari orbit, jari-jari planet (layar), warna cadangan
    {"name": "Merkurius", "asset": "mercury", "R": 95, "r": 7, "color": (170, 160, 150)},
    {"name": "Venus", "asset": "venus", "R": 140, "r": 11, "color": (225, 185, 110)},
    {"name": "Bumi", "asset": "earth", "R": 190, "r": 12, "color": (60, 130, 230), "moon": True},
    {"name": "Mars", "asset": "mars", "R": 240, "r": 9, "color": (205, 90, 55)},
    {"name": "Jupiter", "asset": "jupiter", "R": 320, "r": 26, "color": (215, 165, 120)},
    {"name": "Saturnus", "asset": "saturn", "R": 405, "r": 21, "color": (230, 205, 150), "ring": True},
    {"name": "Uranus", "asset": "uranus", "R": 480, "r": 16, "color": (140, 220, 225)},
    {"name": "Neptunus", "asset": "neptune", "R": 555, "r": 15, "color": (70, 100, 230)},
]


def omega(R):
    """Kecepatan sudut orbit (rad/detik) - makin jauh makin lambat (tidak realistis)."""
    return 1.2 * (95 / R) ** 1.5


# ------------------------------------------------- transformasi (matriks 3x3)
def mat_mul(a, b):
    """Perkalian matriks affine 3x3 (baris terakhir selalu 0,0,1) - ditulis eksplisit agar cepat."""
    (a00, a01, a02), (a10, a11, a12), _ = a
    (b00, b01, b02), (b10, b11, b12), _ = b
    return (
        (a00 * b00 + a01 * b10, a00 * b01 + a01 * b11, a00 * b02 + a01 * b12 + a02),
        (a10 * b00 + a11 * b10, a10 * b01 + a11 * b11, a10 * b02 + a11 * b12 + a12),
        (0, 0, 1),
    )


def compose(*ms):
    """compose(A, B, C) = A . B . C  (C diterapkan lebih dulu ke titik)."""
    return reduce(mat_mul, ms)


def translate_m(tx, ty):
    return ((1, 0, tx), (0, 1, ty), (0, 0, 1))


def rotate_m(a):
    c, s = math.cos(a), math.sin(a)
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))


def scale_m(sx, sy):
    return ((sx, 0, 0), (0, sy, 0), (0, 0, 1))


def reflect_origin_m():
    """Refleksi terhadap titik asal (cermin sumbu X dan sumbu Y sekaligus)."""
    return scale_m(-1, -1)


def apply(m, p):
    x, y = p
    return (
        m[0][0] * x + m[0][1] * y + m[0][2],
        m[1][0] * x + m[1][1] * y + m[1][2],
    )


# ------------------------------------------------------ primitif (per piksel)
def put_pixel(surf, x, y, color):
    if 0 <= x < surf.get_width() and 0 <= y < surf.get_height():
        surf.set_at((x, y), color)


def bresenham_points(x0, y0, x1, y1):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        yield x0, y0
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_line(surf, color, p0, p1):
    x0, y0 = round(p0[0]), round(p0[1])
    x1, y1 = round(p1[0]), round(p1[1])
    for x, y in bresenham_points(x0, y0, x1, y1):
        put_pixel(surf, x, y, color)


@lru_cache(maxsize=None)
def midpoint_octant(r):
    """Titik oktan pertama (x <= y) lingkaran radius r dengan Midpoint Circle."""
    pts = []
    x, y = 0, r
    p = 1 - r
    while x <= y:
        pts.append((x, y))
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
    return tuple(pts)


def circle_points(r):
    """Seluruh titik lingkaran (simetri 8 arah) relatif terhadap pusat (0,0)."""
    out = []
    for x, y in midpoint_octant(r):
        out += [(x, y), (-x, y), (x, -y), (-x, -y), (y, x), (-y, x), (y, -x), (-y, -x)]
    return out


def fill_circle(surf, color, cx, cy, r):
    """Lingkaran terisi: tepi dari Midpoint Circle, isi dengan garis horizontal."""
    cx, cy = round(cx), round(cy)
    for x, y in midpoint_octant(r):
        surf.fill(color, (cx - x, cy + y, 2 * x + 1, 1))
        surf.fill(color, (cx - x, cy - y, 2 * x + 1, 1))
        surf.fill(color, (cx - y, cy + x, 2 * y + 1, 1))
        surf.fill(color, (cx - y, cy - x, 2 * y + 1, 1))



# ------------------------------------------------------- impor aset (sprite)
def load_png(name):
    path = os.path.join(ASSET_DIR, name + ".png")
    if not os.path.isfile(path):
        return None
    try:
        return pygame.image.load(path).convert_alpha()
    except pygame.error:
        return None


def resize(img, scale):
    size = (max(1, round(img.get_width() * scale)), max(1, round(img.get_height() * scale)))
    return pygame.transform.smoothscale(img, size)


def load_assets():
    """Muat semua sprite dari folder assets/. File yang tidak ada dilewati (pakai primitives)."""
    for p in PLANETS:
        img = load_png(p["asset"])
        if img:
            ASSETS[p["asset"]] = resize(img, p["r"] / 100)  # sprite dasar berjari-jari 100 px
    for name, scale in (("sun", SUN_R / 100), ("moon", MOON_R / 100)):
        img = load_png(name)
        if img:
            ASSETS[name] = resize(img, scale)


def blit_center(surf, sprite, x, y):
    surf.blit(sprite, (round(x - sprite.get_width() / 2), round(y - sprite.get_height() / 2)))


# --------------------------------------------------------------- pembuat scene
def make_galaxy():
    """Bintang galaksi spiral 2 lengan + inti (koordinat lokal, pusat 0,0).
    Lengan kedua dibuat dengan REFLEKSI lengan pertama terhadap titik pusat."""
    rng = random.Random(7)
    mirror = reflect_origin_m()
    stars, R_MAX = [], 820
    for _ in range(1200):
        r = R_MAX * rng.random() ** 0.8
        th = 6.5 * (r / R_MAX) + rng.gauss(0, 0.2 + 0.3 * r / R_MAX)
        s = rng.randint(130, 255)
        x, y = r * math.cos(th), r * math.sin(th)
        stars.append((x, y, (int(s * 0.7), int(s * 0.82), s), s > 215))
        mx, my = apply(mirror, (x + rng.gauss(0, 6), y + rng.gauss(0, 6)))  # cermin + sedikit variasi
        s = rng.randint(130, 255)
        stars.append((mx, my, (int(s * 0.7), int(s * 0.82), s), s > 215))
    for _ in range(700):
        r, th = abs(rng.gauss(0, 90)), rng.uniform(0, 2 * math.pi)
        s = rng.randint(150, 255)
        stars.append((r * math.cos(th), r * math.sin(th), (s, int(s * 0.88), int(s * 0.62)), s > 215))
    return stars


def make_background():
    """Latar + bintang statis (digambar sekali)."""
    bg = pygame.Surface((W, H))
    bg.fill(BG_COLOR)
    rng = random.Random(11)
    for _ in range(330):
        s = rng.randint(60, 150)
        put_pixel(bg, rng.randrange(W), rng.randrange(H), (s, s, s))
    return bg


def make_orbit_surface():
    """Garis orbit: Midpoint Circle + scaling sumbu Y, digambar sekali (atau memuat orbits.png)."""
    img = load_png("orbits") if USE_ORBIT_IMAGE else None
    if img and img.get_size() == (W, H):
        img.set_alpha(90)
        return img
    surf = pygame.Surface((W, H), pygame.SRCALPHA)
    cx, cy = W // 2, H // 2
    for p in PLANETS:
        for x, y in circle_points(p["R"]):
            put_pixel(surf, cx + x, cy + round(y * TILT), (255, 255, 255, 50))
    return surf


# ----------------------------------------------------------------- penggambar
def draw_galaxy(surf, stars, t):
    # matriks transformasi dihitung SEKALI per frame, lalu dipakai untuk semua bintang
    m = compose(translate_m(W / 2, H / 2), scale_m(1, 0.55), rotate_m(0.03 * t))
    (a, b, c), (d, e, f), _ = m
    fill, set_at = surf.fill, surf.set_at
    for x, y, color, bright in stars:
        px = int(a * x + b * y + c)
        py = int(d * x + e * y + f)
        if 0 <= px < W - 1 and 0 <= py < H - 1:
            if bright:
                fill(color, (px, py, 2, 2))
            else:
                set_at((px, py), color)


def draw_twinkles(surf, twinkles, t):
    for x, y, phase in twinkles:
        s = 2.5 * (1 + 0.8 * math.sin(t * 3 + phase))  # scaling berdenyut
        m = compose(translate_m(x, y), scale_m(s, s))
        c = (230, 230, 255)
        draw_line(surf, c, apply(m, (-1, 0)), apply(m, (1, 0)))
        draw_line(surf, c, apply(m, (0, -1)), apply(m, (0, 1)))


def orbit_pos(center, R, ang):
    """Posisi = Translasi(pusat) . Scaling(1,TILT) . Rotasi(ang) pada titik (R,0)."""
    m = compose(translate_m(*center), scale_m(1, TILT), rotate_m(ang))
    return apply(m, (R, 0))


def draw_sun(surf, center, t):
    cx, cy = center
    HITS["sun"] = (cx, cy, SUN_R)
    if "sun" in ASSETS:
        blit_center(surf, ASSETS["sun"], cx, cy)
    else:
        for r, c in ((SUN_R, (200, 90, 10)), (SUN_R - 7, (255, 160, 20)), (SUN_R - 14, (255, 215, 60)),
                     (SUN_R - 26, (255, 245, 170))):
            fill_circle(surf, c, cx, cy, r)
    n = 16
    for k in range(n):
        ang = 0.6 * t + k * 2 * math.pi / n
        length = SUN_R + 22 + 10 * math.sin(3 * t + k)
        m = compose(translate_m(cx, cy), rotate_m(ang))
        draw_line(surf, (255, 200, 60), apply(m, (SUN_R + 6, 0)), apply(m, (length, 0)))


def draw_planet(surf, p, pos, t, font, show_labels):
    x, y = pos
    r = p["r"]
    HITS[p["asset"]] = (x, y, int(r * 2.1) if p.get("ring") else max(r + 6, 14))
    moon_back = False
    moon_pos = None
    if p.get("moon"):
        moon_pos = apply(compose(translate_m(x, y), scale_m(1, TILT), rotate_m(4.0 * t)), (MOON_ORBIT, 0))
        moon_back = moon_pos[1] < y
        HITS["moon"] = (moon_pos[0], moon_pos[1], max(MOON_R + 6, 12))

    def draw_moon():
        if "moon" in ASSETS:
            blit_center(surf, ASSETS["moon"], moon_pos[0], moon_pos[1])
        else:
            fill_circle(surf, (190, 190, 195), moon_pos[0], moon_pos[1], MOON_R)

    def ring_half(front):
        m = compose(translate_m(x, y), rotate_m(-0.35), scale_m(1, 0.3))
        for rr, col in ((int(r * 1.7), (200, 175, 130)), (int(r * 2.1), (150, 130, 100))):
            for px, py in circle_points(rr):
                if (py > 0) == front:
                    qx, qy = apply(m, (px, py))
                    put_pixel(surf, round(qx), round(qy), col)

    sprite = ASSETS.get(p["asset"])
    if sprite:
        if moon_back:
            draw_moon()
        blit_center(surf, sprite, x, y)
        if moon_pos and not moon_back:
            draw_moon()
    else:
        if p.get("ring"):
            ring_half(False)
        if moon_back:
            draw_moon()
        fill_circle(surf, p["color"], x, y, r)
        hl = tuple(min(255, c + 60) for c in p["color"])  # highlight agar terlihat bulat
        fill_circle(surf, hl, x - r // 3, y - r // 3, max(1, int(r * 0.45)))
        if moon_pos and not moon_back:
            draw_moon()
        if p.get("ring"):
            ring_half(True)
    if show_labels:
        img = font.render(p["name"], True, (200, 210, 230))
        surf.blit(img, (x - img.get_width() // 2, y + r + 6))


# ------------------------------------------------------------------- program
def make_screen():
    """Jendela bisa di-resize / maximize (kanvas ikut diskalakan); F11 = layar penuh."""
    try:
        return pygame.display.set_mode((W, H), pygame.RESIZABLE | pygame.SCALED)
    except pygame.error:
        return pygame.display.set_mode((W, H))


def hit_test(pos):
    """Benda langit yang diklik (yang paling kecil dipilih bila saling tumpuk, mis. Bulan di dekat Bumi)."""
    best = None
    for key, (x, y, r) in HITS.items():
        if math.hypot(pos[0] - x, pos[1] - y) <= r and (best is None or r < best[1]):
            best = (key, r)
    return best[0] if best else None


def open_panel(screen, key, font):
    """Buat panel penjelasan; latar = tangkapan layar terakhir yang digelapkan."""
    backdrop = screen.copy()
    dim = pygame.Surface((W, H), pygame.SRCALPHA)
    dim.fill((2, 4, 12, 205))
    backdrop.blit(dim, (0, 0))
    screen.blit(backdrop, (0, 0))
    msg = font.render("Memuat tekstur " + BODIES[key]["name"] + " ...", True, (230, 236, 248))
    screen.blit(msg, (W // 2 - msg.get_width() // 2, H // 2))
    pygame.display.flip()
    return Panel(key, backdrop, (W, H))


def set_cursor(hand):
    try:
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)
    except (pygame.error, AttributeError):
        pass


def run(max_frames=None):
    pygame.init()
    screen = make_screen()
    pygame.display.set_caption("Tata Surya - Galaksi Bima Sakti")
    clock = pygame.time.Clock()
    load_assets()
    font = pygame.font.SysFont("arial", 14)
    big = pygame.font.SysFont("arial", 22, bold=True)
    load_font = pygame.font.SysFont("arial", 26, bold=True)

    background = make_background()
    orbit_surface = make_orbit_surface()
    galaxy = make_galaxy()
    rng = random.Random(3)
    twinkles = [(rng.randrange(W), rng.randrange(H), rng.uniform(0, 6.28)) for _ in range(45)]
    belt = [(rng.uniform(262, 298), rng.uniform(0, 2 * math.pi)) for _ in range(190)]

    t, speed = 0.0, 1.0
    paused, show_labels, show_orbits = False, True, True
    panel, hover = None, None
    frames = 0
    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            elif panel:
                if not panel.handle(e):
                    panel = None
                    set_cursor(False)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                key = hit_test(e.pos)
                if key:
                    panel = open_panel(screen, key, load_font)
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False
                elif e.key == pygame.K_SPACE:
                    paused = not paused
                elif e.key == pygame.K_UP:
                    speed = min(5.0, speed + 0.25)
                elif e.key == pygame.K_DOWN:
                    speed = max(0.25, speed - 0.25)
                elif e.key == pygame.K_l:
                    show_labels = not show_labels
                elif e.key == pygame.K_o:
                    show_orbits = not show_orbits

        if panel:  # saat panel terbuka, animasi latar berhenti sementara
            panel.draw(screen)
            pygame.display.flip()
            clock.tick(FPS)
            frames += 1
            if max_frames and frames >= max_frames:
                break
            continue

        if not paused:
            t += speed / FPS  # timeline animasi: 1 frame = speed/FPS detik

        # translasi seluruh tata surya (melayang pelan kiri-kanan)
        center = (W / 2 + 35 * math.sin(0.15 * t), H / 2)
        HITS.clear()

        # Z0: background
        screen.blit(background, (0, 0))
        # Z1: galaksi + bintang berkedip
        draw_galaxy(screen, galaxy, t)
        draw_twinkles(screen, twinkles, t)
        # Z2: orbit (surface di-translasi mengikuti pusat)
        if show_orbits:
            screen.blit(orbit_surface, (center[0] - W / 2, center[1] - H / 2))
        # Z3: sabuk asteroid
        for R, a0 in belt:
            x, y = orbit_pos(center, R, a0 + omega(R) * t)
            screen.fill((140, 135, 130), (round(x), round(y), 2, 2))

        # Z4-Z6: planet dan Matahari diurutkan berdasarkan kedalaman (y)
        placed = []
        for i, p in enumerate(PLANETS):
            ang = i * 0.9 + omega(p["R"]) * t
            placed.append((p, orbit_pos(center, p["R"], ang)))
        for p, pos in placed:
            if pos[1] <= center[1]:
                draw_planet(screen, p, pos, t, font, show_labels)
        draw_sun(screen, center, t)
        for p, pos in placed:
            if pos[1] > center[1]:
                draw_planet(screen, p, pos, t, font, show_labels)

        # Z7: sorotan benda yang ditunjuk mouse (lingkaran Midpoint) + petunjuk klik
        new_hover = hit_test(pygame.mouse.get_pos())
        if new_hover != hover:
            hover = new_hover
            set_cursor(bool(hover))
        if hover:
            hx, hy, hr = HITS[hover]
            for qx, qy in circle_points(hr):
                put_pixel(screen, round(hx + qx), round(hy + qy), (255, 255, 255))
            tip = font.render(BODIES[hover]["name"] + " - klik untuk penjelasan materi", True, (255, 220, 110))
            screen.blit(tip, (min(round(hx) + 14, W - tip.get_width() - 8), max(8, round(hy) - hr - 22)))

        # Z8: HUD
        screen.blit(big.render("Tata Surya di Galaksi Bima Sakti", True, (235, 240, 255)), (16, 12))
        info = f"FPS {clock.get_fps():.0f}  |  Kecepatan x{speed:.2f}" + ("  |  PAUSE" if paused else "")
        screen.blit(font.render(info, True, (160, 175, 200)), (16, 42))
        screen.blit(font.render("Klik Matahari, planet, atau Bulan untuk melihat penjelasan warna, material, dan tekstur",
                                True, (255, 220, 110)), (16, 62))
        hint = "SPASI: pause   ATAS/BAWAH: kecepatan   L: label   O: orbit   F11: layar penuh   ESC: keluar"
        screen.blit(font.render(hint, True, (130, 145, 170)), (16, H - 26))
        note = font.render("*Ukuran dan jarak tidak sesuai skala", True, (130, 145, 170))
        screen.blit(note, (W - note.get_width() - 16, H - 26))

        pygame.display.flip()
        clock.tick(FPS)
        frames += 1
        if max_frames and frames >= max_frames:
            break
    pygame.quit()


if __name__ == "__main__":
    run()

