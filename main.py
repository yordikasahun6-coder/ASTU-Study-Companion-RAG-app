import os
import time
from dotenv import load_dotenv
from llama_index.core import (
    SimpleDirectoryReader, VectorStoreIndex, StorageContext,
    Settings, load_index_from_storage,
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

load_dotenv()

# The "brain" (answers questions) and the "translator" (turns text into numbers for searching)
Settings.llm = GoogleGenAI(model="gemini-3.5-flash-lite")
Settings.embed_model = GoogleGenAIEmbedding(model_name="gemini-embedding-001")

STORAGE = "storage"
from pypdf import PdfReader
from llama_index.core import Document

def load_documents():
    docs = []
    for name in os.listdir("data"):
        path = os.path.join("data", name)
        if name.lower().endswith(".pdf"):
            reader = PdfReader(path)
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if text.strip():
                    docs.append(Document(text=text, metadata={"file_name": name, "page": i + 1}))
        elif name.lower().endswith(".txt"):
            with open(path, encoding="utf-8") as f:
                docs.append(Document(text=f.read(), metadata={"file_name": name}))
    return docs
def build_index():
    print("Loading documents...")
    documents = load_documents()
    print("Pages/files loaded:", len(documents))
    print(documents[-1].text[:300])
    sptiter = SentenceSplitter(
        chunk_size=512,
        chunk_overlap=50
    )
    nodes = sptiter.get_nodes_from_documents(documents)

    print(f"Building index from {len(nodes)} chunks (slowly, to respect free tier)...")
    index = VectorStoreIndex(nodes=[])
    batch_size = 10
    i = 0
    while i < len(nodes):
        try:
            index.insert_nodes(nodes[i:i + batch_size])
            i += batch_size
            print(f"  {min(i, len(nodes))}/{len(nodes)}")
            time.sleep(3)
        except Exception as e:
            if "429" in str(e):
                print("  Rate limit hit, waiting 60s...")
                time.sleep(60)
            else:
                raise
    index.storage_context.persist(STORAGE)
    return index

if os.path.exists(STORAGE):
    print("Loading saved index...")
    index = load_index_from_storage(StorageContext.from_defaults(persist_dir=STORAGE))
else:
    index = build_index()

query_engine = index.as_query_engine()

print("\nReady! Type 'exit' to quit.")
while True:
    q = input("\nYou: ")
    if q.lower() == "exit":
        break
    print("AI:", query_engine.query(q))