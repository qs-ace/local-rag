import chromadb

import config
from llm import embed

client = chromadb.PersistentClient(config.DB_DIR)

class VectorDatabase:
    
    def __init__(self, name):
        self.name = name
        self.collection = client.get_or_create_collection(
            name=name,
            embedding_function=None,
            configuration={
                "hnsw":{
                    "space": "cosine"
                }
            }
        )

    def store(self, blocks, source):
        if not blocks:
            return
        
        contents   = [b['content'] for b in blocks]
        ids        = [f"{source}#{i}" for i in range(len(blocks))]
        metadatas  = [{"header": b['header'], "source": source} for b in blocks]
        embeddings = embed(contents)              

        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=contents,
            metadatas=metadatas,
        )

    def query(self, text, n_results=config.TOP_K):
        recall = self.collection.query(
            query_embeddings=embed(text),
            n_results=n_results
        ) # query 返回的结果和 add 时增加的格式相同
        result = []
        for ids, documents, metadatas, distances in zip(recall["ids"], recall["documents"], recall["metadatas"], recall["distances"]):
            for id, document, metadata,distance in zip(ids, documents, metadatas, distances):
                result.append({
                    "content": document,
                    "header": metadata['header'],
                    "source": metadata['source'],
                    "similarity": 1 - distance,
                })
        return result
                
    def delete(self, rel_path):
        self.collection.delete(where={"source": rel_path})

if __name__ == "__main__":
    from os.path import join

    from chunker import md_split
    from vault_path import find_md_rel_path

    root_path = config.TEST_DATA_ROOT
    rel_paths = find_md_rel_path(root_path)
    vd = VectorDatabase(config.TEST_COLLECTION)

    for rel_path in rel_paths:
        print(rel_path)
        path = join(root_path, rel_path)
        print(path)
        with open(path, 'r', encoding='utf-8') as f:
            md_text = f.read()
            blocks = md_split(md_text)
            vd.store(blocks, rel_path)

    result = vd.query("计算机网络层次结构")
    print(result)




