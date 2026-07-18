# Laporan Tugas Kelompok: Sistem Informasi Pintar Berbasis RAG

**Studi Kasus:** Buku Petunjuk SIAKAD Admin Prodi — Universitas Islam Sultan Agung Semarang

**Anggota Kelompok:**
1. Nama / NIM
2. Nama / NIM
3. Nama / NIM

---

## BAB I — PENDAHULUAN

- Latar belakang pemilihan dokumen (mengapa Buku Petunjuk SIAKAD Admin Prodi?)
  - Contoh argumen: dokumen berisi >50 halaman prosedur teknis (login, KRS,
    cekal, nilai, yudisium, laporan) yang sering ditanyakan berulang oleh
    admin prodi baru — kandidat kuat untuk sistem tanya-jawab otomatis.
- Urgensi: mengurangi beban helpdesk, mempercepat onboarding admin baru,
  menyediakan akses informasi 24/7.
- Rumusan masalah & tujuan sistem.

## BAB II — ARSITEKTUR PIPELINE

Sertakan diagram alur (boleh dibuat dengan draw.io / diagrams.net / hand-drawn):

```
[PDF Buku Petunjuk] --> [Loader: PyPDFLoader]
        --> [Text Splitter: RecursiveCharacterTextSplitter
             (chunk_size=800, overlap=100)]
        --> [Embedding: sentence-transformers/all-MiniLM-L6-v2]
        --> [Vector DB: ChromaDB (persist lokal)]

[Pertanyaan User] --> [Embedding Query]
        --> [Retrieval Top-K + Similarity Score]
        --> [Cek Threshold: dalam konteks? / di luar konteks?]
             --(luar konteks)--> [Tolak halus, tanpa LLM]
             --(dalam konteks)--> [Prompt + Context --> LLM (Ollama)]
        --> [Jawaban ke User]
```

Jelaskan tiap tahap (Ingestion → Retrieval → Generation) 1–2 paragraf.

## BAB III — IMPLEMENTASI & PREVIEW DATA

- Screenshot potongan kode krusial: `ingest.py` (splitter), `rag_chain.py`
  (guardrail), `app.py` (UI).
- **Analisis Chunking:** tempel output `preview_chunks()` dari `ingest.py`
  (3 contoh chunk + halaman asalnya). Jelaskan alasan `chunk_size=800`,
  `chunk_overlap=100` (lihat komentar di `code/config.py`).
- **Uji Validitas Retrieval:** screenshot tab "Uji Validitas Retrieval" di
  Streamlit — tunjukkan top-k dokumen + similarity score untuk 2–3 query.

## BAB IV — EVALUASI & UJI COBA JEBAKAN

Tabel wajib (isi dengan hasil uji nyata dari `code/rag_chain.py` / Streamlit):

| No | Pertanyaan | Jenis | Jawaban Sistem | Similarity Score | Status |
|----|------------|-------|----------------|-------------------|--------|
| 1  | Bagaimana cara login ke SIAKAD? | Sah | ... | ... | ✅ Benar |
| 2  | Bagaimana cara mengubah password? | Sah | ... | ... | ✅ Benar |
| 3  | Bagaimana cara mengelola cekal keuangan? | Sah | ... | ... | ✅ Benar |
| 4  | Siapa pemenang piala dunia 2022? | Jebakan | ... | ... | ✅ Ditolak halus |
| 5  | Bagaimana cara membuat kopi? | Jebakan | ... | ... | ✅ Ditolak halus |

Analisis singkat: apakah guardrail berhasil 100%? Kasus mana yang meleset?

## BAB V — KESIMPULAN & TANTANGAN

- Kesimpulan capaian sistem terhadap tujuan di BAB I.
- Bottleneck yang ditemui, misalnya:
  - Latensi Ollama pada perangkat dengan RAM terbatas.
  - Retrieval kadang mengambil chunk yang benar tapi similarity score
    marginal (dekat threshold) — perlu tuning `SIMILARITY_THRESHOLD`.
  - Chunk yang memotong tabel/gambar sehingga konteks kurang lengkap.
- Saran pengembangan lanjutan (reranking, hybrid search, dsb).

---

*Format pengumpulan: PDF maksimal 15 halaman. Sertakan identitas anggota
kelompok. Link GitHub (struktur `docs/` + `code/`) diunggah sesuai instruksi.*
