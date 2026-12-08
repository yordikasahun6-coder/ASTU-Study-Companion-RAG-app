from pypdf import PdfReader

reader = PdfReader("data/solution.pdf")

for page in reader.pages:

    text = page.extract_text()

    print(text)
    print("-------------------")