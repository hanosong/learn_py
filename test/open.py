# reader = open("test.txt", "r", encoding="utf-8")
# print(reader.read())


writer = open("test.txt", "w", encoding="utf-8")
writer.write("niubi")
writer.flush()
writer.close()


