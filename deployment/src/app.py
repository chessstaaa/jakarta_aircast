# Aplikasi ramalan kualitas udara besok per stasiun
# Cara menjalankan: streamlit run app.py
import pickle
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

FOLDER = Path(__file__).parent
st.set_page_config(page_title='Jakarta Aircast', page_icon='🌤️', layout='wide')


# ---------- Muat model dan data ----------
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

bulan = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli',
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


# ---------- Input ----------
st.title('Jakarta Aircast')
st.caption('Meramal 6 polutan untuk 1 hari ke depan dengan model VAR per stasiun.')

kolom1, kolom2 = st.columns(2)
stasiun = kolom1.selectbox('Stasiun', list(model_stasiun))
data_stasiun = data[data['stasiun'] == stasiun].set_index('tanggal')[polutan_columns].sort_index()
terakhir = kolom2.date_input(
    'Data terakhir yang dipakai', value=data_stasiun.index.max(),
    min_value=pd.Timestamp('2025-01-01'), max_value=data_stasiun.index.max(), format='DD/MM/YYYY',
    help='Ramalan dibuat untuk satu hari setelah tanggal ini.')

# Butuh lag + 1 hari terakhir (1 hari tambahan buat ngitung selisih)
jumlah_hari = model_stasiun[stasiun]['lag'] + 1
masukan = data_stasiun[:pd.Timestamp(terakhir)].tail(jumlah_hari)

with st.expander(f'Lihat atau ubah data {jumlah_hari} hari terakhir'):
    tabel = masukan.rename(columns=nama_polutan)
    tabel.index = tabel.index.strftime('%d/%m/%Y')
    diubah = st.data_editor(
        tabel, width='stretch', key=f'{stasiun}-{terakhir}',
        column_config={n: st.column_config.NumberColumn(n, min_value=0.0, max_value=500.0, format='%.1f') for n in tabel.columns})

if diubah.isna().any().any():
    st.warning('Masih ada nilai yang kosong. Lengkapi dulu supaya bisa diramal.')
    st.stop()

deret = pd.DataFrame(diubah.values.astype(float), index=masukan.index, columns=polutan_columns)
hasil = ramal_besok(stasiun, deret)

# ---------- Output ----------
besok = masukan.index[-1] + pd.Timedelta(days=1)
tertinggi = hasil['ramalan'].idxmax()
nilai = hasil.loc[tertinggi, 'ramalan']
kategori = cek_kategori(nilai)
info = info_kategori[kategori]
batas = {'BAIK': 'masih di bawah batas 50', 'SEDANG': 'ada di rentang 51-100', 'TIDAK SEHAT': 'melewati batas 100',
         'SANGAT TIDAK SEHAT': 'melewati batas 200', 'BERBAHAYA': 'melewati batas 300'}[kategori]

st.markdown(f"""
<div style="background:{info['warna']};color:{info['tulisan']};border-radius:12px;padding:20px 26px;margin:8px 0 18px">
<div style="font-size:16px">{stasiun} · {besok.day} {bulan[besok.month - 1]} {besok.year}</div>
<div style="font-size:40px;font-weight:700;line-height:1.25">{kategori}</div>
<div style="font-size:17px">Karena {tertinggi} diprediksi {nilai:.0f}, {batas}.</div>
</div>""", unsafe_allow_html=True)

# Kalau batas atas interval masuk kategori yang lebih buruk, kasih peringatan
terburuk = cek_kategori(hasil['atas'].max())
if terburuk != kategori:
    st.warning(f'Ramalan bisa meleset. Udara masih mungkin menjadi {terburuk}.')

kiri, kanan = st.columns([3, 2], gap='large')
with kiri:
    st.subheader('Prediksi semua polutan')
    grafik = hasil.reset_index()
    grafik['jenis'] = ['Tertinggi' if p == tertinggi else 'Lainnya' for p in grafik['polutan']]
    urutan = grafik.sort_values('ramalan', ascending=False)['polutan'].tolist()
    sumbu_y = alt.Y('polutan:N', sort=urutan, title=None)
    keterangan = [alt.Tooltip('polutan:N', title='Polutan'), alt.Tooltip('ramalan:Q', title='Prediksi', format='.1f'),
                  alt.Tooltip('bawah:Q', title='Batas bawah 95%', format='.1f'), alt.Tooltip('atas:Q', title='Batas atas 95%', format='.1f')]
    dasar = alt.Chart(grafik)
    batang = dasar.mark_bar(size=20, cornerRadiusEnd=4).encode(
        x=alt.X('ramalan:Q', title='Nilai ISPU',
                scale=alt.Scale(domain=[0, max(110, hasil['atas'].max() + 10)])),
        y=sumbu_y, tooltip=keterangan,
        color=alt.Color('jenis:N', legend=None, scale=alt.Scale(domain=['Tertinggi', 'Lainnya'], range=['#257de0', '#a9bfd9'])))
    interval = dasar.mark_rule(color='#777777', strokeWidth=2).encode(x='bawah:Q', x2='atas:Q', y=sumbu_y, tooltip=keterangan)
    garis_batas = alt.Chart(pd.DataFrame({'x': [50, 100]})).mark_rule(color='#777777', strokeDash=[6, 4]).encode(x='x:Q')
    st.altair_chart((batang + garis_batas + interval).properties(height=270), use_container_width=True)
    st.caption('Garis abu-abu = interval 95%. Garis putus-putus = batas kategori 50 dan 100.')

    tampil = hasil.sort_values('ramalan', ascending=False).round(1)
    tampil.insert(0, 'hari terakhir', deret.iloc[-1].rename(nama_polutan).round(1))
    tampil.columns = ['Hari terakhir', 'Prediksi besok', 'Batas bawah 95%', 'Batas atas 95%']
    tampil.index.name = 'Polutan'
    st.dataframe(tampil.style.format('{:.1f}'), width='stretch')

with kanan:
    st.subheader('Rekomendasi mitigasi')
    st.markdown('**Untuk pemerintah**\n' + '\n'.join(f'- {x}' for x in info['pemerintah']))
    st.markdown(f"**Imbauan untuk warga**\n- {info['warga']}\n- Anak-anak, lansia, ibu hamil, dan penderita penyakit jantung atau paru: {info['rentan'][0].lower() + info['rentan'][1:]}")

st.caption('Proyek belajar, bukan peringatan resmi. Imbauan warga mengacu pada Permen LHK No. 14/2020, '
           'sedangkan saran untuk pemerintah adalah usulan tim. Model tidak memakai data cuaca atau lalu lintas, '
           'jadi tidak menjelaskan penyebab polusinya.')
