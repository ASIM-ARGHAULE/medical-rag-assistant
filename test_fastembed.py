
import math
import chromadb

from pathlib import Path
from fastembed import TextEmbedding


PROJECT_ROOT = Path(__file__).resolve().parent

client = chromadb.PersistentClient(
    path=str(PROJECT_ROOT / "database")
)

collection = client.get_collection(
    name="medical_knowledge"
)

print("Existing documents:", collection.count())

# Get five existing documents and their stored vectors
stored = collection.get(
    limit=5,
    include=["documents", "embeddings"]
)

documents = stored["documents"]
old_embeddings = stored["embeddings"]

# Generate embeddings with FastEmbed
model = TextEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

new_embeddings = list(model.embed(documents))


def cosine_similarity(a, b):

    dot = sum(x * y for x, y in zip(a, b))

    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))

    return dot / (norm_a * norm_b)


print("\nEmbedding compatibility results:")

for i, (old, new) in enumerate(
    zip(old_embeddings, new_embeddings)
):

    similarity = cosine_similarity(old, new.tolist())

    print(
        f"Document {i + 1}: "
        f"Cosine similarity = {similarity:.6f}"
    )

print("\nTest completed.")
