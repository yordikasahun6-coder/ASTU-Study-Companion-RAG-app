import os

files = os.listdir("data")
print(files)

for name in files:

    if name.endswith(".txt"):

        path = os.path.join("data", name)
        print(path)

        with open(path, "r", encoding="utf-8") as file:

            content = file.read()

            print("File name:", name)
            print(content)
            print("--------------------")