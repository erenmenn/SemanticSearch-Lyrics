# 🎵 TayloR — Semantic Search Engine untuk Musik Taylor Swift

> Temukan lagu Taylor Swift yang paling cocok dengan **perasaan, suasana hati, atau situasimu saat ini** — bukan lewat keyword, tapi lewat makna.

---

## 🌟 Tentang Proyek Ini

**Taylor** adalah mesin pencari berbasis semantik yang dirancang khusus untuk menjelajahi katalog musik Taylor Swift. Proyek ini lahir dari pertanyaan sederhana: _bagaimana jika kita bisa mencari lagu bukan berdasarkan judul atau lirik, tapi berdasarkan apa yang kita rasakan?_

Sistem ini memahami bahasa sehari-hari — termasuk **slang Indonesia** seperti "galau", "baper", "bucin", "PHP", atau "situationship" — dan mencocokkannya dengan lagu yang paling sesuai secara emosional dan kontekstual. Cukup ketik apa yang kamu rasakan atau sedang lakukan, dan biarkan sistem menemukan lagunya.

---

## 🧠 Bagaimana Cara Kerjanya?

Sistem ini menggunakan pendekatan **Dual-Field Adaptive Hybrid Search** — sebuah pipeline NLP yang melewati 9 tahap pemrosesan sebelum menghasilkan rekomendasi:

```
Query Input
    ↓
[Stage 1] Situation Detection        ← Deteksi konteks situasional
    ↓
[Stage 2] Query Expansion            ← Perluas query dengan konteks situasi
    ↓
[Stage 3] Slang Preprocessing        ← Expand slang Indonesia
    ↓
[Stage 4] Adaptive Weight Calc       ← Tentukan bobot emotional vs descriptive
    ↓
[Stage 5] SBERT Encoding             ← Encode query → vektor 768D
    ↓
[Stage 6] FAISS Dual-Index Search    ← Cari di 2 indeks sekaligus
    ↓
[Stage 7] Situation Filtering        ← Filter & boost berdasarkan situasi
    ↓
[Stage 8] Additional Filters         ← Filter opsional (album, emotion, fase)
    ↓
[Stage 9] Diversity Injection        ← Pastikan variasi hasil
    ↓
Final Results
```

---

## 📐 Arsitektur Sistem

### 1. 🔍 Semantic Embedding — SBERT

Setiap lagu direpresentasikan dalam bentuk **vektor 768 dimensi** menggunakan model:

```
sentence-transformers/paraphrase-multilingual-mpnet-base-v2
```

Model ini adalah SBERT (_Sentence-BERT_) berbasis arsitektur transformer yang dilatih secara multilingual — mampu memahami dan menyamakan makna antar teks lintas bahasa. Ini berarti query "lagi sedih" dan "feeling heartbroken" menghasilkan representasi vektor yang berdekatan di ruang embedding.

Setiap lagu di-encode dua kali menjadi dua representasi berbeda:

- `emotional_text` → teks yang mendeskripsikan dimensi emosional lagu
- `descriptive_text` → teks yang mendeskripsikan nuansa, genre, dan situasi lagu

### 2. ⚡ FAISS — Three-Index Vector Search

Pencarian menggunakan **Facebook AI Similarity Search (FAISS)** dengan tiga indeks terpisah yang dibangun dari dataset:

| Indeks              | Sumber Teks        | Dimensi | Fungsi                                     |
| ------------------- | ------------------ | ------- | ------------------------------------------ |
| `emotional_index`   | `emotional_text`   | 768D    | Menangkap emosi, perasaan, intensitas mood |
| `descriptive_index` | `descriptive_text` | 768D    | Menangkap genre, vibe, situasi, atmosfer   |
| `situasi_index`     | kolom `situasi`    | 768D    | Menangkap konteks situasional spesifik     |

Pencarian dilakukan di `emotional_index` dan `descriptive_index` secara bersamaan, lalu skornya digabung:

```python
combined_score = (emotional_weight × score_emo) + (descriptive_weight × score_desc)
```

### 3. ⚖️ Adaptive Weighting

Bobot antara dua dimensi **disesuaikan secara otomatis** berdasarkan tipe query:

| Tipe Query                              | Emotional Weight | Descriptive Weight |
| --------------------------------------- | ---------------- | ------------------ |
| Query emosional ("patah hati", "rindu") | **0.80**         | 0.20               |
| Query situasional ("nyetir", "belajar") | **0.50**         | 0.50               |
| Query berbasis waktu ("malam", "pagi")  | **0.65**         | 0.35               |
| Query umum                              | **0.60**         | 0.40               |

### 4. 🗺️ Situation Mapping — 50+ Konteks

Ini adalah salah satu komponen paling unik dari sistem. Sebelum pencarian dilakukan, sistem mendeteksi **situasi** dari query melalui tiga level deteksi:

```
Level 1 → Exact Trigger      (confidence: 1.0)   e.g., "patah hati"
Level 2 → Variation Match    (confidence: 0.9)   e.g., "broken heart", "heartbreak"
Level 3 → Dataset Keyword    (confidence: 0.8)   e.g., "ditinggal", "perpisahan"
```

Setelah situasi terdeteksi, sistem melakukan **4-stage filtering**:

1. **Intensity Filter** — hanya ambil lagu dengan `emotional_intensity` dalam rentang yang sesuai
2. **Avoid Mood** — singkirkan lagu dengan mood yang tidak cocok (misal: lagu ceria untuk situasi malam)
3. **Mood Boost** — gandakan skor lagu yang memiliki mood yang cocok dengan situasi
4. **Dataset Boost** — gandakan skor lagu yang memang terdaftar untuk situasi tersebut

Kategori situasi yang didukung:

| Kategori         | Contoh                                                    |
| ---------------- | --------------------------------------------------------- |
| 🚗 Transportasi  | nyetir, macet, road trip                                  |
| 👥 Sosial        | party, nongkrong, pesta atap                              |
| 🏠 Personal      | sendirian, mandi, olahraga                                |
| 🕐 Waktu         | pagi, sore, malam                                         |
| 📚 Produktivitas | belajar, kerja, perpustakaan                              |
| 📍 Lokasi        | pantai, caffe, gunung, kota, hutan, taman                 |
| 🌦️ Cuaca         | hujan, cerah, mendung                                     |
| 💔 Emosional     | patah hati, healing, overthinking, balas dendam, bangkit  |
| 💑 Relasi        | kencan, kangen mantan, long distance, baru putus, balikan |
| 🎉 Event         | ulang tahun, liburan, akhir tahun                         |

### 5. 🗣️ Indonesian Slang Expansion

Query diperluas otomatis sebelum di-encode. Contoh mapping:

| Slang           | Ekspansi                                             |
| --------------- | ---------------------------------------------------- |
| `galau`         | bingung gelisah cemas ragu sedih melankolis          |
| `bucin`         | budak cinta obsesif tergila-gila devoted passionate  |
| `baper`         | bawa perasaan emosional sensitif tersentuh sedih     |
| `PHP`           | pemberi harapan palsu kecewa bohong dikhianati       |
| `CLBK`          | cinta lama bersemi kembali mantan kembali pulang     |
| `ghosting`      | menghilang ditinggal tanpa kabar ignored disappeared |
| `situationship` | hubungan tidak jelas ambiguous confusing uncertain   |
| `healing`       | pemulihan tenang damai rileks recovery peace         |

---

## 🛠️ Proses Membangun Dataset & Embedding

Berikut adalah alur kerja lengkap yang dilakukan di notebook `final.ipynb` untuk membangun sistem ini dari nol:

### Step 1 — Pengumpulan Data Mentah

Data lagu dikumpulkan secara manual per album dari sumber lirik dan metadata. Setiap file CSV berisi kolom: `song`, `album`, `emotional_text`, `descriptive_text`, `mood`, `situasi`, `genre`, `emotion_category`, `relationship_phase`, `emotional_intensity`.

### Step 2 — Annotasi Manual

Setiap lagu dari 8 album Taylor Swift dianotasi secara manual dengan label-label berikut:

```python
{
  "song": "All Too Well (10 Minute Version)",
  "album": "Red",
  "mood": "melankolis, nostalgia, hancur, kecewa",
  "emotional_intensity": 9,
  "emotion_category": "negative_breakup",
  "relationship_phase": "post_breakup",
  "situasi": "kenangan pahit, patah hati yang mendalam, mengingat masa lalu",
  "emotional_text": "lagu tentang kenangan menyakitkan yang menguras emosi...",
  "descriptive_text": "indie-folk melankolis dengan lirik panjang dan detail..."
}
```

### Step 3 — Pembangunan Situation Mapper

Class `EnhancedSituationMapper` dibangun di notebook dengan 50+ pemetaan situasi. Setiap situasi memiliki:

- `variations` — kata-kata alternatif untuk trigger yang sama
- `situasi_keywords` — kata kunci dari kolom dataset
- `mood_preference` — mood yang di-boost
- `avoid_mood` — mood yang disingkirkan
- `intensity_range` — rentang intensitas yang sesuai
- `boost_factor` — faktor pengali skor

### Step 4 — Loading Model SBERT

```python
model = SentenceTransformer('paraphrase-multilingual-mpnet-base-v2')
# Output: 768-dimensional dense vectors
```

### Step 5 — Pembuatan Embedding

Teks dari setiap kolom di-encode secara terpisah:

```python
# Emotional embeddings
emotional_embeddings = model.encode(df['emotional_text'].tolist())

# Descriptive embeddings
descriptive_embeddings = model.encode(df['descriptive_text'].tolist())

# Situasi embeddings
situasi_embeddings = model.encode(df['situasi'].tolist())
```

### Step 6 — Membangun FAISS Index

Setiap embedding disimpan ke dalam indeks FAISS menggunakan L2 distance:

```python
dim = 768
index_emotional = faiss.IndexFlatL2(dim)
index_emotional.add(emotional_embeddings.astype('float32'))
faiss.write_index(index_emotional, 'cache/emotional_index.faiss')

# hal yang sama untuk descriptive_index dan situasi_index
```

### Step 7 — Validasi & Testing

Notebook melakukan pengujian pencarian dengan berbagai query untuk memvalidasi relevansi hasil sebelum API dibangun.

---

## 📌 Metadata Dataset

Dataset `final_enhanced_dataset.csv` berisi **164 lagu** dari 8 album utama Taylor Swift dengan label:

| Kolom                 | Tipe       | Keterangan                              |
| --------------------- | ---------- | --------------------------------------- |
| `song`                | string     | Judul lagu                              |
| `album`               | string     | Nama album                              |
| `mood`                | string     | Daftar mood lagu (koma-separated)       |
| `emotional_intensity` | int (1–10) | Intensitas emosional lagu               |
| `emotion_category`    | string     | Kategori emosi utama                    |
| `relationship_phase`  | string     | Fase hubungan dalam lagu                |
| `situasi`             | string     | Deskripsi konteks situasional           |
| `emotional_text`      | string     | Teks dimensi emosional untuk embedding  |
| `descriptive_text`    | string     | Teks dimensi deskriptif untuk embedding |
| `genre`               | string     | Genre/subgenre musik                    |

---

## ✨ Highlight Utama

- 🌐 **Bilingual** — Mendukung query bahasa Indonesia dan Inggris secara native tanpa translasi
- 🎯 **Context-Aware** — 9-stage pipeline yang mendeteksi situasi, emosi, dan fase hubungan dari teks bebas
- 🗺️ **50+ Situasi** — Dari aktivitas sehari-hari hingga kondisi cuaca dan konteks relasi
- 🔄 **Diversity Injection** — Memastikan hasil bervariasi dari berbagai album dan kategori mood
- ⚙️ **Fallback Strategy** — Jika filter terlalu ketat, sistem otomatis melonggarkan constraint
- 📊 **Rich Metadata** — Setiap lagu punya 10+ label anotasi manual

---

## 🛠️ Tech Stack

| Komponen        | Teknologi                                      |
| --------------- | ---------------------------------------------- |
| Backend         | Python 3.x, Flask 3.0                          |
| ML / NLP        | Sentence Transformers (SBERT), FAISS           |
| Model           | `paraphrase-multilingual-mpnet-base-v2` (768D) |
| Frontend        | React 18, Vite, TailwindCSS                    |
| Data Processing | pandas, numpy                                  |

---

## 🖥️ Tampilan Antarmuka

Antarmuka dibangun dengan konsep **glassmorphism** di atas foto bertekstur maroon gelap, menciptakan nuansa sinematik yang sesuai dengan estetika era-era Taylor Swift.

| Halaman        | Deskripsi                                                                             |
| -------------- | ------------------------------------------------------------------------------------- |
| **Search**     | Search bar dengan album filter chips per era, hasil muncul sebagai card berlapis kaca |
| **Albums**     | Grid deskripsi setiap album dengan tombol filter langsung                             |
| **About**      | Penjelasan proyek dan cara kerja sistem                                               |
| **Taylor**     | Profil Taylor Swift — Grammy Awards, pencapaian, dan dampak budaya                    |
| **Model Card** | Pop-up teknikal: arsitektur SBERT, FAISS, dan preprocessing pipeline                  |

---

## 🚀 Cara Menjalankan

### Cara Cepat — 1 Klik

Double-click file **`start.bat`** di root folder. Script ini akan otomatis membuka dua terminal — satu untuk backend, satu untuk frontend.

> ⚠️ Backend membutuhkan ~30 detik untuk loading model SBERT ke memori.  
> Tunggu muncul `🎉 FIXED Enhanced Search Engine Ready!` di terminal backend, baru buka browser.

### Cara Manual

**Backend (Terminal 1):**

```bash
venv\Scripts\activate
python backend\app.py
# → Running on http://localhost:5000
```

**Frontend (Terminal 2):**

```bash
cd frontend
npm run dev
# → Running on http://localhost:5173
```

Buka browser ke: **[http://localhost:5173](http://localhost:5173)**

---

> _"Not all those who search know exactly what they're looking for — sometimes they just know how they feel."_
