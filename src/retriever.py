
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_ROOT / "database"

COLLECTION_NAME = "medical_knowledge"

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

DEFAULT_TOP_K = 5
DEFAULT_MIN_SIMILARITY = 0.30


# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

print("Loading embedding model...")

embedding_model = SentenceTransformer(
    EMBEDDING_MODEL_NAME
)


# ==========================================
# CONNECT TO CHROMADB
# ==========================================

client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

collection = client.get_collection(
    name=COLLECTION_NAME
)

print("Connected to ChromaDB.")
print("Total documents:", collection.count())


# ==========================================
# DOCUMENT RETRIEVAL
# ==========================================

def retrieve_documents(
    query: str,
    top_k: int = DEFAULT_TOP_K,
    min_similarity: float = DEFAULT_MIN_SIMILARITY
):

    if not isinstance(query, str) or not query.strip():
        return []

    # Validate top_k
    if isinstance(top_k, bool):
        raise ValueError("top_k must be an integer.")

    try:
        top_k = int(top_k)
    except (TypeError, ValueError):
        raise ValueError("top_k must be an integer.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    # Validate similarity
    min_similarity = float(min_similarity)

    if not 0 <= min_similarity <= 1:
        raise ValueError(
            "min_similarity must be between 0 and 1."
        )

    # Get collection size
    total = collection.count()

    if total == 0:
        print("No documents found in ChromaDB.")
        return []

    n_results = min(top_k, total)

    # Generate embedding
    query_embedding = embedding_model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    retrieved_documents = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        if not document:
            continue

        distance = float(distance)

        # Cosine distance to cosine similarity
        similarity = 1.0 - distance

        if similarity < min_similarity:
            continue

        retrieved_documents.append({
            "document": document,
            "metadata": metadata or {},
            "distance": distance,
            "similarity": similarity
        })

    return retrieved_documents


# ==========================================
# TEST RETRIEVER
# ==========================================

if __name__ == "__main__":

    query = "What are the symptoms of diabetes?"

    results = retrieve_documents(
        query,
        top_k=5,
        min_similarity=0.30
    )

    print("\nRetrieved:", len(results))

    for i, result in enumerate(results, 1):

        print(f"\nDocument {i}")
        print("Similarity:", result["similarity"])
        print("Metadata:", result["metadata"])
        print("Content:", result["document"][:300])
