import os
import time


files = os.listdir("data")
print(files)
for name in files:
    if name.lower().endswith(".pdf"):
        print("the document is a pdf", name)
    elif name.lower().endswith(".txt"):
        print("the document is txt", name)
    else:
        print("not both pdf or text", name)

def calculate_total(a,b):
    add = a + b
    return add

print(calculate_total(15,25))

filess = ["notes.txt", "solution.pdf", "chapter1.pdf"]
countt = 0
for count in filess:
    countt = countt + 1
    

print("Number of documents: ", countt)

docment = {
    "filename": "notes.txt",
    "type": ".txt",
    "page": 20
    
}

print(docment["filename"])