import config
from llm import chat_stream
from vector_database import VectorDatabase as VD


def search(vd:VD, text:str):
    return [r for r in vd.query(text) if r["similarity"] > config.MIN_SIMILARITY]
    
def build_prompt(hits, question):
    information = ""
    
    for i, hit in enumerate(hits):
        information += f'[{i+1}] 来源：{hit["source"]} > {hit["header"]}\n{hit["content"]}\n'
    
    return f"""
仅依据以下提供的资料回答问题。
如果资料中没有相关信息，直接回答 “资料中没有找到相关内容”，
不要使用你的知识补充。
回答中如果引用了某段资料，在相应的内容后标注序号，如 [1]。
    
【资料】
{information}
    
【问题】
{question}
"""

def answer(prompt:str):
    return chat_stream(prompt)

if __name__ == "__main__":
    vd = VD(config.TEST_COLLECTION)
    text = "TCP 协议的要点"
    hits = search(vd, text)

    if not hits:
        print("资料中没有找到相关内容")
    else:
        prompt = build_prompt(hits, text) 
        
        for chunk in answer(prompt):
            print(chunk, end="", flush=True)