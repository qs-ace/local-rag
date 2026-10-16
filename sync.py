import hashlib
import json
from os import path as osp

import config
from chunker import md_split
from vault_path import find_md_rel_path
from vector_database import VectorDatabase


def load_state(state_path):
    if osp.exists(state_path) and osp.getsize(state_path) != 0:
        with open(state_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_state(state_path, state: dict):
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def file_hash(path):
    with open(path, "rb") as f:
        digest = hashlib.file_digest(f, "md5")
    return digest.hexdigest()

def sync_documents(root_path, vd):
    
    state_path = config.state_path(vd.name)

    state = load_state(state_path)
    current_files = set()

    for rel_path in find_md_rel_path(root_path):
        md_path = osp.join(root_path, rel_path)
        key = rel_path

        old_hash = state.get(key)
        current_files.add(key)
        new_hash = file_hash(md_path)

        if old_hash is None or old_hash != new_hash:
            vd.delete(rel_path)
            with open(md_path, "r", encoding="utf-8") as f:
                blocks = md_split(f.read())
                vd.store(blocks, rel_path) 
            state[key] = new_hash

    deleted = set(state.keys()) - current_files

    for key in deleted:
        vd.delete(key)
        del state[key]
        
    save_state(state_path, state)




if __name__ == "__main__":
    root_path = config.TEST_DATA_ROOT
    vd = VectorDatabase(config.TEST_COLLECTION)
    sync_documents(root_path, vd)



    


