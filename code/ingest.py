"""
ingest.py
Tahap Ingestion pipeline RAG:
1. Load dokumen sumber (PDF Buku Petunjuk SIAKAD Admin Prodi)
2. Split menjadi chunk menggunakan RecursiveCharacterTextSplitter
3. Buat embedding vektor dengan model HuggingFace (lokal, gratis)
4. Simpan ke ChromaDB (persist lokal)

Jalankan sekali di awal (atau setiap dokumen sumber berubah):
    python code/ingest.py
"""

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

import config


def load_document(path: str):
    print(f"[1/4] Memuat dokumen: {path}")
    loader = PyPDFLoader(path)
    pages = loader.load()
    print(f"      -> {len(pages)} halaman berhasil dimuat")
    return pages


def split_document(pages):
    print(f"[2/4] Melakukan chunking (chunk_size={config.CHUNK_SIZE}, "
          f"chunk_overlap={config.CHUNK_OVERLAP})")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(pages)
    print(f"      -> {len(chunks)} chunk dihasilkan")
    return chunks


def preview_chunks(chunks, n=3):
    """Untuk BAB III laporan: tunjukkan preview text chunk hasil pemotongan."""
    print(f"\n[Preview] {n} contoh chunk pertama:")
    for i, c in enumerate(chunks[:n]):
        print(f"\n--- Chunk {i + 1} (halaman {c.metadata.get('page', '?')}) ---")
        print(c.page_content[:300].replace("\n", " ") + "...")


def build_vectorstore(chunks):
    print(f"\n[3/4] Membuat embedding dengan model: {config.EMBEDDING_MODEL_NAME}")
    embeddings = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL_NAME)

    print(f"[4/4] Menyimpan ke ChromaDB: {config.VECTOR_DB_DIR}")
    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=config.VECTOR_DB_DIR,
    )
    vectordb.persist()
    print("      -> Vector database berhasil dibuat & disimpan.")
    return vectordb


if __name__ == "__main__":
    pages = load_document(config.SOURCE_DOC_PATH)
    chunks = split_document(pages)
    preview_chunks(chunks)
    build_vectorstore(chunks)
