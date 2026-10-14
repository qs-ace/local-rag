import chromadb
from chromadb import Collection
from llm import embed
client = chromadb.PersistentClient("./db")

def get_collection(name):
    collection = client.get_or_create_collection(
        name=name,
        embedding_function=None,
        configuration={
            "hnsw":{
                "space": "cosine"
            }
        }
    )
    return collection

def block_store(collection, blocks, source):
    contents   = [b['content'] for b in blocks]
    ids        = [f"{source}#{i}" for i in range(len(blocks))]
    metadatas  = [{"header": b['header'], "source": source} for b in blocks]
    embeddings = embed(contents)              

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=contents,
        metadatas=metadatas,
    )

def md_query(collection: Collection, md_text):
    recall = collection.query(query_embeddings=embed(md_text)) # query 返回的结果和 add 时增加的格式相同
    result = []
    for ids, documents, metadatas, distances in zip(recall["ids"], recall["documents"], recall["metadatas"], recall["distances"]):
        for id, document, metadata,distance in zip(ids, documents, metadatas, distances):
            print(id, document, metadata, distance)
            result.append({
                "content": document,
                "header": metadata['header'],
                "source": metadata['source']
            })
    return result
            
def delete(collection: Collection, rel_path):
    collection.delete(where={"source": rel_path})

if __name__ == "__main__":
    from vault_path import find_md_rel_path
    from chunker import md_split
    from os.path import join

    root_path = join('.', 'data')
    rel_paths = find_md_rel_path(root_path)
    col = get_collection("md_bge_m3_test")

    for rel_path in rel_paths:
        print(rel_path)
        path = join(root_path, rel_path)
        print(path)
        with open(path, 'r', encoding='utf-8') as f:
            md_text = f.read()
            blocks = md_split(md_text)
            block_store(col, blocks, rel_path)

    result = md_query(col, "计算机网络层次结构")
    print(result)




