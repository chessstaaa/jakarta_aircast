# Forecasting Polusi per Stasiun dengan VAR

Dokumen ini menjelaskan cara kami meramal polusi udara besok di tiap stasiun Jakarta, seberapa akurat hasilnya, perbandingannya dengan ARIMA, dan cara memakai modelnya.

## 1. Kesimpulan singkat

1. **Meramal per stasiun lebih akurat daripada memakai rata-rata Jakarta**, untuk keenam polutan.
2. **Model per stasiun punya dasar statistik.** Uji ANOVA menunjukkan kadar keenam polutan berbeda signifikan antar stasiun.
3. **VAR per stasiun mengalahkan tebakan "besok sama seperti kemarin"** di 19 dari 30 ramalan, termasuk PM2.5 di kelima stasiun.
4. **Pada data rata-rata Jakarta, ARIMA sedikit lebih akurat dari VAR** untuk sebagian besar polutan. Perbandingan di tingkat stasiun belum ada di proyek ini.
5. Model VAR sudah disimpan dan bisa dipakai untuk meramal besok.

## 2. File yang dipakai

| File | Isi |
|---|---|
| `data_forecasting_var_per_stasiun.ipynb` | Menyiapkan data, uji ANOVA, melatih model, menghitung error, dan menyimpan model |
| `data_inference_var_per_stasiun.ipynb` | Memakai model yang sudah jadi untuk meramal besok |
| `models/var_per_stasiun.pkl` | 5 model VAR yang dilatih dengan data 2024 |
| `datasets/ispu_per_stasiun.csv` | Data harian per stasiun yang sudah diinterpolasi |

## 3. Data

- 5 stasiun, 6 polutan (PM10, PM2.5, SO2, CO, ozon, NO2), 1 Januari 2024 sampai 30 November 2025.
- Data kosong diisi dengan **interpolasi linear per stasiun**: nilai yang hilang diisi garis lurus antara hari sebelum dan sesudahnya, di stasiun yang sama.
- Nilai yang diisi **median** di notebook cleaning dikosongkan dulu, lalu diisi ulang dengan interpolasi. Jadi cara pengisiannya sama untuk semua data.
- PM10 paling banyak kosong: 118 hari di DKI2, 80 di DKI5, dan 52 di DKI4. Di DKI2 pernah kosong 107 hari berturut-turut.

**Nilai hasil interpolasi tidak ikut dinilai.** Garis lurus mudah ditebak, sehingga error akan terlihat lebih bagus dari yang sebenarnya. Error hanya dihitung di hari yang nilai hari itu dan kemarinnya asli.

## 4. Kenapa per stasiun? Uji ANOVA

ANOVA dipakai untuk mengecek apakah rata-rata polutan di 5 stasiun memang berbeda. Data yang dipakai hanya nilai asli tahun 2024.

| Polutan | p-value | Besar perbedaan (eta squared) | Pasangan stasiun yang berbeda (dari 10) |
|---|---|---|---|
| SO2 | < 0,001 | 0,536 (besar) | 9 |
| Ozon | < 0,001 | 0,505 (besar) | 7 |
| NO2 | < 0,001 | 0,443 (besar) | 9 |
| CO | < 0,001 | 0,265 (besar) | 7 |
| PM10 | < 0,001 | 0,113 (sedang) | 9 |
| PM2.5 | < 0,001 | 0,022 (kecil) | 4 |

- **Semua p-value di bawah 0,05**, jadi kadar polutan antar stasiun berbeda signifikan.
- **Besar perbedaannya tidak sama.** SO2, ozon, dan NO2 sangat berbeda. PM2.5 berbeda, tetapi tipis.
- Pasangan stasiun yang berbeda dicari dengan uji Tukey. Uji Kruskal-Wallis juga dijalankan dan kesimpulannya sama.

## 5. Cara kerja model

**VAR (Vector Autoregression)** meramal semua polutan sekaligus. Ramalan PM2.5 di satu stasiun tidak hanya melihat PM2.5 hari-hari sebelumnya, tetapi juga PM10, NO2, dan polutan lain di stasiun itu. Ada **5 model**, satu untuk tiap stasiun.

Langkah untuk tiap stasiun:

1. **Cek kestabilan data (uji ADF).** Polutan yang rata-ratanya masih naik-turun diubah menjadi selisih dari kemarin (differencing).
2. **Pilih jumlah lag**, yaitu berapa hari ke belakang yang dilihat, memakai AIC (maksimal 7 hari).
3. **Latih dengan data 2024**, lalu ramal satu hari ke depan sepanjang Januari-November 2025.

**Ukuran penilaian: MAE**, yaitu rata-rata ramalan meleset berapa poin ISPU. Makin kecil makin baik. Pembandingnya adalah **baseline**, tebakan paling sederhana: "besok sama seperti kemarin".

## 6. Hasil VAR

**Per stasiun dibanding rata-rata Jakarta (MAE):**

| Polutan | Baseline | VAR rata-rata Jakarta | VAR per stasiun |
|---|---|---|---|
| PM10 | 9,22 | 10,66 | **8,71** |
| PM2.5 | 13,15 | 13,80 | **12,12** |
| SO2 | **2,51** | 7,75 | 2,68 |
| CO | 3,59 | 4,00 | **3,43** |
| Ozon | **4,04** | 6,11 | 4,10 |
| NO2 | 7,08 | 11,71 | **6,97** |

- VAR per stasiun lebih akurat dari VAR rata-rata Jakarta di semua polutan.
- **Hasil ini sejalan dengan ANOVA.** Polutan yang paling berbeda antar stasiun (SO2, ozon, NO2) juga yang paling terbantu oleh model per stasiun.
- SO2 dan ozon masih sedikit kalah dari baseline.

**PM2.5 di tiap stasiun (MAE):**

| Stasiun | Baseline | VAR | Selisih |
|---|---|---|---|
| DKI1 Bundaran HI | 11,43 | **10,59** | 0,84 |
| DKI2 Kelapa Gading | 12,93 | **12,33** | 0,59 |
| DKI3 Jagakarsa | 13,01 | **11,58** | 1,43 |
| DKI4 Lubang Buaya | 12,52 | **11,33** | 1,19 |
| DKI5 Kebon Jeruk | 15,91 | **14,82** | 1,10 |

Selisih dihitung sebelum pembulatan. Hasil lengkap untuk 30 ramalan ada di notebook.

## 7. Perbandingan VAR dan ARIMA (rata-rata Jakarta)

Perbandingan ini diambil dari `data_forecasting_var.ipynb`. Keduanya meramal **rata-rata semua stasiun**, dengan data dan pembagian tahun yang sama.

| | VAR | ARIMA |
|---|---|---|
| Yang dilihat saat meramal | Semua polutan sekaligus | Hanya polutan itu sendiri |
| Jumlah model | 1 (untuk 6 polutan) | 6 (satu per polutan) |

**Hasil (MAE):**

| Polutan | Baseline | VAR | ARIMA |
|---|---|---|---|
| PM10 | 7,43 | 7,09 | **6,66** |
| PM2.5 | 11,79 | 11,00 | **10,26** |
| SO2 | 2,11 | **2,04** | 3,46 |
| CO | 3,19 | 2,79 | 2,79 |
| Ozon | 3,49 | 3,33 | **3,28** |
| NO2 | 5,21 | 5,04 | **4,70** |

- **ARIMA lebih akurat** di PM10, PM2.5, dan NO2. Di CO dan ozon keduanya hampir sama.
- **SO2 belum bisa dijadikan patokan.** Setelah orde ARIMA diperbarui di `data_forecasting.ipynb`, MAE SO2 turun menjadi 1,93.
- **Kemungkinan penyebab ARIMA lebih akurat:** VAR harus mempelajari jauh lebih banyak angka, sedangkan data belajarnya hanya satu tahun.

**Tabel ini tidak bisa dibandingkan langsung dengan bagian 6.** Di sini yang diramal adalah rata-rata Jakarta, yang naik-turunnya lebih halus sehingga lebih mudah diramal. Datanya juga masih versi sebelum interpolasi per stasiun.

## 8. Inference: meramal besok

Model yang dipakai **sama persis dengan model di bagian 6**. Modelnya belajar dari data 2024 dan tidak dilatih ulang, jadi MAE di bagian 6 memang milik model ini. Data terbaru hanya dipakai sebagai masukan untuk meramal besok.

**Ramalan untuk 1 Desember 2025:**

| Stasiun | Kategori | Polutan penentu | Ramalan | Interval 95% |
|---|---|---|---|---|
| DKI1 Bundaran HI | SEDANG | PM2.5 | 74,0 | 47,0 - 101,0 |
| DKI2 Kelapa Gading | SEDANG | PM2.5 | 70,8 | 44,2 - 97,4 |
| DKI3 Jagakarsa | SEDANG | NO2 | 61,6 | 25,9 - 97,3 |
| DKI4 Lubang Buaya | SEDANG | PM2.5 | 63,4 | 34,9 - 92,0 |
| DKI5 Kebon Jeruk | SEDANG | PM2.5 | 71,5 | 40,6 - 102,5 |

- **Kategori tidak ditebak model**, tetapi dihitung dari aturan ISPU (role-based): polutan dengan nilai tertinggi menentukan kategorinya.
- Intervalnya lebar. Di DKI1 dan DKI5 batas atasnya melewati 100, jadi TIDAK SEHAT masih mungkin terjadi.
- Nilai asli 1 Desember 2025 tidak ada di data, jadi ramalan ini belum bisa dicek.

### Pesan buat masyarakat

Angka ISPU susah dipahami orang awam, jadi notebook inference juga mengubah ramalan menjadi pesan biasa. Contohnya untuk DKI1:

> 🔵 **DKI1 BUNDARAN HI | 1 Desember 2025 | SEDANG**
> - **Kondisi:** Udara diperkirakan masih bisa diterima, tapi tidak sepenuhnya bersih. Kira-kira lebih baik dari hari sebelumnya.
> - **Paling tinggi:** debu super halus (PM2.5). Ukurannya jauh lebih kecil dari rambut, jadi bisa masuk sampai ke dalam paru-paru.
> - **Semua orang:** Masih bisa berkegiatan di luar.
> - **Perlu hati-hati:** anak-anak, lansia, ibu hamil, serta penderita penyakit jantung dan paru. Kurangi kegiatan fisik yang terlalu lama atau terlalu berat.
> - ⚠️ **Waspada:** ramalan bisa meleset. Udara masih mungkin jadi TIDAK SEHAT, jadi cek lagi kondisi udara sebelum keluar.

Cara pesannya dibuat:

- **Saran dan warna** mengikuti kategori, diambil dari [Permen LHK No. P.14/2020](https://peraturan.go.id/files/bn774-2020.pdf) Lampiran II.
- **Kelompok yang perlu hati-hati** dari [Katadata](https://katadata.co.id/berita/nasional/6b0f7305933f8/kampar-riau-jadi-wilayah-paling-berpolusi-udara-di-indonesia-pagi-ini).
- **Penjelasan polutan** dari [WHO](https://www.who.int/teams/environment-climate-change-and-health/air-quality-and-health/health-impacts/types-of-pollutants) dan [US EPA](https://www.epa.gov/pm-pollution/particulate-matter-pm-basics).
- **"Lebih baik/buruk"** muncul kalau nilai ISPU tertinggi berubah 5 poin atau lebih dari hari terakhir. Angka 5 ini pilihan kita sendiri, bukan aturan resmi.
- **Tanda ⚠️** muncul kalau batas atas ramalan masuk kategori yang lebih buruk. Untuk 1 Desember, ini terjadi di DKI1 dan DKI5.

Pesan ini hasil proyek belajar, **bukan peringatan resmi** BMKG atau pemerintah. Untuk petugas, notebook juga menampilkan tabel angkanya.

**Cara memakai model dengan data baru:**

1. Jalankan bagian 1 dan 2 di `data_inference_var_per_stasiun.ipynb` untuk memuat model dan fungsinya.
2. Siapkan tabel berisi kolom `tanggal` dan 6 polutan. Cukup **4 hari terakhir** untuk semua stasiun. Tanggalnya harus berurutan dan nilainya lengkap.
3. Panggil fungsinya:

```python
tanggal_besok, hasil = ramal_besok('DKI1 BUNDARAN HI', data_baru)
```

Contoh lengkapnya ada di bagian 5 notebook inference.

## 9. Batasan

- **Hanya untuk satu hari ke depan.** Akurasi untuk ramalan lebih jauh belum diuji.
- **Data hanya 23 bulan**, jadi pola tahunan belum bisa dipelajari dengan baik.
- **Data yang kosong lama** (misalnya PM10 di DKI2) hanya diisi perkiraan kasar.
- **Model hanya belajar dari 2024** dan tidak dilatih ulang, padahal kadar beberapa polutan sudah berubah di 2025.
- **ANOVA menganggap tiap hari berdiri sendiri**, padahal polusi hari ini mirip dengan kemarin. Akibatnya p-value terlihat lebih meyakinkan dari seharusnya, terutama untuk PM2.5 yang perbedaannya kecil.
- **Tidak ada data cuaca.** Hujan dan angin bisa menyebabkan lonjakan yang tidak terlihat dari data polutan saja.

## 10. Langkah berikutnya

1. Membuat ARIMA per stasiun sebagai pembanding, supaya diketahui model mana yang paling akurat di tingkat stasiun.
2. Melatih ulang model secara berkala, misalnya setiap bulan, dan mengukur efeknya.
3. Mencoba VAR yang lebih sederhana, misalnya lag 1 atau dengan polutan lebih sedikit.
4. Menambahkan data cuaca harian jika tersedia.
