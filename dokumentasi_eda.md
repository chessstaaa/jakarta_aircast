# Dokumentasi EDA ISPU DKI Jakarta

Untuk tim Data Science (feature engineering, modeling, dan aplikasi) · Disusun 13 Desember 2026 · Lanjutan dari `dokumentasi_data_cleaning.md`

Kode dan grafik lengkap ada di bagian **EXPLORATORY DATA ANALYSIS** pada `notes.ipynb`. Kode bagian (A1 sampai F17) di dokumen ini sama dengan judul cell di notebook.

## 1. Ringkasan

- Data EDA: `df_model`, **3.459 baris** (21 baris anomali DKI1 Desember 2024 sudah dikeluarkan), 1 Jan 2024 sampai 30 Nov 2025.
- Kelas SANGAT TIDAK SEHAT (1 baris) digabung ke TIDAK SEHAT, sehingga target menjadi 3 kelas: **BAIK 12,3%, SEDANG 77,8%, TIDAK SEHAT 9,9%**.
- Kategori hampir sepenuhnya ditentukan oleh **PM2.5** (korelasi dengan `max` 0,97). Ini menguatkan keputusan memakai target **kategori besok**, bukan kategori hari yang sama.
- Baseline "besok = hari ini" mendapat **recall TIDAK SEHAT 34,6%**. Ini angka minimal yang harus dikalahkan model.
- Autokorelasi menunjukkan **lag 1–3 hari dan rolling 7 hari** sudah cukup sebagai fitur time series.
- Musim polusi di data lebih cocok dengan **Mei–Oktober** daripada pembagian BMKG April–September.
- Ada dua masalah kualitas data baru: **PM10 diimputasi berbulan-bulan** di tiga stasiun, dan **SO2 berubah level** antara 2024 dan 2025 dengan arah berbeda per stasiun.

## 2. Temuan per bagian

### A. Target

| Kode | Analisis | Temuan |
|---|---|---|
| A1 | Distribusi kategori | SEDANG 2.692 baris (77,8%), BAIK 425 (12,3%), TIDAK SEHAT 342 (9,9%). Tebakan "selalu SEDANG" sudah mendapat akurasi sekitar 78% |
| A2 | Proporsi kategori per stasiun | TIDAK SEHAT paling sering di DKI5 Kebon Jeruk (16,3%) dan DKI4 Lubang Buaya (11,6%). DKI3 Jagakarsa paling datar: 90,2% SEDANG, BAIK dan TIDAK SEHAT masing-masing 4,9% |

### B. Polutan

| Kode | Analisis | Temuan |
|---|---|---|
| B3 | Histogram dan KDE | Hanya PM2.5 yang sebagian besar nilainya di atas 50 (median 73). CO, O3, dan NO2 condong ke kanan (skew 1,0–1,5). SO2 bimodal (punya dua puncak, sekitar 28 dan 55) karena perbedaan level antar tahun dan antar stasiun (lihat F16) |
| B4 | Boxplot dan outlier IQR | Outlier terbanyak di O3 (169 baris, 4,9%) dan NO2 (59 baris, 1,7%), polutan lain di bawah 1%. Nilai ekstrem seperti NO2 202 dan PM10 187 dianggap kejadian nyata dan **tidak dibuang** |
| B5 | Pola missing value per stasiun dan bulan | Imputasi menumpuk di periode tertentu, bukan acak (detail di bagian 4.1). Lubang tanggal total 20 hari dan tersebar |

### C. Polutan vs target

| Kode | Analisis | Temuan |
|---|---|---|
| C6 | Polutan per kategori | PM2.5 paling jelas memisahkan kategori (median 37, 73, 107). PM10 naik bertahap (29, 52, 67). SO2 dan NO2 hampir sama antara SEDANG dan TIDAK SEHAT |
| C7 | Parameter pencemar kritis | PM2.5 menjadi parameter kritis di 74–97% hari pada semua stasiun, dan di 97,4% hari TIDAK SEHAT. Pengecualian lokal: PM10 di DKI4 (19,1%), SO2 di DKI2 (11,8%), NO2 di DKI3 (9,5%), O3 di DKI5 (6,3%) |
| C8 | Transisi kategori hari ini → besok | Lihat tabel di bawah |

Peluang kategori besok berdasarkan kategori hari ini (3.431 pasangan hari berurutan di stasiun yang sama, tanpa lubang tanggal dan tanpa baris anomali):

| Hari ini | Besok BAIK | Besok SEDANG | Besok TIDAK SEHAT |
|---|---|---|---|
| BAIK | 60,2% | 39,3% | 0,5% |
| SEDANG | 6,3% | 85,5% | 8,2% |
| TIDAK SEHAT | 0,3% | 65,1% | 34,6% |

- Kategori berubah bertahap. Lompatan BAIK ke TIDAK SEHAT atau sebaliknya hanya terjadi 3 kali.
- Hari TIDAK SEHAT jarang bertahan: 65,1% turun ke SEDANG keesokan harinya.
- Dari 337 pasangan yang besoknya TIDAK SEHAT, 218 (65%) didahului hari SEDANG. Model perlu sinyal tambahan seperti tren kenaikan dan kedekatan nilai `max` dengan 100.

### D. Pola waktu

| Kode | Analisis | Temuan |
|---|---|---|
| D9 | Nilai `max` harian per stasiun | Kelima stasiun naik dan turun hampir bersamaan: naik sekitar April–Mei, tinggi sampai September–Oktober, turun tajam November–Januari |
| D10 | Autokorelasi (ACF) lag 1–14 hari | Lag 1 tinggi (0,67–0,71) di empat stasiun, turun paling banyak di lag 1–3, lalu landai sampai 0,4–0,5 di lag 14. **DKI3 berbeda**: lag 1 hanya 0,46 dan lag 2 tinggal 0,27 |
| D11 | Harian vs rata-rata bergerak 7 hari | Rolling 7 hari menangkap tren musiman dan meredam lonjakan satu hari. Hari TIDAK SEHAT biasanya muncul saat rolling 7 hari sudah mendekati 100 |
| D12 | Pola bulanan | Rata-rata `max` tertinggi Mei–Agustus (80–95), terendah Desember–Januari (48–62). TIDAK SEHAT 16–28% pada Mei–Agustus, hampir nol pada Desember–Maret. September dan Oktober masih tinggi (rata-rata `max` 76–83, BAIK sekitar 1%) |
| D13 | Pola hari dalam minggu | Efeknya sangat kecil: `max` hanya bergeser −2,5% sampai +2,4% dan tidak signifikan (Kruskal-Wallis p = 0,31). Hanya NO2 yang mengikuti pola hari kerja: lebih tinggi Selasa–Kamis (+3% sampai +6%), lebih rendah Minggu–Senin (−5% sampai −8%) |

Rata-rata nilai `max` per bulan:

| Tahun | Jan | Feb | Mar | Apr | Mei | Jun | Jul | Agu | Sep | Okt | Nov | Des |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024 | 61,9 | 66,6 | 63,8 | 73,5 | 87,9 | 85,6 | 85,2 | 89,7 | 78,8 | 79,4 | 71,4 | 54,2 |
| 2025 | 48,1 | 57,6 | 55,1 | 65,8 | 83,7 | 94,8 | 85,3 | 80,7 | 82,7 | 76,0 | 55,4 | – |

### E. Hubungan antar variabel

| Kode | Analisis | Temuan |
|---|---|---|
| E14 | Korelasi Spearman antar polutan | `max` vs PM2.5 = 0,97. PM10 vs PM2.5 = 0,72. SO2, O3, dan NO2 lemah terhadap polutan lain (di bawah 0,4), jadi membawa informasi berbeda dan berguna untuk clustering |
| E15 | Korelasi `max` antar stasiun | Tinggi pada hari yang sama, terutama DKI1–DKI2 (0,90) dan DKI2–DKI5 (0,87). DKI3 paling berbeda (0,65–0,75). Polusi Jakarta bersifat regional |

Apakah rata-rata Jakarta hari ini membantu menebak stasiun besok (korelasi Spearman)?

| Stasiun | Stasiun sendiri hari ini | Rata-rata kota hari ini |
|---|---|---|
| DKI1 Bundaran HI | 0,72 | 0,67 |
| DKI2 Kelapa Gading | 0,73 | 0,71 |
| DKI3 Jagakarsa | 0,46 | 0,44 |
| DKI4 Lubang Buaya | 0,78 | 0,67 |
| DKI5 Kebon Jeruk | 0,69 | 0,66 |

Rata-rata kota sedikit lebih lemah dari riwayat stasiun itu sendiri, jadi **bukan pengganti**. Tetap layak sebagai fitur pelengkap. Manfaatnya harus dibuktikan lewat perbandingan model.

### F. Kestabilan data

| Kode | Analisis | Temuan |
|---|---|---|
| F16 | Distribusi 2024 vs 2025 | Semua polutan kecuali NO2 berbeda signifikan (Mann-Whitney p < 0,05). Median SO2 turun 44 ke 29, CO 16 ke 13, O3 23 ke 20, PM10 53 ke 50, `max` 74 ke 71. Pada Januari–November, BAIK naik 5,9% ke 16,7%, TIDAK SEHAT relatif stabil (10,6% ke 9,8%) |
| F17 | Zona perbatasan 30–130 | 12,4% data punya `max` 45–55 dan 9,6% punya `max` 95–105. Pergeseran beberapa poin sudah mengubah kategori |

## 3. Implikasi untuk feature engineering dan modeling

| Temuan | Keputusan atau saran |
|---|---|
| Kelas timpang (SEDANG 77,8%) | Metrik utama recall TIDAK SEHAT dan macro F1. Pakai `class_weight="balanced"` |
| Baseline recall TIDAK SEHAT 34,6% | Target minimal model. Laporkan juga baseline "selalu SEDANG" (akurasi 77,8%, recall TIDAK SEHAT 0%) |
| `max` ≈ PM2.5 (0,97) | Target = kategori **besok**. Riwayat PM2.5 diperkirakan fitur terpenting |
| ACF turun tajam di lag 1–3 | Lag 1–3 hari untuk `max` dan PM2.5. Lag lebih jauh diringkas lewat rolling |
| Tren musiman kuat | Rolling mean 7 hari (coba juga 14 hari) dan selisih nilai hari ini dengan rolling mean |
| Stasiun bergerak bersamaan | Fitur rata-rata Jakarta hari ini dan selisih stasiun dengan rata-rata kota |
| Musim polusi Mei–Oktober | Bulan sin/cos sebagai fitur utama. Uji `musim` versi data (Mei–Oktober) vs versi BMKG (April–September) |
| Efek hari dalam minggu kecil | Fitur hari besok dan akhir pekan boleh dicoba, kontribusinya diperkirakan kecil |
| Banyak hari dekat batas 50 dan 100 | Fitur jarak `max` hari ini ke batas 100 (dan 50). Analisis kesalahan khusus zona perbatasan |
| PM10 vs PM2.5 berkorelasi 0,72 | Waspadai multikolinearitas di Logistic Regression. Tidak masalah untuk Random Forest |
| DKI3 paling acak | Performa DKI3 diperkirakan paling rendah. Wajib laporkan skor per stasiun |
| Outlier O3 dan NO2 | Tidak dibuang. Model tree tidak sensitif. Untuk Logistic Regression cukup StandardScaler |

Catatan: `max` hari ini **boleh** dipakai sebagai fitur untuk memprediksi kategori besok, karena nilainya sudah diketahui saat prediksi dibuat. Larangan `max` di `dokumentasi_data_cleaning.md` bagian 4 berlaku untuk target hari yang sama.

## 4. Disclaimer dan temuan kualitas data baru

### 4.1 PM10 diimputasi berbulan-bulan

Bagian 5.3 di dokumentasi cleaning mencatat pola missing PM10 belum diperiksa. Hasil B5:

| Stasiun | Periode | PM10 kosong |
|---|---|---|
| DKI2 Kelapa Gading | Agustus–Oktober 2025 | 92 hari berturut-turut (seluruh periode) |
| DKI5 Kebon Jeruk | November–Desember 2024 | 57 dari 61 hari |
| DKI4 Lubang Buaya | November–Desember 2024 | 25 dari 61 hari |

- Pada periode tersebut PM10 hanya berisi median, sehingga lag dan rolling PM10 tidak membawa informasi harian. Di grafik D11, DKI4 Oktober–Desember 2024 terlihat sangat halus.
- DKI2 Agustus–Oktober 2025 masuk data **test**. Skor DKI2 di periode ini perlu dibaca dengan hati-hati.
- Saran: tambahkan penanda imputasi per polutan (misalnya `pm10_imputasi`) sebagai fitur, dan cek evaluasi per stasiun dan per bulan.

### 4.2 Perubahan level SO2 per stasiun

Median SO2 per stasiun:

| Stasiun | 2024 | 2025 |
|---|---|---|
| DKI1 Bundaran HI | 14 | 31 |
| DKI2 Kelapa Gading | 57 | 38 |
| DKI3 Jagakarsa | 57 | 45 |
| DKI4 Lubang Buaya | 40 | 23 |
| DKI5 Kebon Jeruk | 32 | 25 |

- Arahnya tidak seragam (DKI1 naik, empat stasiun lain turun) dan perubahannya berupa lompatan mendadak sekitar akhir Desember 2024. Polanya lebih mirip penggantian atau kalibrasi alat daripada perubahan polusi yang nyata. Ini dugaan, belum dikonfirmasi.
- Dampak ke target kecil, karena SO2 jarang menjadi parameter kritis (0,3% pada hari TIDAK SEHAT).
- Karena model dilatih di 2024 dan diuji di 2025, performa test kemungkinan lebih rendah dari validasi. Bandingkan fitur level absolut SO2 dan CO dengan fitur relatif (selisih, tren), dan sebut drift ini di bagian keterbatasan laporan.

### 4.3 Hal lain

- Semua angka di dokumen ini dihitung dari `df_model` (tanpa 21 baris anomali), kecuali analisis yang butuh urutan tanggal lengkap (B5, C8, D9, D10, D11), yang memakai `df_cleaned`. C8 tetap mengeluarkan pasangan hari yang melibatkan baris anomali.
- ACF dihitung pada deret harian dengan tanggal kalender lengkap. Hari kosong dilewati, tidak diinterpolasi.
- Rolling 7 hari di D11 memakai jendela tanggal kalender (`"7D"`, minimal 4 hari terisi). Untuk fitur model, tambahkan `closed="left"` atau geser 1 hari bila perlu, supaya tidak memakai data setelah hari prediksi.
- Angka akan berubah jika data diperbarui atau keputusan baris anomali berubah (Opsi 2 di dokumentasi cleaning).

## 5. Keputusan terbuka yang terbantu EDA

| Keputusan | Status setelah EDA |
|---|---|
| Target hari yang sama atau besok | EDA mendukung **besok**. Target hari yang sama hampir deterministik dari PM2.5 |
| Batas musim | Data lebih cocok dengan Mei–Oktober. Perlu diuji di tahap modeling |
| Metrik utama tuning | Belum diputuskan. EDA menunjukkan akurasi menyesatkan, pilihan tetap recall TIDAK SEHAT atau macro F1 |
| Nasib baris anomali DKI1 | Belum diputuskan. Tidak ada temuan EDA baru |
