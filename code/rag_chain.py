"""
rag_chain.py
Tahap Retrieval + Generation dengan Prompt Guardrail Anti-Halusinasi.
"""

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.chat_models import ChatOllama
from langchain.prompts import ChatPromptTemplate

import config

SYSTEM_PROMPT = """Anda adalah asisten SOP kampus yang HANYA menjawab berdasarkan
potongan dokumen (context) yang diberikan di bawah ini.

ATURAN WAJIB:
1. Jawab HANYA menggunakan informasi yang ada di dalam context.
2. Jika jawaban tidak ditemukan di dalam context, JANGAN mengarang jawaban.
   Katakan dengan sopan bahwa informasi tersebut tidak tersedia dalam dokumen
   yang Anda miliki, dan sarankan pengguna untuk menghubungi bagian terkait
   atau mengecek sumber resmi lain.
3. Jangan menjawab pertanyaan di luar topik dokumen (misalnya pertanyaan
   umum, hiburan, olahraga, berita) walau Anda mengetahui jawabannya.
4. Jawab dengan ringkas, jelas, dan gunakan bahasa Indonesia yang baik.
5. Jika relevan, sebutkan nomor halaman dari dokumen sebagai rujukan.

Context:
{context}

Pertanyaan: {question}

Jawaban:"""


def load_vectorstore():
    embeddings = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL_NAME)
    return Chroma(
        persist_directory=config.VECTOR_DB_DIR,
        embedding_function=embeddings,
    )


def retrieve(vectordb, query: str, k: int = None):
    """Uji Validitas Retrieval: kembalikan top-k dokumen + similarity score."""
    k = k or config.TOP_K
    return vectordb.similarity_search_with_relevance_scores(query, k=k)


def is_out_of_context(results) -> bool:
    if not results:
        return True
    best_score = max(score for _, score in results)
    return best_score < config.SIMILARITY_THRESHOLD


def build_context(results) -> str:
    parts = []
    for doc, score in results:
        page = doc.metadata.get("page", "?")
        parts.append(f"[Halaman {page} | skor={score:.2f}]\n{doc.page_content}")
    return "\n\n---\n\n".join(parts)


def get_llm():
    return ChatOllama(
        model=config.OLLAMA_MODEL,
        base_url=config.OLLAMA_BASE_URL,
        temperature=config.LLM_TEMPERATURE,
        top_p=config.LLM_TOP_P,
        num_predict=config.LLM_MAX_TOKENS,
    )


def answer_question(vectordb, llm, question: str):
    results = retrieve(vectordb, question)

    if is_out_of_context(results):
        return {
            "answer": (
                "Maaf, pertanyaan Anda berada di luar cakupan dokumen "
                "Buku Petunjuk SIAKAD Admin Prodi yang saya miliki. "
                "Silakan ajukan pertanyaan seputar penggunaan sistem SIAKAD, "
                "atau hubungi admin/helpdesk kampus untuk informasi lain."
            ),
            "sources": [],
            "results": results,
        }

    context = build_context(results)
    prompt = ChatPromptTemplate.from_template(SYSTEM_PROMPT)
    chain = prompt | llm

    response = chain.invoke({"context": context, "question": question})
    answer_text = response.content if hasattr(response, "content") else str(response)

    return {
        "answer": answer_text,
        "sources": [doc.metadata.get("page", "?") for doc, _ in results],
        "results": results,
    }


if __name__ == "__main__":
    vectordb = load_vectorstore()
    llm = get_llm()

    # BAB IV laporan: tabel uji coba pertanyaan sah vs pertanyaan jebakan
    test_questions = [
        "Bagaimana cara login ke SIAKAD?",            # relevan
        "Bagaimana cara mengubah password?",           # relevan
        "Siapa pemenang piala dunia 2022?",            # jebakan / luar konteks
    ]

    for q in test_questions:
        print(f"\nQ: {q}")
        result = answer_question(vectordb, llm, q)
        print(f"A: {result['answer']}")
        print(f"Sumber halaman: {result['sources']}")
