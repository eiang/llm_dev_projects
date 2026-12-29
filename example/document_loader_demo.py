from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from fastembed import TextEmbedding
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

print("文本数量:", len(texts))
print("向量数量:", len(vectors))
print("向量维度:", vectors[0].shape)

embedded_chunks = []

for chunk, vector in zip(chunks, vectors, strict=True):
    embedded_chunks.append({
        "text": chunk["text"],
        "metadata": chunk["metadata"].copy(),
        "vector": vector.tolist(),
    })

print("向量化后的 Chunk 数量:", len(embedded_chunks))

for item in embedded_chunks:
    metadata = item["metadata"]

    item["id"] = build_point_id(
        metadata["document_id"],
        metadata["chunk_index"],
    )

    print(
        metadata["document_id"],
        metadata["chunk_index"],
        item["id"],
    )


