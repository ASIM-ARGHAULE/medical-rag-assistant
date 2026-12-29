from src.retriever import retrieve_documents

results = retrieve_documents(
    query="What is diabetes?",
    top_k=5,
    min_similarity=0.30
)

for i, result in enumerate(results, 1):
    print(f"\nDocument {i}")
    print("Content:", result["document"][:300])
    print("Similarity:", result["similarity"])
    print("Metadata:", result["metadata"])