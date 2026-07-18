import os

# ==== Path ====
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_DOC_PATH = os.path.join(BASE_DIR, "docs", "source", "UG_Admin.pdf")
VECTOR_DB_DIR = os.path.join(BASE_DIR, "code", "vectorstore")

# ==== Chunking ====
# chunk_size=800: cukup untuk mencakup satu instruksi/langkah prosedural penuh
# (contoh: satu poin "Langkah-langkah" di Buku Petunjuk SIAKAD) tanpa terpotong
# di tengah kalimat instruksi.
# chunk_overlap=100: menjaga konteks antar-chunk tetap tersambung, penting
# karena banyak langkah saling merujuk (mis. "seperti contoh berikut", "Gambar 5.2").
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

# ==== Embedding ====
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# ==== Retrieval ====
TOP_K = 4
# Skor di bawah ambang ini dianggap "di luar konteks dokumen" -> guardrail
# anti-halusinasi akan menolak menjawab secara halus.
SIMILARITY_THRESHOLD = 0.35

# ==== LLM (Ollama lokal) ====
OLLAMA_MODEL = "llama3"        # alternatif: "mistral", "phi3"
# Default untuk run lokal. Saat dijalankan lewat docker-compose, nilai ini
# di-override otomatis lewat environment variable OLLAMA_HOST -> "http://ollama:11434"
OLLAMA_BASE_URL = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
LLM_TEMPERATURE = 0.1          # rendah -> jawaban faktual, minim kreativitas/halusinasi
LLM_TOP_P = 0.9
LLM_MAX_TOKENS = 512
