import os
from typing import AsyncIterator

from langchain_community.vectorstores import FAISS
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings

embeddings = OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
llm = ChatOpenAI(temperature=0, model="gpt-4o-mini")

VECTOR_ROOT = settings.vector_root


def _org_store_path(organization_id: int) -> str:
    os.makedirs(VECTOR_ROOT, exist_ok=True)
    return os.path.join(VECTOR_ROOT, f"org_{organization_id}")


def build_vector_store(texts: list[str], organization_id: int, sources: list[str] | None = None):
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_text("\n".join(texts))
    if not chunks:
        raise RuntimeError("No extractable text found in document")

    if sources and len(sources) == 1:
        metadatas = [{"source": sources[0]} for _ in chunks]
    elif sources:
        metadatas = [{"source": source_name} for source_name in sources[: len(chunks)]]
    else:
        metadatas = [{"source": f"document-{index + 1}"} for index in range(len(chunks))]

    try:
        vector_store = FAISS.from_texts(chunks, embeddings, metadatas=metadatas)
        vector_store.save_local(_org_store_path(organization_id))
    except Exception as exc:
        raise RuntimeError(f"Failed to build vector store: {exc}") from exc


def ask_question(question: str, organization_id: int):
    store_path = _org_store_path(organization_id)
    if not os.path.isdir(store_path):
        raise ValueError("Vector store not initialized. Upload a document first.")

    try:
        vector_store = FAISS.load_local(store_path, embeddings, allow_dangerous_deserialization=True)
    except Exception as exc:
        raise ValueError(f"Vector store could not be loaded: {exc}") from exc

    docs_with_scores = vector_store.similarity_search_with_score(question, k=4)
    retrieved_documents = [
        {
            "page_content": doc.page_content,
            "metadata": doc.metadata or {},
            "score": score,
        }
        for doc, score in docs_with_scores
    ]

    context = "\n\n".join(doc["page_content"] for doc in retrieved_documents)
    prompt = (
        "You are a helpful assistant. Use the following context to answer the user's question. "
        "If the answer is not contained in the context, say that you don't know.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\n\n"
        "Answer:"
    )

    response = llm.invoke(prompt)
    return {
        "result": getattr(response, "content", str(response)),
        "source_documents": retrieved_documents,
    }


async def ask_question_stream(question: str, organization_id: int) -> AsyncIterator[str]:
    result = ask_question(question, organization_id)
    for chunk in llm.stream(result["result"]):
        content = getattr(chunk, "content", str(chunk))
        if content:
            yield str(content)
