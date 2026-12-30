from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from fastembed import TextEmbedding
from qdrant_client import QdrantClient, models
from text_splitter import split_by_lines

# 加载embedding模型
model = TextEmbedding(
    model_name="BAAI/bge-small-zh-v1.5"
)

BASE_DIR = Path(__file__).resolve().parent.parent
data_dir = BASE_DIR / "data"




def load_documents(data_dir: Path) -> list[dict]:
    documents = []

    for path in sorted(data_dir.glob("*.txt")):
        if not path.is_file():
            continue

        text = path.read_text(encoding="utf-8").strip()

        if not text:
            continue

        document = {
            "text": text,
            "metadata": {
                "source": path.name,
                "document_id": path.relative_to(data_dir).as_posix(),
            },
        }

        documents.append(document)

    return documents





def chunk_documents(
    documents: list[dict],
    chunk_size: int = 30,
) -> list[dict]:

    chunks = []

    for document in documents:

        texts = split_by_lines(
            document["text"],
            chunk_size=chunk_size,
        )

        for index, text in enumerate(texts):
            metadata = document["metadata"].copy()
            metadata["chunk_index"] = index

            chunks.append({
                "text": text,
                "metadata": metadata,
            })

    return chunks

# 构建point id
def build_point_id(
    document_id: str,
    chunk_index: int,
) -> str:
    key = f"{document_id}:{chunk_index}"

    return str(uuid5(NAMESPACE_URL, key))
    
documents = load_documents(data_dir)

chunks = chunk_documents(documents)

texts = [chunk["text"] for chunk in chunks]

vectors = list(model.embed(texts))

# print("文本数量:", len(texts))
# print("向量数量:", len(vectors))
# print("向量维度:", vectors[0].shape)

embedded_chunks = []

for chunk, vector in zip(chunks, vectors, strict=True):
    embedded_chunks.append({
        "text": chunk["text"],
        "metadata": chunk["metadata"].copy(),
        "vector": vector.tolist(),
    })

# print("向量化后的 Chunk 数量:", len(embedded_chunks))

# 构建point id
for item in embedded_chunks:
    metadata = item["metadata"]

    item["id"] = build_point_id(
        metadata["document_id"],
        metadata["chunk_index"],
    )

    # print(
    #     metadata["document_id"],
    #     metadata["chunk_index"],
    #     item["id"],
    # )
client = QdrantClient(url="http://localhost:6333")

COLLECTION_NAME = "company_policy_v2"

if not client.collection_exists(COLLECTION_NAME):
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=512,
            distance=models.Distance.COSINE,
        ),
    )

points = []
for item in embedded_chunks:
    point = models.PointStruct(
        id=item["id"],
        vector=item["vector"],
        payload={
            "text": item["text"],
            **item["metadata"],
        },
    )

    points.append(point)

client.upsert(
    collection_name=COLLECTION_NAME,
    points=points,
    wait=True,
)

count = client.count(
    collection_name=COLLECTION_NAME,
    exact=True,
).count

print("本次写入 Point 数量:", len(points))  
print("数据库实际 Point 数量:", count)  

records = client.retrieve(
    collection_name=COLLECTION_NAME,
    ids=[build_point_id("hr_policy.txt", 0)],
    with_payload=True,
    with_vectors=False,
)

for record in records:
    print("Point ID:", record.id)
    print("Payload:", record.payload)