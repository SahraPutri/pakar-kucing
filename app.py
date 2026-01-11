import streamlit as st

# --- 1. KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Sistem Pakar Diagnosa Kucing", layout="wide")

st.markdown("""
    <style>
    .main-header { background-color: #f0f0f0; text-align: center; padding: 12px; font-weight: bold; border: 1px solid #ccc; margin-bottom: 20px; font-size: 24px; }
    .stat-box { padding: 25px; border-radius: 5px; color: white; text-align: center; font-weight: bold; border: 4px solid white; box-shadow: 2px 2px 10px rgba(0,0,0,0.1); }
    .blue-box { background-color: #3498db; }
    .orange-box { background-color: #e67e22; }
    .green-box { background-color: #2ecc71; }
    .result-card { border: 2px solid #ddd; padding: 30px; background-color: #fcfcfc; border-radius: 10px; margin-bottom: 20px; }
    .solution-box { background-color: #eef9f1; border-left: 5px solid #27ae60; padding: 15px; margin-top: 10px; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. DATA MASTER GEJALA (33 GEJALA) [cite: 189] ---
GEJALA_MASTER = {
    "G01": "Gatal-gatal pada kulit", "G02": "Bulu rontok parah", "G03": "Timbul luka atau lecet",
    "G04": "Muncul kerak di sekitar luka", "G05": "Kulit memerah", "G06": "Sering menggaruk telinga",
    "G07": "Nafsu makan berkurang", "G08": "Kucing tampak lesu/lemas", "G09": "Muntah-muntah",
    "G10": "Diare berulang", "G11": "Air liur berlebihan (ngeces)", "G12": "Perut membuncit",
    "G13": "Berat badan menurun drastis", "G14": "Mata memerah/meradang", "G15": "Mata berair/belekan",
    "G16": "Keluar nanah dari mata", "G17": "Sering menggosok mata", "G18": "Kepala sering miring/geleng",
    "G19": "Bau tidak sedap dari telinga", "G20": "Kejang-kejang", "G21": "Sangat agresif/galak",
    "G22": "Takut air dan cahaya", "G23": "Sembunyi di tempat gelap", "G24": "Suara mengeong serak",
    "G25": "Jalan sempoyongan", "G26": "Bersin-bersin", "G27": "Batuk",
    "G28": "Hidung beringus", "G29": "Demam tinggi", "G30": "Dehidrasi",
    "G31": "Bulu kusam dan kasar", "G32": "Konstipasi (sembelit)", "G33": "Kelumpuhan kaki belakang"
}

# --- 3. DATA PENYAKIT & SOLUSI DETAIL (Sangat Berguna) [cite: 345-365] ---
DATA_INFO = {
    "P01": {
        "nama": "Scabies",
        "solusi": "• Isolasi kucing dari hewan lain.\n• Oleskan salep Permethrin 5% pada area luka.\n• Mandikan dengan sampo sulfur/lime sulfur seminggu sekali.\n• Cuci semua alas tidur dengan air panas.\n• Berikan suplemen vitamin kulit (Omega-3).",
        "rules": ["G01", "G02", "G03", "G04", "G05", "G31"]
    },
    "P02": {
        "nama": "Dermatitis",
        "solusi": "• Identifikasi pemicu alergi (makanan, debu, atau kutu).\n• Berikan obat antihistamin sesuai anjuran dokter.\n• Gunakan sampo hypoallergenic saat mandi.\n• Hindari memberikan makanan yang mengandung pewarna buatan.\n• Jaga kelembapan kulit kucing.",
        "rules": ["G01", "G03", "G05", "G29"]
    },
    "P03": {
        "nama": "Radang Telinga (Otitis)",
        "solusi": "• Bersihkan lubang telinga dengan pembersih khusus (Ear Cleaner).\n• Teteskan obat antibiotik/antijamur telinga.\n• Gunakan E-Collar (corong) agar kucing tidak menggaruk telinga.\n• Pastikan telinga tetap kering setelah mandi.\n• Periksa adanya kutu telinga (Ear Mites).",
        "rules": ["G06", "G18", "G19", "G29", "G11"]
    },
    "P04": {
        "nama": "Keracunan",
        "solusi": "• BERBAHAYA: Segera bawa ke dokter hewan terdekat!\n• Berikan tablet karbon aktif (Norit) untuk menyerap racun.\n• Berikan air kelapa hijau atau susu steril (Bear Brand) sebagai penetral.\n• Jauhkan dari bahan kimia rumah tangga.\n• Amati jika ada darah pada muntahan atau kotoran.",
        "rules": ["G07", "G08", "G09", "G10", "G11", "G20", "G30"]
    },
    "P05": {
        "nama": "Radang Mata (Konjungtivitas)",
        "solusi": "• Bersihkan belek dengan kapas basah/air hangat.\n• Berikan tetes mata antibiotik (Chloramphenicol) 3x sehari.\n• Jauhkan kucing dari lingkungan berdebu.\n• Jangan biarkan kucing mengucek mata.\n• Berikan vitamin L-Lysine untuk memperkuat imun.",
        "rules": ["G14", "G15", "G16", "G17"]
    },
    "P06": {
        "nama": "Cacingan",
        "solusi": "• Berikan obat cacing spektrum luas (seperti Drontal Cat).\n• Berikan obat cacing ulang setelah 2 minggu.\n• Pastikan kucing bebas kutu (kutu adalah pembawa larva cacing).\n• Bersihkan litter box setiap hari.\n• Jangan beri makan daging mentah.",
        "rules": ["G07", "G12", "G13", "G31", "G32"]
    },
    "P07": {
        "nama": "Rabies",
        "solusi": "• PERINGATAN: Zoonosis (Dapat menular ke manusia).\n• Isolasi kucing dalam kandang tertutup.\n• Jangan menyentuh kucing tanpa sarung tangan.\n• Lapor ke Dinas Peternakan atau otoritas kesehatan setempat.\n• Tidak ada obat untuk Rabies; pastikan vaksinasi rutin setiap tahun.",
        "rules": ["G08", "G20", "G21", "G22", "G23", "G25", "G33", "G11"]
    }
}

# --- 4. LOGIKA NAÏVE BAYES (MULTI-DIAGNOSIS) [cite: 142-147] ---
def hitung_diagnosa(pilihan_user):
    prior = 1 / 7
    list_hasil = []
    total_posterior = 0
    
    # Hitung skor untuk tiap penyakit
    scores = {}
    for kode_p, data in DATA_INFO.items():
        likelihood = 1.0
        for gid in GEJALA_MASTER.keys():
            if gid in pilihan_user:
                # 140 Aturan: Gejala relevan bobot tinggi, lainnya rendah [cite: 206]
                prob = 0.85 if gid in data["rules"] else 0.05
                likelihood *= prob
        
        score = prior * likelihood
        scores[kode_p] = score
        total_posterior += score

    # Ubah skor menjadi persentase
    for kode_p, s in scores.items():
        keyakinan = (s / total_posterior * 100) if total_posterior > 0 else 0
        list_hasil.append({
            "nama": DATA_INFO[kode_p]["nama"],
            "keyakinan": round(keyakinan, 1),
            "solusi": DATA_INFO[kode_p]["solusi"]
        })
    
    # Urutkan dari yang paling mungkin (Persen tertinggi)
    return sorted(list_hasil, key=lambda x: x["keyakinan"], reverse=True)

# --- 5. ANTARMUKA (UI) ---
menu = st.sidebar.radio("Sistem Pakar (Admin Panel)", ["Dashboard Admin", "CRUD Data Penyakit", "Form Konsultasi (User)", "Hasil Diagnosa"])

if menu == "Dashboard Admin":
    st.markdown("<div class='main-header'>DASHBOARD ADMINISTRATOR</div>", unsafe_allow_html=True) # [cite: 319]
    c1, c2, c3 = st.columns(3)
    with c1: st.markdown("<div class='stat-box blue-box'><p>Total Penyakit</p><h1>7</h1></div>", unsafe_allow_html=True) # [cite: 323]
    with c2: st.markdown("<div class='stat-box orange-box'><p>Total Gejala</p><h1>33</h1></div>", unsafe_allow_html=True) # [cite: 324]
    with c3: st.markdown("<div class='stat-box green-box'><p>Basis Aturan</p><h1>140</h1></div>", unsafe_allow_html=True) # [cite: 325]
    st.write("")
    st.markdown("<p style='text-align: center;'>Gunakan panel ini untuk memantau data pelatihan sistem pakar.</p>", unsafe_allow_html=True)

elif menu == "CRUD Data Penyakit":
    st.markdown("<div class='main-header'>Manajemen Data Penyakit</div>", unsafe_allow_html=True) # [cite: 338]
    st.table([{"Kode": k, "Penyakit": v["nama"], "Solusi Utama": v["solusi"].split('\n')[0]} for k, v in DATA_INFO.items()]) # [cite: 342-344]
    st.write("---")
    st.markdown("<b>Form Input/Edit Penyakit</b>", unsafe_allow_html=True) # [cite: 366]
    st.text_input("Nama Penyakit:")
    st.text_area("Detail Solusi:")
    st.button("Simpan Perubahan Database")

elif menu == "Form Konsultasi (User)":
    st.markdown("<div class='main-header'>KONSULTASI GEJALA</div>", unsafe_allow_html=True) # [cite: 375]
    st.info("Centang gejala yang terlihat. Jika gejala sedikit, sistem akan memberikan beberapa kemungkinan penyakit.")
    pilihan = []
    col_a, col_b = st.columns(2)
    for i, (gid, gname) in enumerate(GEJALA_MASTER.items()):
        with col_a if i < 17 else col_b:
            if st.checkbox(f"{gid} - {gname}"):
                pilihan.append(gid)
    if st.button("PROSES DIAGNOSA >>", use_container_width=True): # [cite: 385]
        if pilihan:
            st.session_state['hasil_list'] = hitung_diagnosa(pilihan)
            st.success("Diagnosa Selesai! Klik tab 'Hasil Diagnosa' untuk melihat semua kemungkinan.")
        else:
            st.warning("Mohon pilih minimal satu gejala.")

elif menu == "Hasil Diagnosa":
    st.markdown("<div class='main-header'>HASIL DIAGNOSA SISTEM</div>", unsafe_allow_html=True) # [cite: 411]
    if 'hasil_list' in st.session_state:
        hasil = st.session_state['hasil_list']
        
        # 1. Diagnosa Utama (Paling Tinggi) [cite: 412-414]
        utama = hasil[0]
        st.markdown(f"""
            <div class="result-card" style="border-left: 10px solid #c0392b;">
                <p>Hasil Diagnosa Utama:</p>
                <h1 style="color: #c0392b; margin:0;">{utama['nama'].upper()}</h1>
                <h3 style="color: #27ae60;">Tingkat Keyakinan: {utama['keyakinan']}%</h3>
            </div>
            """, unsafe_allow_html=True)
        
        with st.expander("Klik untuk melihat Solusi Penanganan Detail"):
            st.markdown(f"<div class='solution-box'>{utama['solusi'].replace('\n', '<br>')}</div>", unsafe_allow_html=True)

        # 2. Kemungkinan Lain (Terutama jika gejala sedikit/lemas)
        st.write("---")
        st.subheader("📋 Kemungkinan Penyakit Lainnya")
        st.write("Berdasarkan gejala yang dipilih, berikut adalah penyakit lain yang mungkin diderita:")
        
        for p in hasil[1:4]: # Menampilkan 3 alternatif teratas lainnya
            if p['keyakinan'] > 0:
                with st.expander(f"Possibility: {p['nama']} ({p['keyakinan']}%)"):
                    st.write("<b>Saran Penanganan:</b>", unsafe_allow_html=True)
                    st.write(p['solusi'])
    else:
        st.warning("Belum ada data diagnosa. Silakan lakukan konsultasi terlebih dahulu.")