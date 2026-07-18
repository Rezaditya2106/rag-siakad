#!/bin/bash
set -e

VECTORSTORE_DIR="/app/code/vectorstore"

if [ ! -d "$VECTORSTORE_DIR" ] || [ -z "$(ls -A "$VECTORSTORE_DIR" 2>/dev/null)" ]; then
  echo ">> Vectorstore belum ditemukan, menjalankan ingestion terlebih dahulu..."
  python code/ingest.py
else
  echo ">> Vectorstore sudah ada, melewati proses ingestion."
  echo "   (hapus folder code/vectorstore jika ingin membangun ulang)"
fi

echo ">> Menjalankan Streamlit..."
exec streamlit run code/app.py --server.address=0.0.0.0 --server.port=8501
