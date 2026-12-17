# Import libraries
import pandas as pd

import streamlit as st
from PIL import Image


def run():
    # Membuat title
    st.title('AirCast Jakarta: Exploratory Data Analysis')

    st.write('Author: Darrell Chesta Adabi, Josua Naiktua Simanjuntak, Rizqi Utama.')

    # Membuat sub-header
    st.subheader('Halaman ini berisi temuan penting dari EDA data ISPU harian DKI Jakarta')
    st.write('Data: lima stasiun pemantauan (DKI1-DKI5), Januari 2024 - November 2025.')
    st.markdown('---')

    # Referensi Kategori ISPU Resmi
    st.write('Panduan Kategori Indeks Standar Pencemar Udara (ISPU)')
    st.caption('Berdasarkan Permen LHK No. P.14/MENLHK/SETJEN/KUM.1/7/2020')

    ispu_df = pd.DataFrame({
        'Rentang ISPU': ['1 – 50', '51 – 100', '101 – 200', '201 – 300', '≥ 301'],
        'Kategori': ['Baik', 'Sedang', 'Tidak Sehat', 'Sangat Tidak Sehat', 'Berbahaya'],
        'Keterangan': [
            'Sangat baik, tidak berdampak negatif.',
            'Masih dapat diterima bagi kesehatan.',
            'Merugikan manusia, hewan, dan tumbuhan.',
            'Meningkatkan risiko kesehatan populasi.',
            'Merugikan serius, perlu penanganan cepat.'
        ]
    })
    st.dataframe(ispu_df, hide_index=True, use_container_width=True)

    # 1. Time Series ISPU
    st.write('1. Time Series ISPU')
    image = Image.open('img_assets/eda_timeseries.png')
    st.image(image)
    st.markdown("""
    - PM10 dan PM2.5 menunjukkan pola musiman yang berulang antara tahun 2024 dan 2025, yakni cenderung naik pada pertengahan tahun lalu turun pada akhir hingga awal tahun.
    - Terjadi penurunan tajam secara tiba-tiba pada SO2 akhir tahun 2024, sebelum perlahan naik kembali sepanjang tahun 2025.
    - Polutan CO, O3, dan NO2 juga mengalami fluktuasi harian yang cukup tajam, tetapi secara umum nilainya di tahun 2025 terlihat lebih rendah dan lebih stabil dibandingkan puncak-puncak yang terjadi pada tahun 2024.
    """)

    # 2. Distribusi kategori
    st.write('2. Distribusi kategori ISPU')
    image = Image.open('img_assets/eda_distribusi_kategori.png')
    st.image(image)
    st.markdown("""
    - Kualitas udara sebagian besar di DKI Jakarta cukup buruk karena selama dua tahun 78% hari berkategori sedang dan hanya 10% hari berkategori tidak sehat.
    - Risiko kesehatan cukup tinggi karena hanya 12% hari berkategori baik. Artinya, sebagian besar hari di Jakarta tidak aman untuk kelompok sensitif (anak-anak, lansia, dan penderita penyakit pernapasan).
    """)

    # 3. Kategori per stasiun
    st.write('3. Proporsi kategori per stasiun')
    image = Image.open('img_assets/eda_kategori_per_stasiun.png')
    st.image(image)
    st.markdown("""
    - Stasiun Jagakarsa memiliki kualitas udara terburuk (5% hari baik) dan disusul oleh Stasiun Kelapa Gading dan Bundaran HI.
    - Ketiga Stasiun ini sama-sama memiliki karakteristik daerah sentral perkotaan dengan kepadatan pengguna kendaraan bermotor yang tinggi sehingga memicu adanya kemacetan dan polusi.
    
    Source:
    - [DKI3 Jagakarsa](https://www.cnnindonesia.com/nasional/20240101143326-20-1044017/macet-parah-akses-menuju-ragunan-dialihkan-ke-kolong-jagakarsa)
    - [DKI3 Jagakarsa](https://news.detik.com/berita/d-7437113/bikin-macet-angkot-ngetem-di-pasar-lenteng-agung-ditertibkan-dishub-dki)
    - [DKI2 Kelapa Gading](https://news.detik.com/foto-news/d-7217868/ampun-macet-di-kelapa-gading-nggak-ada-obat)
    """)

    # 4. Distribusi polutan
    st.write('4. Distribusi enam polutan')
    image = Image.open('img_assets/eda_distribusi_polutan.png')
    st.image(image)
    st.markdown("""
    - PM2.5 menjadi satu-satunya polutan yang sebagian besar nilainya berada di atas angka 50 dan cukup sering melewati batas 100.
    - PM10 dan SO2 memiliki pola yang berbeda: PM10 banyak berkumpul di sekitar batas 50, sedangkan SO2 terbagi menjadi dua kelompok nilai, yakni di kisaran rendah (sekitar 20–30) dan sedang (sekitar 50–60).
    - Sementara itu, kadar polutan CO, O3, dan NO2 umumnya berada pada tingkat yang rendah (di bawah 50).
    """)

    # 5. Distribusi polutan per stasiun
    st.write('5. Distribusi enam polutan per stasiun')
    image = Image.open('img_assets/eda_distribusi_polutan_per_stasiun.png')
    st.image(image)
    image2 = Image.open('img_assets/eda_boxplot_polutan_per_stasiun.png')
    st.image(image2)

    # Aturan Uji ANOVA
    st.markdown("""
    **Uji ANOVA: Apakah polutan tiap stasiun memang beda?**

    Sebelum ke tahap modeling, kita perlu tahu dulu apakah polutan di tiap stasiun memang berbeda. Kalau ternyata sama aja, satu model Jakarta udah cukup.

    Rules ANOVA:
    - **H0**: rata-rata polutan di 5 stasiun sama.
    - **H1**: minimal ada satu stasiun yang rata-ratanya beda.
    - Kalau **p-value < 0.05**, H0 ditolak. Artinya bedanya signifikan.
    """)

    # Tabel Hasil Uji ANOVA
    anova_df = pd.DataFrame({
        'polutan': ['PM10', 'PM2.5', 'SO2', 'CO', 'Ozon', 'NO2'],
        'p-value ANOVA': ['2.0e-42', '2.1e-14', '9.1e-320', '1.2e-124', '7.1e-284', '1.5e-199'],
        'eta squared': [0.113, 0.041, 0.587, 0.293, 0.544, 0.425],
        'signifikan': [True, True, True, True, True, True]
    })
    st.dataframe(
        anova_df[['polutan', 'p-value ANOVA', 'eta squared', 'signifikan']],
        hide_index=True,
        use_container_width=True
    )
    st.markdown("""
    Insights:
    - PM2.5 merupakan polutan paling dominan di seluruh stasiun dengan kadar yang tinggi dan cenderung merata. Oleh karena itu, meskipun uji ANOVA menunjukkan perbedaan yang signifikan, efek perbedaan antar lokasinya paling kecil (eta squared hanya 0.041).
    - Polutan lain memiliki karakteristik lokasi yang lebih spesifik: SO2 lebih tinggi di Kelapa Gading dan Jagakarsa (DKI2–DKI3), O3 lebih tinggi di Kebon Jeruk (DKI5), sedangkan NO2 paling tinggi di Jagakarsa (DKI3).
    - Berdasarkan hasil uji ANOVA, semua polutan memiliki perbedaan kadar yang signifikan antar stasiun.
    """)

    # 6. Pola bulanan
    st.write('6. Pola bulanan')
    image = Image.open('img_assets/eda_pola_bulanan.png')
    st.image(image)
    st.markdown("""
    - Polusi tertinggi terjadi pada Mei-Agustus dan terendah pada Desember-Januari, polanya sama di 2024 dan 2025.
    - Hari dengan udara tidak sehat melonjak pada Mei-Agustus dan terendah pada Desember-Maret.
    """)

    # 7. Parameter pencemar yang dominan
    st.write('7. Parameter pencemar yang dominan')
    image = Image.open('img_assets/eda_distribusi_pencemaran_kritis_per_stasiun_per_kategori.png')
    st.image(image)
    st.markdown("""
    - PM2.5 menjadi parameter kritis (tertinggi) pada semua stasiun.
    - Rekomendasi awal untuk pemerintah: mitigasi hari 'tidak sehat' di Jakarta pada dasarnya bisa dari mitigasi PM2.5.
    """)

    # 8. Korelasi polutan
    st.write('8. Hubungan antar polutan')
    image = Image.open('img_assets/eda_korelasi_polutan.png')
    st.image(image)
    st.markdown("""
    - PM10 dan PM2.5 berkorelasi kuat dengan nilai 0.72.
    - CO dan PM10 memiliki korelasi terkuat kedua dengan nilai 0.40.
    - CO dan O3 dengan PM25 menduduki korelasi terkuat ketiga dengan nilai 0.37.
    """)

    # 9. Perbandingan 2024 vs 2025
    st.write('9. Perbandingan 2024 dan 2025')
    image = Image.open('img_assets/eda_drift_2024_2025.png')
    st.image(image)
    st.markdown("""
    - Data 2025 memiliki pola yang cukup mirip dengan data 2024, terutama pada fitur polutan PM10, PM25, dan NO2. Namun, terdapat penurunan signifikan pada SO2, CO, dan O3.
    - Berdasarkan distribusi kategori, kondisi 2025 lebih baik dari 2024 karena memiliki proporsi hari baik yang lebih tinggi.
    - Karena distribusinya relatif stabil antara 2024 dan 2025 serta memiliki indeks tertinggi, PM2.5 dapat dipertimbangkan sebagai fitur utama dalam memprediksi kualitas udara di Jakarta.
    """)

    # Kesimpulan
    st.markdown('---')
    st.subheader('Kesimpulan')
    st.markdown("""
    1. Kualitas udara di DKI Jakarta sebagian besar berada pada kategori sedang (78%), dengan hari berkategori baik hanya 12% dan tidak sehat 10%. Kondisi ini menunjukkan risiko kesehatan yang cukup tinggi, terutama bagi kelompok sensitif.
    2. Setiap stasiun memiliki karakteristik polutan yang berbeda. Stasiun Jagakarsa memiliki proporsi hari baik terendah (5%), disusul oleh Kelapa Gading dan Bundaran HI. Berdasarkan uji ANOVA, perbedaan kadar seluruh polutan antar stasiun terbukti signifikan.
    3. PM2.5 merupakan polutan paling dominan di seluruh stasiun dengan nilai yang cenderung tinggi, merata, dan stabil antara tahun 2024 dan 2025. Selain itu, PM2.5 memiliki korelasi yang kuat dengan PM10.
    4. Pola polusi sangat dipengaruhi oleh waktu atau musim. Tingkat polusi dan hari tidak sehat memuncak pada Mei–Agustus, lalu mencapai titik terendah pada Desember–Januari.
    5. Kondisi udara pada tahun 2025 lebih baik dibandingkan tahun 2024 karena memiliki proporsi hari baik yang lebih tinggi serta penurunan kadar pada polutan SO2, CO, dan O3.
    6. Implikasi: Untuk upaya mitigasi awal, perhatian utama dapat difokuskan pada pengendalian PM2.5, terutama pada periode puncak polusi di bulan Mei–Agustus. Dalam pemodelan, PM2.5 juga dapat dipertimbangkan sebagai fitur utama untuk memprediksi kualitas udara di Jakarta.

    Batasan: Data yang digunakan mencakup periode Januari 2024 hingga November 2025 dari lima stasiun pemantauan. Hasil analisis ini menunjukkan pola dan hubungan antar variabel, bukan hubungan sebab-akibat.
    """)


if __name__ == '__main__':
    run()
