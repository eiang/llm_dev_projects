from pathlib import Path
from text_splitter import split_by_lines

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


    
documents = load_documents(data_dir)

chunks = chunk_documents(documents)

print("文档数量:", len(documents))
print("Chunk 数量:", len(chunks))

for chunk in chunks:
    print(chunk)




