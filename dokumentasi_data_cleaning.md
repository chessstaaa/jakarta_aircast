# Dokumentasi Data Cleaning ISPU DKI Jakarta

Untuk tim Data Science (feature engineering dan modeling) · Disusun 12 Desember 2026 · Target klasifikasi: kolom `kategori`

## 1. Ringkasan

- Sumber: `data.xlsx`, 3.501 baris mentah, 13 kolom. Data harian dari 5 stasiun pemantau (DKI1–DKI5), 1 Jan 2024 sampai 30 Nov 2025 (700 hari kalender).
- Setelah cleaning: **3.480 baris** (21 baris dibuang), tanpa missing value dan tanpa duplikat (`tanggal` + `stasiun`).
- Ada **21 baris dengan label tidak konsisten** terhadap `max`, seluruhnya di DKI1 pada Desember 2024. Baris ini ditandai, belum dibuang dari `df_cleaned`.
- Ada **20 hari tanpa data** (lubang) tersebar di 5 stasiun.
- Kualitas data **SO2 diragukan**, terutama 2024: plateau tidak wajar di DKI1 (Des 2024), penurunan serentak di semua stasiun pada 14–21 Des 2024, dan SO2 2024 yang terlalu mulus di beberapa stasiun (lihat 5.1 dan 5.4).
- Kelas target sangat timpang: SEDANG 77,4%, BAIK 12,8%, TIDAK SEHAT 9,8%, SANGAT TIDAK SEHAT hanya 1 baris, BERBAHAYA tidak ada.

## 2. Hasil cleaning

| No | Langkah | Hasil |
|---|---|---|
| 1 | Rapikan nama kolom (strip, lowercase) | Selesai |
| 2 | Standarisasi nama stasiun lewat kode DKI1–DKI5 | 13 variasi penulisan menjadi 5 stasiun |
| 3 | Rekonstruksi `tanggal` lengkap dari `periode_data` (YYYYMM), `bulan`, dan hari | Kolom `tanggal` bertipe datetime. Kolom asli `tanggal` hanya berisi hari dalam bulan (1–31) |
| 4 | Konversi 6 polutan dan `max` ke numerik (`errors='coerce'`) | Karakter non-numerik menjadi NaN |
| 5 | Buang baris `TIDAK ADA DATA`, `kategori` kosong, atau semua polutan kosong | 21 baris dibuang. Termasuk 1 baris bertanggal tidak valid (31 September 2025, DKI5) |
| 6 | Urutkan menurut `stasiun`, lalu `tanggal` | Data urut waktu per stasiun |
| 7 | Imputasi median berjenjang: (`stasiun`, `bulan`), lalu `stasiun`, lalu global | 0 missing pada kolom polutan |
| 8 | Isi ulang `parameter_pencemar_kritis` dengan `idxmax` dari 6 polutan | 0 missing. Cocok 97,4% (3.346 dari 3.436) dengan label asli |
| 9 | Validasi `max` terhadap ambang resmi ISPU | 21 baris tidak konsisten (lihat bagian 5) |

Missing value polutan sebelum imputasi (setelah 21 baris dibuang): PM10 243, PM2.5 40, SO2 35, CO 29, O3 25, NO2 48. Sebanyak **348 baris** memiliki minimal satu nilai hasil imputasi.

Ambang kategori yang dipakai (Permen LHK P.14/MENLHK/SETJEN/KUM.1/7/2020): 1–50 BAIK, 51–100 SEDANG, 101–200 TIDAK SEHAT, 201–300 SANGAT TIDAK SEHAT, 301 ke atas BERBAHAYA.

## 3. Penambahan fitur dan kolom

| Kolom | Tipe | Isi | Asal |
|---|---|---|---|
| `tahun` | int | Tahun dari `periode_data` | Rekonstruksi tanggal |
| `tanggal` | datetime | Tanggal lengkap | Rekonstruksi tanggal |
| `hari` | int | Hari dalam minggu, 0 = Senin sampai 6 = Minggu | Turunan `tanggal` |
| `akhir_pekan` | int | 1 jika Sabtu atau Minggu | Turunan `hari` |
| `musim` | str | Kemarau (bulan 4–9) atau Hujan (bulan 10–3), mengacu BMKG | Turunan `bulan` |
| `flag_label_anomali` | int | 1 jika `kategori` tidak sesuai ambang resmi dari `max` | Validasi |
| `n_imputasi` | int | Jumlah polutan yang diimputasi pada baris itu | Setelah imputasi |
| `kritis_asli` | str | Label `parameter_pencemar_kritis` sebelum ditimpa | Sebelum idxmax |
| `kritis_seri` | int | 1 jika ada lebih dari satu polutan dengan nilai tertinggi (40 baris) | Sebelum idxmax |
| `pm25_rata7hari` (opsional) | float | Rata-rata PM2.5 7 hari terakhir per stasiun, jendela berbasis tanggal | Fitur rolling |

## 4. Fitur yang perlu dipakai

**Disarankan dipakai**

- Enam polutan: `pm_sepuluh`, `pm_duakomalima`, `sulfur_dioksida`, `karbon_monoksida`, `ozon`, `nitrogen_dioksida`. Catatan: `sulfur_dioksida` dipakai dengan hati-hati karena kualitasnya diragukan pada 2024 (lihat 5.1 dan 5.4). Bandingkan model dengan dan tanpa kolom ini.
- `stasiun` (kategorikal, 5 nilai).
- `bulan` (disarankan diubah menjadi sin/cos agar siklik), `hari`, `akhir_pekan`, `musim`.

**Boleh dipertimbangkan, dengan syarat**

- `n_imputasi`: berguna sebagai penanda kualitas data, tetapi hanya layak dipakai jika imputasi saat inferensi dijalankan dengan cara yang sama.
- `pm25_rata7hari` dan fitur rolling lain: hitung di `df_cleaned` yang masih utuh sebelum baris anomali dikeluarkan, gunakan jendela berbasis waktu (`"7D"`) dan `closed="left"`.
- `tahun`: tidak disarankan sebagai fitur karena ada pergeseran distribusi antar-tahun (bagian 5). Pakai untuk analisis dan split saja.

**Jangan dipakai sebagai fitur**

| Kolom | Alasan |
|---|---|
| `max` | `kategori` diturunkan langsung dari `max`, sehingga menyebabkan data leakage |
| `parameter_pencemar_kritis` | Argmax dari 6 polutan, ikut mengandung informasi `max` |
| `kritis_asli`, `kritis_seri` | Kolom audit |
| `flag_label_anomali` | Kolom audit, dihitung dari `kategori` (target) |
| `periode_data`, `tanggal` | Dipakai untuk pengurutan dan split, bukan fitur |

Keputusan tim yang masih terbuka: membuat fitur `max` dari keenam polutan (nilai tertinggi di antara polutan) secara praktis mereproduksi `max`, sehingga masalahnya menjadi hampir deterministik. Tentukan dulu apakah ini diperbolehkan untuk skenario penggunaan model.

## 5. Disclaimer

### 5.1 Data anomali (label tidak konsisten)

- 21 baris (0,60%) memiliki `kategori` yang tidak sesuai dengan `max`. Seluruhnya di **DKI1**, **1–28 Desember 2024**.
- 17 dari 21 baris jatuh pada 1–20 Desember 2024, saat nilai SO2 hampir konstan di 67–69 (rata-rata 68, standar deviasi 0,73), sementara PM2.5 pada hari yang sama bervariasi (standar deviasi 18). SO2 DKI1 pada November 2024 rata-rata 11,9 dan setelah 20 Desember kembali ke sekitar 13, jadi plateau ini naik dan turun mendadak. Pada baris itu `max` sama dengan nilai SO2. Diduga sensor SO2 bermasalah (macet), belum dikonfirmasi ke pemilik data.
- Jika SO2 diabaikan, 12 dari 21 label menjadi cocok. Artinya, pada sebagian baris label mungkin benar dan yang salah adalah `sulfur_dioksida` serta `max`. Ini dugaan, belum terbukti.
- 4 baris lain (tanggal 7, 21, 23, 28) tidak dijelaskan oleh SO2 dan tampak seperti salah label biasa.
- Ini adalah **label noise, bukan outlier**: nilai `max` pada baris tersebut tidak ekstrem.
- Baris ini **belum dibuang** dari `df_cleaned`. `df_cleaned` untuk EDA, `df_model` untuk modeling. Keputusan pembuangan belum final:
  - Opsi 1: buang 21 baris yang di-flag.
  - Opsi 2 (lebih konservatif): buang seluruh DKI1 1–20 Desember 2024 (20 hari), karena SO2 pada periode itu diduga rusak walau sebagian labelnya kebetulan cocok.
  - Tidak disarankan relabel otomatis dari `max`, karena `max` sendiri bisa tercemar.
- Disarankan membandingkan skor model dengan dan tanpa baris ini.

### 5.2 Lubang pada time series

- Total ada **20 hari tanpa data** dari 3.500 hari-stasiun yang seharusnya ada (5 stasiun × 700 hari): DKI1 1 hari, DKI2 3, DKI3 4, DKI4 10, DKI5 2.
- Lubang terpanjang hanya 2 hari berurutan, jadi dampaknya kecil.
- Membuang baris anomali akan menambah lubang. Untuk model yang hanya memakai nilai polutan di hari yang sama, ini tidak masalah. Untuk fitur lag atau rolling, hitung dulu sebelum baris dikeluarkan dan pakai jendela berbasis tanggal kalender, bukan jumlah baris, agar `shift` tidak mengambil hari yang salah.
- Jangan melakukan interpolasi atau split waktu seolah-olah data kontinu tanpa memeriksa lubang ini.

### 5.3 Imputasi

- Imputasi median dilakukan pada **seluruh data** sebelum split. Untuk modeling, ulangi di dalam `Pipeline` agar median hanya dihitung dari data train (menghindari leakage).
- Median `(stasiun, bulan)` mencampur tahun 2024 dan 2025, padahal ada pergeseran distribusi. Pertimbangkan `(stasiun, tahun, bulan)` atau interpolasi per stasiun sebagai pembanding.
- Pada data asli, `max` selalu sama dengan polutan tertinggi yang terukur, sehingga polutan yang hilang tidak mungkin melebihi `max`. Namun **58 baris** punya nilai imputasi yang melebihi `max`. Pada baris tersebut `parameter_pencemar_kritis` hasil idxmax bisa menunjuk ke nilai imputasi. Jangan memakai `max` untuk membatasi imputasi pada tahap modeling (leakage dan tidak tersedia saat deploy).
- PM10 paling banyak diimputasi (243 baris, sekitar 7%). Pola missing-nya belum diperiksa per stasiun dan periode.

### 5.4 Pergeseran distribusi antar-tahun

- Pada periode Januari–November, distribusi 2024 dan 2025 berbeda. Contoh: median SO2 turun dari 45 ke 29 (PSI 0,97), dan proporsi BAIK naik dari 5,9% ke 16,7%.
- Pergeseran SO2 kemungkinan besar sebagian merupakan artefak pengukuran atau pengolahan data, bukan perubahan udara. Dasarnya:
  - **Penurunan serentak.** Semua stasiun mengalami lompatan turun SO2 pada 14–21 Desember 2024 (DKI2 −49 pada 14 Des, DKI3 −43 pada 21 Des, DKI4 −32 pada 21 Des, DKI5 −36 pada 20 Des). Penurunan serempak di lima lokasi lebih mirip perubahan sistematis (kalibrasi, metode pengukuran, atau pengolahan data) daripada kejadian udara.
  - **SO2 2024 terlalu mulus di beberapa stasiun.** Rata-rata selisih harian SO2 (Maret–November) di DKI2 hanya 0,7 pada 2024 dan 3,1 pada 2025. Di DKI4 0,4 pada 2024 dan 1,7 pada 2025. PM2.5 pada periode 2024 yang sama bergerak rata-rata 11–14 per hari.
  - **Kasus DKI1 Desember 2024** (lihat 5.1) adalah salah satu gejalanya.
- Penyebab belum bisa dipastikan (sensor macet, pergantian alat atau metode, kalibrasi ulang, atau data dihaluskan/diisi oleh pengelola). Konfirmasi ke pemilik data (mis. DLH DKI atau sumber unduhan) diperlukan.
- Implikasi modeling: label di stasiun lain tetap konsisten dengan `max`, tetapi SO2 jarang menjadi polutan tertinggi di sana, jadi label tidak banyak bergantung padanya. Nilai SO2 tetap tidak bisa dipercaya penuh, dan model berisiko mempelajari pola palsu (mis. "SO2 tinggi dan mulus berarti 2024") yang tidak berlaku di 2025. Bandingkan model **dengan dan tanpa SO2**.
- Gunakan time-based split (latih 2024, uji 2025) sebagai uji ketahanan, di samping Stratified K-Fold.

### 5.5 Target dan label

- Kelas `SANGAT TIDAK SEHAT` hanya 1 baris (NO2 = 202, 2024). Gabungkan ke `TIDAK SEHAT` atau buang sebelum stratified split. `BERBAHAYA` tidak ada di data.
- Sekitar 4,5% data berada pada nilai `max` 48–52 dan 4,3% pada 98–102. Zona perbatasan ini kemungkinan jadi sumber utama salah klasifikasi.

### 5.6 Hal lain

- Pembagian musim mengikuti BMKG secara nasional. Pada data Jakarta, Oktober masih menyerupai pola kemarau (BAIK hanya sekitar 1%, lalu 24% di November). Ini pengamatan awal, belum diuji.
- Parameter kritis hasil idxmax pada 40 baris seri selalu memilih kolom pertama menurut urutan (PM10 mendahului PM2.5). Aturan seri belum ditetapkan.
- Hasil di dokumen ini berasal dari data saat ini (`data.xlsx`). Jika data diganti atau diperbarui, angka perlu dihitung ulang.