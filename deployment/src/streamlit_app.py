# AirCast Jakarta: gabungan app.py (prediksi) dan eda.py (EDA)
# Cara menjalankan: streamlit run streamlit_app.py
import pickle
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

FOLDER = Path(__file__).parent
GAMBAR = FOLDER / 'img_assets'
LOGO = GAMBAR / 'logo'

st.set_page_config(page_title='AirCast Jakarta', page_icon=str(LOGO / 'aircast-jakarta-ikon-aplikasi.svg'), layout='wide')
st.logo(str(LOGO / 'aircast-jakarta-logo-utama.svg'), size='large')

BIRU = '#1F73AC'
BIRU_MUDA = '#A9D3EC'
ABU = '#5B7080'

st.markdown("""<style>
.block-container {padding-top: 5rem; max-width: 1180px;}
[data-testid="stHeaderLogo"], [data-testid="stLogo"] {height: 2.6rem; max-width: none;}
h1 {font-size: 2.1rem !important; padding-bottom: 0 !important;}
h3 {font-size: 1.25rem !important;}
.hasil {display: flex; flex-wrap: wrap; border: 1px solid #D5E3EC; border-radius: 14px; overflow: hidden; margin-bottom: 1rem;}
.hasil .kiri {flex: 1 1 260px; padding: 24px 28px;}
.hasil .kanan {flex: 2 1 420px; padding: 24px 28px;}
.angka {font-size: 4rem; font-weight: 700; line-height: 1.05;}
.kategori {font-size: 1.6rem; font-weight: 700; line-height: 1.2;}
.skala {position: relative; display: flex; gap: 2px; margin-top: 30px;}
.skala div {height: 10px;}
.skala .penanda {position: absolute; top: -7px; width: 4px; height: 24px; border-radius: 2px; background: #17344A; box-shadow: 0 0 0 2px white;}
.label-skala {display: flex; font-size: .82rem; color: #5B7080; margin-top: 8px;}
.stasiun {display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 1rem;}
.stasiun > div {border: 1px solid #D5E3EC; border-radius: 12px; padding: 14px 16px;}
.stasiun > div.dipilih {background: #EEF6FB; border-color: #1F73AC;}
.stasiun b {font-size: 1.8rem; line-height: 1.3;}
.persen {border: 1px solid #D5E3EC; border-radius: 12px; padding: 14px 18px; margin-bottom: 1rem;}
.persen b {font-size: 2rem; line-height: 1.4;}
.cip {display: inline-block; border-radius: 6px; padding: 1px 8px; font-size: .78rem; font-weight: 600;}
</style>""", unsafe_allow_html=True)


# ---------- Muat model dan data ----------
def nama_wilayah(stasiun):
    # 'DKI1 BUNDARAN HI' -> 'Bundaran HI'
    return stasiun[5:].title().replace('Hi', 'HI')


@st.cache_resource
def muat_model():
    with open(FOLDER / 'models' / 'var_per_stasiun.pkl', 'rb') as f:
        return pickle.load(f)


@st.cache_data
def muat_data():
    return pd.read_csv(FOLDER / 'datasets' / 'ispu_per_stasiun.csv', parse_dates=['tanggal'])


simpanan = muat_model()
model_stasiun = simpanan['model']
polutan_columns = simpanan['polutan']
nama_polutan = simpanan['nama_polutan']
data = muat_data()
daftar_stasiun = list(model_stasiun)
tanggal_akhir = data['tanggal'].max()

BULAN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli',
         'Agustus', 'September', 'Oktober', 'November', 'Desember']

# Warna dan saran warga: Lampiran II Permen LHK No. 14/2020 (kalimat disederhanakan)
# Saran pemerintah: usulan tim, bukan aturan resmi
info_kategori = {
    'BAIK': {
        'warna': '#008a17', 'tulisan': 'white',
        'warga': 'Sangat baik untuk berkegiatan di luar.',
        'rentan': 'Boleh berkegiatan di luar seperti biasa.',
        'pemerintah': ['Lanjutkan pemantauan harian.', 'Umumkan bahwa udara aman untuk kegiatan luar ruangan.']},
    'SEDANG': {
        'warna': '#1c62b4', 'tulisan': 'white',
        'warga': 'Masih bisa berkegiatan di luar.',
        'rentan': 'Kurangi kegiatan fisik yang terlalu lama atau berat.',
        'pemerintah': ['Sebarkan imbauan untuk kelompok rentan.', 'Pantau stasiun ini lebih sering jika nilainya mendekati 100.',
                       'Ajak warga memakai transportasi umum dan tidak membakar sampah.']},
    'TIDAK SEHAT': {
        'warna': '#f2c200', 'tulisan': '#191919',
        'warga': 'Kurangi kegiatan fisik yang terlalu lama di luar ruangan.',
        'rentan': 'Pilih kegiatan ringan dan sering istirahat. Penderita asma siapkan obat.',
        'pemerintah': ['Kirim peringatan dini ke warga di sekitar stasiun.', 'Imbau sekolah memindahkan olahraga ke dalam ruangan.',
                       'Perketat uji emisi kendaraan dan pengawasan pembakaran terbuka.', 'Siapkan masker dan layanan puskesmas untuk kelompok rentan.']},
    'SANGAT TIDAK SEHAT': {
        'warna': '#c62828', 'tulisan': 'white',
        'warga': 'Hindari kegiatan fisik yang lama di luar, usahakan di dalam ruangan.',
        'rentan': 'Hindari semua kegiatan di luar sampai udara membaik.',
        'pemerintah': ['Kirim peringatan darurat ke warga.', 'Pertimbangkan sekolah dan kerja dari rumah.',
                       'Batasi kendaraan dan kegiatan industri di sekitar stasiun.']},
    'BERBAHAYA': {
        'warna': '#191919', 'tulisan': 'white',
        'warga': 'Hindari semua kegiatan di luar.',
        'rentan': 'Tetap di dalam ruangan dan kurangi kegiatan.',
        'pemerintah': ['Aktifkan penanganan darurat kualitas udara.', 'Hentikan sementara kegiatan luar ruangan.',
                       'Siagakan rumah sakit dan puskesmas.']},
}
# Penjelasan polutan dengan bahasa awam, dari notebook inference (WHO dan EPA)
info_polutan = {
    'PM2.5': 'debu super halus yang bisa masuk sampai ke dalam paru-paru',
    'PM10': 'debu halus yang bisa ikut terhirup masuk ke paru-paru',
    'SO2': 'gas belerang, umumnya dari pembakaran batu bara dan minyak, yang bisa memicu kambuhnya asma',
    'CO': 'gas karbon monoksida yang membuat darah lebih sulit membawa oksigen',
    'Ozon': 'gas di dekat permukaan tanah yang bisa membuat napas terganggu dan memicu asma',
    'NO2': 'gas nitrogen dioksida yang bisa membuat saluran napas iritasi',
}


# ---------- Fungsi ramalan (sama seperti notebook inference) ----------
def cek_kategori(nilai):
    nilai = round(nilai)
    if nilai <= 50: return 'BAIK'
    if nilai <= 100: return 'SEDANG'
    if nilai <= 200: return 'TIDAK SEHAT'
    if nilai <= 300: return 'SANGAT TIDAK SEHAT'
    return 'BERBAHAYA'


def ramal_besok(stasiun, deret):
    model = model_stasiun[stasiun]['model']
    lag = model_stasiun[stasiun]['lag']
    perlu_diff = model_stasiun[stasiun]['perlu_diff']

    # Samakan dengan waktu latihan: sebagian polutan dipakai selisihnya
    siap = deret.copy()
    siap[perlu_diff] = deret[perlu_diff].diff()
    tebak, bawah, atas = model.forecast_interval(siap.tail(lag).values, steps=1, alpha=0.05)

    # Balikin selisih ke nilai asli, lalu batasi minimal 0
    tambah = deret.iloc[-1].where(deret.columns.isin(perlu_diff), 0).values
    return pd.DataFrame({
        'polutan': [nama_polutan[c] for c in polutan_columns],
        'ramalan': tebak[0] + tambah,
        'bawah': bawah[0] + tambah,
        'atas': atas[0] + tambah,
    }).set_index('polutan').clip(lower=0)


def ambil_masukan(stasiun, terakhir):
    # Butuh lag + 1 hari terakhir (1 hari tambahan buat ngitung selisih)
    data_stasiun = data[data['stasiun'] == stasiun].set_index('tanggal')[polutan_columns].sort_index()
    return data_stasiun[:pd.Timestamp(terakhir)].tail(model_stasiun[stasiun]['lag'] + 1)


# ---------- Halaman prediksi ----------
def halaman_prediksi():
    st.title('Prediksi kualitas udara besok')
    st.markdown('Meramal 6 polutan untuk 1 hari ke depan di 5 stasiun pemantau Jakarta.')

    # Input
    kolom1, kolom2 = st.columns(2)
    stasiun = kolom1.selectbox('Stasiun', daftar_stasiun)
    terakhir = kolom2.date_input(
        'Data terakhir yang dipakai', value=tanggal_akhir, min_value=pd.Timestamp('2025-01-01'), max_value=tanggal_akhir,
        format='DD/MM/YYYY', help='Ramalan dibuat untuk satu hari setelah tanggal ini.')
    masukan = ambil_masukan(stasiun, terakhir)

    with st.expander(f'Lihat atau ubah data {len(masukan)} hari terakhir', icon=':material/edit_note:'):
        tabel = masukan.rename(columns=nama_polutan)
        tabel.index = tabel.index.strftime('%d/%m/%Y')
        tabel.index.name = 'Tanggal'
        diubah = st.data_editor(
            tabel, width='stretch', key=f'{stasiun}-{terakhir}',
            column_config={n: st.column_config.NumberColumn(n, min_value=0.0, max_value=500.0, format='%.1f') for n in tabel.columns})
    if diubah.isna().any().any():
        st.warning('Masih ada nilai yang kosong. Lengkapi dulu supaya bisa diramal.')
        st.stop()

    deret = pd.DataFrame(diubah.values.astype(float), index=masukan.index, columns=polutan_columns)
    hasil = ramal_besok(stasiun, deret)

    # Hasil utama
    besok = masukan.index[-1] + pd.Timedelta(days=1)
    tertinggi = hasil['ramalan'].idxmax()
    nilai = hasil.loc[tertinggi, 'ramalan']
    kategori = cek_kategori(nilai)
    info = info_kategori[kategori]
    batas = {'BAIK': 'masih di bawah batas 50', 'SEDANG': 'ada di rentang 51-100', 'TIDAK SEHAT': 'melewati batas 100',
             'SANGAT TIDAK SEHAT': 'melewati batas 200', 'BERBAHAYA': 'melewati batas 300'}[kategori]

    # Bandingkan dengan hari terakhir (beda di bawah 5 poin dianggap mirip)
    selisih = nilai - deret.iloc[-1].max()
    arah = 'lebih baik dari' if selisih <= -5 else 'lebih buruk dari' if selisih >= 5 else 'mirip dengan'

    # Skala ISPU 0-300, penandanya di nilai prediksi
    warna = [info_kategori[k]['warna'] for k in ['BAIK', 'SEDANG', 'TIDAK SEHAT', 'SANGAT TIDAK SEHAT']]
    skala = ''.join(f'<div style="flex:{lebar};background:{w}"></div>' for lebar, w in zip([1, 1, 2, 2], warna))
    st.markdown(f"""<div class="hasil">
<div class="kiri" style="background:{info['warna']};color:{info['tulisan']}">
<div>{besok.day} {BULAN[besok.month - 1]} {besok.year}</div>
<div class="angka">{nilai:.0f}</div><div class="kategori">{kategori}</div></div>
<div class="kanan"><div style="font-size:1.2rem;font-weight:600">Karena {tertinggi} diprediksi {nilai:.0f}, {batas}.</div>
<div style="margin-top:6px">{tertinggi} adalah {info_polutan[tertinggi]}. Udara besok kira-kira {arah} hari sebelumnya.</div>
<div class="skala">{skala}<div class="penanda" style="left:calc({min(nilai, 300) / 3:.1f}% - 2px)"></div></div>
<div class="label-skala"><span style="flex:1">0</span><span style="flex:1">50</span><span style="flex:2">100</span><span style="flex:2">200</span></div>
</div></div>""", unsafe_allow_html=True)

    # Kalau batas atas interval masuk kategori yang lebih buruk, kasih peringatan
    terburuk = cek_kategori(hasil['atas'].max())
    if terburuk != kategori:
        st.warning(f'Ramalan bisa meleset. Udara masih mungkin menjadi {terburuk}.', icon=':material/warning:')

    kiri, kanan = st.columns([3, 2], gap='medium')
    with kiri.container(border=True, height='stretch'):
        st.subheader('Prediksi semua polutan')
        grafik = hasil.reset_index()
        grafik['jenis'] = ['Tertinggi' if p == tertinggi else 'Lainnya' for p in grafik['polutan']]
        urutan = grafik.sort_values('ramalan', ascending=False)['polutan'].tolist()
        sumbu_y = alt.Y('polutan:N', sort=urutan, title=None)
        keterangan = [alt.Tooltip('polutan:N', title='Polutan'), alt.Tooltip('ramalan:Q', title='Prediksi', format='.1f'),
                      alt.Tooltip('bawah:Q', title='Batas bawah 95%', format='.1f'), alt.Tooltip('atas:Q', title='Batas atas 95%', format='.1f')]
        dasar = alt.Chart(grafik)
        batang = dasar.mark_bar(size=20, cornerRadiusEnd=4).encode(
            x=alt.X('ramalan:Q', title='Nilai ISPU', axis=alt.Axis(tickCount=6, grid=False),
                    scale=alt.Scale(domain=[0, max(110, hasil['atas'].max() + 10)])),
            y=sumbu_y, tooltip=keterangan,
            color=alt.Color('jenis:N', legend=None, scale=alt.Scale(domain=['Tertinggi', 'Lainnya'], range=[BIRU, BIRU_MUDA])))
        interval = dasar.mark_rule(color='#17344A', strokeWidth=2).encode(x='bawah:Q', x2='atas:Q', y=sumbu_y, tooltip=keterangan)
        garis_batas = alt.Chart(pd.DataFrame({'x': [50, 100]})).mark_rule(color=ABU, strokeDash=[6, 4]).encode(x='x:Q')
        st.altair_chart((batang + garis_batas + interval).properties(height=270), use_container_width=True)
        st.caption('Garis mendatar = interval 95%. Garis putus-putus = batas kategori 50 dan 100.')
    with kanan.container(border=True, height='stretch'):
        st.subheader('Rekomendasi mitigasi')
        st.markdown('**Untuk pemerintah**\n' + '\n'.join(f'- {x}' for x in info['pemerintah']))
        st.markdown(f"**Imbauan untuk warga**\n- {info['warga']}\n- Anak-anak, lansia, ibu hamil, dan penderita penyakit "
                    f"jantung atau paru: {info['rentan'][0].lower() + info['rentan'][1:]}")

    kiri, kanan = st.columns(2, gap='medium')
    with kiri.container(border=True, height='stretch'):
        st.subheader('Angka lengkap')
        tampil = hasil.sort_values('ramalan', ascending=False).round(1)
        tampil.insert(0, 'hari terakhir', deret.iloc[-1].rename(nama_polutan).round(1))
        tampil.columns = ['Hari terakhir', 'Prediksi', 'Batas bawah', 'Batas atas']
        tampil.index.name = 'Polutan'
        st.dataframe(tampil.style.format('{:.1f}'), width='stretch')
    with kanan.container(border=True, height='stretch'):
        # Sama seperti grafik di notebook inference, tapi untuk stasiun yang dipilih
        st.subheader('PM2.5: 14 hari terakhir dan besok')
        akhir = data[(data['stasiun'] == stasiun) & (data['tanggal'] <= masukan.index[-1])].set_index('tanggal')['pm_duakomalima'].tail(14)
        akhir.update(deret['pm_duakomalima'])
        titik = hasil.loc[['PM2.5']].assign(tanggal=besok)
        sumbu_x = alt.X('tanggal:T', title=None, axis=alt.Axis(format='%d/%m', grid=False, tickCount=5))
        garis = alt.Chart(akhir.rename('nilai').reset_index()).mark_line(color=ABU, strokeWidth=2).encode(
            x=sumbu_x, y=alt.Y('nilai:Q', title='Nilai ISPU', axis=alt.Axis(tickCount=5)),
            tooltip=[alt.Tooltip('tanggal:T', title='Tanggal', format='%d/%m/%Y'), alt.Tooltip('nilai:Q', title='PM2.5', format='.1f')])
        rentang = alt.Chart(titik).mark_rule(color=BIRU, strokeWidth=2).encode(x=sumbu_x, y='bawah:Q', y2='atas:Q')
        bulat = alt.Chart(titik).mark_circle(color=BIRU, size=110, opacity=1).encode(
            x=sumbu_x, y='ramalan:Q', tooltip=[alt.Tooltip('ramalan:Q', title='Prediksi', format='.1f')])
        batas_100 = alt.Chart(pd.DataFrame({'y': [100]})).mark_rule(color=ABU, strokeDash=[6, 4]).encode(y='y:Q')
        st.altair_chart((batas_100 + garis + rentang + bulat).properties(height=230), use_container_width=True)
        st.caption('Titik biru = prediksi besok dan interval 95%. Garis putus-putus = batas 100.')

    # Ringkasan kelima stasiun untuk tanggal yang sama
    st.subheader('Prediksi besok di semua stasiun')
    kartu = ''
    for s in daftar_stasiun:
        h = hasil if s == stasiun else ramal_besok(s, ambil_masukan(s, terakhir))
        k = cek_kategori(h['ramalan'].max())
        kartu += (f'<div class="{"dipilih" if s == stasiun else ""}">{nama_wilayah(s)}<br><b>{h["ramalan"].max():.0f}</b><br>'
                  f'<span class="cip" style="background:{info_kategori[k]["warna"]};color:{info_kategori[k]["tulisan"]}">{k}</span> '
                  f'{h["ramalan"].idxmax()}</div>')
    st.markdown(f'<div class="stasiun">{kartu}</div>', unsafe_allow_html=True)

    st.caption('Proyek belajar, bukan peringatan resmi. Imbauan warga mengacu pada Permen LHK No. 14/2020, '
               'sedangkan saran untuk pemerintah adalah usulan tim. Model tidak memakai data cuaca atau lalu lintas, '
               'jadi tidak menjelaskan penyebab polusinya.')


# ---------- Halaman EDA (gambar, insight, dan kesimpulan dari eda.py) ----------
EDA = [
    ('1. Time Series ISPU', ['eda_timeseries.png'], """
- PM10 dan PM2.5 menunjukkan pola musiman yang berulang antara tahun 2024 dan 2025, yakni cenderung naik pada pertengahan tahun lalu turun pada akhir hingga awal tahun.
- Terjadi penurunan tajam secara tiba-tiba pada SO2 akhir tahun 2024, sebelum perlahan naik kembali sepanjang tahun 2025.
- Polutan CO, O3, dan NO2 juga mengalami fluktuasi harian yang cukup tajam, tetapi secara umum nilainya di tahun 2025 terlihat lebih rendah dan lebih stabil dibandingkan puncak-puncak yang terjadi pada tahun 2024.
"""),
    ('2. Distribusi kategori ISPU', ['eda_distribusi_kategori.png'], """
- Kualitas udara sebagian besar di DKI Jakarta cukup buruk karena selama dua tahun 78% hari berkategori sedang dan hanya 10% hari berkategori tidak sehat.
- Risiko kesehatan cukup tinggi karena hanya 12% hari berkategori baik. Artinya, sebagian besar hari di Jakarta tidak aman untuk kelompok sensitif (anak-anak, lansia, dan penderita penyakit pernapasan).
"""),
    ('3. Proporsi kategori per stasiun', ['eda_kategori_per_stasiun.png'], """
- Stasiun Jagakarsa memiliki kualitas udara terburuk (5% hari baik) dan disusul oleh Stasiun Kelapa Gading dan Bundaran HI.
- Ketiga Stasiun ini sama-sama memiliki karakteristik daerah sentral perkotaan dengan kepadatan pengguna kendaraan bermotor yang tinggi sehingga memicu adanya kemacetan dan polusi.

Source:
- [DKI3 Jagakarsa](https://www.cnnindonesia.com/nasional/20240101143326-20-1044017/macet-parah-akses-menuju-ragunan-dialihkan-ke-kolong-jagakarsa)
- [DKI3 Jagakarsa](https://news.detik.com/berita/d-7437113/bikin-macet-angkot-ngetem-di-pasar-lenteng-agung-ditertibkan-dishub-dki)
- [DKI2 Kelapa Gading](https://news.detik.com/foto-news/d-7217868/ampun-macet-di-kelapa-gading-nggak-ada-obat)
"""),
    ('4. Distribusi enam polutan', ['eda_distribusi_polutan.png'], """
- PM2.5 menjadi satu-satunya polutan yang sebagian besar nilainya berada di atas angka 50 dan cukup sering melewati batas 100.
- PM10 dan SO2 memiliki pola yang berbeda: PM10 banyak berkumpul di sekitar batas 50, sedangkan SO2 terbagi menjadi dua kelompok nilai, yakni di kisaran rendah (sekitar 20–30) dan sedang (sekitar 50–60).
- Sementara itu, kadar polutan CO, O3, dan NO2 umumnya berada pada tingkat yang rendah (di bawah 50).
"""),
    ('5. Distribusi enam polutan per stasiun', ['eda_distribusi_polutan_per_stasiun.png', 'eda_boxplot_polutan_per_stasiun.png'], """
- PM2.5 merupakan polutan paling dominan di seluruh stasiun dengan kadar yang tinggi dan cenderung merata. Oleh karena itu, meskipun uji ANOVA menunjukkan perbedaan yang signifikan, efek perbedaan antar lokasinya paling kecil (eta squared hanya 0.041).
- Polutan lain memiliki karakteristik lokasi yang lebih spesifik: SO2 lebih tinggi di Kelapa Gading dan Jagakarsa (DKI2–DKI3), O3 lebih tinggi di Kebon Jeruk (DKI5), sedangkan NO2 paling tinggi di Jagakarsa (DKI3).
- Berdasarkan hasil uji ANOVA, semua polutan memiliki perbedaan kadar yang signifikan antar stasiun.
"""),
    ('6. Pola bulanan', ['eda_pola_bulanan.png'], """
- Polusi tertinggi terjadi pada Mei-Agustus dan terendah pada Desember-Januari, polanya sama di 2024 dan 2025.
- Hari dengan udara tidak sehat melonjak pada Mei-Agustus dan terendah pada Desember-Maret.
"""),
    ('7. Parameter pencemar yang dominan', ['eda_distribusi_pencemaran_kritis_per_stasiun_per_kategori.png'], """
- PM2.5 menjadi parameter kritis (tertinggi) pada semua stasiun.
- Rekomendasi awal untuk pemerintah: mitigasi hari 'tidak sehat' di Jakarta pada dasarnya bisa dari mitigasi PM2.5.
"""),
    ('8. Hubungan antar polutan', ['eda_korelasi_polutan.png'], """
- PM10 dan PM2.5 berkorelasi kuat dengan nilai 0.72.
- CO dan PM10 memiliki korelasi terkuat kedua dengan nilai 0.40.
- CO dan O3 dengan PM25 menduduki korelasi terkuat ketiga dengan nilai 0.37.
"""),
    ('9. Perbandingan 2024 dan 2025', ['eda_drift_2024_2025.png'], """
- Data 2025 memiliki pola yang cukup mirip dengan data 2024, terutama pada fitur polutan PM10, PM25, dan NO2. Namun, terdapat penurunan signifikan pada SO2, CO, dan O3.
- Berdasarkan distribusi kategori, kondisi 2025 lebih baik dari 2024 karena memiliki proporsi hari baik yang lebih tinggi.
- Karena distribusinya relatif stabil antara 2024 dan 2025 serta memiliki indeks tertinggi, PM2.5 dapat dipertimbangkan sebagai fitur utama dalam memprediksi kualitas udara di Jakarta.
"""),
]

ATURAN_ANOVA = """
**Uji ANOVA: Apakah polutan tiap stasiun memang beda?**

Sebelum ke tahap modeling, kita perlu tahu dulu apakah polutan di tiap stasiun memang berbeda. Kalau ternyata sama aja, satu model Jakarta udah cukup.

Rules ANOVA:
- **H0**: rata-rata polutan di 5 stasiun sama.
- **H1**: minimal ada satu stasiun yang rata-ratanya beda.
- Kalau **p-value < 0.05**, H0 ditolak. Artinya bedanya signifikan.
"""

KESIMPULAN = """
1. Kualitas udara di DKI Jakarta sebagian besar berada pada kategori sedang (78%), dengan hari berkategori baik hanya 12% dan tidak sehat 10%. Kondisi ini menunjukkan risiko kesehatan yang cukup tinggi, terutama bagi kelompok sensitif.
2. Setiap stasiun memiliki karakteristik polutan yang berbeda. Stasiun Jagakarsa memiliki proporsi hari baik terendah (5%), disusul oleh Kelapa Gading dan Bundaran HI. Berdasarkan uji ANOVA, perbedaan kadar seluruh polutan antar stasiun terbukti signifikan.
3. PM2.5 merupakan polutan paling dominan di seluruh stasiun dengan nilai yang cenderung tinggi, merata, dan stabil antara tahun 2024 dan 2025. Selain itu, PM2.5 memiliki korelasi yang kuat dengan PM10.
4. Pola polusi sangat dipengaruhi oleh waktu atau musim. Tingkat polusi dan hari tidak sehat memuncak pada Mei–Agustus, lalu mencapai titik terendah pada Desember–Januari.
5. Kondisi udara pada tahun 2025 lebih baik dibandingkan tahun 2024 karena memiliki proporsi hari baik yang lebih tinggi serta penurunan kadar pada polutan SO2, CO, dan O3.
6. Implikasi: Untuk upaya mitigasi awal, perhatian utama dapat difokuskan pada pengendalian PM2.5, terutama pada periode puncak polusi di bulan Mei–Agustus. Dalam pemodelan, PM2.5 juga dapat dipertimbangkan sebagai fitur utama untuk memprediksi kualitas udara di Jakarta.

Batasan: Data yang digunakan mencakup periode Januari 2024 hingga November 2025 dari lima stasiun pemantauan. Hasil analisis ini menunjukkan pola dan hubungan antar variabel, bukan hubungan sebab-akibat.
"""


def tampil_eda(judul, gambar, insight):
    with st.container(border=True):
        st.subheader(judul)
        for g in gambar:
            st.image(str(GAMBAR / g))
        if judul.startswith('5.'):
            with st.expander('Uji ANOVA: apakah polutan tiap stasiun memang beda?', expanded=True):
                st.markdown(ATURAN_ANOVA)
                st.dataframe(pd.DataFrame({
                    'polutan': ['PM10', 'PM2.5', 'SO2', 'CO', 'Ozon', 'NO2'],
                    'p-value ANOVA': ['2.0e-42', '2.1e-14', '9.1e-320', '1.2e-124', '7.1e-284', '1.5e-199'],
                    'eta squared': [0.113, 0.041, 0.587, 0.293, 0.544, 0.425],
                    'signifikan': [True] * 6}), hide_index=True, width='stretch')
        st.markdown('**Insight**')
        st.markdown(insight)


def halaman_eda():
    st.title('Exploratory Data Analysis')
    st.markdown('Temuan penting dari data ISPU harian lima stasiun DKI Jakarta, Januari 2024 - November 2025.')
    st.caption('Author: Darrell Chesta Adabi, Josua Naiktua Simanjuntak, Rizqi Utama.')

    for kolom, kategori, persen in zip(st.columns(3), ['BAIK', 'SEDANG', 'TIDAK SEHAT'], ['12%', '78%', '10%']):
        info = info_kategori[kategori]
        kolom.markdown(f'<div class="persen"><span class="cip" style="background:{info["warna"]};color:{info["tulisan"]}">'
                       f'{kategori}</span><br><b>{persen}</b> hari</div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(['Tren dan kategori', 'Polutan', 'Pola dan hubungan', 'Kesimpulan'])
    for tab, isi in [(tab1, EDA[:3]), (tab2, EDA[3:5]), (tab3, EDA[5:])]:
        with tab:
            for judul, gambar, insight in isi:
                tampil_eda(judul, gambar, insight)
    with tab4:
        with st.container(border=True):
            st.subheader('Kesimpulan')
            st.markdown(KESIMPULAN)
        with st.container(border=True):
            st.subheader('Panduan Kategori Indeks Standar Pencemar Udara (ISPU)')
            st.dataframe(pd.DataFrame({
                'Rentang ISPU': ['1 – 50', '51 – 100', '101 – 200', '201 – 300', '≥ 301'],
                'Kategori': ['Baik', 'Sedang', 'Tidak Sehat', 'Sangat Tidak Sehat', 'Berbahaya'],
                'Keterangan': ['Sangat baik, tidak berdampak negatif.', 'Masih dapat diterima bagi kesehatan.',
                               'Merugikan manusia, hewan, dan tumbuhan.', 'Meningkatkan risiko kesehatan populasi.',
                               'Merugikan serius, perlu penanganan cepat.']}), hide_index=True, width='stretch')
            st.caption('Berdasarkan Permen LHK No. P.14/MENLHK/SETJEN/KUM.1/7/2020')


# ---------- Navigasi ----------
st.navigation([
    st.Page(halaman_prediksi, title='Prediksi', icon=':material/air:', default=True),
    st.Page(halaman_eda, title='EDA', icon=':material/bar_chart:', url_path='eda'),
], position='top').run()
