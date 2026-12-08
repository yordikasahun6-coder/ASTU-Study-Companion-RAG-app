from llama_index.core import SimpleDirectoryReader

docs = SimpleDirectoryReader("data").load_data()
print("Total documents:", len(docs))
for d in docs[:3]:
    print("-----", d.metadata.get("file_name"))
    print(d.text[:500])