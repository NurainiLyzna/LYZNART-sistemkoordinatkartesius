"""Konten & konfigurasi halaman AI Tutor LYZNART.

Bagian file ini:
1. RMT              - fase Input-Elaborasi-Output, kriteria MLE, dan pemetaan diagnosis ke fase.
                      Sumber: ringkasan dosen atas buku Kinard & Kozulin, "Rigorous Mathematical Thinking"
                      (rujukan bab ditulis pada setiap bagian). Urutan fase dipilih bersama pengguna
                      dari Bab 4.3 / 5.2 / 5.4.
2. COGNITIVE_LOAD   - struktur pengelolaan Intrinsic / Extraneous / Germane load (bukan bagian RMT).
3. PROBLEMS         - bank soal bertingkat (kunci jawaban hanya di server). Petunjuk ke-i = fase RMT ke-i.
4. check_answer()   - pemeriksaan jawaban + diagnosis kekeliruan umum (tanpa membocorkan jawaban).
"""

# ------------------------------------------------------------------ 1. RMT
RMT_SOURCE = "Kinard & Kozulin, Rigorous Mathematical Thinking (ringkasan materi dosen)"

# Fase fungsi kognitif (Feuerstein) - Bab 4.3; pilar pertama arsitektur RMT - Bab 5.2;
# dipakai untuk mendiagnosis fase yang mengalami kendala - Bab 5.4.
RMT_STAGES = [
    {"id": "input", "name": "Input", "full": "Mengumpulkan informasi", "source": "Bab 4.3",
     "goal": "Mengumpulkan informasi soal dengan jelas dan teliti.",
     "student": "Sebutkan apa yang diketahui dan apa yang ditanyakan.",
     "indicators": ["Persepsi yang jelas dan terorganisasi", "Orientasi ruang dan waktu yang tepat",
                    "Ketepatan dan akurasi dalam mengumpulkan data"],
     "ai": "Arahkan siswa mengamati dan mengumpulkan data soal secara teliti: titik yang diketahui, arah, "
           "banyak satuan, sumbu, dan apa yang ditanyakan. Jangan masuk ke pengolahan sebelum datanya lengkap."},
    {"id": "elaborasi", "name": "Elaborasi", "full": "Memproses dan mengolah data", "source": "Bab 4.3",
     "goal": "Mengolah hubungan antara posisi/gerak dan nilai koordinat.",
     "student": "Jelaskan bagaimana data itu mengubah nilai x dan y.",
     "indicators": ["Menganalisis hubungan sebab-akibat", "Mengorientasikan hubungan bagian-keseluruhan (part-whole)",
                    "Penalaran hipotetis dan berpikir induktif/deduktif"],
     "ai": "Bimbing siswa mengolah hubungan sebab-akibat (gerak mendatar mengubah x, gerak tegak mengubah y), "
           "memecah masalah menjadi bagian lalu menyatukannya kembali, dan menguji dugaannya sendiri."},
    {"id": "output", "name": "Output", "full": "Mengekspresikan hasil", "source": "Bab 4.3",
     "goal": "Mengomunikasikan jawaban dengan notasi dan bahasa matematika yang tepat.",
     "student": "Tulis jawaban sebagai (x, y) dan jelaskan alasannya.",
     "indicators": ["Mengomunikasikan jawaban dengan jelas dan tanpa keraguan",
                    "Menghindari perilaku trial-and-error (coba-coba tanpa arah)",
                    "Ketepatan dalam penggunaan bahasa dan simbol"],
     "ai": "Minta siswa menuliskan jawaban dengan notasi (x, y) yang tepat dan menjelaskan alasannya memakai "
           "bahasa matematika (absis, ordinat, sumbu, kuadran). Cegah tebakan coba-coba."},
]
RMT_STAGE_IDS = [s["id"] for s in RMT_STAGES]
RMT_STAGE_BY_ID = {s["id"]: s for s in RMT_STAGES}

# Kriteria Pengalaman Belajar Ter-mediasi (MLE) - Bab 4.2; peran mediator dalam RMT - Bab 5.2 & 5.4.
MLE_CRITERIA = [
    ("Intensionalitas dan resiprositas", "arahkan perhatian siswa pada tujuan belajar dan selalu minta tanggapan aktif siswa"),
    ("Transendensi", "hubungkan soal dengan aturan atau prinsip umum yang berlaku di luar soal ini"),
    ("Pemberian makna", "bantu siswa memahami alasan dan pentingnya konsep yang dipelajari"),
]

# Pemetaan jenis kekeliruan ke fase yang KEMUNGKINAN bermasalah (Bab 5.4).
# Satu jawaban tidak cukup untuk memastikan; AI diminta mengonfirmasi lewat pertanyaan.
DIAGNOSIS_PHASE = {
    "sign_x": ("input", "arah mendatar (kanan/kiri) kemungkinan keliru: orientasi ruang"),
    "sign_y": ("input", "arah tegak (atas/bawah) kemungkinan keliru: orientasi ruang"),
    "sign_both": ("input", "kedua arah kemungkinan terbalik: orientasi ruang"),
    "x_wrong": ("elaborasi", "perubahan nilai x kemungkinan salah diolah (bisa juga salah membaca data)"),
    "y_wrong": ("elaborasi", "perubahan nilai y kemungkinan salah diolah (bisa juga salah membaca data)"),
    "swapped": ("output", "urutan (x, y) tertukar: ketepatan penggunaan simbol"),
}

# Indikasi coba-coba (trial-and-error), fungsi kognitif fase Output - Bab 4.3 & 5.2.
TRIAL_ERROR = {"wrong_attempts": 3, "within_seconds": 90}


# ------------------------------------------------------------------ 2. Cognitive Load (bukan bagian RMT)
COGNITIVE_LOAD = {
    "intrinsic": {
        "label": "Intrinsic Load",
        "desc": "Kesulitan materi dikelola bertahap: konsep dasar dulu, baru soal kompleks.",
        # level yang tersedia, urut dari mudah ke sulit
        "levels": {
            1: {"name": "Dasar", "desc": "Menempatkan titik & kuadran"},
            2: {"name": "Menengah", "desc": "Pergeseran & titik acuan"},
            3: {"name": "Kontekstual", "desc": "Masalah sehari-hari (literasi matematika)"},
        },
        # level berikutnya terbuka setelah sekian soal di level sebelumnya benar
        "unlock_after": 2,
    },
    "extraneous": {
        "label": "Extraneous Load",
        "desc": "Tampilan sederhana: satu soal, satu petunjuk, dan jawaban AI yang singkat dalam satu waktu.",
        "one_problem_at_a_time": True,
        "one_hint_at_a_time": True,
        "max_reply_words": 120,       # dipakai di prompt AI
        "chat_history_per_problem": True,  # percakapan dimulai ulang saat ganti soal
    },
    "germane": {
        "label": "Germane Load",
        "desc": "Siswa diajak menjelaskan alasan, merefleksikan, dan menghubungkan dengan kehidupan nyata.",
        "ask_reason": True,           # kolom "alasanmu" pada jawaban
        "reflection_prompts": [
            "Langkah mana yang paling membantumu menemukan jawaban?",
            "Adakah cara lain untuk menyelesaikan soal ini?",
            "Di mana kamu bisa memakai cara ini dalam kehidupan sehari-hari?",
        ],
    },
}

MAX_HINTS = len(RMT_STAGES)  # satu petunjuk per fase RMT


# ------------------------------------------------------------------ 3. Bank soal
# answer = koordinat (x, y) yang harus ditemukan siswa; plot = titik yang digambar sejak awal.
# hints  = [Input, Elaborasi, Output] - petunjuk bertahap per fase (format "cake", Bab 3.3).
PROBLEMS = [
    # ---- Level 1: dasar
    {"id": "t1", "level": 1, "topic": "Bidang Kartesius",
     "text": "Letakkan titik B(−4, 3) pada bidang koordinat.",
     "plot": [], "answer": (-4, 3),
     "hints": ["Dari B(−4, 3), mana yang absis (x) dan mana yang ordinat (y)? Sebutkan keduanya.",
               "Mulai dari O(0, 0). Absis −4 berarti bergerak mendatar ke kiri atau ke kanan? "
               "Lalu ordinat 3 berarti naik atau turun?",
               "Sebelum menaruh titik, ceritakan langkahmu memakai kata \"absis\" dan \"ordinat\", "
               "lalu cek apakah titikmu benar-benar mewakili B(−4, 3)."]},
    {"id": "t2", "level": 1, "topic": "Jarak ke Sumbu",
     "text": "Sebuah titik berada 5 satuan di kanan sumbu-y dan 2 satuan di bawah sumbu-x. Letakkan titik itu.",
     "plot": [], "answer": (5, -2),
     "hints": ["Catat dua informasi: jarak ke sumbu-y dan jarak ke sumbu-x, beserta arahnya.",
               "Jarak ke sumbu-y menentukan nilai x, jarak ke sumbu-x menentukan nilai y. "
               "Arahnya menentukan tanda: kanan atau kiri, atas atau bawah?",
               "Tulis titikmu sebagai (x, y). Apakah nilai x-mu cocok dengan \"di kanan sumbu-y\" "
               "dan nilai y-mu cocok dengan \"di bawah sumbu-x\"?"]},
    {"id": "t3", "level": 1, "topic": "Kuadran",
     "text": "Letakkan sebuah titik di kuadran III yang berjarak 3 satuan dari sumbu-x dan 1 satuan dari sumbu-y.",
     "plot": [], "answer": (-1, -3),
     "hints": ["Ada tiga informasi: kuadran III, jarak 3 dari sumbu-x, dan jarak 1 dari sumbu-y. Tandai masing-masing.",
               "Kuadran III menentukan tanda x dan y. Jarak ke sumbu-x adalah |y| dan jarak ke sumbu-y adalah |x|. "
               "Gabungkan besar nilai dengan tandanya.",
               "Jelaskan mengapa x-mu bernilai itu dan y-mu bernilai itu. Pastikan keduanya tidak tertukar."]},
    # ---- Level 2: pergeseran & titik acuan
    {"id": "t4", "level": 2, "topic": "Pergeseran", "context": True,
     "text": "Seorang siswa berada di titik A(2, 3). Ia berjalan 4 langkah ke kanan dan 2 langkah ke bawah. "
             "Di manakah posisi akhirnya?",
     "plot": [[2, 3, "A"]], "answer": (6, 1),
     "hints": ["Apa saja yang diketahui? Sebutkan titik awal, arah gerak, dan banyak langkahnya.",
               "Gerak ke kanan atau kiri mengubah x, gerak ke atas atau bawah mengubah y. "
               "Bagaimana x berubah dari 2? Bagaimana y berubah dari 3?",
               "Tulis posisi akhir sebagai (x, y), lalu jelaskan dengan kalimat "
               "\"x berubah dari … menjadi … karena …\"."]},
    {"id": "t5", "level": 2, "topic": "Pergeseran",
     "text": "Titik K(−3, 1) digeser 5 satuan ke kanan, lalu 4 satuan ke bawah. Letakkan bayangan titik K.",
     "plot": [[-3, 1, "K"]], "answer": (2, -3),
     "hints": ["Tuliskan titik awal K beserta dua gerakannya: arah dan banyak satuannya.",
               "Kerjakan satu gerakan dulu. Setelah digeser 5 ke kanan, x berubah dari −3 menjadi berapa? "
               "Lalu setelah turun 4, y berubah dari 1 menjadi berapa?",
               "Tulis bayangan K sebagai (x, y), lalu jelaskan mengapa titikmu berada di kuadran itu."]},
    {"id": "t6", "level": 2, "topic": "Titik Acuan",
     "text": "Terhadap titik acuan R(1, 2), titik S berada pada posisi (3, −4). "
             "Tentukan koordinat S terhadap titik asal O.",
     "plot": [[1, 2, "R"]], "answer": (4, -2),
     "hints": ["Bedakan dua informasi: koordinat R terhadap O, dan posisi S terhadap R.",
               "Posisi (3, −4) terhadap R artinya: dari R bergerak 3 mendatar dan −4 tegak. Mulai dari R, bukan dari O.",
               "Tulis koordinat S terhadap O sebagai (x, y), lalu jelaskan hubungan antara koordinat R, "
               "posisi S terhadap R, dan jawabanmu."]},
    # ---- Level 3: kontekstual / literasi matematika
    {"id": "t7", "level": 3, "topic": "Denah", "context": True,
     "text": "Pada denah sekolah, gerbang ada di titik asal O(0, 0) dan 1 satuan = 10 meter. "
             "Perpustakaan ada di P(−3, 4). Kantin berada 60 meter ke kanan dan 50 meter ke bawah dari perpustakaan. "
             "Di mana koordinat kantin?",
     "plot": [[0, 0, "Gerbang"], [-3, 4, "P"]], "answer": (3, -1),
     "hints": ["Kumpulkan datanya: posisi perpustakaan, skala denah (1 satuan = 10 meter), serta jarak dan arah ke kantin.",
               "Ubah meter menjadi satuan denah dulu. Setelah itu, gerak ke kanan mengubah x dan gerak ke bawah "
               "mengubah y dari posisi perpustakaan.",
               "Tulis koordinat kantin, lalu periksa kembali: jika berjalan dari kantin ke perpustakaan, "
               "apakah jaraknya 60 meter ke kiri dan 50 meter ke atas?"]},
    {"id": "t8", "level": 3, "topic": "Bangun Datar", "context": True,
     "text": "Titik A(−2, −1), B(3, −1), dan C(3, 3) adalah tiga titik sudut persegi panjang ABCD. "
             "Letakkan titik D.",
     "plot": [[-2, -1, "A"], [3, -1, "B"], [3, 3, "C"]], "answer": (-2, 3),
     "hints": ["Catat koordinat A, B, dan C. Sisi mana yang sudah terbentuk, dan sisi mana yang belum?",
               "Sisi persegi panjang ini sejajar sumbu. Titik yang segaris tegak punya x sama, "
               "titik yang segaris mendatar punya y sama. D segaris dengan titik mana saja?",
               "Tulis koordinat D, lalu tunjukkan sisi mana yang sejajar sumbu-x dan mana yang sejajar sumbu-y."]},
    {"id": "t9", "level": 3, "topic": "Navigasi", "context": True,
     "text": "Sebuah robot pengantar barang berangkat dari (−4, −2). Ia bergerak 3 satuan ke atas, "
             "6 satuan ke kanan, lalu 1 satuan ke bawah. Letakkan titik tempat robot berhenti. "
             "Apakah titik itu berada di suatu kuadran? Jelaskan alasanmu.",
     "plot": [[-4, -2, "Start"]], "answer": (2, 0),
     # dibahas lewat chat setelah titiknya benar (bagian ini tidak dinilai otomatis)
     "follow_up": "Apakah titik (2, 0) berada di suatu kuadran? Siswa perlu menyadari bahwa titik dengan "
                  "y = 0 terletak pada sumbu-x, bukan di kuadran mana pun.",
     "hints": ["Catat titik awal robot dan ketiga gerakannya secara berurutan.",
               "Hitung posisi setelah setiap gerakan. Gerak naik dan turun sama-sama mengubah y. "
               "Berapa total perubahan y?",
               "Tulis titik akhirnya sebagai (x, y). Perhatikan nilai y-nya: apa artinya bagi letak titik itu?"]},
]
PROBLEM_BY_ID = {p["id"]: p for p in PROBLEMS}


def public_problems():
    """Data soal untuk browser (tanpa kunci jawaban, petunjuk, dan pertanyaan lanjutan)."""
    return [{"id": p["id"], "level": p["level"], "topic": p["topic"], "text": p["text"],
             "plot": p["plot"], "context": bool(p.get("context"))} for p in PROBLEMS]


def public_rmt():
    """Data tahapan RMT untuk indikator di halaman (tanpa instruksi khusus AI)."""
    return [{k: s[k] for k in ("id", "name", "full", "goal", "student", "indicators", "source")} for s in RMT_STAGES]


def hint(pid, step):
    p = PROBLEM_BY_ID.get(pid)
    if not p or not (0 <= step < len(p["hints"])):
        return None
    return p["hints"][step]


# ------------------------------------------------------------------ 4. Pemeriksaan jawaban
def check_answer(pid, x, y):
    """Mengembalikan {correct, kind, phase, feedback}. 'kind' = jenis kekeliruan, 'phase' = fase RMT terkait."""
    ax, ay = PROBLEM_BY_ID[pid]["answer"]
    if (x, y) == (ax, ay):
        return {"correct": True, "kind": "correct", "phase": None,
                "feedback": "Tepat sekali! Sekarang coba jelaskan bagaimana kamu menemukannya."}
    if (x, y) == (ay, ax):
        kind, fb = "swapped", "Hampir! Sepertinya nilai x dan y tertukar. Ingat: (x, y) = (mendatar, tegak)."
    elif (x, y) == (-ax, ay) and ax != 0:
        kind, fb = "sign_x", "Nilai y sudah tepat. Periksa lagi arah gerak mendatar: kanan atau kiri?"
    elif (x, y) == (ax, -ay) and ay != 0:
        kind, fb = "sign_y", "Nilai x sudah tepat. Periksa lagi arah gerak tegak: atas atau bawah?"
    elif (x, y) == (-ax, -ay):
        kind, fb = "sign_both", "Besarnya sudah benar, tetapi tandanya terbalik. Periksa arah gerak mendatar dan tegak."
    elif x == ax:
        kind, fb = "y_wrong", "Nilai x sudah tepat! Sekarang periksa nilai y."
    elif y == ay:
        kind, fb = "x_wrong", "Nilai y sudah tepat! Sekarang periksa nilai x."
    else:
        kind, fb = "other", "Belum tepat, tapi tidak apa-apa. Coba ceritakan langkahmu ke Kak Lyz atau minta petunjuk."
    phase = DIAGNOSIS_PHASE.get(kind, (None, ""))[0]
    return {"correct": False, "kind": kind, "phase": phase, "feedback": fb}
