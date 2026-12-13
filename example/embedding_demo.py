import numpy as np
from fastembed import TextEmbedding

model = TextEmbedding(
    model_name="BAAI/bge-small-zh-v1.5"
)



def cosine_similarity(a, b):
    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )





long_document = """
公司将生产事故分为P1、P2、P3三个等级。
P1属于最高等级事故，必须在15分钟内响应。
事故发生后值班人员需要立即通知相关负责人。负责人确认事故等级后进入应急处理流程。处理过程中需要记录事故发生时间和影响范围。
生产环境发布必须经过Code Review。
"""
long_line = (
    "事故发生后值班人员需要立即通知相关负责人。"
    "负责人确认事故等级后进入应急处理流程。"
    "处理过程中需要记录事故发生时间和影响范围。"
)

def merge_parts(parts, chunk_size=30):
    chunks = []
    current = ""

    for part in parts:
        if not current:
            current = part
            continue

        candidate = current + "、" + part

        if len(candidate) <= chunk_size:
            current = candidate
        else:
            chunks.append(current)
            current = part

    if current:
        chunks.append(current)

    return chunks

def split_fixed(text, chunk_size=30, chunk_overlap=5):
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    chunks = []
    step = chunk_size - chunk_overlap

    for start in range(0, len(text), step):
        chunk = text[start:start + chunk_size]
        chunks.append(chunk)

        if start + chunk_size >= len(text):
            break

    return chunks
def split_by_sentence(text):
    sentences = []

    for sentence in text.split("。"):
        sentence = sentence.strip()

        if not sentence:
            continue

        sentences.append(sentence+"。")

    return sentences
def split_by_lines(text, chunk_size=30):
    chunks = []

    for line in text.split("\n"):
        line = line.strip()

        if not line:
            continue

        if len(line) <= chunk_size:
            chunks.append(line)
        else:
            sentences = split_by_sentence(line)
            for sentence in sentences:
                if len(sentence) <= chunk_size:
                    chunks.append(sentence)
                else:
                    comma_parts = sentence.split("，")

                    for part in comma_parts:
                        part = part.strip()

                        if not part:
                            continue

                        if len(part) <= chunk_size:
                            chunks.append(part)
                        else:
                            sub_parts = part.split("、")
                            merged_parts = merge_parts(
                                sub_parts,
                                chunk_size=chunk_size,
                                )
                         

                            for merged_part in merged_parts:
                                if len(merged_part) <= chunk_size:
                                    chunks.append(merged_part)
                                else:
                                    fallback_chunks = split_fixed(
                                        merged_part,
                                        chunk_size=chunk_size,
                                        chunk_overlap=5,
                                    )
                                    chunks.extend(fallback_chunks)
                            

    return chunks

very_long_sentence = (
    "当生产事故影响多个核心业务系统并造成大面积用户无法正常使用时，"
    "值班人员需要立即通知相关负责人并同步事故影响范围、发生时间、"
    "当前处理进度以及预计恢复时间，同时持续更新事故状态。"
)



chunks = split_by_lines(very_long_sentence)

for index, chunk in enumerate(chunks):
    print(index, repr(chunk), len(chunk))

documents = []

for index, chunk in enumerate(chunks):
    document = {
        "text": chunk,
        "metadata": {
            "source": "company_policy.txt",
            "chunk_index": index,
        },
    }

    documents.append(document)

for document in documents:
    print(document)

embedding_texts = []

for document in documents:
    if document["metadata"]["chunk_index"] == 2:
        embedding_text = (
            "事故处理中需要同步的信息："
            + document["text"]
        )
    else:
        embedding_text = document["text"]

    embedding_texts.append(embedding_text)
document_vectors = list(
    model.embed(embedding_texts)
)

# print("documents 数量:", len(documents))
# print("vectors 数量:", len(document_vectors))
# print("第一个 vector shape:", document_vectors[0].shape)


def search(query,documents,document_vectors,model,top_k=2):
    query_vector = list(
        model.embed([query])
    )[0]
    results = []
    comparison_count = 0
    
    for index, document in enumerate(documents):
        comparison_count += 1
        score = cosine_similarity(
            query_vector,
            document_vectors[index],
        )
        results.append(
            {
                "text": document["text"],
                "metadata": document["metadata"],
                "score": float(score),
            }
        )
        
    print("本次向量比较次数:", comparison_count)
    
    sorted_results = sorted(
        results,
        key=lambda item: item["score"],
        reverse=True,
    )
    top_results = sorted_results[:top_k]
    return top_results

query = "事故影响多个系统时，需要同步哪些信息？"
results = search(
    query=query,
    documents=documents,
    document_vectors=document_vectors,
    model=model,
    top_k=4,
)

for index, result in enumerate(results):
    print(
        index + 1,
        result["metadata"]["chunk_index"],
        result["score"],
        repr(result["text"]),
    )

context_parts = []

for result in results:
    context_parts.append(result["text"])

context = "\n".join(context_parts)

print("=== Context ===")
print(context)











