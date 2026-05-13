# 2. Qdrant setup
from typing import List
from langchain_core.tools import tool
from qdrant_client import QdrantClient, models
from qdrant_client.http.models import VectorParams, Distance
from sentence_transformers import SentenceTransformer
from helpers.config import QdrantConfig

conf = QdrantConfig()

encoder = SentenceTransformer("all-MiniLM-L6-v2")
client = QdrantClient(url=conf.url, api_key=conf.api_key)

# Ensure the collection exists
collection_name = conf.collection_name

def recreate_collections():
    existing_collections = client.get_collections().collections

    if not any(c.name == collection_name for c in existing_collections):
        print(f"🟡 Qdrant collection '{collection_name}' not found. Creating it...")
        client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(
            size=encoder.get_sentence_embedding_dimension(),  # Match OpenAI embedding dimensionality
            distance=Distance.COSINE,
        )
    )
    else:
        print(f"✅ Qdrant collection '{collection_name}' already exists.")

retrieve_fact_description = "Search stored user facts and assistant vector memory by semantic similarity. Input should be a natural language query about something the assistant might know (e.g. user's preferences, constraints, prior facts). Make sure that you always integrate the results of this tool smoothly into your response. Make it feel like you're a human who 'knows' or 'remembers' these retrieved facts"

@tool(description=retrieve_fact_description)
def retrieve_fact(query: str) -> List[models.ScoredPoint]:
    hits = client.query_points(
        collection_name="my_books",
        query=encoder.encode(query).tolist(),
        limit=5,
    ).points
    
    def filter_func(point: models.ScoredPoint):
        return point.score > 0.3
    
    # relevant_hits: List[models.ScoredPoint] = list(filter(filter_func, hits))
    relevant_hits = hits

    for hit in hits:
        print(hit.payload, "score:", hit.score)

    return relevant_hits
