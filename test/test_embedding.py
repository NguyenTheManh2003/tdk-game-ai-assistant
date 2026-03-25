from app.ingest.embedder import embed_text
text = "Linh Thạch kiếm ở đâu?"
vector = embed_text(text)

print("Số chiều vector:", len(vector))
print("5 giá trị đầu:", vector[:5])