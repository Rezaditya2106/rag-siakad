# Cara Menjalankan Sistem RAG SIAKAD

Ada dua cara: **manual** (install Python & Ollama langsung di komputer) atau
**Docker** (semua terisolasi di container, cocok untuk laporan "reproducible").

---

## OPSI A — Cara Manual (tanpa Docker)

### Langkah 1: Install Ollama
Download & install dari https://ollama.com sesuai OS Anda (Windows/Mac/Linux).

Setelah terinstall, pastikan servicenya berjalan (biasanya otomatis), lalu
tarik model LLM yang akan dipakai:
```bash
ollama pull llama3
```
> Model ini berukuran beberapa GB, proses download bisa memakan waktu.
> Kalau perangkat Anda kurang kuat, ganti ke model lebih ringan:
> `ollama pull phi3` — lalu ubah `OLLAMA_MODEL = "phi3"` di `code/config.py`.

### Langkah 2: Install dependensi Python
Disarankan pakai virtual environment:
```bash
cd rag-siakad
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Langkah 3: Jalankan Ingestion (bangun vector database)
```bash
python code/ingest.py
```
Ini akan:
- Membaca `docs/source/UG_Admin.pdf`
- Memecahnya jadi chunk (chunk_size=800, overlap=100)
- Membuat embedding dan menyimpannya ke `code/vectorstore/`
- Mencetak 3 contoh chunk ke terminal (screenshot ini untuk laporan BAB III)

**Jalankan ulang langkah ini** setiap kali dokumen sumber di `docs/source/`
diganti/diperbarui.

### Langkah 4: (Opsional) Uji cepat lewat terminal
```bash
python code/rag_chain.py
```
Akan mencetak hasil 3 pertanyaan uji (2 relevan + 1 jebakan) — cocok
untuk bahan tabel BAB IV.

### Langkah 5: Jalankan UI Streamlit
```bash
streamlit run code/app.py
```
Buka browser ke `http://localhost:8501`. Ada 3 tab:
- **Tanya Jawab** — chat dengan sistem
- **Uji Validitas Retrieval** — cek top-k dokumen & similarity score
- **Parameter LLM** — lihat semua parameter yang dipakai

---

## OPSI B — Menggunakan Docker

Bisa. Ada 2 service yang dijalankan bersama lewat `docker-compose`:
1. **ollama** — container LLM lokal (gantinya install Ollama manual)
2. **app** — container Streamlit + pipeline RAG (otomatis menjalankan
   ingestion saat pertama kali start)

### Prasyarat
- Install Docker Desktop (Windows/Mac) atau Docker Engine + Compose plugin (Linux).

### Langkah 1: Build & jalankan semua service
```bash
cd rag-siakad
docker compose up -d --build
```
Tunggu sampai kedua container `rag-siakad-ollama` dan `rag-siakad-app`
berstatus running (`docker compose ps`).

### Langkah 2: Tarik model LLM di dalam container Ollama
Ini **wajib dilakukan sekali** setelah container Ollama pertama kali jalan
(model tidak ikut ter-build ke image agar image tetap ringan):
```bash
docker exec -it rag-siakad-ollama ollama pull llama3
```

### Langkah 3: Restart container app
Supaya proses ingestion di dalam container `app` berjalan setelah model
Ollama siap:
```bash
docker compose restart app
```
Container `app` otomatis mengecek: kalau `code/vectorstore/` masih kosong,
ia akan menjalankan `ingest.py` dulu sebelum start Streamlit (lihat isi
`entrypoint.sh`).

### Langkah 4: Buka aplikasi
Akses `http://localhost:8501` dari browser — sama seperti mode manual.

### Melihat log / debug
```bash
docker compose logs -f app
docker compose logs -f ollama
```

### Menghentikan / membersihkan
```bash
docker compose down            # stop, data (vectorstore & model) tetap tersimpan di volume
docker compose down -v         # stop + hapus semua volume (ingestion & model harus diulang)
```

### Kenapa strukturnya begini?
- **Ollama dipisah jadi container sendiri** — karena model LLM besar (GB),
  lebih baik pakai image resmi `ollama/ollama` yang sudah dioptimalkan,
  daripada install Ollama di dalam image Python custom.
- **Volume `vectorstore_data` & `ollama_data`** — supaya vector database dan
  model LLM tidak hilang/perlu diunduh ulang tiap kali container di-restart.
- **`entrypoint.sh` mengecek vectorstore dulu** — supaya container `app`
  bisa langsung dipakai ulang tanpa re-ingest kalau datanya sudah ada.

### Untuk laporan (BAB III)
Screenshot `docker compose ps` (kedua service running) dan `docker compose
logs app` (menunjukkan proses ingestion + preview chunk) bisa jadi bukti
sistem berjalan secara containerized — nilai tambah untuk penilaian
"struktur kode bersih & fungsionalitas berjalan lancar".
