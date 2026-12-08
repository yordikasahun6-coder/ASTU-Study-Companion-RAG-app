class Document:
    def __init__(self,file_name, content , page):
        self.file_name = file_name
        self.content = content
        self.page = page


op1 = Document("chapter1.pdf", "Introduction to Artificial Intelligence", 5)

print(op1.file_name)
print(op1.content)
print(op1.page)