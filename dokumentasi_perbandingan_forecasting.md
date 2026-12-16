# Perbandingan Model Forecasting Polusi Udara Jakarta

Dokumen ini merangkum dan membandingkan hasil dari tiga notebook forecasting. Semuanya menjawab pertanyaan yang sama: **seberapa baik kita bisa meramal polusi udara besok?**

## 1. Kesimpulan singkat

1. **Untuk meramal nilai polutan, ARIMA lebih baik dari VAR.** ARIMA unggul di PM10, PM2.5, dan NO2. Di CO dan ozon keduanya hampir sama. SO2 belum bisa disimpulkan (lihat bagian 4).
2. **Untuk memberi peringatan hari TIDAK SEHAT, yang terbaik adalah ARIMA PM2.5 per stasiun dengan batas peringatan 90.** Cara ini menangkap 91 dari 161 kejadian TIDAK SEHAT di 2025. Kalau hanya menebak "besok sama seperti hari ini", yang tertangkap 61.
3. **Kekurangannya, alarm palsunya banyak.** Sekitar 2 dari 3 peringatan ternyata salah.
4. **PM2.5 adalah polutan paling berpengaruh.** PM2.5 menjadi penentu kategori di 333 dari 342 kejadian TIDAK SEHAT selama 2024-2025.

## 2. Tiga notebook yang dibandingkan

| | Notebook 1 | Notebook 2 | Notebook 3 |
|---|---|---|---|
| File | `data_forecasting.ipynb` | `data_forecasting_var.ipynb` | `data_forecasting_pm25_stasiun.ipynb` |
| Model | ARIMA | VAR | ARIMA |
| Yang diramal | 6 polutan | 6 polutan | PM2.5 saja |
| Data yang dipakai | Rata-rata semua stasiun | Rata-rata semua stasiun | Tiap stasiun sendiri-sendiri |
| Jumlah model | 6 (satu per polutan) | 1 (untuk 6 polutan sekaligus) | 5 (satu per stasiun) |
| Batas TIDAK SEHAT | Di atas 100 (aturan ISPU) | Di atas 100 (aturan ISPU) | Di atas 100, dan batas peringatan 90 |

**Bedanya ARIMA dan VAR:**
- **ARIMA** meramal satu polutan dari riwayat polutan itu sendiri.
- **VAR** meramal semua polutan sekaligus. Ramalan PM2.5, misalnya, juga melihat nilai PM10, NO2, dan polutan lain di hari sebelumnya.

## 3. Cara membandingkannya

Ketiga notebook memakai aturan yang sama:

- **Data belajar:** 2024. **Data tes:** Januari-November 2025.
- **Yang diramal:** satu hari ke depan. Setiap hari, model memakai data asli sampai kemarin.
- **Pembanding (baseline):** tebakan paling sederhana, yaitu "besok sama seperti hari ini". Model baru berguna kalau bisa mengalahkan tebakan ini.

**Cara menentukan kategori (role-based):** ikut aturan ISPU, bukan ditebak model. Nilai polutan tertinggi di hari itu menentukan kategorinya: sampai 50 BAIK, 51-100 SEDANG, di atas 100 TIDAK SEHAT. SANGAT TIDAK SEHAT digabung ke TIDAK SEHAT karena datanya hanya 1.

**Arti istilah:**

| Istilah | Artinya | Yang bagus |
|---|---|---|
| MAE | Rata-rata ramalan meleset berapa poin ISPU | Makin kecil |
| Recall | Dari semua hari TIDAK SEHAT, berapa persen yang tertangkap | Makin besar |
| Precision | Dari semua peringatan yang diberikan, berapa persen yang benar | Makin besar |
| F1 | Gabungan recall dan precision dalam satu angka | Makin besar |
| Macro F1 | Rata-rata F1 dari ketiga kategori | Makin besar |

## 4. Perbandingan 1: meramal nilai polutan

**ARIMA vs VAR pada rata-rata semua stasiun (Notebook 1 dan 2), dalam MAE:**

| Polutan | Baseline | ARIMA | VAR | Lebih baik |
|---|---|---|---|---|
| PM10 | 7,43 | **6,66** | 7,09 | ARIMA |
| PM2.5 | 11,79 | **10,26** | 11,00 | ARIMA |
| SO2 | 2,11 | 2,02 atau 3,46 | 2,04 | Belum pasti |
| CO | 3,19 | 2,79 | 2,79 | Seri |
| Ozon | 3,49 | 3,28 | 3,33 | Hampir sama |
| NO2 | 5,21 | **4,70** | 5,04 | ARIMA |

- ARIMA mengalahkan VAR di 9 dari 11 bulan untuk PM10 dan PM2.5, jadi keunggulannya cukup konsisten.
- VAR tetap lebih baik dari baseline di semua polutan.
- **Kenapa SO2 belum pasti?** Pengaturan (orde) ARIMA untuk SO2 berbeda antara dua notebook: (0,1,1) di Notebook 1 dan (3,1,2) di Notebook 2. Hasilnya ikut berbeda. Dengan orde pertama, ARIMA dan VAR praktis seri. Dengan orde kedua, VAR menang.
- **Kenapa VAR tidak lebih baik, padahal melihat lebih banyak data?** Kemungkinan karena VAR harus mempelajari jauh lebih banyak angka (72 koefisien) dari data belajar yang hanya sekitar satu tahun.

**ARIMA PM2.5 per stasiun (Notebook 3), dalam MAE:**

| Stasiun | Baseline | ARIMA |
|---|---|---|
| DKI1 Bundaran HI | 11,31 | **10,13** |
| DKI2 Kelapa Gading | 13,00 | **11,76** |
| DKI3 Jagakarsa | 13,06 | **11,04** |
| DKI4 Lubang Buaya | 12,64 | **10,92** |
| DKI5 Kebon Jeruk | 15,66 | **13,46** |
| **Semua stasiun** | 13,14 | **11,47** |

> **Jangan bandingkan langsung 10,26 dengan 11,47.** Angka pertama untuk rata-rata Jakarta, yang naik-turunnya lebih halus sehingga lebih mudah diramal. Yang adil adalah melihat perbaikannya dari baseline masing-masing, dan keduanya sama: error turun sekitar 13%.

## 5. Perbandingan 2: menebak kategori besok

Ini perbandingan utama, karena semua cara diuji pada data yang sama: 1.643 baris (satu baris = satu stasiun di satu hari), dengan 161 kejadian TIDAK SEHAT.

| Cara | Notebook | Akurasi | Macro F1 | F1 TIDAK SEHAT | Recall TIDAK SEHAT |
|---|---|---|---|---|---|
| Baseline: kategori kemarin | semua | 0,752 | 0,609 | 0,381 | 0,379 |
| ARIMA rata-rata Jakarta | 1 | 0,749 | 0,513 | 0,136 | 0,081 |
| VAR rata-rata Jakarta | 2 | 0,729 | 0,518 | 0,234 | 0,168 |
| ARIMA PM2.5 per stasiun, batas 100 | 3 | **0,774** | 0,600 | 0,318 | 0,242 |
| **ARIMA PM2.5 per stasiun, batas 90** | 3 | 0,732 | **0,625** | **0,433** | **0,565** |

**Dua hal yang membuat hasilnya membaik:**

1. **Meramal per stasiun.** Recall naik dari 0,081 ke 0,242. Saat semua stasiun dirata-rata, hari TIDAK SEHAT yang hanya terjadi di satu atau dua stasiun jadi tidak kelihatan.
2. **Menurunkan batas peringatan ke 90.** Recall naik lagi ke 0,565. Ramalan model cenderung mendekati nilai tengah, sehingga jarang menembus 100 walaupun kenyataannya TIDAK SEHAT.

Batas 90 belum dicoba di ARIMA dan VAR rata-rata Jakarta.

## 6. Harga yang harus dibayar: alarm palsu

| Cara | TIDAK SEHAT tertangkap (dari 161) | Alarm palsu | Precision |
|---|---|---|---|
| Baseline: kategori kemarin | 61 | 98 | 0,384 |
| Baseline: PM2.5 kemarin ≥ 94 | 83 | 178 | 0,318 |
| ARIMA per stasiun, batas 100 | 39 | 45 | **0,464** |
| ARIMA per stasiun, batas 90 | **91** | 168 | 0,351 |

- Batas 90 cocok kalau **melewatkan hari berbahaya dianggap lebih buruk** daripada salah memberi peringatan.
- Batas 90 adalah **peringatan dini**. Kategori resminya tetap memakai batas 100 sesuai aturan ISPU.
- Batas 90 dipilih dari data 2024, jadi data tes 2025 tidak ikut menentukan.
- Supaya adil, baseline juga dicarikan batas terbaiknya (94). Dibanding baseline itu, ARIMA menangkap 8 kejadian lebih banyak dengan 10 alarm palsu lebih sedikit. Lebih baik, tetapi selisihnya kecil.

**Hasil batas 90 per stasiun:**

| Stasiun | Kejadian TIDAK SEHAT | Tertangkap | Alarm palsu |
|---|---|---|---|
| DKI1 Bundaran HI | 31 | 17 | 40 |
| DKI2 Kelapa Gading | 30 | 15 | 38 |
| DKI3 Jagakarsa | 12 | 0 | 5 |
| DKI4 Lubang Buaya | 41 | 32 | 28 |
| DKI5 Kebon Jeruk | 47 | 27 | 57 |

Hasil terbaik ada di DKI4. Di DKI3 tidak ada satu pun yang tertangkap, jadi satu batas untuk semua stasiun belum cocok di sana.

## 7. Confidence level

Selain satu angka ramalan, model juga memberi rentang, misalnya "PM2.5 besok antara 50 dan 100". Pada tingkat kepercayaan 95%, nilai asli seharusnya masuk ke rentang itu di sekitar 95% hari.

| Polutan | ARIMA | VAR |
|---|---|---|
| PM10 | 94,3% | 94,0% |
| PM2.5 | 95,8% | 95,2% |
| SO2 | 78,1% | 94,0% |
| CO | 94,9% | 93,7% |
| Ozon | 94,0% | 93,4% |
| NO2 | 96,7% | 96,7% |

- Rentang dari kedua model bisa dipercaya, kecuali ARIMA untuk SO2 yang rentangnya terlalu sempit. Angka SO2 ini memakai orde (3,1,2).
- Rentang PM2.5 masih lebar, sekitar 25 poin ke atas dan ke bawah dari ramalan. Jadi ramalan PM2.5 belum terlalu presisi.
- Confidence level untuk model per stasiun (Notebook 3) belum dihitung.

## 8. Kelebihan dan kekurangan

| Model | Kelebihan | Kekurangan |
|---|---|---|
| ARIMA rata-rata Jakarta | Paling akurat untuk gambaran umum Jakarta | Hampir tidak bisa menangkap hari TIDAK SEHAT di tiap stasiun (13 dari 161) |
| VAR rata-rata Jakarta | Bisa menunjukkan polutan mana yang membantu meramal polutan lain. Contohnya, PM10 dan NO2 membantu meramal PM2.5 | Error lebih besar dari ARIMA di PM10, PM2.5, dan NO2 |
| ARIMA PM2.5 per stasiun, batas 90 | Paling banyak menangkap hari TIDAK SEHAT dan hasilnya spesifik per stasiun | Banyak alarm palsu, hanya meramal PM2.5, dan gagal di DKI3 |

**Rekomendasi:**
- Untuk **ramalan nilai polutan Jakarta**, pakai ARIMA (Notebook 1).
- Untuk **peringatan hari TIDAK SEHAT**, pakai ARIMA PM2.5 per stasiun dengan batas 90 (Notebook 3).

## 9. Batasan

- **Data hanya 2024-2025 (23 bulan).** Pola tahunan, misalnya musim kemarau dan hujan, belum bisa dipelajari dengan baik.
- **Model hanya belajar dari 2024** dan tidak dilatih ulang selama 2025, padahal kadar beberapa polutan sudah berubah.
- **Keunggulan model per stasiun belum pasti berulang.** Di data validasi 2024, baseline "PM2.5 kemarin" masih sedikit lebih baik (F1 0,395 vs 0,379). Keunggulan ARIMA baru terlihat di 2025.
- **Notebook 3 hanya melihat PM2.5.** Hari yang kategorinya ditentukan polutan lain bisa salah ditebak.
- **Data stasiun tidak selalu lengkap.** Ada 19 dari 700 hari yang datanya kurang dari 5 stasiun.
- **Data SO2 perlu dicek.** Nilainya turun tajam di Desember 2024 dan penyebabnya belum diketahui.

## 10. Langkah berikutnya

1. Membuat **SARIMA** untuk melengkapi perbandingan yang diminta mentor.
2. Menyepakati **satu orde ARIMA untuk SO2**, supaya hasil Notebook 1 dan 2 sama.
3. Mencoba **batas peringatan berbeda per stasiun**, terutama untuk DKI3.
4. Mencoba **melatih ulang model secara berkala**, misalnya setiap bulan.
