import hashlib
import json
from os import path as osp

import config
from chunker import md_split
from vault_path import find_md_rel_path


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
    n_create = n_update = 0
    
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
            if old_hash is None:
                n_create += 1
            else:
                n_update += 1

    deleted = set(state.keys()) - current_files
    n_delete = len(deleted)

    for key in deleted:
        vd.delete(key)
        del state[key]
    
    n_else = len(current_files) - n_update - n_create
            
    save_state(state_path, state)
    
    return f"新增文件 {n_create} 个，更新 {n_update} 个，跳过 {n_else} 个，删除 {n_delete} 个"


    


