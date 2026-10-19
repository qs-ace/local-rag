import argparse

import config
import query
from sync import sync_documents
from vector_database import VectorDatabase as VD
from vector_database import reset_collection


def show_hits(hits):
    for i, h in enumerate(hits, start=1):
        print(f"[{i}] 相似度 {h['similarity']:.3f}")
        print(h["source"])
        print(h["content"])
        print()

def show_sources(hits):
    print("--- 参考来源 ---")
    for i, h in enumerate(hits, start=1):
        print(f"[{i}] {h['source']} > {h['header']}")

def cmd_ask(args):
    vd = VD(config.TEST_COLLECTION) if args.test else VD(config.COLLECTION)
    raw = vd.query(args.question)
    hits = [r for r in raw if r["similarity"] > config.MIN_SIMILARITY]

    if not hits:
        top = raw[0]["similarity"] if raw else 0.0
        print(f"资料中没有找到相关内容（最高相似度 {top:.3f}）")
        return

    if args.no_llm:
        show_hits(hits)
        return

    for piece in query.answer(query.build_prompt(hits, args.question)):
        print(piece, end="", flush=True)
    print()
    show_sources(hits)

def cmd_sync(args):
    collection = config.TEST_COLLECTION if args.test else config.COLLECTION
    root = config.TEST_DATA_ROOT if args.test else config.DATA_ROOT

    if args.reset:
        reset_collection(collection)

    vd = VD(collection)
    message = sync_documents(root, vd)
    print(message)

def build_parser():
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    # ask 子命令
    p_ask = subparsers.add_parser(name="ask")
    p_ask.add_argument("question", type=str)
    p_ask.add_argument("--no-llm", action="store_true")
    p_ask.add_argument("-t", "--test", action="store_true")
    p_ask.set_defaults(func=cmd_ask)
    # sync 子命令
    p_sync = subparsers.add_parser(name="sync")
    p_sync.add_argument("-t", "--test", action="store_true")
    p_sync.add_argument("-r", "--reset", action="store_true")
    p_sync.set_defaults(func=cmd_sync)

    return parser

def main():
    parser = build_parser()
    args = parser.parse_args()

    args.func(args)

if __name__ == "__main__":
    main()