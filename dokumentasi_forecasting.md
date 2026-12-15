# Dokumentasi Forecasting Polutan Udara (ARIMA per Polutan, Prediksi Satu Hari ke Depan)

Disusun 15 Desember 2026, diperbarui setelah pendekatan disederhanakan: notebook hanya memuat alur yang dipakai (split 2024/2025, prediksi satu hari ke depan, kategori besok). Kode forecasting 30 hari, evaluasi pada test November, dan inference 30 hari sudah dihapus.

## 1. Perubahan rencana

- Arahan mentor: tidak memakai clustering (C9 di PDF), langsung forecasting time series. Fitur yang diramalkan adalah polutan satu per satu tanpa `max`, dengan model ARIMA.
- Keputusan: seluruh enam polutan dimasukkan (PM10, PM2.5, SO2, CO, ozon, NO2), sehingga ada 6 model, masing-masing memakai rata-rata harian seluruh stasiun.
- Setelah forecasting, dilakukan EDA untuk melihat polutan mana yang paling memengaruhi penentuan kategori. **Bagian ini belum dikerjakan.**
- File `c9_clustering.py` tidak terpakai lagi. `c8_rekomendasi_fitur.py` (fitur lag dan rolling untuk model klasifikasi) juga belum jelas relevansinya dengan pendekatan ini. Dampak perubahan ini pada tugas Kiki dan Josua di PDF belum dibahas.

## 2. Dataset yang dipakai

| Kebutuhan | Dataset | Alasan |
|---|---|---|
| Forecasting polutan (file ini) | `ispu_cleaned.csv` (3.480 baris) | Selisih dengan `ispu_model.csv` hanya 21 baris anomali label (DKI1, 1-28 Desember 2024). Yang bermasalah adalah label kategori, sedangkan forecasting memakai nilai polutan. Memakai `ispu_cleaned.csv` membuat tidak ada hari yang hilang pada Desember 2024 |
| EDA pengaruh polutan terhadap kategori (berikutnya) | `ispu_model.csv` (3.459 baris) | Analisis ini memakai label `kategori`, sehingga baris dengan label tidak konsisten sebaiknya dikeluarkan |

Pada 21 baris itu, satu-satunya nilai yang mencurigakan adalah SO2 DKI1 (konstan 67-69 selama 1-20 Desember 2024). Nilai ini ikut dalam rata-rata harian dan menaikkan rata-rata SO2 Jakarta rata-rata 3,1 poin pada 20 hari tersebut (maksimal 5,7). Jika nilai itu dibuang, metrik uji SO2 hampir tidak berubah, sehingga tidak ditambahkan cell pembersihan khusus.

## 3. Keputusan desain

| Keputusan | Pilihan | Catatan |
|---|---|---|
| Jumlah model | 6 (PM10, PM2.5, SO2, CO, ozon, NO2) | SO2 diikutkan, dengan catatan kualitas data di bagian 5 |
| Satu deret per polutan | Rata-rata harian dari seluruh stasiun yang tercatat | Jumlah stasiun per hari: 5 stasiun pada 681 hari, 4 pada 18 hari, 3 pada 1 hari. Alternatif: satu model per stasiun per polutan (30 model), tidak dipilih agar jumlah model tidak bertambah |
| Split | Train 2024 (366 hari), test Januari-November 2025 (334 hari) | Split yang sama dipakai untuk analisis stasioneritas, ACF/PACF, pencarian orde, dan prediksi |
| Cara prediksi | Satu hari ke depan, parameter dilatih pada 2024 dan dibuat tetap | Setiap hari data aktual hari sebelumnya dipakai untuk meramal hari berikutnya |
| Orde `d` | Dari uji ADF pada data train | PM10, PM2.5, SO2, dan CO `d = 1`. Ozon dan NO2 `d = 0` |
| Orde `p` dan `q` | Pencarian 0-3 dengan AIC terkecil | Pada contoh format, orde memakai default (1,1,1). Di sini dicari per polutan karena karakter polutan berbeda |
| Seasonal | Tidak dipakai | Pola mingguan sampai 6 bulanan tidak menonjol dibanding data acak (bagian 6). Pola tahunan ada pada PM tetapi belum bisa dimodelkan dengan data 23 bulan |
| Nilai hasil imputasi | Tetap dipakai | 348 baris punya imputasi. Selisih rata-rata harian dibanding hanya memakai baris tanpa imputasi sekitar 0,5-1,7 poin ISPU |
| Kategori | Nilai tertinggi dari enam polutan, ambang ISPU 50 dan 100 | SANGAT TIDAK SEHAT digabung ke TIDAK SEHAT sehingga ada 3 kelas |
| Metrik utama | Macro F1 | F1 tiap kelas dirata-ratakan sama besar, sehingga kelas langka TIDAK SEHAT sama pentingnya dengan SEDANG. Dilaporkan bersama F1 per kelas dan recall TIDAK SEHAT |

## 4. Hasil

Orde: PM10 (1,1,2), PM2.5 (1,1,1), SO2 (3,1,2), CO (1,1,2), ozon (1,0,2), NO2 (2,0,1).

Rata-rata polutan pada data test lebih rendah dari data train: SO2 turun 21,5%, ozon 21,0%, CO 18,6%, PM10 9,9%, sedangkan PM2.5 (-1,6%) dan NO2 (+0,3%) relatif stabil.

**Nilai polutan (MAE prediksi satu hari, Januari-November 2025)**

| Polutan | MAE ARIMA | MAE baseline (kemarin) |
|---|---|---|
| PM10 | 6,66 | 7,43 |
| PM2.5 | 10,26 | 11,79 |
| SO2 | 3,75 | 2,11 |
| CO | 2,79 | 3,19 |
| Ozon | 3,28 | 3,49 |
| NO2 | 4,70 | 5,21 |

**Kategori besok.** Karena modelnya memakai rata-rata seluruh stasiun, evaluasi dilakukan terhadap dua target: *kategori rata-rata Jakarta* (dari nilai tertinggi rata-rata harian polutan, target turunan yang tidak ada di dataset) dan *kategori asli per stasiun* (kolom `kategori`, dengan prediksi yang sama dipakai untuk semua stasiun).

| Target | Metode | Akurasi | Macro F1 | F1 BAIK | F1 SEDANG | F1 TIDAK SEHAT | Recall TIDAK SEHAT |
|---|---|---|---|---|---|---|---|
| Kategori Jakarta (334 hari) | Baseline (kemarin) | 0,781 | 0,594 | 0,713 | 0,852 | 0,217 | 0,217 |
| Kategori Jakarta (334 hari) | ARIMA | 0,823 | 0,601 | 0,710 | 0,885 | 0,207 | 0,130 |
| Kategori stasiun (1.643 baris) | Baseline (kemarin) | 0,752 | 0,609 | 0,615 | 0,832 | 0,381 | 0,379 |
| Kategori stasiun (1.643 baris) | ARIMA | 0,749 | 0,513 | 0,566 | 0,836 | 0,136 | 0,081 |

## 5. Temuan dan batasan

1. **Nilai polutan besok** lebih akurat diprediksi ARIMA daripada baseline "kemarin" pada lima polutan (error 6-13% lebih kecil). SO2 lebih buruk (3,75 vs 2,11), kemungkinan terkait pergeseran level sekitar Desember 2024 (belum diuji).
2. **Pada kategori Jakarta**, macro F1 ARIMA dan baseline hampir sama (0,601 vs 0,594). Kelas TIDAK SEHAT hanya 23 hari (3 yang tertangkap), sehingga selisih 0,007 tidak bermakna.
3. **Pada kategori asli per stasiun**, ARIMA lebih buruk dari baseline (macro F1 0,513 vs 0,609). Dari 161 hari TIDAK SEHAT, 148 diprediksi SEDANG dan hanya 13 yang tertangkap. Rata-rata seluruh stasiun menyembunyikan hari TIDAK SEHAT yang hanya terjadi di sebagian stasiun, dan prediksi ARIMA cenderung mendekati rata-rata sehingga nilai tinggi terlewat.
4. **Macro F1** cocok untuk kasus multikelas dengan kelas timpang, tetapi mudah berubah oleh sedikit kasus pada kelas kecil, sehingga perlu dilaporkan bersama F1 per kelas dan recall TIDAK SEHAT.
5. **SO2 perlu dibaca hati-hati.** Rata-rata SO2 Jakarta turun dari sekitar 55 (1-20 Desember 2024) menjadi sekitar 17 (21-31 Desember 2024), penurunan serentak antar stasiun yang tidak dibersihkan. Autokorelasi lag 1 SO2 sebesar 0,94, jauh di atas polutan lain (0,54-0,81). Orde SO2 (3,1,2) lebih kompleks dari pola ACF dan PACF, dan p = 3 berada di batas atas pencarian. Penyebab pergeseran belum dikonfirmasi ke pemilik data.
6. **Pengaruh polutan terhadap kategori (ringkasan awal, pada `ispu_model.csv`):** SO2 adalah parameter kritis pada 6,1% hari (PM2.5 85,2%, PM10 5,4%, NO2 2,0%, ozon 1,3%, CO 0%). Pada hari TIDAK SEHAT, 333 dari 342 kejadian dipicu PM2.5 dan hanya 1 oleh SO2. EDA lengkap belum dikerjakan.

**Batasan model (juga ada di notebook):**

- Satu model per polutan memakai rata-rata seluruh stasiun, sehingga perbedaan antar stasiun tidak tertangkap dan hari TIDAK SEHAT yang hanya terjadi di sebagian stasiun sering terlewat.
- Model univariat, tidak memakai informasi polutan lain.
- Parameter dilatih pada 2024 dan dibuat tetap selama 2025, padahal ada pergeseran level pada beberapa polutan.
- Prediksi cenderung mendekati rata-rata sehingga nilai tinggi mendekati ambang 100 sering terlewat.

## 6. Pengecekan periode seasonal (7, 30, 90, 180, dan 365)

Tujuan: memastikan tidak ada pola seasonal yang terlewat. Dikerjakan pada cell 09 dan 10 di `forecasting_ispu.py`.

**Periode 12 bulan adalah 365 hari (bukan 3600).** Periode 365 tidak bisa dijalankan dengan `seasonal_decompose` karena butuh minimal dua siklus penuh (730 hari), sedangkan data hanya 700 hari. `STL` dengan periode 365 memang bisa dijalankan, tetapi hasilnya tidak bermakna (residual 0), jadi tidak dipakai.

**Periode 7, 30, 90, dan 180: kekuatan seasonal (0 sampai 1) dibanding data yang urutannya diacak**

| Periode | Kekuatan data asli | Kekuatan data acak | Catatan |
|---|---|---|---|
| 7 | 0,01-0,05 | 0,01 | NO2 sedikit lebih tinggi (0,05 vs 0,01) |
| 30 | 0,03-0,06 | 0,04-0,05 | Tidak berbeda |
| 90 | 0,15-0,19 | 0,14-0,17 | PM10 sedikit lebih tinggi (0,19 vs 0,14) |
| 180 | 0,27-0,44 | 0,33-0,36 | Ozon sedikit lebih tinggi (0,44 vs 0,33) |

Angka naik seiring periode semata karena siklus yang dirata-ratakan makin sedikit, bukan karena pola nyata. Data asli hampir sama dengan data acak, sehingga tidak ada pola mingguan, bulanan, 3 bulanan, maupun 6 bulanan yang menonjol. Perbandingan dengan data acak adalah acuan kasar, bukan uji statistik formal.

**Pola tahunan (dicek dengan cara lain)**

| Polutan | ACF lag 91 | ACF lag 182 | ACF lag 274 | ACF lag 365 | Korelasi pola bulanan 2024 vs 2025 | Selisih rata-rata 2025 - 2024 |
|---|---|---|---|---|---|---|
| PM10 | 0,03 | -0,38 | -0,05 | 0,41 | 0,90 | -6,5 |
| PM2.5 | 0,02 | -0,45 | 0,03 | 0,40 | 0,93 | -4,0 |
| SO2 | 0,17 | -0,32 | -0,15 | 0,61 | 0,84 | -8,5 |
| CO | 0,07 | -0,10 | -0,08 | 0,14 | 0,24 | -3,5 |
| Ozon | -0,02 | -0,13 | -0,07 | 0,23 | 0,72 | -6,5 |
| NO2 | 0,03 | -0,27 | 0,00 | 0,16 | 0,50 | -0,5 |

- **PM10 dan PM2.5 jelas memiliki pola tahunan** (ACF negatif di lag 182, positif di lag 365, pola bulanan nyaris sama antar tahun, tinggi pada Mei-Oktober). Ini sejalan dengan temuan EDA.
- **SO2 dan ozon** polanya mirip, tetapi bercampur dengan pergeseran level setelah Desember 2024 (rata-rata 2025 lebih rendah), sehingga belum bisa dipastikan sebagai pola musiman. **NO2 dan CO** tidak jelas.
- Siklus tahunan hanya berulang sekali pada data 23 bulan, sehingga belum cukup untuk SARIMA periode 365.

**Keputusan:** model utama tetap ARIMA tanpa seasonal, sesuai kriteria bahwa seasonal yang mingguan sampai 6 bulanan tidak ada. Pola tahunan pada PM menjadi opsi pengembangan.

**Uji cepat opsi ARIMAX (di luar notebook, pada split lama dengan test 30 hari November 2025, dan tidak lagi ada di `forecasting_ispu.py`):** orde ARIMA yang sama ditambah sin dan cos hari dalam tahun sebagai variabel eksternal.

| Polutan | MAE 30 hari ARIMA | MAE 30 hari ARIMAX | MAE 1 hari ARIMA | MAE 1 hari ARIMAX |
|---|---|---|---|---|
| PM10 | 17,87 | 14,00 | 8,51 | 8,23 |
| PM2.5 | 19,67 | 14,90 | 10,52 | 10,10 |
| SO2 | 4,17 | 3,97 | 2,22 | 2,23 |
| CO | 5,90 | 5,58 | 3,20 | 3,20 |
| Ozon | 6,48 | 5,99 | 2,59 | 2,57 |
| NO2 | 11,13 | 9,88 | 6,76 | 6,58 |

Error forecast 30 hari turun pada keenam polutan (paling besar pada PM10 dan PM2.5), sedangkan prediksi satu hari praktis tidak berubah. Interpretasikan dengan hati-hati: hanya satu jendela test (November 2025), data train sudah memuat November 2024 sehingga musim yang diuji pernah dilihat model, dan ada peringatan konvergensi pada beberapa model. Hasil ini belum bisa dianggap bukti.

## 7. Error menurut jarak prediksi (evaluasi rolling, di luar notebook)

Dikerjakan untuk menjawab apakah model lebih baik pada prediksi jangka pendek daripada jangka panjang. Tidak ada di `forecasting_ispu.py`.

**Metode:** 18 titik awal, satu setiap 14 hari dari 24 Februari sampai 20 Oktober 2025. Di setiap titik awal, model dilatih ulang pada data sampai titik itu (minimal 420 hari), lalu meramal 30 hari ke depan. Orde ARIMA memakai orde dari split lama (dicari memakai data sampai 31 Oktober 2025, sehingga ada sedikit pengaruh data yang belum terlihat). Split dan orde itu sudah tidak ada di notebook. Baseline: nilai terakhir diulang.

**MAE ARIMA menurut jarak prediksi (hari)**

| Polutan | h=1 | h=2 | h=3 | h=7 | h=14 | h=30 |
|---|---|---|---|---|---|---|
| PM10 | 5,8 | 6,6 | 8,9 | 7,5 | 5,1 | 8,3 |
| PM2.5 | 10,5 | 11,3 | 14,5 | 13,4 | 7,8 | 12,8 |
| SO2 | 2,1 | 2,0 | 2,5 | 2,1 | 3,5 | 3,2 |
| CO | 2,4 | 2,9 | 3,6 | 3,7 | 2,8 | 3,1 |
| Ozon | 4,2 | 3,6 | 4,2 | 5,4 | 4,5 | 3,9 |
| NO2 | 2,9 | 5,6 | 6,5 | 5,6 | 4,5 | 6,7 |

**Rasio MAE ARIMA terhadap baseline (di bawah 1 berarti ARIMA lebih baik)**

| Polutan | h=1 | h=2 | h=3 | h=7 | h=14 | h=30 |
|---|---|---|---|---|---|---|
| PM10 | 0,72 | 0,87 | 0,99 | 0,81 | 0,92 | 0,92 |
| PM2.5 | 0,86 | 1,04 | 0,99 | 0,96 | 0,81 | 0,78 |
| SO2 | 0,92 | 0,97 | 0,85 | 0,87 | 0,92 | 0,92 |
| CO | 0,83 | 0,75 | 0,71 | 0,86 | 0,71 | 0,72 |
| Ozon | 0,85 | 0,78 | 0,91 | 0,88 | 0,87 | 0,71 |
| NO2 | 0,74 | 0,88 | 0,90 | 0,90 | 0,82 | 0,86 |

**Temuan**

1. **Error tidak banyak naik seiring jarak prediksi.** Rata-rata MAE untuk h=1-7 dan h=1-30 hampir sama pada PM10 (8,1 vs 8,2), PM2.5 (13,3 vs 13,9), CO (3,1 vs 3,2), dan ozon (4,5 vs 4,4). Kenaikannya lebih terlihat pada SO2 (2,2 vs 2,9) dan NO2 (5,0 vs 5,6). Error besar sudah muncul sejak h=1, karena fluktuasi harian polutan yang besar tidak bisa diprediksi pada jarak berapa pun.
2. **Selisih besar antara error satu hari dan 30 hari pada test November (misalnya PM10 8,5 vs 17,9) sebagian besar berasal dari penurunan musiman November**, bukan dari jarak prediksi. Forecast jangka panjang gagal mengikuti perubahan musim, sedangkan prediksi satu hari dikoreksi oleh data terbaru.
3. **Terhadap baseline, ARIMA sedikit lebih baik di hampir semua jarak** (rasio 0,71-0,99, kecuali PM2.5 pada h=2 yang 1,04). Pada h=1 error ARIMA lebih kecil sekitar 8-28%. Dengan hanya 18 titik awal, ini berupa kecenderungan, bukan kepastian.
4. **Satu pencocokan model gagal dan dikecualikan:** ozon pada titik awal 22 September 2025 menghasilkan konstanta -226,8 dan forecast -226,8 (error 246), yang merusak rata-rata sebelum dikecualikan. Pada notebook saat ini, prediksi semua polutan berada dalam rentang data train, tetapi risiko ini perlu diantisipasi, misalnya dengan memeriksa bahwa forecast berada dalam rentang data.

## 8. Uji pembanding model per stasiun (di luar notebook)

ARIMA per stasiun (30 model, train 2024, prediksi satu hari Januari-November 2025, label kategori asli per stasiun) menghasilkan recall TIDAK SEHAT 0,22 dan macro F1 0,58. Hasil ini lebih baik dari rata-rata Jakarta pada uji yang sama (recall 0,08, macro F1 0,51), tetapi masih di bawah baseline "kategori kemarin" (recall 0,38, macro F1 0,61). Menurunkan ambang peringatan (misalnya max prediksi >= 90) menaikkan recall tetapi menambah peringatan palsu. Ambang itu belum divalidasi pada data terpisah.

## 9. Belum dikerjakan

- EDA pengaruh polutan terhadap kategori (dengan `ispu_model.csv`). Bagian EDA sebelumnya yang membahas polutan per kategori dan parameter pencemar kritis bisa disalin dari notebook EDA Anda. SO2 sebaiknya ikut dianalisis dengan catatan kualitas data 2024.
- Inference kategori besok yang sesungguhnya (melatih pada seluruh data lalu memprediksi 1 Desember 2025). Notebook saat ini hanya mengevaluasi Januari-November 2025.
- Pemilihan ambang peringatan dengan data validasi terpisah, dan model per stasiun jika diputuskan.
- Konfirmasi pergeseran SO2 (dan polutan lain) ke pemilik data.

## 10. File dan status pengujian

| File | Isi |
|---|---|
| `forecasting_ispu.py` | 20 cell kode forecasting dengan insight, mengikuti format `P1LC4_darrell_chesta.ipynb` |
| `dokumentasi_forecasting.md` | Dokumen ini |

- Format: `# %%` adalah cell kode, `# %% [markdown]` adalah cell markdown (isi dalam docstring). Bisa dijalankan per cell di VS Code atau diubah menjadi notebook dengan `jupytext --to ipynb forecasting_ispu.py`. Cell pertama hasil konversi berisi komentar penjelasan dan boleh dihapus.
- Letakkan `ispu_cleaned.csv` satu folder dengan file ini. Library tambahan: `statsmodels`.
- **Status pengujian:** file dijalankan penuh pada `ispu_cleaned.csv` di sandbox (pandas 3, statsmodels 0.15) tanpa error, dan semua angka insight diambil dari hasil itu. Grafik yang saya lihat langsung: ACF/PACF pada train 2024 dan time series lima polutan non-SO2 (dari versi sebelum SO2 ditambahkan). Panel time series SO2, decomposition, plot rata-rata bulanan 2024 vs 2025, dan plot train-test tidak saya lihat, insight-nya berasal dari angka. Belum dijalankan di komputer Anda atau versi library Anda.
