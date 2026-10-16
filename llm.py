import ollama

import config


def embed(texts):

    response = ollama.embed(
        model=config.EMBED_MODEL,  
        input=texts
    )

    return response['embeddings']

def chat_stream(prompt):

    stream = ollama.chat(
        model=config.CHAT_MODEL, 
        messages=[{'role':'user', 'content':prompt}],
        think=False,
        stream=True
    )

    for chunk in stream:
        yield chunk['message']['content'] # 使用 yield 产生生成器，调用端能流式输出

if __name__ == "__main__":

    vec = embed("你好")
    print(len(vec[0]))

    for chunk in chat_stream('讲一个小故事'):
        print(chunk,  end='', flush=True)
    
