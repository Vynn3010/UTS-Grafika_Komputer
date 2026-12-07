"""
materi.py - Panel penjelasan materi "Model Warna, Material, dan Tekstur".

Panel ini muncul saat sebuah benda langit di animasi diklik. Isinya:
  - bola 3D berputar dengan TEXTURE MAPPING buatan sendiri (koordinat UV -> piksel tekstur)
  - penjelasan: model warna, atribut warna, interpolasi/gradient, material, tekstur, UV, praktikum

Tekstur 2D (equirectangular) dibuat secara prosedural dari fungsi noise, lalu dipetakan
ke bola: untuk tiap piksel bola dihitung (u, v) kemudian diambil warna texel-nya.
Nilai material (diffuse, specular, roughness, ...) hanya ilustrasi untuk belajar.
"""
import colorsys
import math
import random

import pygame

TEX_W, TEX_H = 256, 128  # ukuran texture image (u x v)
SPH_D = 210  # diameter bola pratinjau (piksel)
SPH_STEPS = 24  # jumlah langkah putaran bola

# --------------------------------------------------------------------- warna UI
CARD = (20, 29, 54)
BOX = (30, 43, 78)
BOX2 = (42, 58, 104)
LINE = (66, 88, 140)
TXT = (230, 236, 248)
DIM = (150, 165, 195)
BLUE = (90, 155, 255)
YEL = (255, 206, 72)
GREEN = (90, 205, 150)

_F = {}


def fonts():
    if not _F:
        def mk(size, bold=False):
            return pygame.font.SysFont("arial", size, bold=bold)

        _F.update(title=mk(30, True), h2=mk(20, True), h3=mk(17, True), body=mk(16),
                  bodyb=mk(16, True), small=mk(14), smallb=mk(14, True), tiny=mk(12))
    return _F


# ------------------------------------------------------------------ util teks/UI
def wrap(font, text, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if font.size(t)[0] <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(surf, font, text, x, y, maxw, color=TXT, gap=2):
    for ln in wrap(font, text, maxw):
        surf.blit(font.render(ln, True, color), (x, y))
        y += font.get_linesize() + gap
    return y


def put(surf, font, text, x, y, color=TXT):
    img = font.render(text, True, color)
    surf.blit(img, (x, y))
    return img.get_width()


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def mixc(c1, c2, t):
    t = clamp(t)
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(3))


def bar(surf, x, y, w, h, frac, color):
    pygame.draw.rect(surf, BOX2, (x, y, w, h), border_radius=4)
    pygame.draw.rect(surf, color, (x, y, max(2, int(w * clamp(frac))), h), border_radius=4)


def box(surf, rect, color=BOX, radius=12):
    pygame.draw.rect(surf, color, rect, border_radius=radius)


# ------------------------------------------------------------------------ noise
def n3(x, y, z, s=0.0):
    return (math.sin(1.7 * x + 2.3 * y - 1.1 * z + s) * math.cos(2.1 * y + 1.3 * z + 0.7 * x - s)
            + 0.5 * math.sin(3.9 * x - 3.1 * y + 2.7 * z + 2 * s)) / 1.5


def fbm(x, y, z, f=1.0, s=0.0):
    return (n3(x * f, y * f, z * f, s)
            + 0.5 * n3(x * f * 2.1, y * f * 2.1, z * f * 2.1, s + 1.7)
            + 0.25 * n3(x * f * 4.3, y * f * 4.3, z * f * 4.3, s + 3.1)) / 1.75


def make_craters(seed, n, lo, hi):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        th, ph = rng.uniform(0, 2 * math.pi), math.asin(rng.uniform(-1, 1))
        a = rng.uniform(lo, hi)
        out.append((math.cos(ph) * math.sin(th), math.sin(ph), math.cos(ph) * math.cos(th),
                    math.cos(a), math.cos(a * 1.25)))
    return out


CRATERS_A = make_craters(1, 30, 0.07, 0.22)
CRATERS_B = make_craters(4, 36, 0.05, 0.18)


def crater_k(x, y, z, craters):
    k = 1.0
    for cx, cy, cz, c_in, c_rim in craters:
        d = x * cx + y * cy + z * cz
        if d > c_in:
            k *= 0.78
        elif d > c_rim:
            k *= 1.12
    return k


# ------------------------------------------------------- fungsi tekstur prosedural
def tex_sun(x, y, z):
    base = mixc((255, 250, 195), (255, 140, 15), (fbm(x, y, z, 5, 3) * 0.5 + 0.5) * 0.9)
    s = fbm(x, y, z, 3.2, 8)
    if s > 0.5:
        base = mixc(base, (130, 55, 10), (s - 0.5) * 4)
    return base


def tex_mercury(x, y, z):
    base = mixc((140, 132, 125), (188, 180, 170), fbm(x, y, z, 2.2, 1) * 0.5 + 0.5)
    k = crater_k(x, y, z, CRATERS_A)
    return tuple(c * k for c in base)


def tex_venus(x, y, z):
    t = (math.sin(y * 8 + 3 * fbm(x, y, z, 1.4, 2)) + 1) / 2
    return mixc((200, 160, 95), (238, 205, 140), t)


def tex_earth(x, y, z):
    base = (30, 90, 205)
    land = fbm(x, y, z, 1.6, 3)
    if land > 0.0:
        base = mixc(base, (60, 130, 220), land * 3)
    if land > 0.12:
        base = mixc((65, 145, 65), (150, 125, 80), fbm(x, y, z, 4, 9) * 0.5 + 0.5)
    if abs(y) > 0.86 + 0.05 * fbm(x, y, z, 5, 5):
        base = (240, 245, 250)
    cloud = fbm(x, y, z, 3.2, 4)
    if cloud > 0.28:
        base = mixc(base, (255, 255, 255), min(0.85, (cloud - 0.28) * 2.4))
    return base


def tex_moon(x, y, z):
    base = mixc((160, 160, 165), (205, 205, 208), fbm(x, y, z, 3, 11) * 0.5 + 0.5)
    m = fbm(x, y, z, 1.2, 5)
    if m > 0.25:
        base = mixc(base, (95, 95, 105), (m - 0.25) * 3)
    k = crater_k(x, y, z, CRATERS_B)
    return tuple(c * k for c in base)


def tex_mars(x, y, z):
    base = mixc((205, 95, 58), (150, 70, 45), (fbm(x, y, z, 2.4, 6) - 0.1) * 2.5)
    if y > 0.88 + 0.04 * fbm(x, y, z, 6, 6):
        base = (240, 240, 245)
    return base


_SPOT_J = (math.sin(0.8) * math.cos(-0.3), math.sin(-0.3), math.cos(0.8) * math.cos(-0.3))  # lon 0.8, lat -0.3


def tex_jupiter(x, y, z):
    band = (math.sin(y * 16 + 1.5 * fbm(x, y, z, 1.5, 7)) + 1) / 2
    base = mixc((172, 118, 84), (238, 214, 178), band)
    dot = x * _SPOT_J[0] + y * _SPOT_J[1] + z * _SPOT_J[2]
    c0 = math.cos(0.16)
    if dot > c0:
        base = mixc(base, (195, 80, 60), (dot - c0) / (1 - c0) * 2)
    return base


def tex_saturn(x, y, z):
    band = (math.sin(y * 11 + 0.6 * fbm(x, y, z, 1.5, 8)) + 1) / 2
    return mixc((205, 180, 125), (242, 224, 178), band)


def tex_uranus(x, y, z):
    base = mixc((120, 205, 215), (175, 238, 240), (math.sin(y * 9 + 0.8 * fbm(x, y, z, 1.5, 4)) + 1) / 2)
    base = mixc(base, (200, 248, 248), clamp((abs(y) - 0.62) / 0.38))  # kutub lebih terang
    return mixc(base, (110, 195, 210), clamp(fbm(x, y, z, 3, 6) * 0.5))


_SPOT_N = (math.sin(-1.2) * math.cos(0.2), math.sin(0.2), math.cos(-1.2) * math.cos(0.2))  # lon -1.2, lat 0.2


def tex_neptune(x, y, z):
    base = mixc((55, 85, 215), (85, 120, 240), (math.sin(y * 7 + fbm(x, y, z, 1.5, 9)) + 1) / 2)
    dot = x * _SPOT_N[0] + y * _SPOT_N[1] + z * _SPOT_N[2]
    c0 = math.cos(0.2)
    if dot > c0:
        base = mixc(base, (25, 45, 140), (dot - c0) / (1 - c0) * 2)
    return base


# ------------------------------------------------------------------- data benda langit
def _m(diffuse, specular, roughness, metallic, transparency, emissive=False):
    return dict(diffuse=diffuse, specular=specular, roughness=roughness, metallic=metallic,
                transparency=transparency, emissive=emissive)


BODIES = {
    "sun": dict(
        name="Matahari", color=(255, 170, 30), tex=tex_sun, mat=_m(0.0, 0.0, 1.0, 0.0, 0.0, True), ref=None,
        textype="Prosedural (noise granulasi + bintik gelap)",
        info=dict(
            warna="Matahari tampak kuning-oranye karena permukaannya sangat panas (sekitar 5.500 °C) dan memancarkan "
                  "cahaya sendiri. Di layar, warna itu dibuat dari R tinggi, G sedang-tinggi, dan B rendah.",
            grad="Matahari memakai radial gradient: dari pusat (kuning keputihan) ke tepi (oranye), dengan t mengikuti "
                 "jarak dari pusat. Tepinya sedikit digelapkan agar terlihat bulat, mirip efek limb darkening pada "
                 "Matahari sungguhan.",
            mat="Di luar tabel materi: Matahari memancarkan cahaya sendiri (emissive), bukan memantulkan cahaya dari "
                "sumber lain. Karena itu diffuse, specular, dan roughness tidak berlaku, dan bola tidak punya sisi "
                "gelap; hanya tepinya yang sedikit digelapkan.",
            tekstur="Prosedural: noise (fbm) menentukan campuran dua warna, ditambah bintik gelap di tempat noise "
                    "melewati ambang tertentu. Permukaan Matahari berupa plasma bergejolak tanpa pola tetap, jadi "
                    "noise lebih cocok daripada gambar berulang.",
            uv="Bintik gelap tersebar acak tanpa arah dominan. Di tekstur 2D bentuknya melebar mendekati tepi atas dan "
               "bawah (kutub), padahal pada bola bintik itu tetap bulat. Itulah distorsi pemetaan UV.",
            coba="Tekan M untuk membandingkan: mode Polos tampak seperti cakram oranye rata (hanya warna objek), "
                 "sedangkan mode Tekstur memunculkan granulasi dan bintik. Matahari adalah contoh objek yang tidak "
                 "butuh tabel material karena memancarkan cahayanya sendiri.")),
    "mercury": dict(
        name="Merkurius", color=(160, 152, 145), tex=tex_mercury, mat=_m(0.65, 0.10, 0.90, 0.0, 0.0), ref="Batu",
        textype="Prosedural (noise + kawah)",
        info=dict(
            warna="Abu-abu kecokelatan karena permukaannya batuan gelap tanpa atmosfer atau awan. Saturasi (S) yang "
                  "rendah menunjukkan warna pudar mendekati abu-abu.",
            grad="Gradasinya halus dan acak: abu gelap dan abu terang dicampur dengan interpolasi, t diambil dari noise. "
                 "Hasilnya bercak terang-gelap alami, bukan gradient searah seperti pita awan Jupiter.",
            mat="Dinilai Batu karena permukaannya berdebu, berkawah, dan tanpa lautan atau awan yang memantulkan "
                "cahaya: roughness tinggi ({r}) dan specular rendah ({s}). Kawahnya bukan bagian material, "
                "melainkan tekstur; material hanya mengatur kasar dan kilaunya.",
            tekstur="Prosedural: kawah dibuat dari banyak lingkaran acak pada bola (bagian dalam digelapkan, tepinya "
                    "diterangkan) di atas noise abu-abu. Pola acak seperti ini lebih mudah dirumuskan lewat algoritma "
                    "daripada digambar satu per satu.",
            uv="Kawah dekat kutub tampak melebar di tekstur 2D, tetapi tetap bulat saat dipetakan ke bola. UV "
               "meregangkan tekstur sesuai bentuk permukaan: baris paling atas dan bawah tekstur sebenarnya hanya "
               "satu titik kutub.",
            coba="Tekan M: pada mode Polos tidak ada kawah sama sekali, hanya abu merata dengan shading. Kawah baru "
                 "muncul pada mode Tekstur, jadi detail permukaan datang dari tekstur tanpa menambah kompleksitas "
                 "geometri.")),
    "venus": dict(
        name="Venus", color=(219, 182, 115), tex=tex_venus, mat=_m(0.75, 0.12, 0.78, 0.0, 0.0), ref="Batu",
        textype="Prosedural (pita awan sinus + noise)",
        info=dict(
            warna="Krem kekuningan karena planet ini terbungkus awan tebal (mengandung asam sulfat) yang memantulkan "
                  "cahaya Matahari. R dan G tinggi dengan B lebih rendah menghasilkan kuning-oranye yang pucat.",
            grad="Pusaran awan memakai gradient bergelombang: krem gelap dan krem terang dicampur dengan t dari fungsi "
                 "sinus terhadap lintang yang dibelokkan noise. Hasilnya pita halus berpusar, bukan garis lurus.",
            mat="Dinilai Batu karena tampilannya doff: cahaya menyebar (diffuse {d}) tanpa kilau tajam (specular {s}, "
                "roughness {r}), dan Venus memang planet berbatu. Awan krem pada bola ini adalah tekstur, bukan "
                "material.",
            tekstur="Prosedural: pita awan = gelombang sinus pada lintang yang digeser noise. Awan Venus menutupi "
                    "seluruh permukaan dengan corak lembut tanpa detail tajam, dan itu mudah ditiru dengan fungsi "
                    "halus seperti ini.",
            uv="Pita awan sejajar garis lintang, jadi di tekstur 2D tampak sebagai garis mendatar (V konstan). Pada "
               "bola, garis itu menjadi lingkaran lintang yang mengelilingi planet.",
            coba="Tekan M sampai mode UV (checker): kotak-kotak tampak melengkung mengikuti bola dan menyempit di "
                 "dekat kutub. Pusaran awan hanya ada di mode Tekstur, sedangkan mode UV hanya menunjukkan letak "
                 "koordinatnya.")),
    "earth": dict(
        name="Bumi", color=(60, 130, 230), tex=tex_earth, mat=_m(0.70, 0.12, 0.75, 0.0, 0.0), ref="Batu",
        textype="Prosedural (noise daratan, es kutub, awan)",
        info=dict(
            warna="Dominan biru karena sekitar 70% permukaannya lautan; daratan hijau-cokelat, kutub putih (es), dan "
                  "awan putih. Warna dasar biru (B tinggi) dipakai untuk mode Polos, sisanya ditambah lewat tekstur.",
            grad="Ada tiga campuran warna: lautan dalam ke dangkal (biru tua ke biru muda), daratan hijau ke cokelat, "
                 "dan awan yang dicampur putih dengan blending (mirip alpha). Awan menunjukkan prinsip transparansi "
                 "pada slide atribut warna.",
            mat="Dinilai Batu hanya sebagai analogi: bagian padatnya (daratan) kasar dan doff (roughness {r}, "
                "specular {s}). Lautan aslinya mengilap, tetapi material di sini satu per objek. Perbedaan lautan, "
                "daratan, dan awan datang dari tekstur; ini contoh membedakan material dan tekstur.",
            tekstur="Prosedural, tiga lapis noise: daratan (noise melewati ambang), es kutub (lintang tinggi dengan "
                    "tepi bergelombang), dan awan (noise lain yang dicampur putih). Satu tekstur menyimpan banyak "
                    "'bahan' visual sekaligus.",
            uv="Es kutub tampak sebagai pita lebar di tepi atas dan bawah tekstur 2D, padahal pada bola hanya tutup "
               "kecil di kutub. Itu distorsi UV: makin dekat kutub, makin banyak texel yang 'diperas' menjadi satu "
               "titik.",
            coba="Tekan M: mode Polos hanya satu warna biru (warna objek); mode Tekstur menambah daratan, es, dan "
                 "awan. Material tetap sama (Batu), jadi yang berubah murni tekstur.")),
    "moon": dict(
        name="Bulan", color=(185, 185, 190), tex=tex_moon, mat=_m(0.70, 0.08, 0.92, 0.0, 0.0), ref="Batu",
        textype="Prosedural (noise + kawah + maria)",
        info=dict(
            warna="Abu-abu netral karena batuan dan debu tanpa atmosfer. S hampir nol berarti nilai R, G, B hampir "
                  "sama; itu ciri warna abu-abu pada model RGB maupun HSV.",
            grad="Abu terang dan abu gelap dicampur lewat interpolasi dengan t dari noise. Daerah gelap yang luas "
                 "(maria) memakai interpolasi ke warna lebih gelap setelah noise melewati ambang, jadi peralihan di "
                 "tepinya halus.",
            mat="Dinilai Batu: permukaan berdebu dan berkawah, hampir tanpa kilau (roughness {r}, specular {s}). Ini "
                "paling mendekati contoh batu di materi. Kawah dan daerah gelap berasal dari tekstur.",
            tekstur="Prosedural: kawah dari lingkaran acak plus daerah gelap (maria) yang muncul saat noise "
                    "frekuensi rendah melewati ambang. Dibuat mirip Merkurius tetapi lebih terang dan ada maria, "
                    "supaya dua benda berlabel Batu ini bisa dibandingkan.",
            uv="Maria berupa bercak besar di tekstur 2D. Saat diputar ke tepi bola, bentuknya menyempit karena "
               "permukaan bola miring terhadap pandangan; mode UV (checker) menunjukkan efek yang sama pada "
               "kotak-kotaknya.",
            coba="Bandingkan dengan Merkurius: material sama-sama Batu (roughness tinggi), tetapi teksturnya berbeda "
                 "sehingga tampilannya berbeda. Tekan M untuk melihat bahwa kawah dan maria hanya muncul di mode "
                 "Tekstur.")),
    "mars": dict(
        name="Mars", color=(205, 90, 55), tex=tex_mars, mat=_m(0.75, 0.08, 0.85, 0.0, 0.0), ref="Batu",
        textype="Prosedural (noise bercak + tutup kutub)",
        info=dict(
            warna="Merah-jingga karena debu dan tanah kaya besi oksida (karat). Kanal R jauh di atas G dan B, dan "
                  "pada CMYK nilai K kecil karena warnanya cerah.",
            grad="Tanah merah dan bercak cokelat gelap dicampur dengan interpolasi (t dari noise). Tutup es di kutub "
                 "utara dicampur putih dengan tepi bergelombang, jadi peralihan merah ke putih bukan garis lurus.",
            mat="Dinilai Batu: tanah dan batuan berdebu yang kasar dan doff (roughness {r}, specular {s}). Warna "
                "merah dan tutup es adalah tekstur; material hanya mengatur seberapa kasar dan mengilap "
                "permukaannya.",
            tekstur="Prosedural: noise untuk bercak gelap, dan batas kutub utara ditentukan oleh lintang tinggi "
                    "dengan tepi digoyang noise. Dua aturan itu sudah cukup membentuk gambaran Mars tanpa memakai "
                    "foto.",
            uv="Tutup es kutub utara muncul sebagai pita putih di tepi atas tekstur 2D (V mendekati 1). Pada bola, "
               "pita itu mengecil menjadi tutup bundar di puncak: contoh nyata distorsi UV di kutub.",
            coba="Cari tutup putih di bagian atas bola, lalu lihat letaknya pada gambar tekstur 2D di kiri (tepi "
                 "atas). Tekan M ke mode UV dan perhatikan kotak-kotak yang merapat di dekat kutub.")),
    "jupiter": dict(
        name="Jupiter", color=(215, 165, 120), tex=tex_jupiter, mat=_m(0.65, 0.15, 0.60, 0.0, 0.0), ref="Kayu",
        textype="Prosedural (pita sinus + bintik merah)", spot=(0.8, -0.3),
        info=dict(
            warna="Cokelat-krem berlapis karena awan amonia dan senyawa lain membentuk pita terang dan gelap. S dan V "
                  "sedang; bintik merah memakai warna yang lebih jenuh.",
            grad="Jupiter memakai linear gradient berulang: cokelat gelap dan krem terang dicampur dengan t dari sinus "
                 "lintang, jadi warna berubah bertahap searah utara-selatan dan berulang menjadi pita. Bintik merah "
                 "memakai radial gradient dari pusat bintik.",
            mat="Dinilai Kayu sebagai analogi tampilan: pita cokelat-krem berlapis mirip serat kayu, dengan permukaan "
                "semi-kasar dan doff (roughness {r}, specular {s} rendah). Planetnya gas, jadi ini murni kemiripan "
                "visual, bukan bahan.",
            tekstur="Prosedural: pita = sinus terhadap lintang yang dibelokkan noise, bintik merah = satu titik pada "
                    "bola. Pola garis sejajar lintang mudah dirumuskan, jadi tidak perlu gambar; hasilnya juga mirip "
                    "pola serat pada tekstur kayu.",
            uv="Bintik merah berada di sekitar (u, v) = ({spot_u:.2f}, {spot_v:.2f}) pada tekstur 2D. Pita-pitanya "
               "menjadi garis mendatar karena V konstan sepanjang lintang; hanya bintik yang punya posisi U tertentu.",
            coba="Perhatikan bintik merah pada gambar tekstur 2D, lalu cari di bola saat berputar: ia tepat di tengah "
                 "ketika garis merah mendekati u = {spot_u:.2f}. Tekan M untuk membandingkan dengan dan tanpa "
                 "tekstur.")),
    "saturn": dict(
        name="Saturnus", color=(230, 205, 150), tex=tex_saturn, mat=_m(0.65, 0.15, 0.55, 0.0, 0.0), ref="Kayu",
        textype="Prosedural (pita sinus + noise)",
        info=dict(
            warna="Krem keemasan pucat karena awan amonia di bagian atas atmosfernya. Pitanya lebih samar daripada "
                  "Jupiter, jadi S rendah-sedang dan V tinggi (terang dan pucat).",
            grad="Seperti Jupiter tetapi gradiennya lebih lembut: dua warna krem dicampur dengan t dari sinus lintang. "
                 "Cincin memakai prinsip lain, yaitu transparansi (alpha sedikit di bawah 1) agar sebagian bola tetap "
                 "terlihat di baliknya.",
            mat="Dinilai Kayu: pita krem-keemasan berlapis mirip serat kayu muda, permukaan doff semi-kasar "
                "(roughness {r}, specular {s}). Seperti Jupiter, ini analogi tampilan, bukan bahan. Cincinnya "
                "objek terpisah dengan sifat berbeda.",
            tekstur="Prosedural: pita sinus yang lebih lembut daripada Jupiter, tanpa bintik. Cincin bukan bagian "
                    "tekstur bola: ia digambar terpisah sebagai dua setengah elips (belakang dan depan planet), "
                    "sehingga urutan layer (Z-order) menentukan mana yang terlihat.",
            uv="Pita sejajar lintang menjadi garis mendatar pada tekstur 2D tanpa fitur di satu posisi U tertentu, "
               "jadi seam di u = 0 / 1 hampir tidak terlihat. Cincin tidak ikut dipetakan UV.",
            coba="Tekan M ke mode UV: kotak-kotak mengikuti lengkung bola. Lalu lihat di animasi utama bagaimana "
                 "cincin lewat di belakang dan depan planet; itu contoh Z-order, bukan texture mapping.")),
    "uranus": dict(
        name="Uranus", color=(140, 220, 225), tex=tex_uranus, mat=_m(0.60, 0.50, 0.35, 0.0, 0.0), ref="Plastik",
        textype="Prosedural (pita samar + kutub terang)",
        info=dict(
            warna="Biru kehijauan pucat (cyan) karena gas metana di atmosfernya menyerap cahaya merah, sehingga yang "
                  "dipantulkan terutama hijau dan biru. Pada RGB, R paling rendah sedangkan G dan B tinggi.",
            grad="Gradasi sangat halus: dua nuansa cyan dicampur dengan t dari sinus lintang beramplitudo kecil, "
                 "ditambah sedikit noise dan kutub yang lebih terang. Karena itu tampak hampir polos.",
            mat="Dinilai Plastik: permukaan halus, rata, dan sedikit mengilap (roughness {r}, specular {s}), tanpa "
                "kawah atau tonjolan kasar. Seperti bola plastik di materi, kilaunya tampak sebagai titik terang "
                "di sisi yang menghadap cahaya.",
            tekstur="Prosedural dengan sedikit variasi: pita samar dan kutub lebih terang. Dipilih begitu karena "
                    "atmosfer Uranus memang nyaris tanpa fitur, jadi tekstur yang halus lebih tepat daripada "
                    "menambah detail buatan.",
            uv="Hampir tidak ada fitur yang bisa dilacak di tekstur 2D, jadi putaran bola sulit dilihat. Mode UV "
               "(checker) membantu: kotak-kotaknya yang bergerak, bukan teksturnya.",
            coba="Tekan M ke mode UV (checker): karena tekstur Uranus nyaris polos, kotak-kotak adalah satu-satunya "
                 "petunjuk bahwa bola berputar. Ini menunjukkan fungsi checker untuk memeriksa pemetaan UV.")),
    "neptune": dict(
        name="Neptunus", color=(70, 100, 230), tex=tex_neptune, mat=_m(0.60, 0.55, 0.30, 0.0, 0.0), ref="Plastik",
        textype="Prosedural (pita sinus + bintik gelap)", spot=(-1.2, 0.2),
        info=dict(
            warna="Biru pekat karena metana menyerap cahaya merah (seperti Uranus), dan ada komponen lain di "
                  "atmosfer yang membuat birunya lebih pekat. Di HSV, S tinggi menandakan warna yang jenuh.",
            grad="Biru tua dan biru terang dicampur dengan t dari sinus lintang, membentuk pita samar. Bintik "
                 "gelapnya memakai radial gradient: paling gelap di pusat bintik dan memudar ke tepi.",
            mat="Dinilai Plastik: halus dan sedikit mengilap (roughness {r}). Seperti Uranus, tetapi specular dibuat "
                "sedikit lebih tinggi ({s}) agar kilau terlihat jelas di atas warna biru yang gelap.",
            tekstur="Prosedural: pita sinus biru dan satu bintik gelap yang ditempatkan di arah tetap pada bola. "
                    "Bintik itu dipakai untuk menunjukkan bagaimana satu titik pada tekstur 2D menjadi satu titik "
                    "pada bola.",
            uv="Bintik gelap berada di sekitar (u, v) = ({spot_u:.2f}, {spot_v:.2f}) pada tekstur 2D. Cari titik itu "
               "pada gambar di kiri, lalu lihat kapan ia melewati garis merah (pusat bola).",
            coba="Cocokkan posisi bintik gelap di tekstur 2D dengan di bola: saat garis merah mendekati "
                 "u = {spot_u:.2f}, bintik berada di tengah bola. Itu inti texture mapping: pasangan (u, v) "
                 "menentukan warna piksel.")),
}

# material rujukan (tabel "Karakteristik Utama" pada materi)
REFS = [
    ("Plastik", (205, 40, 40), _m(0.60, 0.50, 0.35, 0.0, 0.0), "Roughness 0.2-0.5, Metallic 0.0"),
    ("Logam", (190, 195, 205), _m(0.15, 0.90, 0.15, 1.0, 0.0), "Roughness 0.0-0.3, Metallic 1.0"),
    ("Kaca", (205, 228, 242), _m(0.15, 0.90, 0.05, 0.0, 0.85), "Roughness 0.0-0.1, Transparency 0.7-1.0"),
    ("Kayu", (170, 110, 60), _m(0.60, 0.15, 0.65, 0.0, 0.0), "Roughness 0.5-0.8, Metallic 0.0"),
    ("Batu", (140, 140, 140), _m(0.60, 0.15, 0.85, 0.0, 0.0), "Roughness 0.7-1.0, Metallic 0.0"),
]


# ------------------------------------------------------------- texture & bola
_TEX_CACHE = {}


def get_texture(key):
    """Buat texture image 2D (u,v) dari fungsi prosedural; hasilnya di-cache."""
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    fn = BODIES[key]["tex"]
    lon_sc = [((tx + 0.5) / TEX_W - 0.5) * 2 * math.pi for tx in range(TEX_W)]
    sin_l = [math.sin(a) for a in lon_sc]
    cos_l = [math.cos(a) for a in lon_sc]
    rows, buf = [], bytearray(TEX_W * TEX_H * 3)
    for ty in range(TEX_H):
        v = 1 - (ty + 0.5) / TEX_H  # v = 1 di atas
        lat = (v - 0.5) * math.pi
        cl, y = math.cos(lat), math.sin(lat)
        row = []
        for tx in range(TEX_W):
            c = fn(cl * sin_l[tx], y, cl * cos_l[tx])
            c = (min(255, int(c[0])), min(255, int(c[1])), min(255, int(c[2])))
            row.append(c)
            i = (ty * TEX_W + tx) * 3
            buf[i], buf[i + 1], buf[i + 2] = c
        rows.append(row)
    surf = pygame.image.frombuffer(bytes(buf), (TEX_W, TEX_H), "RGB").convert()
    _TEX_CACHE[key] = {"rows": rows, "surf": surf}
    return _TEX_CACHE[key]


_TABLE = []


def _norm(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def sphere_table():
    """Data per piksel bola (dihitung sekali): posisi buffer, u0, ty, N.L, N.H, nz, alpha."""
    if _TABLE:
        return _TABLE
    D = SPH_D
    R = D / 2
    L = _norm((-0.5, -0.5, 0.7))
    Hh = _norm((L[0], L[1], L[2] + 1))
    for py in range(D):
        for px in range(D):
            dx, dy = (px + 0.5 - R) / R, (py + 0.5 - R) / R
            d2 = dx * dx + dy * dy
            if d2 >= 1:
                continue
            d = math.sqrt(d2)
            nz = math.sqrt(1 - d2)
            alpha = int(255 * min(1.0, (1 - d) * R))
            nl = max(0.0, dx * L[0] + dy * L[1] + nz * L[2])
            nh = max(0.0, dx * Hh[0] + dy * Hh[1] + nz * Hh[2])
            u0 = 0.5 + math.atan2(dx, nz) / (2 * math.pi)  # koordinat U (sebelum diputar)
            v = 0.5 + math.asin(-dy) / math.pi  # koordinat V (1 = atas)
            ty = min(TEX_H - 1, int((1 - v) * TEX_H))
            _TABLE.append(((py * D + px) * 4, u0, ty, nl, int(nh * 255), nz, alpha, v))
    return _TABLE


_FRAMES = {}


def render_sphere(key, mode, step):
    """mode 0 = polos (warna dasar), 1 = checker UV, 2 = tekstur. Texture mapping: (u,v) -> texel."""
    ck = (key, mode, step)
    if ck in _FRAMES:
        return _FRAMES[ck]
    body = BODIES[key]
    mat = body["mat"]
    rows = get_texture(key)["rows"]
    table = sphere_table()
    off = step / SPH_STEPS
    br, bg_, bb = body["color"]
    shin = max(2.0, (1 - mat["roughness"]) ** 2 * 150 + 2)
    lut = [255 * (i / 255) ** shin for i in range(256)]
    kd = min(1.0, mat["diffuse"] * 1.2)
    ks = mat["specular"] * 0.9
    emissive = mat["emissive"]
    buf = bytearray(SPH_D * SPH_D * 4)
    for i, u0, ty, nl, nh, nz, alpha, v in table:
        u = u0 + off
        u -= int(u)
        if mode == 2:
            r, g, b = rows[ty][int(u * TEX_W)]
        elif mode == 1:
            if (int(u * 16) + int(v * 8)) & 1:
                r, g, b = 225, 228, 240
            else:
                r, g, b = 50, 62, 110
        else:
            r, g, b = br, bg_, bb
        if emissive:
            k = 0.75 + 0.25 * nz
            sp = 0.0
        else:
            k = 0.18 + kd * nl
            sp = ks * lut[nh]
        buf[i] = min(255, int(r * k + sp))
        buf[i + 1] = min(255, int(g * k + sp))
        buf[i + 2] = min(255, int(b * k + sp))
        buf[i + 3] = alpha
    surf = pygame.image.frombuffer(bytes(buf), (SPH_D, SPH_D), "RGBA").convert_alpha()
    _FRAMES[ck] = surf
    return surf


_REF_SPH = {}


def material_sphere(name, base, m, D=84):
    """Bola contoh material (Phong sederhana + pantulan lingkungan untuk logam + alpha untuk kaca)."""
    if name in _REF_SPH:
        return _REF_SPH[name]
    R = D / 2
    L = _norm((-0.5, -0.5, 0.7))
    Hh = _norm((L[0], L[1], L[2] + 1))
    shin = max(2.0, (1 - m["roughness"]) ** 2 * 150 + 2)
    buf = bytearray(D * D * 4)
    for py in range(D):
        for px in range(D):
            dx, dy = (px + 0.5 - R) / R, (py + 0.5 - R) / R
            d2 = dx * dx + dy * dy
            if d2 >= 1:
                continue
            d = math.sqrt(d2)
            nz = math.sqrt(1 - d2)
            edge = min(1.0, (1 - d) * R)
            nl = max(0.0, dx * L[0] + dy * L[1] + nz * L[2])
            nh = max(0.0, dx * Hh[0] + dy * Hh[1] + nz * Hh[2])
            k = (0.18 + min(1.0, m["diffuse"] * 1.2) * nl) * (1 - m["metallic"])
            col = [c * k for c in base]
            if m["metallic"] > 0:  # pantulan lingkungan: langit di atas, tanah gelap di bawah
                r_up = -(2 * nz * dy)
                env = mixc((215, 228, 245), (110, 140, 190), r_up) if r_up > 0 else mixc((70, 75, 85), (25, 28, 34), -r_up)
                col = [env[i] * base[i] / 255 * m["metallic"] + col[i] for i in range(3)]
            sp = m["specular"] * 255 * (nh ** shin)
            alpha = 255
            if m["transparency"] > 0:
                alpha = min(255, int(255 * (0.16 + (1 - nz) ** 1.6 * 0.8) + sp))
            i = (py * D + px) * 4
            buf[i] = min(255, int(col[0] + sp))
            buf[i + 1] = min(255, int(col[1] + sp))
            buf[i + 2] = min(255, int(col[2] + sp))
            buf[i + 3] = int(alpha * edge)
    surf = pygame.image.frombuffer(bytes(buf), (D, D), "RGBA").convert_alpha()
    _REF_SPH[name] = surf
    return surf


# ---------------------------------------------------------------------- konversi warna
def to_cmyk(r, g, b):
    r, g, b = r / 255, g / 255, b / 255
    k = 1 - max(r, g, b)
    if k >= 1:
        return 0.0, 0.0, 0.0, 1.0
    return (1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k


def hue_name(h):
    for lim, nm in ((15, "merah"), (45, "jingga"), (70, "kuning"), (165, "hijau"), (200, "cyan"),
                    (260, "biru"), (290, "ungu"), (345, "magenta"), (361, "merah")):
        if h < lim:
            return nm


def color_analysis(rgb):
    """Kalimat analisis warna yang dihitung dari nilai warna dasar benda."""
    r, g, b = rgb
    h, sa, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    mx = max(rgb)
    if mx - min(rgb) < 15:
        dom = "kanal R, G, B hampir sama (abu-abu)"
    else:
        dom = "kanal " + " dan ".join(n for n, c in zip("RGB", rgb) if c >= mx - 6) + " paling besar"
    val = "terang" if v >= 0.7 else ("sedang" if v >= 0.45 else "gelap")
    if sa < 0.15:
        hsv = f"Di HSV: S = {sa:.2f} (sangat rendah, jadi hue hampir tak berpengaruh), V = {v:.2f} ({val})."
    else:
        sat = "pekat" if sa >= 0.5 else "agak pudar"
        hsv = f"Di HSV: hue {h * 360:.0f}° ({hue_name(h * 360)}), S = {sa:.2f} ({sat}), V = {v:.2f} ({val})."
    return f"Dalam angka: RGB({r}, {g}, {b}), {dom}. {hsv}"


def tile_pattern(w, h):
    """Contoh pola (pattern texture): dinding bata."""
    s = pygame.Surface((w, h))
    s.fill((210, 200, 190))
    bh, bw = 14, 34
    for row in range(h // bh + 1):
        off = (bw // 2) if row % 2 else 0
        for col in range(-1, w // bw + 2):
            pygame.draw.rect(s, (178, 74, 52), (col * bw + off + 2, row * bh + 2, bw - 3, bh - 3))
    return s


def noise_thumb(w, h):
    """Contoh tekstur prosedural: awan (noise)."""
    buf = bytearray(w * h * 3)
    for y in range(h):
        for x in range(w):
            wx = x / 26 + 0.9 * n3(y / 17, x / 19, 1.0, 0.0)  # domain warp agar tidak berpola garis
            wy = y / 26 + 0.9 * n3(x / 21, y / 15, 2.0, 1.3)
            v = int(clamp(fbm(wx, wy, 0.5, 1.6, 2) * 0.6 + 0.5) * 255)
            i = (y * w + x) * 3
            buf[i] = buf[i + 1] = buf[i + 2] = v
    return pygame.image.frombuffer(bytes(buf), (w, h), "RGB").convert()


def sky_thumb(w, h):
    """Contoh tekstur lingkungan: panorama langit dan tanah."""
    s = pygame.Surface((w, h))
    hz = int(h * 0.6)
    for y in range(h):
        c = mixc((70, 130, 225), (200, 225, 250), y / hz) if y < hz else mixc((90, 120, 60), (50, 80, 40), (y - hz) / (h - hz))
        pygame.draw.line(s, [int(v) for v in c], (0, y), (w, y))
    for cx, cy, r in ((30, 24, 12), (44, 20, 15), (60, 25, 11), (118, 34, 13), (134, 30, 10)):
        pygame.draw.circle(s, (250, 250, 255), (cx, cy), r)
    pygame.draw.circle(s, (255, 235, 130), (96, 16), 9)
    return s


_THUMBS = {}


# ===================================================================== PANEL
class Panel:
    CW, CH = 788, 670
    TABS = ["1 Warna", "2 Gradient", "3 Material", "4 Tekstur", "5 UV Map", "6 Praktikum"]
    MODES = ["Polos", "UV (checker)", "Tekstur"]
    STRIP = (370, 185)

    def __init__(self, key, backdrop, size):
        self.key = key
        self.body = BODIES[key]
        self.backdrop = backdrop
        w, h = size
        self.card = pygame.Rect((w - 1260) // 2, (h - 770) // 2, 1260, 770)
        self.f = fonts()
        self.tab = 0
        self.mode = 2
        self.tick = 0
        self.cache = {}
        self.tex = get_texture(key)
        strip = pygame.transform.scale(self.tex["surf"], self.STRIP)
        for i in range(1, 8):  # garis bantu koordinat U
            x = i * self.STRIP[0] // 8
            pygame.draw.line(strip, (255, 255, 255), (x, 0), (x, self.STRIP[1]), 1)
        for i in range(1, 4):  # garis bantu koordinat V
            y = i * self.STRIP[1] // 4
            pygame.draw.line(strip, (255, 255, 255), (0, y), (self.STRIP[0], y), 1)
        strip.set_alpha(255)
        self.strip = strip
        self.hit_tabs, self.hit_modes = [], []
        self.hit_close = pygame.Rect(0, 0, 0, 0)

    # ------------------------------------------------------------- interaksi
    def handle(self, e):
        """Kembalikan False jika panel harus ditutup."""
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                return False
            if pygame.K_1 <= e.key <= pygame.K_6:
                self.tab = e.key - pygame.K_1
            elif e.key == pygame.K_RIGHT:
                self.tab = (self.tab + 1) % len(self.TABS)
            elif e.key == pygame.K_LEFT:
                self.tab = (self.tab - 1) % len(self.TABS)
            elif e.key == pygame.K_m:
                self.mode = (self.mode + 1) % 3
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if self.hit_close.collidepoint(e.pos) or not self.card.collidepoint(e.pos):
                return False
            for i, r in enumerate(self.hit_tabs):
                if r.collidepoint(e.pos):
                    self.tab = i
            for i, r in enumerate(self.hit_modes):
                if r.collidepoint(e.pos):
                    self.mode = i
        return True

    def why(self, field):
        """Teks khusus benda langit ini; {r}, {s}, {d}, {spot_u}, {spot_v} diisi dari datanya."""
        b = self.body
        m = b["mat"]
        vals = dict(r=f"{m['roughness']:.2f}", s=f"{m['specular']:.2f}", d=f"{m['diffuse']:.2f}")
        if "spot" in b:
            vals["spot_u"] = 0.5 + b["spot"][0] / (2 * math.pi)
            vals["spot_v"] = 0.5 + b["spot"][1] / math.pi
        return b["info"][field].format(**vals)

    def callout(self, s, y, title, text, x=0, w=None, color=GREEN):
        """Kotak penjelasan khusus benda langit. Mengembalikan y di bawah kotak."""
        f = self.f
        w = w or self.CW
        lines = wrap(f["small"], text, w - 30)
        lh = f["small"].get_linesize() + 1
        h = 36 + len(lines) * lh + 6
        pygame.draw.rect(s, (22, 50, 62), (x, y, w, h), border_radius=10)
        pygame.draw.rect(s, color, (x, y, 5, h), border_top_left_radius=10, border_bottom_left_radius=10)
        put(s, f["smallb"], title, x + 16, y + 8, color)
        yy = y + 30
        for ln in lines:
            put(s, f["small"], ln, x + 16, yy, TXT)
            yy += lh
        return y + h

    def frame(self, mode, step):
        return render_sphere(self.key, mode, step)

    # ----------------------------------------------------------------- gambar
    def draw(self, surf):
        self.tick += 1
        step = (self.tick // 8) % SPH_STEPS
        surf.blit(self.backdrop, (0, 0))
        c = self.card
        pygame.draw.rect(surf, CARD, c, border_radius=18)
        pygame.draw.rect(surf, LINE, c, 2, border_radius=18)
        ox, oy = c.x, c.y
        self.draw_left(surf, ox, oy, step)
        pygame.draw.line(surf, LINE, (ox + 424, oy + 24), (ox + 424, oy + c.h - 24), 1)
        self.draw_tabs(surf, ox, oy)
        surf.blit(self.static(self.tab), (ox + 448, oy + 80))
        if self.tab == 4:
            self.draw_uv_live(surf, ox + 448, oy + 80, step)
        self.hit_close = pygame.Rect(c.right - 48, c.y + 4, 34, 24)
        pygame.draw.rect(surf, BOX2, self.hit_close, border_radius=6)
        put(surf, self.f["smallb"], "X", self.hit_close.x + 12, self.hit_close.y + 3, TXT)

    def draw_tabs(self, surf, ox, oy):
        self.hit_tabs = []
        for i, name in enumerate(self.TABS):
            r = pygame.Rect(ox + 448 + i * 132, oy + 32, 126, 38)
            self.hit_tabs.append(r)
            on = i == self.tab
            pygame.draw.rect(surf, BLUE if on else BOX, r, border_radius=10)
            img = self.f["smallb"].render(name, True, (10, 20, 40) if on else TXT)
            surf.blit(img, (r.centerx - img.get_width() // 2, r.centery - img.get_height() // 2))

    def draw_left(self, surf, ox, oy, step):
        f, b = self.f, self.body
        put(surf, f["title"], b["name"], ox + 24, oy + 20)
        if b["ref"]:
            sub = f"Kesan material: {b['ref']}   |   Tekstur: prosedural"
        else:
            sub = "Di luar tabel material (emissive)   |   Tekstur: prosedural"
        put(surf, f["smallb"], sub, ox + 24, oy + 62, GREEN)
        plate = pygame.Rect(ox + 24, oy + 86, 380, 226)
        box(surf, plate, BOX, 14)
        sph = self.frame(self.mode, step)
        surf.blit(sph, (plate.centerx - SPH_D // 2, plate.centery - SPH_D // 2))
        self.hit_modes = []
        for i, name in enumerate(self.MODES):
            r = pygame.Rect(ox + 24 + i * 131, oy + 322, 118, 32)
            self.hit_modes.append(r)
            on = i == self.mode
            pygame.draw.rect(surf, YEL if on else BOX, r, border_radius=9)
            img = f["smallb"].render(name, True, (30, 25, 5) if on else TXT)
            surf.blit(img, (r.centerx - img.get_width() // 2, r.centery - img.get_height() // 2))
        put(surf, f["smallb"], "Texture image 2D (sumbu U mendatar, V tegak)", ox + 24, oy + 366, YEL)
        sx, sy = ox + 24, oy + 388
        surf.blit(self.strip, (sx, sy))
        pygame.draw.rect(surf, LINE, (sx, sy, *self.STRIP), 1)
        uc = (0.5 + step / SPH_STEPS) % 1
        draw_uv_marker(surf, pygame.Rect(sx, sy, *self.STRIP), uc)
        put(surf, f["tiny"], "U = 0", sx, sy + self.STRIP[1] + 3, DIM)
        put(surf, f["tiny"], "U = 1", sx + self.STRIP[0] - 34, sy + self.STRIP[1] + 3, DIM)
        r, g, bl = b["color"]
        put(surf, f["small"], f"Titik pusat bola: u = {uc:.3f}, v = 0.500", ox + 24, oy + 606, TXT)
        put(surf, f["small"], f"Warna dasar: RGB({r}, {g}, {bl})   HEX #{r:02X}{g:02X}{bl:02X}", ox + 24, oy + 628, TXT)
        pygame.draw.rect(surf, (r, g, bl), (ox + 24, oy + 654, 26, 18), border_radius=4)
        put(surf, f["tiny"], "Tombol: 1-6 pindah tab | M ganti tampilan | ESC tutup", ox + 58, oy + 656, DIM)

    def static(self, tab):
        if tab not in self.cache:
            s = pygame.Surface((self.CW, self.CH), pygame.SRCALPHA)
            [self.t_warna, self.t_gradient, self.t_material, self.t_tekstur, self.t_uv, self.t_praktikum][tab](s)
            self.cache[tab] = s
        return self.cache[tab]

    # =============================================================== TAB 1
    def t_warna(self, s):
        f, CW = self.f, self.CW
        b = self.body
        r, g, bl = b["color"]
        put(s, f["h2"], "Review Model Warna Digital", 0, 0, YEL)
        y = text_block(s, f["small"], "Model warna adalah cara merepresentasikan warna dalam bentuk numerik di komputer "
                       "untuk ditampilkan, dicetak, maupun dimanipulasi dalam aplikasi grafika komputer.", 0, 28, CW, TXT, 0)
        y = self.callout(s, y + 6, f"Khusus {b['name']}: kenapa warnanya begini?",
                         self.why("warna") + " " + color_analysis(b["color"])) + 8
        cw = (CW - 32) // 3
        cmyk = to_cmyk(r, g, bl)
        h, sa, v = colorsys.rgb_to_hsv(r / 255, g / 255, bl / 255)
        hue_c = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h, 1, 1))
        cards = [
            ("RGB", "(Additive Color)", (40, 110, 230),
             [("R", r / 255, f"{r}  ({r / 255:.0%})", (230, 60, 60)), ("G", g / 255, f"{g}  ({g / 255:.0%})", (60, 200, 90)),
              ("B", bl / 255, f"{bl}  ({bl / 255:.0%})", (70, 120, 240))],
             "Berbasis cahaya (ditambahkan), umum dipakai pada layar digital."),
            ("CMYK", "(Subtractive Color)", (200, 50, 140),
             [("C", cmyk[0], f"{cmyk[0]:.0%}", (0, 190, 230)), ("M", cmyk[1], f"{cmyk[1]:.0%}", (230, 50, 170)),
              ("Y", cmyk[2], f"{cmyk[2]:.0%}", (240, 210, 40)), ("K", cmyk[3], f"{cmyk[3]:.0%}", (140, 140, 140))],
             "Berbasis tinta (dikurangi), dipakai dalam proses pencetakan."),
            ("HSV", "(Perceptual Color)", (110, 80, 200),
             [("H", h, f"{h * 360:.0f}°", hue_c), ("S", sa, f"{sa:.2f}", (150, 150, 255)),
              ("V", v, f"{v:.2f}", (205, 205, 205))],
             "Berbasis persepsi manusia, memudahkan pemilihan dan pengaturan warna."),
        ]
        for i, (title, sub, col, rows, desc) in enumerate(cards):
            x = i * (cw + 16)
            box(s, (x, y, cw, 204), BOX, 12)
            pygame.draw.rect(s, col, (x, y, cw, 44), border_top_left_radius=12, border_top_right_radius=12)
            put(s, f["h3"], title, x + 12, y + 4, (255, 255, 255))
            put(s, f["tiny"], sub, x + 12, y + 26, (235, 235, 255))
            for j, (lab, frac, txt, c) in enumerate(rows):
                yy = y + 52 + j * 27
                pygame.draw.rect(s, c, (x + 12, yy, 22, 22), border_radius=5)
                put(s, f["smallb"], lab, x + 17, yy + 3, (15, 15, 25))
                bar(s, x + 42, yy + 4, cw - 150, 14, frac, c)
                put(s, f["small"], txt, x + 42 + cw - 150 + 6, yy + 2, TXT)
            text_block(s, f["small"], desc, x + 12, y + 52 + len(rows) * 27 + 2, cw - 24, DIM, 0)
        y += 212
        cols = [118, (CW - 118) // 3, (CW - 118) // 3, CW - 118 - 2 * ((CW - 118) // 3)]
        head = ["Aspek", "RGB", "CMYK", "HSV"]
        hcol = [(50, 70, 130), (40, 110, 230), (200, 50, 140), (110, 80, 200)]
        data = [("Komponen", "R, G, B", "C, M, Y, K", "H, S, V"),
                ("Prinsip", "Additive (cahaya)", "Subtractive (tinta)", "Perseptual (warna)"),
                ("Rentang umum", "0 - 255 (8 bit)", "0 - 100%", "H: 0 - 360°, S dan V: 0 - 1"),
                ("Penggunaan", "Layar digital (monitor, web, animasi)", "Pencetakan (printer, desain cetak)",
                 "Pemilihan dan pengaturan warna")]
        heights = [26, 26, 26, 38]
        x = 0
        for i, w in enumerate(cols):
            pygame.draw.rect(s, hcol[i], (x, y, w - 2, 26))
            put(s, f["smallb"], head[i], x + 8, y + 5, (255, 255, 255))
            x += w
        y += 28
        for ri, row in enumerate(data):
            x = 0
            for ci, w in enumerate(cols):
                pygame.draw.rect(s, BOX if ri % 2 == 0 else (36, 50, 92), (x, y, w - 2, heights[ri] - 2))
                text_block(s, f["small"], row[ci], x + 8, y + 3, w - 16, TXT if ci else YEL, 0)
                x += w
            y += heights[ri]
        y += 8
        put(s, f["h3"], "Penerapan dalam grafika komputer", 0, y, YEL)
        for j, t in enumerate(["Menentukan warna objek (garis, bidang, atau permukaan).",
                               "Memberikan efek warna, gradient, dan blending.",
                               "Menjadi dasar pemberian material dan tekstur pada objek."]):
            put(s, f["small"], "-  " + t, 12, y + 24 + j * 19, TXT)

    # =============================================================== TAB 2
    def t_gradient(self, s):
        f, CW = self.f, self.CW
        b = self.body
        col = b["color"]
        c_dark, c_light = mixc(col, (0, 0, 0), 0.55), mixc(col, (255, 255, 255), 0.5)
        put(s, f["h2"], "Warna sebagai Atribut Objek Grafis", 0, 0, YEL)
        y = text_block(s, f["small"], "Warna adalah atribut visual utama yang menentukan tampilan, karakter, dan kualitas "
                       "persepsi objek grafis.", 0, 28, CW, TXT, 0)
        y = self.callout(s, y + 6, f"Khusus {b['name']}: gradient apa yang dipakai?", self.why("grad")) + 8
        attrs = [("Warna Objek", "Warna dasar yang diberikan pada suatu objek grafis."),
                 ("Warna Permukaan", "Warna yang dipadukan pada permukaan objek, misalnya dengan gradient "
                                     "(perubahan halus antarwarna)."),
                 ("Transparansi (Alpha)", "Tingkat keterlihatan objek melalui nilai alpha dengan rentang 0 - 1."),
                 ("Konsistensi Visual", "Keselarasan warna dalam satu scene agar tampilan harmonis, jelas, "
                                        "dan mudah dipahami.")]
        bw = (CW - 14) // 2
        for i, (t, d) in enumerate(attrs):
            x, yy = (i % 2) * (bw + 14), y + (i // 2) * 66
            box(s, (x, yy, bw, 58), BOX, 10)
            put(s, f["smallb"], t, x + 12, yy + 5, BLUE)
            text_block(s, f["small"], d, x + 12, yy + 24, bw - 24, TXT, 0)
        y += 136
        put(s, f["h3"], "Color Interpolation dan Gradient", 0, y, YEL)
        y = text_block(s, f["small"], "Color interpolation adalah proses menghitung warna peralihan di antara dua atau lebih "
                       "warna. Gradient adalah perubahan warna bertahap (kontinu) pada suatu bidang.", 0, y + 24, CW, TXT, 0)
        box(s, (0, y + 4, 340, 32), BOX2, 8)
        put(s, f["bodyb"], "C(t) = (1 − t) · C1  +  t · C2     (0 ≤ t ≤ 1)", 12, y + 10, YEL)
        c1 = tuple(int(c) for c in c_dark)
        c2 = tuple(int(c) for c in c_light)
        put(s, f["small"], f"C1 = RGB{c1} (sisi gelap)", 356, y + 4, TXT)
        put(s, f["small"], f"C2 = RGB{c2} (sisi terang)", 356, y + 21, TXT)
        y += 44
        put(s, f["smallb"], "Interpolasi warna", 0, y, BLUE)
        for i in range(5):
            t = i / 4
            c = mixc(c_dark, c_light, t)
            x = i * 76
            pygame.draw.rect(s, [int(v) for v in c], (x, y + 20, 68, 36))
            put(s, f["tiny"], f"t = {t:.2f}", x + 6, y + 59, TXT)
            put(s, f["tiny"], f"{int(c[0])},{int(c[1])},{int(c[2])}", x + 1, y + 73, DIM)
        put(s, f["smallb"], "Linear gradient", 0, y + 94, BLUE)
        for x in range(378):
            c = mixc(c_dark, c_light, x / 377)
            pygame.draw.line(s, [int(v) for v in c], (x, y + 114), (x, y + 138))
        put(s, f["smallb"], "Radial gradient", 404, y, BLUE)
        D = 118
        buf = bytearray(D * D * 4)
        for py in range(D):
            for px in range(D):
                d = math.hypot(px + 0.5 - D / 2, py + 0.5 - D / 2) / (D / 2)
                if d < 1:
                    c = mixc(c_light, c_dark, d)
                    i = (py * D + px) * 4
                    buf[i], buf[i + 1], buf[i + 2], buf[i + 3] = int(c[0]), int(c[1]), int(c[2]), 255
        s.blit(pygame.image.frombuffer(bytes(buf), (D, D), "RGBA"), (404, y + 20))
        put(s, f["smallb"], "Transparansi (alpha)", 548, y, BLUE)
        chk = pygame.Surface((240, 96))
        for cy in range(0, 96, 12):
            for cx in range(0, 240, 12):
                chk.fill((70, 80, 110) if (cx // 12 + cy // 12) % 2 else (110, 120, 150), (cx, cy, 12, 12))
        s.blit(chk, (548, y + 20))
        for i, a in enumerate((1.0, 0.5, 0.2)):
            tmp = pygame.Surface((240, 96), pygame.SRCALPHA)
            pygame.draw.circle(tmp, (*col, int(255 * a)), (46 + i * 58, 48), 38)
            s.blit(tmp, (548, y + 20))
            put(s, f["tiny"], f"α = {a}", 548 + 24 + i * 58, y + 120, TXT)
        y += 150
        text_block(s, f["small"], "Penerapan: transisi warna pada objek dan latar (background), efek pencahayaan atau efek "
                   "visual yang halus, serta objek 2D/3D (sky, cahaya, material).", 0, y, CW, DIM, 0)

    # =============================================================== TAB 3
    def t_material(self, s):
        f, CW = self.f, self.CW
        b = self.body
        m = b["mat"]
        put(s, f["h2"], "Material pada Grafika Komputer", 0, 0, YEL)
        y = text_block(s, f["small"], "Material adalah kumpulan atribut visual yang mendefinisikan karakteristik permukaan "
                       "objek, yaitu bagaimana permukaan objek tampak dan berinteraksi dengan cahaya.", 0, 28, CW, TXT, 0)
        y += 6
        r, g, bl = b["color"]
        rows = [("Base Color", None, f"RGB({r}, {g}, {bl}): warna utama permukaan tanpa pengaruh pencahayaan."),
                ("Diffuse", m["diffuse"], "Seberapa banyak cahaya menyebar di permukaan (tampilan doff/matte)."),
                ("Specular", m["specular"], "Intensitas kilau pada permukaan akibat pantulan cahaya langsung."),
                ("Roughness", m["roughness"], "Tingkat kekasaran. Rendah: halus/mengilap, tinggi: kasar/doff."),
                ("Metallic", m["metallic"], "Sifat logam atau non-logam (0 sampai 1)."),
                ("Transparency", m["transparency"], "Tingkat keterlihatan objek, dinyatakan dengan alpha 0 - 1.")]
        for i, (lab, val, desc) in enumerate(rows):
            yy = y + i * 30
            box(s, (0, yy, CW, 27), BOX, 7)
            put(s, f["smallb"], lab, 10, yy + 5, BLUE)
            if val is None:
                pygame.draw.rect(s, (r, g, bl), (122, yy + 4, 60, 19), border_radius=4)
                put(s, f["small"], desc, 196, yy + 5, TXT)
            else:
                bar(s, 122, yy + 7, 60, 13, val, YEL)
                put(s, f["small"], f"{val:.2f}", 190, yy + 5, TXT)
                put(s, f["small"], desc, 232, yy + 5, TXT)
        y += 6 * 30 + 6
        if m["emissive"]:
            title = "Matahari: di luar tabel materi (emissive)"
        else:
            title = f"Khusus {b['name']}: kenapa dinilai {b['ref']}?"
        y = self.callout(s, y, title, self.why("mat")) + 8
        put(s, f["h3"], "Perbandingan Material Objek", 0, y, YEL)
        y += 26
        for i, (name, base, mm, lab) in enumerate(REFS):
            x = i * 158 + 8
            if name == b["ref"]:
                pygame.draw.rect(s, GREEN, (x - 4, y - 4, 150, 150), 2, border_radius=10)
            s.blit(material_sphere(name, base, mm), (x + 30, y))
            put(s, f["smallb"], name, x + 75 - f["smallb"].size(name)[0] // 2, y + 88, TXT)
            text_block(s, f["tiny"], lab, x + 2, y + 106, 140, DIM, 0)
        y += 154
        text_block(s, f["small"], "Inti pembahasan: material memberikan karakter visual pada permukaan objek, sehingga objek "
                   "yang sama dapat terlihat sangat berbeda tergantung material yang digunakan.", 0, y, CW, TXT, 0)

    # =============================================================== TAB 4
    def t_tekstur(self, s):
        f, CW = self.f, self.CW
        b = self.body
        put(s, f["h2"], "Mengenal Tekstur dan Texture Mapping", 0, 0, YEL)
        defs = [("Tekstur (Texture)", "Citra/gambar 2D yang berisi pola permukaan (misal: kayu, batu, kain, dinding)."),
                ("Texture Image", "File gambar yang digunakan sebagai tekstur (misal: JPG, PNG, BMP)."),
                ("Texture Mapping", "Proses memetakan texture image ke permukaan objek menggunakan koordinat tekstur (UV).")]
        y = 32
        for t, d in defs:
            put(s, f["bodyb"], t, 0, y, BLUE)
            y = text_block(s, f["small"], d, 0, y + 20, 440, TXT, 0) + 4
        sx = 488
        s.blit(pygame.transform.scale(self.tex["surf"], (300, 150)), (sx, 32))
        pygame.draw.rect(s, LINE, (sx, 32, 300, 150), 1)
        put(s, f["tiny"], f"Texture image 2D: {b['name']} ({TEX_W} x {TEX_H} piksel)", sx, 186, DIM)
        y = max(y, 206) + 4
        y = self.callout(s, y, f"Khusus {b['name']}: kenapa tekstur ini?",
                         self.why("tekstur") + f" Jenis: {b['textype']}.") + 8
        put(s, f["h3"], "Penerapan dalam grafika komputer", 0, y, YEL)
        items = ["Detail permukaan yang realistis", "Objek 3D: game, animasi, VR", "Menghemat kompleksitas geometri",
                 "Meningkatkan kualitas visual"]
        for i, t in enumerate(items):
            x = i * 198
            box(s, (x, y + 24, 190, 36), BOX, 9)
            text_block(s, f["small"], t, x + 8, y + 27, 176, TXT, 0)
        y += 70
        put(s, f["h2"], "Jenis dan Sumber Tekstur", 0, y, YEL)
        if not _THUMBS:
            _THUMBS["proc"] = noise_thumb(172, 92)
            _THUMBS["pat"] = tile_pattern(172, 92)
            _THUMBS["env"] = sky_thumb(172, 92)
        types = [("Image Texture", "(Tekstur Gambar)", "Tekstur berupa gambar 2D, misal foto kayu, batu, kain.",
                  pygame.transform.scale(self.tex["surf"], (172, 92)), "Dipakai: aset PNG animasi"),
                 ("Procedural", "(Tekstur Prosedural)", "Dihasilkan secara algoritmik, misal noise, marble, wood, cloud.",
                  _THUMBS["proc"], "Dipakai: tekstur pada panel ini"),
                 ("Pola (Pattern)", "(Pattern Texture)", "Pola berulang beraturan (tiling) seperti ubin, bata, atau kain.",
                  _THUMBS["pat"], "Contoh saja"),
                 ("Lingkungan", "(Environment Texture)", "Merepresentasikan lingkungan: skybox, HDRI, panorama 360.",
                  _THUMBS["env"], "Contoh saja")]
        y += 28
        cw = (CW - 3 * 12) // 4
        for i, (t, sub, d, img, tag) in enumerate(types):
            x = i * (cw + 12)
            box(s, (x, y, cw, 222), BOX, 10)
            s.blit(img, (x + (cw - 172) // 2, y + 8))
            put(s, f["bodyb"], t, x + 10, y + 106, BLUE)
            put(s, f["tiny"], sub, x + 10, y + 126, DIM)
            text_block(s, f["small"], d, x + 10, y + 142, cw - 20, TXT, 0)
            used = tag.startswith("Dipakai")
            pygame.draw.rect(s, (35, 110, 80) if used else (60, 70, 100), (x + 8, y + 194, cw - 16, 22), border_radius=6)
            put(s, f["tiny"], tag, x + 14, y + 198, (230, 255, 240) if used else DIM)

    # =============================================================== TAB 5
    UV = (60, 108, 280, 140)  # kotak diagram UV (koordinat konten)
    LIVE_Y = 470  # baris perhitungan UV langsung (koordinat konten)

    def t_uv(self, s):
        f, CW = self.f, self.CW
        b = self.body
        put(s, f["h2"], "UV Coordinates dan Texture Mapping", 0, 0, YEL)
        text_block(s, f["small"], "UV coordinates adalah sistem koordinat 2D (U, V) berentang 0 - 1 yang digunakan untuk "
                   "memetakan gambar tekstur ke permukaan objek 3D. U: koordinat horizontal (0 = kiri, 1 = kanan). V: "
                   "koordinat vertikal (0 = bawah, 1 = atas). Setiap titik tekstur diacu dengan pasangan (U, V), "
                   "misalnya (0.5, 0.5) berada di tengah tekstur.", 0, 28, CW, TXT, 0)
        ux, uy, uw, uh = self.UV
        s.blit(pygame.transform.scale(self.tex["surf"], (uw, uh)), (ux, uy))
        pygame.draw.rect(s, TXT, (ux, uy, uw, uh), 1)
        put(s, f["smallb"], "V", ux - 22, uy - 4, YEL)
        put(s, f["tiny"], "1.0", ux - 30, uy + 10, DIM)
        put(s, f["tiny"], "0.0", ux - 30, uy + uh - 12, DIM)
        put(s, f["smallb"], "U", ux + uw + 8, uy + uh - 16, YEL)
        put(s, f["tiny"], "0.0", ux, uy + uh + 4, DIM)
        put(s, f["tiny"], "1.0", ux + uw - 20, uy + uh + 4, DIM)
        tx = 410
        put(s, f["smallb"], "Hubungan Vertex, UV, dan Tekstur", tx, uy - 22, BLUE)
        pygame.draw.rect(s, (50, 70, 130), (tx, uy, 190, 26))
        pygame.draw.rect(s, (50, 70, 130), (tx + 192, uy, 130, 26))
        put(s, f["smallb"], "Vertex (x, y, z)", tx + 8, uy + 5, (255, 255, 255))
        put(s, f["smallb"], "UV (u, v)", tx + 200, uy + 5, (255, 255, 255))
        for i, (vx, uv) in enumerate([("V0 (0, 0, 0)", "(0.0, 0.0)"), ("V1 (1, 0, 0)", "(1.0, 0.0)"),
                                       ("V2 (1, 1, 0)", "(1.0, 1.0)"), ("V3 (0, 1, 0)", "(0.0, 1.0)")]):
            yy = uy + 28 + i * 28
            pygame.draw.rect(s, BOX if i % 2 == 0 else (36, 50, 92), (tx, yy, 190, 26))
            pygame.draw.rect(s, BOX if i % 2 == 0 else (36, 50, 92), (tx + 192, yy, 130, 26))
            put(s, f["small"], vx, tx + 8, yy + 5, TXT)
            put(s, f["small"], uv, tx + 200, yy + 5, TXT)
        y = 274
        put(s, f["h3"], "Proses Texture Mapping", 0, y, YEL)
        y += 26
        s0 = pygame.transform.smoothscale(self.frame(0, 0), (90, 90))
        s2 = pygame.transform.smoothscale(self.frame(2, 0), (90, 90))
        s.blit(s0, (0, y))
        put(s, f["h2"], "+", 102, y + 30, TXT)
        s.blit(pygame.transform.scale(self.tex["surf"], (130, 65)), (124, y + 12))
        put(s, f["h2"], "→", 264, y + 30, TXT)
        s.blit(s2, (300, y))
        put(s, f["tiny"], "Tanpa tekstur", 8, y + 94, DIM)
        put(s, f["tiny"], "Texture image (UV)", 134, y + 94, DIM)
        put(s, f["tiny"], "Dengan tekstur", 306, y + 94, DIM)
        self.callout(s, y - 26, f"Khusus {b['name']}: UV pada benda ini", self.why("uv"), x=412, w=CW - 412)
        put(s, f["smallb"], "Perhitungan UV pada titik pusat bola (diperbarui saat bola berputar):", 0, self.LIVE_Y - 24, BLUE)
        y = 548
        put(s, f["h3"], "Inti pembahasan", 0, y, YEL)
        for j, t in enumerate(["UV coordinates: koordinat 2D (U, V) bernilai 0 - 1.",
                               "Texture mapping: memetakan tekstur ke permukaan objek 3D.",
                               "Setiap vertex memiliki pasangan koordinat UV.",
                               "Dengan pemetaan UV, tekstur mengikuti bentuk permukaan secara tepat.",
                               "UV unwrapping: permukaan 3D dibentangkan jadi bidang 2D; seam = tepi potongan "
                               "(pada bola: u = 0 / u = 1)."]):
            put(s, f["small"], "-  " + t, 10, y + 24 + j * 19, TXT)

    def draw_uv_live(self, surf, cx, cy, step):
        f = self.f
        uc = (0.5 + step / SPH_STEPS) % 1
        ux, uy, uw, uh = self.UV
        draw_uv_marker(surf, pygame.Rect(cx + ux, cy + uy, uw, uh), uc)
        tx = min(TEX_W - 1, int(uc * TEX_W))
        ty = TEX_H // 2
        col = self.tex["rows"][ty][tx]
        lines = [
            "u = 0.5 + atan2(x, z) / 2π = %.3f        v = 0.5 + asin(y) / π = 0.500" % uc,
            "texel (tx, ty) = (u × %d, (1 − v) × %d) = (%d, %d)" % (TEX_W, TEX_H, tx, ty),
            "warna texel = RGB%s   →   dipakai pada piksel di tengah bola" % (tuple(col),),
        ]
        w = 0
        for i, t in enumerate(lines):
            w = put(surf, f["small"], t, cx, cy + self.LIVE_Y + i * 19, TXT)
        pygame.draw.rect(surf, col, (cx + w + 10, cy + self.LIVE_Y + 2 * 19 + 1, 22, 16), border_radius=3)

    # =============================================================== TAB 6
    def t_praktikum(self, s):
        f, CW = self.f, self.CW
        b = self.body
        put(s, f["h2"], "Peta Pembelajaran", 0, 0, YEL)
        chips = [("Warna", (40, 110, 230)), ("Material", (110, 80, 200)), ("Tekstur", (30, 150, 140)),
                 ("Texture Mapping", (225, 135, 40)), ("Visualisasi Objek", (30, 60, 140))]
        cw = 134
        for i, (t, c) in enumerate(chips):
            x = i * (cw + 29)
            pygame.draw.rect(s, c, (x, 30, cw, 34), border_radius=10)
            img = f["smallb"].render(t, True, (255, 255, 255))
            s.blit(img, (x + cw // 2 - img.get_width() // 2, 39))
            if i < 4:
                put(s, f["h3"], "→", x + cw + 7, 36, TXT)
        mat = f"material {b['ref']}" if b["ref"] else "material emissive (di luar tabel)"
        y = self.callout(s, 74, f"Khusus {b['name']}: coba di panel ini",
                         self.why("coba") + f" Ringkasan objek ini: {mat}; tekstur {b['textype'].lower()}.") + 8
        put(s, f["h3"], "Capaian Pembelajaran", 0, y, YEL)
        outs = ["Menjelaskan kembali model warna RGB, CMYK, dan HSV sebagai dasar representasi warna.",
                "Menjelaskan konsep warna objek dan atribut visual permukaan.",
                "Membedakan material dan tekstur pada objek grafis.",
                "Memahami konsep texture mapping dan koordinat UV.",
                "Menerapkan warna, material, dan tekstur pada objek geometris 2D/3D.",
                "Membuat visualisasi objek dengan karakteristik permukaan berbeda menggunakan Python."]
        for i, t in enumerate(outs):
            x, yy = (i % 2) * 398, y + 26 + (i // 2) * 38
            pygame.draw.circle(s, BLUE, (x + 10, yy + 11), 10)
            put(s, f["smallb"], str(i + 1), x + 6, yy + 4, (10, 20, 40))
            text_block(s, f["small"], t, x + 26, yy, 360, TXT, 0)
        y += 26 + 3 * 38 + 4
        put(s, f["h3"], "Praktikum dan Mini Project", 0, y, YEL)
        cards = [("Praktikum 1: Material dan Warna", (40, 110, 230),
                  "Tujuan: menerapkan model warna dan mengatur parameter material (diffuse, specular, roughness, "
                  "metallic, transparency). Ketentuan: minimal 4 objek geometris berbeda, minimal 3 jenis material, "
                  "tampil dalam satu scene (Python: PyOpenGL / Pygame / moderngl, atau Blender). "
                  "Output: kode, screenshot, penjelasan singkat."),
                 ("Praktikum 2: Texture Mapping", (30, 150, 140),
                  "Tujuan: memetakan gambar tekstur ke permukaan objek 3D dan memahami hubungan UV dengan tampilan "
                  "tekstur. Ketentuan: minimal 2 objek geometris, minimal 2 jenis tekstur berbeda (kayu, bata, kain, "
                  "batu), koordinat UV pada tiap vertex, satu scene. Output: kode, screenshot, penjelasan."),
                 ("Mini Project: Material dan Texture Showcase", (225, 135, 40),
                  "Satu scene 3D berisi 4-6 objek dengan material dan tekstur berbeda (minimal 3 material dan 2 "
                  "tekstur), atur pencahayaan dan komposisi. Penilaian: kelengkapan objek dan variasi material 30%, "
                  "texture mapping 30%, kualitas visual 20%, kreativitas dan kerapian 20%.")]
        cwid = (CW - 24) // 3
        y += 28
        for i, (t, c, d) in enumerate(cards):
            x = i * (cwid + 12)
            box(s, (x, y, cwid, 196), BOX, 10)
            pygame.draw.rect(s, c, (x, y, cwid, 38), border_top_left_radius=10, border_top_right_radius=10)
            text_block(s, f["smallb"], t, x + 8, y + 4, cwid - 16, (255, 255, 255), -2)
            text_block(s, f["small"], d, x + 8, y + 44, cwid - 16, TXT, 0)
        y += 204
        put(s, f["h3"], "Kesimpulan", 0, y, YEL)
        y = text_block(s, f["small"], "Material menentukan karakter visual permukaan (warna, kilap, kasar-halus, transparansi). "
                       "Tekstur memberi detail permukaan, dan texture mapping memakai koordinat UV untuk menghubungkan "
                       "gambar tekstur dengan permukaan objek.", 0, y + 24, CW, TXT, 0)
        text_block(s, f["small"], "Pertemuan berikutnya: pemodelan kurva dan permukaan (Bezier, B-Spline, permukaan parametrik).",
                   0, y + 2, CW, GREEN, 0)


def draw_uv_marker(surf, rect, uc):
    """Penanda titik pusat bola pada texture image: pita separuh bola yang terlihat + garis + titik."""
    band_w = rect.w // 2
    x0 = int(uc * rect.w) - band_w // 2
    tmp = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    for k in (-rect.w, 0, rect.w):  # sambung di sisi (seam) agar pita tidak terpotong
        tmp.fill((255, 255, 255, 38), (x0 + k, 0, band_w, rect.h))
    surf.blit(tmp, rect.topleft)
    x = rect.x + int(uc * rect.w)
    pygame.draw.line(surf, (255, 70, 70), (x, rect.y), (x, rect.bottom), 2)
    pygame.draw.circle(surf, (255, 70, 70), (x, rect.centery), 5)
    pygame.draw.circle(surf, (255, 255, 255), (x, rect.centery), 5, 1)