# 合并文本片段，直到每个chunk的长度不超过指定值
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

# 按固定长度分割文本，且允许重叠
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

# 按句子分割文本
def split_by_sentence(text):
    sentences = []

    for sentence in text.split("。"):
        sentence = sentence.strip()

        if not sentence:
            continue

        sentences.append(sentence + "。")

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
