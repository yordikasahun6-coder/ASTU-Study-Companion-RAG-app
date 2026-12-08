import os
import time
from pypdf import PdfReader

documents = []

files = os.listdir("data")

for name in files:
    path = os.path.join("data", name)

    if name.lower().endswith(".txt"):
        with open(path, "r", encoding="utf-8") as file:
            content = file.read()

            documents.append({
                "file_name": name,
                "content": content
            })
    elif name.lower().endswith(".pdf"):
        reder = PdfReader(path)

        for i , page in enumerate(reder.pages):
            content = page.extract_text() or ""

            if content.split():

                documents.append(
                    {
                        "file_name": name,
                        "page": 1+ i,
                        "content": content
                    }
                )

print("Total documents/pages loaded:", len(documents))

for document in documents:

    print("\nFile:", document["file_name"])

    if "page" in document:
        print("Page:", document["page"])

    print("Content:", document["content"][:200])