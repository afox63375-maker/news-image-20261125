# progress.md — news-image-20261125 (finisher)

## Keadaan awal

Builder sebelumnya sudah menulis `main.py` (713 baris, Python stdlib
only, 38 cerita) dan `entry.png` sudah ter-render (1024×1024, 54.412
byte). Inspeksi visual menemukan cacat overlap; tugas finisher adalah
memperbaiki layout di `main.py` dengan edit nyata, render ulang, dan
verifikasi visual sampai bersih.

## Perbaikan layout di main.py (8 edit)

1. **Panel 2 — disc Bumi (`scene_space`)**: disc biru lama berpusat di
   `y + h + 75` dengan radius 95 — menjorok jauh keluar panel, menutupi
   headline "Shenzhou-24 docks at Tiangong" dan body caption (tinta
   gelap di atas biru, tidak terbaca), serta menutupi caption mini card
   6 (Kospi). Diganti disc kecil yang SEPENUHNYA di dalam panel:
   pusat `(x + w//2, y + 78)`, radius 24 (luar) / 18 (dalam), merentang
   y+54..y+102 dari panel setinggi 104px. Sekarang tampil sebagai Bumi
   kecil di bawah stasiun Tiangong, di dalam panel.
2. **Index kolom kanan/kiri — headline dipendekkan** (penyebab
   terpotong di tepi kanan dan tabrakan antar-kolom): no. 16
   "North Korea expels Swiss diplomat, shuts office" → "North Korea
   expels Swiss diplomat"; no. 19 "…in financing for 2027" →
   "Ukraine needs 115bn euros for 2027"; no. 24 "…as 2025 AFCON
   champions" → "CAS reinstates Senegal as AFCON champions"; no. 26
   "…funding secured to January" → "Trump: Iran war funding to
   January"; no. 30 "Two Libyan officers die after Ukraine hits ship"
   → "Ukraine hits ship; two Libyan officers die"; no. 36 "…and Lucas
   drones" → "Iran claims downing of US MQ-9 drone". Semua 25 headline
   index kini ≤ 251px (lebar kolom tersedia 254–258px) — diverifikasi
   dengan hitungan lebar per headline, semua OK.
3. **Stat strip**: label "charged in US anti-scam sweep" (wrap 2 baris,
   kata "sweep" menabrak regional bar) dipendekkan menjadi
   "in US anti-scam sweep" — kini satu baris, bersih dari bar.
4. **Card 8 (Huawei)**: label "GUILTY" digeser dari `x + w - 62` ke
   `x + w - 74` — huruf "Y" sebelumnya terpotong di tepi kanan kartu;
   kini utuh di dalam kartu.
5. **Card 7 (Dhaka, perbaikan tambahan)**: kotak hijau "17,000"
   dilebarkan dari 26px ke 40px — teks putih sebelumnya meluber keluar
   kotak ke latar krem dan sulit dibaca; kini utuh di dalam kotak.
6. **Card 4 (Ofgem) diperiksa**: label "£2,166" di kanan atas scene,
   tidak menabrak tag nomor "4" di kiri atas — tidak perlu edit.
7. **DATE CHECK diperiksa (zoom 3×)**: "developing on" terbaca bersih,
   tidak ada kata bertumpuk — tidak perlu edit.

## Verifikasi visual

- Render ulang: `python3 main.py` → `entry.png` 1024×1024,
  **53.016 byte** (sha256 `9a9ff1931abd89dacbec712858d40a7b57be57456d118d5c8071d424bfeba2cb`).
- Crop zoom 2× diperiksa: panel 2 + card 6, kolom index penuh,
  stat strip, card 8, card 7; DATE CHECK di-zoom 3×.
- Hasil: tidak ada teks tertutup, tidak ada teks terpotong di tepi,
  tidak ada baris bertumpuk. Area yang diperiksa: headline/body panel
  2, caption card 6, seluruh 25 baris index (kiri + kanan), stat strip
  + regional bar, label "GUILTY" card 8, label "£2,166" card 4,
  "17,000" card 7, DATE CHECK box ("developing on"), dan tampilan
  penuh satu halaman.

## File yang ditulis

- `README.md` — 3 baris badge make.fun (slug news-image-20261125,
  repo afox63375-maker/news-image-20261125) di paling atas + deskripsi
  entry. Format badge meniru `news-image-20261124/README.md`.
- `prompt.txt` — berisi persis (verbatim) `Selesaikan 1persatu`.
- `STORIES.md` — daftar 38 cerita (nomor, kota, headline, sumber)
  sesuai tabel `STORIES` di `main.py` setelah perbaikan headline.
- `progress.md` — file ini.

## Belum dilakukan (tugas parent)

Commit, push, pembuatan repo GitHub, dan submit — dijalankan oleh
parent melalui pipeline (repo init, branding About, bundle, check,
submit, verifikasi).
