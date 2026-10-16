import argparse

import config
import query
from vector_database import VectorDatabase as VD


def show_hits(hits):
    for i, h in enumerate(hits, start=1):
        print(f"[{i}] 相似度 {h['similarity']:.3f} {h['source']} > {h['header']}")
        print(h["content"])
        print()

def show_sources(hits):
    print("--- 参考来源 ---")
    for i, h in enumerate(hits, start=1):
        print(f"[{i}] {h['source']} > {h['header']}")
        
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question", type=str)
    parser.add_argument("--no-llm", action="store_true")
    parser.add_argument("-t", "--test", action="store_true")
    args = parser.parse_args()

    vd = VD(config.TEST_COLLECTION) if args.test else VD(config.COLLECTION)
    hits = query.search(vd, args.question)

    if not hits:
        print(f"资料中没有找到相关内容（最高相似度 {vd.query(args.question)[0]['similarity']:.3f}")
        return

    if args.no_llm:
        show_hits(hits)
        return

    for piece in query.answer(query.build_prompt(hits, args.question)):
        print(piece, end="", flush=True)
    print()
    show_sources(hits)

if __name__ == "__main__":
    main()