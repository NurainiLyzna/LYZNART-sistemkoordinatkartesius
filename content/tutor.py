"""Konten & konfigurasi halaman AI Tutor LYZNART.

Bagian file ini:
1. RMT_STAGES      - KOSONG dengan sengaja. Diisi HANYA berdasarkan ringkasan materi RMT dari dosen.
2. COGNITIVE_LOAD  - struktur pengelolaan Intrinsic / Extraneous / Germane load yang dipakai halaman.
3. PROBLEMS        - bank soal bertingkat (kunci jawaban hanya di server).
4. check_answer()  - pemeriksaan jawaban + diagnosis kekeliruan umum (tanpa membocorkan jawaban).
"""

# ------------------------------------------------------------------ 1. RMT
# Format setiap tahap (diisi setelah materi dosen tersedia):
#   {"id": "kode-singkat", "name": "Nama tahap sesuai dosen", "goal": "Apa yang dilakukan siswa",
#    "prompt": "Arahan untuk AI tutor pada tahap ini"}
# Selama daftar ini kosong, indikator RMT di halaman menampilkan status "belum diatur"
# dan AI tutor TIDAK diberi tahapan RMT apa pun.
RMT_STAGES = []


# ------------------------------------------------------------------ 2. Cognitive Load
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

MAX_HINTS = 3


# ------------------------------------------------------------------ 3. Bank soal
# answer = koordinat (x, y) yang harus ditemukan siswa; plot = titik yang digambar sejak awal.
PROBLEMS = [
    # ---- Level 1: dasar
    {"id": "t1", "level": 1, "topic": "Bidang Kartesius",
     "text": "Letakkan titik B(−4, 3) pada bidang koordinat.",
     "plot": [], "answer": (-4, 3),
     "hints": ["Angka pertama pada (x, y) adalah absis, angka kedua adalah ordinat.",
               "Mulai dari titik asal O(0, 0). Nilai x negatif berarti bergerak ke arah mana?",
               "Setelah bergerak mendatar sesuai nilai x, sekarang bergerak tegak sesuai nilai y."]},
    {"id": "t2", "level": 1, "topic": "Jarak ke Sumbu",
     "text": "Sebuah titik berada 5 satuan di kanan sumbu-y dan 2 satuan di bawah sumbu-x. Letakkan titik itu.",
     "plot": [], "answer": (5, -2),
     "hints": ["Jarak ke sumbu-y ditentukan oleh nilai x, jarak ke sumbu-x ditentukan oleh nilai y.",
               "Di kanan sumbu-y berarti nilai x positif atau negatif?",
               "Di bawah sumbu-x berarti nilai y bertanda apa?"]},
    {"id": "t3", "level": 1, "topic": "Kuadran",
     "text": "Letakkan sebuah titik di kuadran III yang berjarak 3 satuan dari sumbu-x dan 1 satuan dari sumbu-y.",
     "plot": [], "answer": (-1, -3),
     "hints": ["Ingat tanda x dan y di kuadran III.",
               "Jarak ke sumbu-x itu nilai |y|, jarak ke sumbu-y itu nilai |x|.",
               "Gabungkan: besar nilainya dari jarak, tandanya dari kuadran."]},
    # ---- Level 2: pergeseran & titik acuan
    {"id": "t4", "level": 2, "topic": "Pergeseran", "context": True,
     "text": "Seorang siswa berada di titik A(2, 3). Ia berjalan 4 langkah ke kanan dan 2 langkah ke bawah. "
             "Di manakah posisi akhirnya?",
     "plot": [[2, 3, "A"]], "answer": (6, 1),
     "hints": ["Pisahkan gerakannya: gerak mendatar mengubah x, gerak tegak mengubah y.",
               "Ke kanan berarti nilai x bertambah atau berkurang? Berapa x yang baru?",
               "Ke bawah berarti nilai y bertambah atau berkurang? Berapa y yang baru?"]},
    {"id": "t5", "level": 2, "topic": "Pergeseran",
     "text": "Titik K(−3, 1) digeser 5 satuan ke kanan, lalu 4 satuan ke bawah. Letakkan bayangan titik K.",
     "plot": [[-3, 1, "K"]], "answer": (2, -3),
     "hints": ["Kerjakan satu gerakan dulu: geser ke kanan 5 satuan.",
               "Hitung x baru: −3 ditambah atau dikurangi 5?",
               "Sekarang geser ke bawah 4 satuan dari posisi barumu. Bagaimana nilai y berubah?"]},
    {"id": "t6", "level": 2, "topic": "Titik Acuan",
     "text": "Terhadap titik acuan R(1, 2), titik S berada pada posisi (3, −4). "
             "Tentukan koordinat S terhadap titik asal O.",
     "plot": [[1, 2, "R"]], "answer": (4, -2),
     "hints": ["Posisi (3, −4) terhadap R artinya: dari R bergerak 3 mendatar dan −4 tegak.",
               "Mulai dari R, bukan dari O. Ke mana kamu bergerak kalau nilai mendatarnya 3?",
               "Nilai tegak −4 berarti turun 4 satuan dari R. Di mana kamu berhenti?"]},
    # ---- Level 3: kontekstual / literasi matematika
    {"id": "t7", "level": 3, "topic": "Denah", "context": True,
     "text": "Pada denah sekolah, gerbang ada di titik asal O(0, 0) dan 1 satuan = 10 meter. "
             "Perpustakaan ada di P(−3, 4). Kantin berada 60 meter ke kanan dan 50 meter ke bawah dari perpustakaan. "
             "Di mana koordinat kantin?",
     "plot": [[0, 0, "Gerbang"], [-3, 4, "P"]], "answer": (3, -1),
     "hints": ["Ubah dulu jarak meter menjadi satuan denah. 60 meter itu berapa satuan?",
               "Mulai dari perpustakaan, lalu gerak mendatar. Bagaimana nilai x berubah?",
               "Lanjutkan gerak tegak ke bawah. Bagaimana nilai y berubah?"]},
    {"id": "t8", "level": 3, "topic": "Bangun Datar", "context": True,
     "text": "Titik A(−2, −1), B(3, −1), dan C(3, 3) adalah tiga titik sudut persegi panjang ABCD. "
             "Letakkan titik D.",
     "plot": [[-2, -1, "A"], [3, -1, "B"], [3, 3, "C"]], "answer": (-2, 3),
     "hints": ["Sisi-sisi persegi panjang ini sejajar sumbu. Sisi AB sejajar sumbu apa?",
               "D harus sejajar dengan A pada satu arah dan sejajar dengan C pada arah lain.",
               "Titik yang segaris tegak dengan A punya nilai x sama. Nilai y-nya ikut titik mana?"]},
    {"id": "t9", "level": 3, "topic": "Navigasi", "context": True,
     "text": "Sebuah robot pengantar barang berangkat dari (−4, −2). Ia bergerak 3 satuan ke atas, "
             "6 satuan ke kanan, lalu 1 satuan ke bawah. Letakkan titik tempat robot berhenti. "
             "Apakah titik itu berada di suatu kuadran? Jelaskan alasanmu.",
     "plot": [[-4, -2, "Start"]], "answer": (2, 0),
     # dibahas lewat chat setelah titiknya benar (bagian ini tidak dinilai otomatis)
     "follow_up": "Apakah titik (2, 0) berada di suatu kuadran? Siswa perlu menyadari bahwa titik dengan "
                  "y = 0 terletak pada sumbu-x, bukan di kuadran mana pun.",
     "hints": ["Catat posisi robot setelah setiap gerakan, satu per satu.",
               "Gerakan ke atas dan ke bawah sama-sama mengubah y. Berapa total perubahan y?",
               "Perhatikan nilai y akhirnya. Apa artinya jika y = 0?"]},
]
PROBLEM_BY_ID = {p["id"]: p for p in PROBLEMS}


def public_problems():
    """Data soal untuk browser (tanpa kunci jawaban dan tanpa petunjuk)."""
    return [{"id": p["id"], "level": p["level"], "topic": p["topic"], "text": p["text"],
             "plot": p["plot"], "context": bool(p.get("context"))} for p in PROBLEMS]


def hint(pid, step):
    p = PROBLEM_BY_ID.get(pid)
    if not p or not (0 <= step < len(p["hints"])):
        return None
    return p["hints"][step]


# ------------------------------------------------------------------ 4. Pemeriksaan jawaban
def check_answer(pid, x, y):
    """Mengembalikan {correct, kind, feedback}. 'kind' = jenis kekeliruan untuk tutor adaptif."""
    ax, ay = PROBLEM_BY_ID[pid]["answer"]
    if (x, y) == (ax, ay):
        return {"correct": True, "kind": "correct", "feedback": "Tepat sekali! Sekarang coba jelaskan bagaimana kamu menemukannya."}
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
    return {"correct": False, "kind": kind, "feedback": fb}
