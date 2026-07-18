"""
app.py
Antarmuka Streamlit untuk sistem RAG Buku Petunjuk SIAKAD Admin Prodi.
Jalankan: streamlit run code/app.py
"""

import streamlit as st
import pandas as pd

import config
from rag_chain import load_vectorstore, get_llm, answer_question, retrieve, is_out_of_context

st.set_page_config(page_title="Asisten SOP Kampus (RAG)", page_icon="🎓", layout="wide")

st.title("🎓 Asisten SOP Kampus — Buku Petunjuk SIAKAD Admin Prodi")
st.caption("Sistem Information Retrieval berbasis RAG (100% lokal, tanpa API berbayar)")


@st.cache_resource
def init():
    vectordb = load_vectorstore()
    llm = get_llm()
    return vectordb, llm


vectordb, llm = init()

tab_chat, tab_retrieval, tab_params = st.tabs(
    ["💬 Tanya Jawab", "🔍 Uji Validitas Retrieval", "⚙️ Parameter LLM"]
)

# ---------------- TAB 1: CHAT ----------------
with tab_chat:
    if "history" not in st.session_state:
        st.session_state.history = []

    question = st.text_input("Ajukan pertanyaan seputar SIAKAD Admin Prodi:")
    if st.button("Kirim") and question:
        with st.spinner("Mencari jawaban di dokumen..."):
            result = answer_question(vectordb, llm, question)
        st.session_state.history.append((question, result))

    for q, r in reversed(st.session_state.history):
        st.markdown(f"**Anda:** {q}")
        st.markdown(f"**Asisten:** {r['answer']}")
        if r["sources"]:
            st.caption(f"Rujukan halaman: {r['sources']}")
        st.divider()

# ---------------- TAB 2: RETRIEVAL VALIDITY ----------------
with tab_retrieval:
    st.subheader("Uji Top-K Retrieval & Similarity Score")
    query = st.text_input("Masukkan query uji:", key="retrieval_query")
    if st.button("Jalankan Retrieval") and query:
        results = retrieve(vectordb, query)
        oos = is_out_of_context(results)
        status = "⚠️ Di luar konteks dokumen" if oos else "✅ Relevan dengan dokumen"
        st.write(f"**Status:** {status}")

        rows = [
            {
                "Halaman": doc.metadata.get("page", "?"),
                "Similarity Score": round(score, 4),
                "Cuplikan": doc.page_content[:150].replace("\n", " ") + "...",
            }
            for doc, score in results
        ]
        st.dataframe(pd.DataFrame(rows), use_container_width=True)

# ---------------- TAB 3: LLM PARAMETERS ----------------
with tab_params:
    st.subheader("Parameter LLM yang Digunakan")
    st.json({
        "model": config.OLLAMA_MODEL,
        "temperature": config.LLM_TEMPERATURE,
        "top_p": config.LLM_TOP_P,
        "max_tokens": config.LLM_MAX_TOKENS,
        "chunk_size": config.CHUNK_SIZE,
        "chunk_overlap": config.CHUNK_OVERLAP,
        "embedding_model": config.EMBEDDING_MODEL_NAME,
        "top_k_retrieval": config.TOP_K,
        "similarity_threshold": config.SIMILARITY_THRESHOLD,
    })
    st.markdown("""
    **Penjelasan Parameter:**
    - `temperature` rendah (0.1) → jawaban lebih deterministik & faktual, mengurangi risiko halusinasi.
    - `top_p` 0.9 → nucleus sampling, membatasi token yang dipertimbangkan pada 90% probabilitas kumulatif teratas.
    - `chunk_size` 800 karakter → cukup untuk mencakup satu instruksi/langkah prosedural penuh tanpa terpotong.
    - `chunk_overlap` 100 karakter → menjaga konteks antar-chunk tetap tersambung.
    - `similarity_threshold` 0.35 → ambang batas deteksi pertanyaan di luar cakupan dokumen (guardrail anti-halusinasi).
    """)
