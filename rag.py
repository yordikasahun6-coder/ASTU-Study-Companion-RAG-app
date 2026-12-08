import os
import time
from dotenv import load_dotenv
from pypdf import PdfReader
from llama_index.core import (
    Document, VectorStoreIndex, StorageContext,
    Settings, load_index_from_storage,
)
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.core.node_parser import SentenceSplitter
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

load_dotenv()

Settings.llm = GoogleGenAI(model="gemini-3.5-flash")
Settings.embed_model = GoogleGenAIEmbedding(model_name="gemini-embedding-001")

DATA = "data"
STORAGE = "storage"
SUPPORTED = ["pdf", "txt", "md"]

SYSTEM_PROMPT = (
    "You are ASTU Study Companion, a helpful study assistant. "
    "Answer using ONLY the provided document context. "
    "If the answer is not in the documents, say you could not find it in the uploaded documents. "
    "Keep answers clear and well organized."
)

os.makedirs(DATA, exist_ok=True)


def list_files():
    return sorted(f for f in os.listdir(DATA) if f.lower().split(".")[-1] in SUPPORTED)


def load_file(path):
    name = os.path.basename(path)
    docs = []
    if name.lower().endswith(".pdf"):
        for i, page in enumerate(PdfReader(path).pages):
            text = page.extract_text() or ""
            if text.strip():
                docs.append(Document(text=text, metadata={"file_name": name, "page": i + 1}))
    else:
        with open(path, encoding="utf-8", errors="ignore") as f:
            text = f.read()
        if text.strip():
            docs.append(Document(text=text, metadata={"file_name": name}))
    return docs


def add_file(index, path, progress=None):
    docs = load_file(path)
    if not docs:
        raise ValueError("No readable text found (scanned PDFs are not supported).")
    nodes = SentenceSplitter(chunk_size=512, chunk_overlap=50).get_nodes_from_documents(docs)
    batch_size, i = 10, 0
    while i < len(nodes):
        try:
            index.insert_nodes(nodes[i:i + batch_size])
            i += batch_size
            if progress:
                progress(min(i, len(nodes)), len(nodes))
            time.sleep(3)
        except Exception as e:
            if "429" in str(e):
                time.sleep(60)
            else:
                raise
    index.storage_context.persist(STORAGE)


def save_and_index(index, name, data, progress=None):
    path = os.path.join(DATA, name)
    with open(path, "wb") as f:
        f.write(data)
    try:
        add_file(index, path, progress)
    except Exception:
        os.remove(path)
        raise


def get_index():
    if os.path.exists(STORAGE):
        return load_index_from_storage(StorageContext.from_defaults(persist_dir=STORAGE))
    index = VectorStoreIndex(nodes=[])
    for name in list_files():
        add_file(index, os.path.join(DATA, name))
    return index


def has_documents(index):
    return len(index.docstore.docs) > 0


def new_memory():
    return ChatMemoryBuffer.from_defaults(token_limit=3000)


MODELS = ["gemini-3.5-flash-lite", "gemini-3.5-flash"]


def get_chat_engine(index, memory, model=MODELS[0], temperature=0.2):
    llm = GoogleGenAI(model=model, temperature=temperature)
    return index.as_chat_engine(
        chat_mode="condense_plus_context",
        llm=llm,
        memory=memory,
        similarity_top_k=4,
        system_prompt=SYSTEM_PROMPT,
    )

def delete_file(index, name):
    ref_ids = {
        n.ref_doc_id
        for n in index.docstore.docs.values()
        if n.metadata.get("file_name") == name and n.ref_doc_id
    }
    for rid in ref_ids:
        index.delete_ref_doc(rid, delete_from_docstore=True)
    index.storage_context.persist(STORAGE)
    path = os.path.join(DATA, name)
    if os.path.exists(path):
        os.remove(path)