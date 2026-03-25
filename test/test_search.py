from app.rag.retriever import retrieve_documents

query = "Tinh Thiết Thương"

results = retrieve_documents(query)

print("🔍 Query:", query)
print("=" * 60)
print("Số kết quả:", len(results))

if not results:
    print("Không tìm thấy kết quả nào.")
else:
    for i, hit in enumerate(results, start=1):
        source = hit.get("_source", {})
        print(f"Kết quả {i}:")
        print("Score:", hit.get("_score"))
        print("ID:", source.get("id"))
        print("Title:", source.get("title"))
        print("Content:", source.get("content"))
        print("-" * 60)