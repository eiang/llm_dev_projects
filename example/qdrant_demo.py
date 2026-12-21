from fastembed import TextEmbedding
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct

client = QdrantClient(url="http://localhost:6333")



# client.create_collection(
#     collection_name="company_policy",
#     vectors_config=VectorParams(
#         size=512,
#         distance=Distance.COSINE,
#     ),
# )

model = TextEmbedding(
    model_name="BAAI/bge-small-zh-v1.5"
)

document = {
    "text": "P1属于最高等级事故，必须在15分钟内响应。",
    "metadata": {
        "source": "company_policy.txt",
        "chunk_index": 0,
    },
}
document2 = {
    "text": "员工每年有10天带薪年假。",
    "metadata": {
        "source": "company_policy.txt",
        "chunk_index": 1,
    },
}
vector = list(
    model.embed([document["text"]])
)[0]
vector2 = list(
    model.embed([document2["text"]])
)[0]

point = PointStruct(
    id=1,
    vector=vector.tolist(),
    payload={
        "text": document["text"],
        "source": document["metadata"]["source"],
        "chunk_index": document["metadata"]["chunk_index"],
    },
)
point2 = PointStruct(
    id=2,
    vector=vector2.tolist(),
    payload={
        "text": document2["text"],
        "source": document2["metadata"]["source"],
        "chunk_index": document2["metadata"]["chunk_index"],
    },
)



# client.upsert(
#     collection_name="company_policy",
#     points=[point,point2],
#     wait=True,
# )

# print("Point 写入成功")

points = client.retrieve(
    collection_name="company_policy",
    ids=[1, 2],
    with_payload=True,
    with_vectors=False,
)

# for point in points:
#     print("id:", point.id)
#     print("payload:", point.payload)
#     print("---")

query = "员工一年有多少天年假？"

query_vector = list(
    model.embed([query])
)[0]



results = client.query_points(
    collection_name="company_policy",
    query=query_vector.tolist(),
    limit=2,
    with_payload=True,
).points


for result in results:
    print("id:", result.id)
    print("score:", result.score)
    print("payload:", result.payload)
    print("---")

collection_info = client.get_collection(
    collection_name="company_policy"
)

print("points_count:", collection_info.points_count)
print("indexed_vectors_count:", collection_info.indexed_vectors_count)
print("status:", collection_info.status)