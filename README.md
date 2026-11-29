# Tata Surya di Galaksi Bima Sakti – Animasi 2D

Proyek UTS Grafika Komputer (CS20-3505) – Universitas Nahdlatul Ulama Blitar

- Nama: [Celvyn Revaldo]
- NIM: [2455201009]
- Dosen Pengampu: Abd. Charis Fauzan, M.Kom.

## Deskripsi dan Tujuan Animasi

Animasi 2D yang menampilkan tata surya lengkap di dalam galaksi Bima Sakti: Matahari, 8 planet (Merkurius sampai Neptunus), Bulan yang mengorbit Bumi, cincin Saturnus, sabuk asteroid, dan latar galaksi spiral yang berputar pelan dengan bintang-bintang berkedip.

Tujuan proyek ini adalah menerapkan algoritma dasar grafika komputer (gambar garis dan lingkaran), transformasi geometri 2D, serta teknik animasi dan komposisi layer dalam sebuah aplikasi grafika 2D sederhana menggunakan Python. Ukuran dan jarak planet sengaja tidak sesuai skala asli agar seluruh tata surya muat di layar.

## Konsep Grafika Komputer yang Digunakan

| Materi | Penerapan dalam program |
|---|---|
| Sistem koordinat dan piksel | Koordinat layar dengan titik asal di kiri atas. Bintang, sinar, dan garis orbit digambar piksel demi piksel menggunakan `set_at` dan `fill`. |
| Algoritma gambar garis | **Bresenham** untuk sinar Matahari dan tanda "+" pada bintang yang berkedip. |
| Algoritma gambar lingkaran | **Midpoint Circle** untuk 8 garis orbit (digambar saat program berjalan, lalu di-scaling pada sumbu Y agar berbentuk elips), serta bentuk cadangan Matahari dan planet jika folder aset tidak ada. |
| Transformasi geometri 2D | Matriks homogen 3x3 (translasi, rotasi, scaling, refleksi) yang digabung dengan `compose()`. |
| Animasi 2D | Loop frame dengan FPS 60, timeline waktu `t`, dan kecepatan yang dapat diatur. |
| Pemodelan dan komposisi objek | Geometric primitives (garis, lingkaran, titik) digabung dengan imported assets berupa gambar PNG. |
| Layering, scene composition, dan Z-order | Objek digambar berlapis dari belakang ke depan, dan planet diurutkan berdasarkan kedalaman. |

## Transformasi dan Teknik Animasi yang Diterapkan

**Transformasi geometri**

- **Translasi (gerakan utama):** seluruh tata surya melayang pelan ke kiri dan kanan, dan posisi setiap planet serta Bulan dihitung dengan translasi ke pusat induknya (Matahari atau Bumi).
- **Rotasi:** orbit planet dan Bulan, sinar Matahari yang berputar, serta putaran galaksi.
- **Scaling:** kemiringan sudut pandang (sumbu Y dikali 0,55) yang membuat orbit tampak elips, dan bintang yang berkedip karena ukurannya berdenyut.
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

**Urutan layer (Z-order, dari belakang ke depan)**

1. Latar dan bintang statis
2. Galaksi spiral dan bintang berkedip
3. Garis orbit
4. Sabuk asteroid
5. Planet yang berada di belakang Matahari
6. Matahari dan sinarnya
7. Planet yang berada di depan Matahari
8. Teks dan informasi (HUD)

## Aset

Imported assets berupa gambar PNG (Matahari, planet, dan Bulan) disimpan di folder `assets/` dan dimuat saat program dijalankan. Seluruh pergerakan objek memakai transformasi yang ditulis sendiri di kode program. Jika folder `assets/` tidak ada, program otomatis memakai geometric primitives sebagai gantinya.

## Library yang Digunakan

- Python 3.9 atau lebih baru
- [pygame](https://www.pygame.org/) (versi 2.5 atau lebih baru) – hanya untuk membuat jendela, menulis piksel, membaca input keyboard, dan mengatur FPS. Algoritma garis, lingkaran, dan transformasi ditulis sendiri.
- Library bawaan Python: `math`, `os`, `random`, `functools`

## Cara Menjalankan Program

Langkah berikut memakai Thonny.

1. Unduh repository ini (tombol **Code > Download ZIP** di GitHub), lalu ekstrak.
2. Pastikan file `UTS_GrafikaKomputer.py` dan folder `assets` berada dalam satu folder.
3. Buka `UTS_GrafikaKomputer.py` di Thonny.
4. Pasang library pygame: buka **Tools > Manage packages...**, cari `pygame`, lalu klik **Install**.
5. Jalankan program dengan menekan **F5** atau tombol **Run** (panah hijau) di bagian atas.

**Kontrol keyboard**

| Tombol | Fungsi |
|---|---|
| `SPASI` | Pause / lanjut |
| `ATAS` / `BAWAH` | Menambah / mengurangi kecepatan animasi |
| `L` | Menampilkan / menyembunyikan nama planet |
| `O` | Menampilkan / menyembunyikan garis orbit |
| `ESC` | Keluar |

## Struktur Folder

```
UTS_GrafikaKomputer.py
README.md
assets/        (gambar PNG: matahari, planet, bulan)
```
