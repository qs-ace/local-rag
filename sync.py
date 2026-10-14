from store import block_store, delete, get_collection
import json
from os import path as osp
import  hashlib
from chunker import md_split
from vault_path import find_md_rel_path, get_root_path

STATE_FILE = "./db/index.json"
COLLECTION_NAME = "md_bge_m3"

collection = get_collection(COLLECTION_NAME)

def load_state():
    if osp.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_state(state: dict):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def file_hash(path):
    with open(path, "rb") as f:
        digest = hashlib.file_digest(f, "md5")
    return digest.hexdigest()

def sync_documents(root):
    state = load_state()
    current_files = set()

    for rel_path in find_md_rel_path(root):
        md_path = osp.join(root, rel_path)
        key = rel_path

        old_hash = state.get(key)
        current_files.add(key)
        new_hash = file_hash(md_path)

        if old_hash is None or old_hash != new_hash:
            delete(collection, rel_path)
            with open(md_path, "r", encoding="utf-8") as f:
                blocks = md_split(f.read())
                block_store(collection, blocks, rel_path) 
            state[key] = new_hash

    deleted = set(state.keys()) - current_files

    for file in deleted:
        delete(collection, file)
        
    save_state(state)




if __name__ == "__main__":
    ROOT_PATH = get_root_path()
    COLLECTION_NAME = "md_bge_m3_text"

    collection = get_collection(COLLECTION_NAME)
    


    


