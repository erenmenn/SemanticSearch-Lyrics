# 🎵 TayloR — Semantic Search Engine for Taylor Swift's Music

> Discover the Taylor Swift song that best matches your **feeling, mood, or current situation** — not through keywords, but through meaning.

---

## 🌟 About This Project

**TayloR** is a semantic search engine built specifically to explore Taylor Swift's music catalog. It was born from a simple question: _what if you could search for a song not by its title or lyrics, but by how you actually feel?_

The system understands natural, everyday language — including **Indonesian slang** like "galau" (confused/melancholic), "baper" (overly emotional), "bucin" (lovesick), "PHP" (false hope giver), or "situationship" — and maps it to the most emotionally and contextually fitting song. Just type what you're feeling or what you're doing, and let the system find the song.

---

## 🧠 How Does It Work?

The system employs a **Dual-Field Adaptive Hybrid Search** — an NLP pipeline that goes through 9 processing stages before returning a recommendation:

```
Query Input
    ↓
[Stage 1] Situation Detection        ← Detect situational context
    ↓
[Stage 2] Query Expansion            ← Expand query with situation context
    ↓
[Stage 3] Slang Preprocessing        ← Expand Indonesian slang terms
    ↓
[Stage 4] Adaptive Weight Calc       ← Determine emotional vs descriptive weight
    ↓
[Stage 5] SBERT Encoding             ← Encode query → 768D vector
    ↓
[Stage 6] FAISS Dual-Index Search    ← Search across 2 indexes simultaneously
    ↓
[Stage 7] Situation Filtering        ← Filter & boost based on detected situation
    ↓
[Stage 8] Additional Filters         ← Optional filters (album, emotion, phase)
    ↓
[Stage 9] Diversity Injection        ← Ensure variety in results
    ↓
Final Results
```

---

## 📐 System Architecture

### 1. 🔍 Semantic Embedding — SBERT

Every song is represented as a **768-dimensional vector** using:

```
sentence-transformers/paraphrase-multilingual-mpnet-base-v2
```

This is a Sentence-BERT model based on a multilingual transformer architecture trained to understand and match meaning across languages. This means a query like "lagi sedih" and "feeling heartbroken" produce vectors that are geometrically close in embedding space.

Each song is encoded twice into two distinct representations:

- `emotional_text` → text describing the emotional dimension of the song
- `descriptive_text` → text describing the genre, vibe, and situational nuance

### 2. ⚡ FAISS — Three-Index Vector Search

Search is performed using **Facebook AI Similarity Search (FAISS)** across three separate indexes built from the dataset:

| Index               | Source Text        | Dimension | Function                                    |
| ------------------- | ------------------ | --------- | ------------------------------------------- |
| `emotional_index`   | `emotional_text`   | 768D      | Captures emotions, feelings, mood intensity |
| `descriptive_index` | `descriptive_text` | 768D      | Captures genre, vibe, situation, atmosphere |
| `situasi_index`     | `situasi` column   | 768D      | Captures specific situational context       |

Search runs on `emotional_index` and `descriptive_index` simultaneously, then scores are combined:

```python
combined_score = (emotional_weight × score_emo) + (descriptive_weight × score_desc)
```

### 3. ⚖️ Adaptive Weighting

The weight balance between the two dimensions is **automatically adjusted** based on query type:

| Query Type                                   | Emotional Weight | Descriptive Weight |
| -------------------------------------------- | ---------------- | ------------------ |
| Emotional ("heartbroken", "missing someone") | **0.80**         | 0.20               |
| Situational ("driving", "studying")          | **0.50**         | 0.50               |
| Time-based ("late night", "morning")         | **0.65**         | 0.35               |
| General query                                | **0.60**         | 0.40               |

### 4. 🗺️ Situation Mapping — 50+ Contexts

This is one of the most unique components of the system. Before search runs, the system detects a **situation** from the query through three detection levels:

```
Level 1 → Exact Trigger      (confidence: 1.0)   e.g., "patah hati"
Level 2 → Variation Match    (confidence: 0.9)   e.g., "broken heart", "heartbreak"
Level 3 → Dataset Keyword    (confidence: 0.8)   e.g., "ditinggal", "perpisahan"
```

Once a situation is detected, the system applies **4-stage filtering**:

1. **Intensity Filter** — only keep songs with `emotional_intensity` in the appropriate range
2. **Avoid Mood** — remove songs with incompatible moods (e.g., upbeat songs for late-night situations)
3. **Mood Boost** — multiply scores of songs with moods that fit the situation
4. **Dataset Boost** — multiply scores of songs explicitly tagged for that situation

Supported situation categories:

| Category          | Examples                                                             |
| ----------------- | -------------------------------------------------------------------- |
| 🚗 Transportation | driving, traffic jam, road trip                                      |
| 👥 Social         | party, hangout, rooftop gathering                                    |
| 🏠 Personal       | alone, shower songs, workout                                         |
| 🕐 Time-based     | morning, afternoon, late night                                       |
| 📚 Productivity   | studying, working, library                                           |
| 📍 Location       | beach, café, mountain, city, forest, park                            |
| 🌦️ Weather        | rainy day, sunny, cloudy                                             |
| 💔 Emotional      | heartbreak, healing, overthinking, revenge mode, rising up           |
| 💑 Relationship   | date night, missing ex, long distance, fresh breakup, reconciliation |
| 🎉 Events         | birthday, vacation, new year                                         |

### 5. 🗣️ Indonesian Slang Expansion

Queries are automatically expanded before encoding. Example mappings:

| Slang           | Expansion                                            |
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

## 🛠️ How the Dataset & Embeddings Were Built

The following is the complete pipeline executed in `final.ipynb` to build this system from scratch:

### Step 1 — Raw Data Collection

Song data was manually gathered per album from lyric and metadata sources. Each CSV file contains: `song`, `album`, `emotional_text`, `descriptive_text`, `mood`, `situasi`, `genre`, `emotion_category`, `relationship_phase`, `emotional_intensity`.

### Step 2 — Manual Annotation

Every song across 8 Taylor Swift albums was manually annotated with the following labels:

```python
{
  "song": "All Too Well (10 Minute Version)",
  "album": "Red",
  "mood": "melancholic, nostalgic, devastated, disappointed",
  "emotional_intensity": 9,
  "emotion_category": "negative_breakup",
  "relationship_phase": "post_breakup",
  "situasi": "painful memories, deep heartbreak, reminiscing the past",
  "emotional_text": "a song about haunting memories that drain the emotions...",
  "descriptive_text": "melancholic indie-folk with long, detailed lyrics..."
}
```

### Step 3 — Building the Situation Mapper

The `EnhancedSituationMapper` class was built in the notebook with 50+ situation mappings. Each situation has:

- `variations` — alternative words for the same trigger
- `situasi_keywords` — keywords linked to dataset column values
- `mood_preference` — moods to boost
- `avoid_mood` — moods to filter out
- `intensity_range` — appropriate intensity range
- `boost_factor` — score multiplier

### Step 4 — Loading the SBERT Model

```python
model = SentenceTransformer('paraphrase-multilingual-mpnet-base-v2')
# Output: 768-dimensional dense vectors
```

### Step 5 — Generating Embeddings

Text from each column is encoded separately:

```python
# Emotional embeddings
emotional_embeddings = model.encode(df['emotional_text'].tolist())

# Descriptive embeddings
descriptive_embeddings = model.encode(df['descriptive_text'].tolist())

# Situasi embeddings
situasi_embeddings = model.encode(df['situasi'].tolist())
```

### Step 6 — Building FAISS Indexes

Each embedding set is stored in a FAISS index using L2 distance:

```python
dim = 768
index_emotional = faiss.IndexFlatL2(dim)
index_emotional.add(emotional_embeddings.astype('float32'))
faiss.write_index(index_emotional, 'cache/emotional_index.faiss')

# same for descriptive_index and situasi_index
```

### Step 7 — Validation & Testing

The notebook runs test queries to validate result relevance before the API is built.

---

## 📌 Dataset Metadata

`final_enhanced_dataset.csv` contains **164 songs** from 8 major Taylor Swift albums with these labels:

| Column                | Type       | Description                              |
| --------------------- | ---------- | ---------------------------------------- |
| `song`                | string     | Song title                               |
| `album`               | string     | Album name                               |
| `mood`                | string     | Song mood tags (comma-separated)         |
| `emotional_intensity` | int (1–10) | Emotional intensity score                |
| `emotion_category`    | string     | Primary emotion category                 |
| `relationship_phase`  | string     | Relationship phase in the song           |
| `situasi`             | string     | Situational context description          |
| `emotional_text`      | string     | Emotional dimension text for embedding   |
| `descriptive_text`    | string     | Descriptive dimension text for embedding |
| `genre`               | string     | Music genre/subgenre                     |

---

## ✨ Key Highlights

- 🌐 **Truly Bilingual** — Native support for Indonesian and English queries without separate translation
- 🎯 **Context-Aware** — 9-stage pipeline detecting situation, emotion, and relationship phase from free text
- 🗺️ **50+ Situations** — From daily activities to weather conditions and relationship contexts
- 🔄 **Diversity Injection** — Ensures varied results across albums and mood categories
- ⚙️ **Fallback Strategy** — Automatically relaxes constraints when filters are too strict
- 📊 **Rich Metadata** — Each song carries 10+ manually annotated labels

---

## 🛠️ Tech Stack

| Layer           | Technology                                     |
| --------------- | ---------------------------------------------- |
| Backend         | Python 3.x, Flask 3.0                          |
| ML / NLP        | Sentence Transformers (SBERT), FAISS           |
| Model           | `paraphrase-multilingual-mpnet-base-v2` (768D) |
| Frontend        | React 18, Vite, TailwindCSS                    |
| Data Processing | pandas, numpy                                  |

---

## 🖥️ Interface

The UI is built around a **glassmorphism** aesthetic over a dark maroon textured background, creating a cinematic feel that matches the visual identity of Taylor Swift's eras.

| Page           | Description                                                                       |
| -------------- | --------------------------------------------------------------------------------- |
| **Search**     | Search bar with per-era album filter chips; results appear as layered glass cards |
| **Albums**     | Grid view of all albums with descriptions and instant filter buttons              |
| **About**      | Project overview and system explanation                                           |
| **Taylor**     | Taylor Swift profile — Grammy Awards, achievements, and cultural impact           |
| **Model Card** | Technical popup: SBERT architecture, FAISS, and preprocessing pipeline            |

---

## 🔌 API Endpoints

### `POST /search` — Main Search

```json
{
  "query": "feeling lost and missing someone late at night",
  "top_k": 10,
  "use_preprocessing": true,
  "use_adaptive_weight": true,
  "use_diversity": false,
  "diversity_factor": 0.3,
  "albums": ["Folklore", "Evermore"],
  "verbose": false
}
```

Response includes: song title, album, mood, emotional_text, match score, detected_situation, emotional_weight used, and preprocessing metadata.

### `GET /health` — Server Status

Returns server status, FAISS index sizes, and embedding dimensions.

### `GET /albums` — Album List

Returns all available album names from the dataset.

### `GET /stats` — Dataset Statistics

Distribution of songs by album, emotion category, relationship phase, and emotional intensity stats.

---

## 💡 Example Queries

| Query                                 | Detected Situation          | Emotional Weight |
| ------------------------------------- | --------------------------- | ---------------- |
| `"heartbroken and can't move on"`     | heartbreak                  | 0.80             |
| `"music for a late night drive"`      | driving + night             | 0.50             |
| `"galau gabisa move on"`              | missing ex                  | 0.80             |
| `"studying focus playlist"`           | studying                    | 0.50             |
| `"songs for a rainy afternoon"`       | rainy weather               | 0.65             |
| `"totally lovesick (bucin)"`          | falling in love (via slang) | 0.80             |
| `"healing from a toxic relationship"` | healing                     | 0.65             |
| `"hype party weekend vibes"`          | party                       | 0.50             |
| `"crying alone in my room"`           | alone                       | 0.80             |
| `"morning run motivation"`            | workout + morning           | 0.65             |

---

## 🔬 Technical Notes

### Why Dual-Field Instead of a Single Index?

Songs have two dimensions that can contradict each other: the **emotional** dimension (how it feels) and the **descriptive** dimension (how it sounds). A song can have a cheerful melody but melancholic lyrics. By separating the two indexes, the system matches both independently and combines scores with adaptive weights — capturing nuance that a single index cannot.

### Why FAISS Over Other Vector Databases?

FAISS was chosen for its blazing-fast L2 similarity search without GPU requirements, small memory footprint for medium-sized datasets (164 songs), and seamless integration with NumPy arrays from SBERT output.

### Why `paraphrase-multilingual-mpnet-base-v2`?

This model is specifically trained for **paraphrase detection across languages** — meaning two sentences with the same meaning in different languages will produce geometrically close vectors. This is ideal for supporting Indonesian and English queries without a separate translation layer. The model is also relatively lightweight (~420MB) yet produces rich 768D representations.

### Fallback Mechanism

If situation filtering leaves zero songs (filters too strict), the system automatically widens `intensity_range` by ±2 points and retries — ensuring users always get results, even if imperfect.

### Diversity Injection

When enabled (`use_diversity: true`), the system uses greedy re-ranking considering three diversity dimensions:

- **Album diversity** (+0.3 bonus) — avoids songs from the same album
- **Emotion category diversity** (+0.4 bonus) — varies emotion categories
- **Relationship phase diversity** (+0.3 bonus) — varies relationship phases

---

## 🚀 Running the Project

### Quick Start — 1 Click

Double-click **`start.bat`** in the root folder. It will automatically open two terminals — one for the backend, one for the frontend.

> ⚠️ The backend needs ~30 seconds to load the SBERT model into memory.  
> Wait until `🎉 FIXED Enhanced Search Engine Ready!` appears in the backend terminal, then open the browser.

### Manual Start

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

Open browser at: **[http://localhost:5173](http://localhost:5173)**

---

> _"Not all those who search know exactly what they're looking for — sometimes they just know how they feel."_
