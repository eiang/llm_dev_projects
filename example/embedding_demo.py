import numpy as np
from fastembed import TextEmbedding

model = TextEmbedding(
    model_name="BAAI/bge-small-zh-v1.5"
)



def cosine_similarity(a, b):
    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )




documents = [
    "员工每年有10天带薪年假。",
    "P1级生产事故需要在15分钟内响应。",
    "生产环境发布必须经过Code Review。",
]
query = "线上最高等级事故多久必须响应？"



document_vectors = list(
        model.embed(documents)
    )

def search(query,documents,document_vectors,model,top_k=2):
    query_vector = list(
        model.embed([query])
    )[0]
   
    results = []
    for index, document in enumerate(documents):
        score = cosine_similarity(
            query_vector,
            document_vectors[index],
        )
        results.append(
            {
                "document": document,
                "score": score,
            }
        )
    sorted_results = sorted(
        results,
        key=lambda item: item["score"],
        reverse=True,
    )
    top_results = sorted_results[:top_k]
    return top_results


query1 = "线上最高等级事故多久必须响应？"
query2 = "员工一年有多少天年假？"

results1 = search(
    query=query1,
    documents=documents,
    document_vectors=document_vectors,
    model=model,
    top_k=1,
)

results2 = search(
    query=query2,
    documents=documents,
    document_vectors=document_vectors,
    model=model,
    top_k=1,
)
print("query1:", results1)
print("query2:", results2)


