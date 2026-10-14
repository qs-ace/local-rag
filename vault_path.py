from dotenv import load_dotenv
import os

load_dotenv()

def find_md_rel_path(root_path):
    for root, dir, files in os.walk(root_path): # os.walk 遍历目录下的结构
        for file in files:
            if file.endswith('.md'):
                full_path = os.path.join(root, file)
                yield os.path.relpath(full_path, root_path)

def get_root_path():
    return os.getenv("RAG_DATA_DIR") # 使用 os.getenv 获取环境变量（键值对形式）


if __name__ == '__main__':
    vault_path = get_root_path()
    paths = find_md_rel_path(vault_path)
    for path in paths:
        print(path)
