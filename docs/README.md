# Asisten SOP Kampus — RAG Buku Petunjuk SIAKAD Admin Prodi

Sistem *Information Retrieval* pintar berbasis **Retrieval-Augmented Generation (RAG)**
yang menjawab pertanyaan seputar Buku Petunjuk SIAKAD Admin Prodi (UNISSULA),
berjalan 100% lokal tanpa biaya API.

## Struktur Proyek

```
rag-siakad/
├── code/
│   ├── config.py       # semua parameter (chunking, embedding, LLM)
│   ├── ingest.py        # ingestion: load PDF -> chunk -> embed -> simpan ke ChromaDB
│   ├── rag_chain.py      # retrieval + generation + guardrail anti-halusinasi
│   ├── app.py            # antarmuka Streamlit
│   └── vectorstore/     # (dibuat otomatis) database vektor ChromaDB
├── docs/
│   ├── source/
│   │   └── UG_Admin.pdf  # dokumen sumber (Buku Petunjuk SIAKAD Admin Prodi)
│   ├── laporan_template.md
│   └── README.md
└── requirements.txt
```

## Tech Stack

| Komponen         | Pilihan                                          |
|-------------------|--------------------------------------------------|
| Framework RAG     | LangChain                                         |
| Text Splitter     | RecursiveCharacterTextSplitter                    |
| Embedding Model   | sentence-transformers/all-MiniLM-L6-v2 (HuggingFace, lokal) |
| Vector Database   | ChromaDB (persist lokal)                          |
| LLM Engine        | Ollama (llama3 / mistral / phi3, lokal)           |
| UI                | Streamlit                                         |

## Instalasi

1. **Install Ollama** (untuk LLM lokal): https://ollama.com
   ```bash
   ollama pull llama3
   ```

2. **Install dependensi Python:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan ingestion** (sekali di awal, atau setiap dokumen sumber berubah):
   ```bash
   python code/ingest.py
   ```
   Perintah ini akan mencetak preview chunk hasil pemotongan — screenshot output
   ini untuk BAB III laporan.

4. **Uji cepat lewat terminal** (opsional, untuk BAB IV — tabel uji jebakan):
   ```bash
   python code/rag_chain.py
   ```

5. **Jalankan UI Streamlit:**
   ```bash
   streamlit run code/app.py
   ```
   - Tab **Tanya Jawab**: chat dengan sistem.
   - Tab **Uji Validitas Retrieval**: lihat top-k dokumen + similarity score.
   - Tab **Parameter LLM**: lihat & jelaskan parameter yang dipakai.

## Guardrail Anti-Halusinasi

Sistem menolak menjawab secara halus (bukan mengarang jawaban) ketika:
1. Skor kemiripan (*similarity score*) hasil retrieval berada di bawah
   `SIMILARITY_THRESHOLD` (default 0.35) — artinya pertanyaan kemungkinan
   di luar cakupan dokumen.
2. System prompt secara eksplisit melarang LLM menjawab dari pengetahuan
   umum di luar `context` yang diberikan.

Contoh pertanyaan jebakan yang harus ditolak secara halus:
> "Siapa pemenang piala dunia 2022?" (pada sistem SOP SIAKAD)

## Catatan Penyesuaian

- Ganti `OLLAMA_MODEL` di `config.py` ke `mistral` atau `phi3` jika model
  llama3 terlalu berat untuk perangkat Anda.
- Jika ingin memakai *free-tier API* (NVIDIA NIM / DeepSeek) alih-alih Ollama,
  ganti fungsi `get_llm()` di `rag_chain.py` dengan client API yang sesuai —
  jangan lupa sembunyikan API key di file `.env` (jangan di-commit ke GitHub).
