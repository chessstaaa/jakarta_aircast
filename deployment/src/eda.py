# Import libraries
import streamlit as st
from PIL import Image


def run():
    # Membuat title
    st.title('AirCast Jakarta: Exploratory Data Analysis')

    st.write('Author: Chesta')

    # Membuat sub-header
    st.subheader('Halaman ini berisi temuan penting dari EDA data ISPU harian DKI Jakarta')
    st.write('Data: lima stasiun pemantauan (DKI1-DKI5), Januari 2024 - November 2025.')
    st.markdown('---')

    # 1. Distribusi kategori
    st.write('1. Distribusi kategori ISPU')
    image = Image.open('img_assets/eda_distribusi_kategori.png')
    st.image(image)
    st.markdown("""
    - Data sangat tidak seimbang: SEDANG 77,8%, BAIK 12,3%, TIDAK SEHAT 9,9%.
    - Menebak "selalu SEDANG" saja sudah benar sekitar 78%, jadi akurasi bukan ukuran yang cukup.
    """)

    # 2. Kategori per stasiun
    st.write('2. Proporsi kategori per stasiun')
    image = Image.open('img_assets/eda_kategori_per_stasiun.png')
    st.image(image)
    st.markdown("""
    - DKI5 Kebon Jeruk paling sering TIDAK SEHAT (16,3%), disusul DKI4 Lubang Buaya (11,6%).
    - DKI3 Jagakarsa paling datar: 90,2% SEDANG.
    """)

    # 3. Distribusi polutan
    st.write('3. Distribusi enam polutan')
    image = Image.open('img_assets/eda_distribusi_polutan.png')
    st.image(image)
    st.markdown("""
    - PM2.5 satu-satunya polutan yang nilainya sebagian besar di atas 50 (median 73) dan cukup sering melewati 100.
    - CO, O3, dan NO2 umumnya bernilai rendah.
    """)

    # 4. Distribusi polutan per stasiun
    st.write('4. Distribusi enam polutan per stasiun')
    image = Image.open('img_assets/eda_distribusi_polutan_per_stasiun.png')
    st.image(image)
    image2 = Image.open('img_assets/eda_boxplot_polutan_per_stasiun.png')
    st.image(image2)
    st.markdown("""
    - PM2.5 memiliki median tertinggi di semua stasiun, sehingga menjadi polutan yang paling dominan.
    - Polutan lain menunjukkan pola yang lebih spesifik per lokasi: SO2 lebih tinggi di DKI2-DKI3, O3 menonjol di DKI5, dan NO2 paling tinggi di DKI3.
    - Pencilan terlihat pada beberapa polutan, terutama NO2 di DKI3, PM10 di DKI4, dan O3 di DKI5. Nilai ini perlu dicermati sebagai kemungkinan lonjakan pencemaran, bukan otomatis dibuang.
    """)

    # 5. Polutan per kategori
    st.write('5. Nilai polutan pada tiap kategori')
    image = Image.open('img_assets/eda_polutan_per_kategori.png')
    st.image(image)
    st.markdown("""
    - PM2.5 paling jelas membedakan kategori: median 37 (BAIK), 73 (SEDANG), 107 (TIDAK SEHAT).
    - Artinya hari tidak sehat di Jakarta pada dasarnya ditentukan oleh PM2.5.
    """)

    # 6. Pola bulanan
    st.write('6. Pola bulanan')
    image = Image.open('img_assets/eda_pola_bulanan.png')
    st.image(image)
    st.markdown("""
    - Polusi tertinggi pada Mei-Agustus dan terendah pada Desember-Januari, polanya sama di 2024 dan 2025.
    - Hari TIDAK SEHAT melonjak pada Mei-Agustus (16-28%) dan hampir tidak ada pada Desember-Maret.
    """)

    # 7. Parameter pencemar yang dominan
    st.write('7. Parameter pencemar yang dominan')
    image = Image.open('img_assets/eda_distribusi_pencemaran_kritis_per_stasiun_per_kategori.png')
    st.image(image)
    image2 = Image.open('img_assets/eda_pencemaran_kritis_per_stasiun_per_kategori.png')
    st.image(image2)
    st.markdown("""
    - PM2.5 menjadi parameter kritis di 74-97% hari pada semua stasiun, dan di 97,4% hari TIDAK SEHAT.
    - Ada pengecualian lokal: PM10 di DKI4 Lubang Buaya (19,1%), SO2 di DKI2 Kelapa Gading (11,8%), NO2 di DKI3 Jagakarsa (9,5%), dan O3 di DKI5 Kebon Jeruk (6,3%).
    - Pada hari BAIK, polutan kritis lebih beragam (PM10 23,3%, SO2 11,5%), karena saat PM2.5 rendah polutan lain bisa menjadi yang tertinggi.
    - Insight awal untuk pemerintah: mitigasi hari 'tidak sehat' di Jakarta pada dasarnya bisa dari mitigasi PM2.5.
    """)

    # 8. Korelasi polutan
    st.write('8. Hubungan antar polutan')
    image = Image.open('img_assets/eda_korelasi_polutan.png')
    st.image(image)
    st.markdown("""
    - Nilai max hampir identik dengan PM2.5 (korelasi 0,97).
    - PM10 dan PM2.5 berkorelasi kuat (0,72), sedangkan SO2, O3, dan NO2 hampir tidak berkorelasi dengan polutan lain.
    """)

    # 9. Perbandingan 2024 vs 2025
    st.write('9. Perbandingan 2024 dan 2025')
    image = Image.open('img_assets/eda_drift_2024_2025.png')
    st.image(image)
    st.markdown("""
    - Data 2025 berbeda dari 2024. Penurunan terbesar ada pada SO2 (median 44 ke 29), lalu CO dan O3.
    - Hari BAIK naik dari 5,9% (2024) menjadi 16,7% (2025) pada bulan yang sama.
    - Pergeseran SO2 tidak seragam antar stasiun, kemungkinan terkait perubahan alat ukur.
    """)

    # Kesimpulan
    st.markdown('---')
    st.subheader('Kesimpulan')
    st.markdown("""
    1. **Sebagian besar hari berkategori SEDANG** (77,8%). Hari TIDAK SEHAT sekitar 9,9% dan hari BAIK 12,3%.
    2. **Tiap stasiun punya karakter berbeda.** DKI5 Kebon Jeruk paling sering TIDAK SEHAT (16,3%) dengan O3 yang menonjol, DKI4 Lubang Buaya tinggi di PM10, DKI3 Jagakarsa tinggi di SO2 dan NO2 tetapi paling stabil kategorinya.
    3. **Polusi mengikuti musim.** Mei-Agustus paling buruk dan Desember-Januari paling baik. Polanya sama di 2024 dan 2025.
    4. **Kualitas udara berubah bertahap.** Hari TIDAK SEHAT jarang berlangsung berturut-turut dan hampir tidak pernah melompat langsung dari BAIK.
    5. **Kondisi 2025 lebih baik dari 2024.** Hari BAIK naik dari 5,9% menjadi 16,7%, sementara hari TIDAK SEHAT relatif tetap (10,6% menjadi 9,8%).
    6. **Implikasi:** Sebagai insight awal, sebaiknya berfokus pada PM2.5 (kendaraan dan pembakaran), terutama pada Mei-Agustus dan di sekitar DKI5 dan DKI4.

    Batasan: data hanya sekitar dua tahun (Januari 2024 - November 2025) dari lima stasiun, sebagian nilai PM10 berasal dari imputasi, dan pergeseran SO2 kemungkinan terkait alat ukur. Hasil ini menunjukkan pola dan hubungan, bukan sebab-akibat.
    """)


if __name__ == '__main__':
    run()
