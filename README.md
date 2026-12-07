# Tata Surya di Galaksi Bima Sakti – Animasi 2D

Proyek UTS Grafika Komputer (CS20-3505) – Universitas Nahdlatul Ulama Blitar

- Nama: Celvyn Revaldo
- NIM: 2455201009
- Dosen Pengampu: Abd. Charis Fauzan, M.Kom.

![Tampilan animasi](<img width="1917" height="1077" alt="image" src="https://github.com/user-attachments/assets/8c475982-3f24-471d-add6-aca2df69d5f2" />)

## Deskripsi dan Tujuan Animasi

Animasi 2D yang menampilkan tata surya lengkap di dalam galaksi Bima Sakti: Matahari, 8 planet (Merkurius sampai Neptunus), Bulan yang mengorbit Bumi, cincin Saturnus, sabuk asteroid, dan latar galaksi spiral yang berputar pelan dengan bintang-bintang berkedip.

Animasi ini interaktif: **Matahari, planet, dan Bulan dapat diklik** untuk membuka panel penjelasan materi Model Warna, Material, dan Tekstur. Panel menampilkan bola 3D bertekstur yang berputar, lengkap dengan penjelasan yang berbeda untuk tiap benda langit.

Tujuan proyek ini adalah menerapkan algoritma dasar grafika komputer (gambar garis dan lingkaran), transformasi geometri 2D, teknik animasi, komposisi layer, serta konsep warna, material, dan texture mapping dalam sebuah aplikasi grafika sederhana menggunakan Python. Ukuran dan jarak planet sengaja tidak sesuai skala asli agar seluruh tata surya muat di layar.

## Konsep Grafika Komputer yang Digunakan

| Materi | Penerapan dalam program |
|---|---|
| Sistem koordinat dan piksel | Koordinat layar dengan titik asal di kiri atas. Bintang, sinar, garis orbit, dan bola bertekstur digambar piksel demi piksel. |
| Algoritma gambar garis | **Bresenham** untuk sinar Matahari dan tanda "+" pada bintang yang berkedip. |
| Algoritma gambar lingkaran | **Midpoint Circle** untuk 8 garis orbit (digambar saat program berjalan, lalu di-scaling pada sumbu Y agar berbentuk elips), lingkaran sorot saat mouse menunjuk benda langit, serta bentuk cadangan Matahari dan planet jika folder aset tidak ada. |
| Transformasi geometri 2D | Matriks homogen 3x3 (translasi, rotasi, scaling, refleksi) yang digabung dengan `compose()`. |
| Animasi 2D | Loop frame dengan FPS 60, timeline waktu `t`, dan kecepatan yang dapat diatur. |
| Pemodelan dan komposisi objek | Geometric primitives (garis, lingkaran, titik) digabung dengan imported assets berupa gambar PNG. |
| Layering, scene composition, dan Z-order | Objek digambar berlapis dari belakang ke depan, dan planet diurutkan berdasarkan kedalaman. |
| Model warna, material, dan tekstur | Panel materi: RGB, CMYK, HSV, interpolasi warna (gradient), parameter material, tekstur prosedural, texture mapping, dan koordinat UV. |

## Transformasi dan Teknik Animasi yang Diterapkan

**Transformasi geometri**

- **Translasi (gerakan utama):** seluruh tata surya melayang pelan ke kiri dan kanan, dan posisi setiap planet serta Bulan dihitung dengan translasi ke pusat induknya (Matahari atau Bumi).
- **Rotasi:** orbit planet dan Bulan, sinar Matahari yang berputar, serta putaran galaksi.
- **Scaling:** kemiringan sudut pandang (sumbu Y dikali 0,55) yang membuat orbit tampak elips, cincin Saturnus yang dipipihkan, dan bintang yang berkedip karena ukurannya berdenyut.
- **Refleksi:** lengan kedua galaksi dibuat sebagai cermin lengan pertama terhadap titik pusat (`scale_m(-1, -1)`).

Posisi planet dihitung dengan rumus:

```
posisi = Translasi(pusat) · Scaling(1, 0.55) · Rotasi(sudut) · titik (R, 0)
```

**Teknik animasi**

- Nilai waktu `t` bertambah sebesar `kecepatan / FPS` pada setiap frame, dan semua posisi dihitung dari `t`.
- `clock.tick(60)` menjaga animasi pada 60 frame per detik.
- Orbit bertingkat: Bulan mengorbit Bumi, dan Bumi mengorbit Matahari.
- Elemen statis (latar, bintang diam, garis orbit) digambar sekali ke surface cadangan agar program tetap ringan.
- Saat panel materi terbuka, animasi latar berhenti sementara dan dilanjutkan setelah panel ditutup.

**Urutan layer (Z-order, dari belakang ke depan)**

1. Latar dan bintang statis
2. Galaksi spiral dan bintang berkedip
3. Garis orbit
4. Sabuk asteroid
5. Planet yang berada di belakang Matahari
6. Matahari dan sinarnya
7. Planet yang berada di depan Matahari
8. Sorotan benda yang ditunjuk mouse, teks, dan informasi (HUD)
9. Panel materi (muncul di atas semua lapisan saat benda diklik)

## Fitur Interaktif: Panel Materi

Klik Matahari, planet, atau Bulan untuk membuka panel. Di sebelah kiri ada bola 3D yang berputar dengan **texture mapping buatan sendiri**: untuk setiap piksel bola dihitung koordinat (u, v), lalu warna diambil dari texel pada texture image 2D. Tampilan bola dapat diganti antara Polos, UV (checker), dan Tekstur.

Panel memiliki 6 tab, dan setiap tab berisi materi umum serta kotak penjelasan khusus untuk benda yang diklik:

| Tab | Isi materi | Penjelasan khusus benda |
|---|---|---|
| 1 Warna | Model warna RGB, CMYK, HSV | Alasan warna benda dan analisis nilai RGB/HSV-nya |
| 2 Gradient | Atribut warna, interpolasi C(t), linear dan radial gradient, alpha | Jenis gradient yang dipakai benda tersebut |
| 3 Material | Base color, diffuse, specular, roughness, metallic, transparency | Alasan benda dinilai Batu, Kayu, atau Plastik |
| 4 Tekstur | Tekstur, texture image, jenis-jenis tekstur | Alasan teknik tekstur yang dipilih |
| 5 UV Map | Koordinat UV, tabel vertex-UV, proses texture mapping | Posisi dan perilaku UV pada benda tersebut |
| 6 Praktikum | Peta pembelajaran, praktikum, mini project | Hal yang bisa dicoba pada benda tersebut |

**Pembagian material** (berdasarkan tampilan permukaan, sebagai analogi untuk belajar, bukan komposisi bahan sebenarnya):

| Material | Benda | Alasan singkat |
|---|---|---|
| Batu | Merkurius, Venus, Bumi, Mars, Bulan | Permukaan kasar dan doff (roughness tinggi, specular rendah) |
| Kayu | Jupiter, Saturnus | Pita cokelat-krem berlapis mirip serat kayu, semi-kasar |
| Plastik | Uranus, Neptunus | Permukaan halus dan sedikit mengilap |
| Di luar tabel materi | Matahari | Memancarkan cahaya sendiri (emissive) |

Nilai parameter material pada panel hanya ilustrasi untuk pembelajaran, bukan data astronomi. Tekstur setiap benda dibuat secara prosedural (noise, gelombang sinus, dan lingkaran acak untuk kawah), lalu dipetakan ke bola lewat koordinat UV.

## Aset

Imported assets berupa gambar PNG (Matahari, planet, dan Bulan) disimpan di folder `assets/` dan dimuat saat program dijalankan. Seluruh pergerakan objek memakai transformasi yang ditulis sendiri di kode program. Jika folder `assets/` tidak ada, program otomatis memakai geometric primitives sebagai gantinya.

## Library yang Digunakan

- Python 3.9 atau lebih baru
- [pygame](https://www.pygame.org/) (versi 2.5 atau lebih baru) – untuk membuat jendela, menulis piksel, membaca input, dan mengatur FPS. Algoritma garis, lingkaran, transformasi, dan texture mapping ditulis sendiri. Elemen antarmuka panel (kotak, tombol, teks) memakai fungsi bawaan pygame.
- Library bawaan Python: `math`, `os`, `random`, `functools`, `colorsys`

## Cara Menjalankan Program

Langkah berikut memakai Thonny.

1. Unduh repository ini (tombol **Code > Download ZIP** di GitHub), lalu ekstrak.
2. Pastikan `UTS_GrafikaKomputer.py`, `materi.py`, dan folder `assets` berada dalam satu folder.
3. Buka `UTS_GrafikaKomputer.py` di Thonny.
4. Pasang library pygame: buka **Tools > Manage packages...**, cari `pygame`, lalu klik **Install**.
5. Jalankan program dengan menekan **F5** atau tombol **Run** (panah hijau) di bagian atas.

**Kontrol**

| Tombol | Fungsi |
|---|---|
| Klik Matahari / planet / Bulan | Membuka panel materi |
| `SPASI` | Pause / lanjut animasi |
| `ATAS` / `BAWAH` | Menambah / mengurangi kecepatan animasi |
| `L` | Menampilkan / menyembunyikan nama planet |
| `O` | Menampilkan / menyembunyikan garis orbit |
| `F11` | Layar penuh (jendela juga bisa di-maximize) |
| `ESC` | Keluar |

**Kontrol di dalam panel materi**

| Tombol | Fungsi |
|---|---|
| `1` sampai `6` atau `KIRI` / `KANAN` | Pindah tab |
| `M` | Ganti tampilan bola (Polos, UV, Tekstur) |
| `ESC`, tombol X, atau klik di luar kartu | Menutup panel |

## Struktur Folder

```
UTS_GrafikaKomputer.py   (program utama: animasi tata surya)
materi.py                (panel penjelasan materi dan texture mapping)
README.md
Output-UTS GrafKom.png   (screenshot hasil)
assets/                  (gambar PNG: matahari, planet, bulan)
```# Tata Surya di Galaksi Bima Sakti – Animasi 2D

Proyek UTS Grafika Komputer (CS20-3505) – Universitas Nahdlatul Ulama Blitar

- Nama: Celvyn Revaldo
- NIM: 2455201009
- Dosen Pengampu: Abd. Charis Fauzan, M.Kom.

![Tampilan animasi](Output-UTS%20GrafKom.png)

## Deskripsi dan Tujuan Animasi

Animasi 2D yang menampilkan tata surya lengkap di dalam galaksi Bima Sakti: Matahari, 8 planet (Merkurius sampai Neptunus), Bulan yang mengorbit Bumi, cincin Saturnus, sabuk asteroid, dan latar galaksi spiral yang berputar pelan dengan bintang-bintang berkedip.

Animasi ini interaktif: **Matahari, planet, dan Bulan dapat diklik** untuk membuka panel penjelasan materi Model Warna, Material, dan Tekstur. Panel menampilkan bola 3D bertekstur yang berputar, lengkap dengan penjelasan yang berbeda untuk tiap benda langit.

Tujuan proyek ini adalah menerapkan algoritma dasar grafika komputer (gambar garis dan lingkaran), transformasi geometri 2D, teknik animasi, komposisi layer, serta konsep warna, material, dan texture mapping dalam sebuah aplikasi grafika sederhana menggunakan Python. Ukuran dan jarak planet sengaja tidak sesuai skala asli agar seluruh tata surya muat di layar.

## Konsep Grafika Komputer yang Digunakan

| Materi | Penerapan dalam program |
|---|---|
| Sistem koordinat dan piksel | Koordinat layar dengan titik asal di kiri atas. Bintang, sinar, garis orbit, dan bola bertekstur digambar piksel demi piksel. |
| Algoritma gambar garis | **Bresenham** untuk sinar Matahari dan tanda "+" pada bintang yang berkedip. |
| Algoritma gambar lingkaran | **Midpoint Circle** untuk 8 garis orbit (digambar saat program berjalan, lalu di-scaling pada sumbu Y agar berbentuk elips), lingkaran sorot saat mouse menunjuk benda langit, serta bentuk cadangan Matahari dan planet jika folder aset tidak ada. |
| Transformasi geometri 2D | Matriks homogen 3x3 (translasi, rotasi, scaling, refleksi) yang digabung dengan `compose()`. |
| Animasi 2D | Loop frame dengan FPS 60, timeline waktu `t`, dan kecepatan yang dapat diatur. |
| Pemodelan dan komposisi objek | Geometric primitives (garis, lingkaran, titik) digabung dengan imported assets berupa gambar PNG. |
| Layering, scene composition, dan Z-order | Objek digambar berlapis dari belakang ke depan, dan planet diurutkan berdasarkan kedalaman. |
| Model warna, material, dan tekstur | Panel materi: RGB, CMYK, HSV, interpolasi warna (gradient), parameter material, tekstur prosedural, texture mapping, dan koordinat UV. |

## Transformasi dan Teknik Animasi yang Diterapkan

**Transformasi geometri**

- **Translasi (gerakan utama):** seluruh tata surya melayang pelan ke kiri dan kanan, dan posisi setiap planet serta Bulan dihitung dengan translasi ke pusat induknya (Matahari atau Bumi).
- **Rotasi:** orbit planet dan Bulan, sinar Matahari yang berputar, serta putaran galaksi.
- **Scaling:** kemiringan sudut pandang (sumbu Y dikali 0,55) yang membuat orbit tampak elips, cincin Saturnus yang dipipihkan, dan bintang yang berkedip karena ukurannya berdenyut.
- **Refleksi:** lengan kedua galaksi dibuat sebagai cermin lengan pertama terhadap titik pusat (`scale_m(-1, -1)`).

Posisi planet dihitung dengan rumus:

```
posisi = Translasi(pusat) · Scaling(1, 0.55) · Rotasi(sudut) · titik (R, 0)
```

**Teknik animasi**

- Nilai waktu `t` bertambah sebesar `kecepatan / FPS` pada setiap frame, dan semua posisi dihitung dari `t`.
- `clock.tick(60)` menjaga animasi pada 60 frame per detik.
- Orbit bertingkat: Bulan mengorbit Bumi, dan Bumi mengorbit Matahari.
- Elemen statis (latar, bintang diam, garis orbit) digambar sekali ke surface cadangan agar program tetap ringan.
- Saat panel materi terbuka, animasi latar berhenti sementara dan dilanjutkan setelah panel ditutup.

**Urutan layer (Z-order, dari belakang ke depan)**

1. Latar dan bintang statis
2. Galaksi spiral dan bintang berkedip
3. Garis orbit
4. Sabuk asteroid
5. Planet yang berada di belakang Matahari
6. Matahari dan sinarnya
7. Planet yang berada di depan Matahari
8. Sorotan benda yang ditunjuk mouse, teks, dan informasi (HUD)
9. Panel materi (muncul di atas semua lapisan saat benda diklik)

## Fitur Interaktif: Panel Materi

Klik Matahari, planet, atau Bulan untuk membuka panel. Di sebelah kiri ada bola 3D yang berputar dengan **texture mapping buatan sendiri**: untuk setiap piksel bola dihitung koordinat (u, v), lalu warna diambil dari texel pada texture image 2D. Tampilan bola dapat diganti antara Polos, UV (checker), dan Tekstur.

Panel memiliki 6 tab, dan setiap tab berisi materi umum serta kotak penjelasan khusus untuk benda yang diklik:

| Tab | Isi materi | Penjelasan khusus benda |
|---|---|---|
| 1 Warna | Model warna RGB, CMYK, HSV | Alasan warna benda dan analisis nilai RGB/HSV-nya |
| 2 Gradient | Atribut warna, interpolasi C(t), linear dan radial gradient, alpha | Jenis gradient yang dipakai benda tersebut |
| 3 Material | Base color, diffuse, specular, roughness, metallic, transparency | Alasan benda dinilai Batu, Kayu, atau Plastik |
| 4 Tekstur | Tekstur, texture image, jenis-jenis tekstur | Alasan teknik tekstur yang dipilih |
| 5 UV Map | Koordinat UV, tabel vertex-UV, proses texture mapping | Posisi dan perilaku UV pada benda tersebut |
| 6 Praktikum | Peta pembelajaran, praktikum, mini project | Hal yang bisa dicoba pada benda tersebut |

**Pembagian material** (berdasarkan tampilan permukaan, sebagai analogi untuk belajar, bukan komposisi bahan sebenarnya):

| Material | Benda | Alasan singkat |
|---|---|---|
| Batu | Merkurius, Venus, Bumi, Mars, Bulan | Permukaan kasar dan doff (roughness tinggi, specular rendah) |
| Kayu | Jupiter, Saturnus | Pita cokelat-krem berlapis mirip serat kayu, semi-kasar |
| Plastik | Uranus, Neptunus | Permukaan halus dan sedikit mengilap |
| Di luar tabel materi | Matahari | Memancarkan cahaya sendiri (emissive) |

Nilai parameter material pada panel hanya ilustrasi untuk pembelajaran, bukan data astronomi. Tekstur setiap benda dibuat secara prosedural (noise, gelombang sinus, dan lingkaran acak untuk kawah), lalu dipetakan ke bola lewat koordinat UV.

## Aset

Imported assets berupa gambar PNG (Matahari, planet, dan Bulan) disimpan di folder `assets/` dan dimuat saat program dijalankan. Seluruh pergerakan objek memakai transformasi yang ditulis sendiri di kode program. Jika folder `assets/` tidak ada, program otomatis memakai geometric primitives sebagai gantinya.

## Library yang Digunakan

- Python 3.9 atau lebih baru
- [pygame](https://www.pygame.org/) (versi 2.5 atau lebih baru) – untuk membuat jendela, menulis piksel, membaca input, dan mengatur FPS. Algoritma garis, lingkaran, transformasi, dan texture mapping ditulis sendiri. Elemen antarmuka panel (kotak, tombol, teks) memakai fungsi bawaan pygame.
- Library bawaan Python: `math`, `os`, `random`, `functools`, `colorsys`

## Cara Menjalankan Program

Langkah berikut memakai Thonny.

1. Unduh repository ini (tombol **Code > Download ZIP** di GitHub), lalu ekstrak.
2. Pastikan `UTS_GrafikaKomputer.py`, `materi.py`, dan folder `assets` berada dalam satu folder.
3. Buka `UTS_GrafikaKomputer.py` di Thonny.
4. Pasang library pygame: buka **Tools > Manage packages...**, cari `pygame`, lalu klik **Install**.
5. Jalankan program dengan menekan **F5** atau tombol **Run** (panah hijau) di bagian atas.

**Kontrol**

| Tombol | Fungsi |
|---|---|
| Klik Matahari / planet / Bulan | Membuka panel materi |
| `SPASI` | Pause / lanjut animasi |
| `ATAS` / `BAWAH` | Menambah / mengurangi kecepatan animasi |
| `L` | Menampilkan / menyembunyikan nama planet |
| `O` | Menampilkan / menyembunyikan garis orbit |
| `F11` | Layar penuh (jendela juga bisa di-maximize) |
| `ESC` | Keluar |

**Kontrol di dalam panel materi**

| Tombol | Fungsi |
|---|---|
| `1` sampai `6` atau `KIRI` / `KANAN` | Pindah tab |
| `M` | Ganti tampilan bola (Polos, UV, Tekstur) |
| `ESC`, tombol X, atau klik di luar kartu | Menutup panel |

## Struktur Folder

```
UTS_GrafikaKomputer.py   (program utama: animasi tata surya)
materi.py                (panel penjelasan materi dan texture mapping)
README.md
Output-UTS GrafKom.png   (screenshot hasil)
assets/                  (gambar PNG: matahari, planet, bulan)
```
