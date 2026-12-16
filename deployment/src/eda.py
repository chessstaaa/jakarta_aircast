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
    st.markdown("""
    - PM2.5 satu-satunya polutan yang nilainya sebagian besar di atas 50 (median 73) dan cukup sering melewati 100.
    - CO, O3, dan NO2 umumnya bernilai rendah.
    """)

    # 5. Polutan per kategori
    st.write('5. Nilai polutan pada tiap kategori')
    image = Image.open('img_assets/eda_polutan_per_kategori.png')
    st.image(image)
    st.markdown("""
    - PM2.5 paling jelas membedakan kategori: median 37 (BAIK), 73 (SEDANG), 107 (TIDAK SEHAT).
    - Artinya hari tidak sehat di Jakarta pada dasarnya ditentukan oleh PM2.5.
    """)

    # 6. Transisi kategori
    st.write('6. Perpindahan kategori dari hari ini ke besok')
    image = Image.open('img_assets/eda_transisi_kategori.png')
    st.image(image)
    st.markdown("""
    - Kategori cenderung bertahan: 85,5% hari SEDANG diikuti SEDANG.
    - Hari TIDAK SEHAT jarang bertahan: hanya 34,6% diikuti TIDAK SEHAT, sisanya turun ke SEDANG.
    - Kualitas udara berubah bertahap, hampir tidak ada lompatan dari BAIK langsung ke TIDAK SEHAT.
    """)

    # 7. Pola bulanan
    st.write('7. Pola bulanan')
    image = Image.open('img_assets/eda_pola_bulanan.png')
    st.image(image)
    st.markdown("""
    - Polusi tertinggi pada Mei-Agustus dan terendah pada Desember-Januari, polanya sama di 2024 dan 2025.
    - Hari TIDAK SEHAT melonjak pada Mei-Agustus (16-28%) dan hampir tidak ada pada Desember-Maret.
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


if __name__ == '__main__':
    run()
