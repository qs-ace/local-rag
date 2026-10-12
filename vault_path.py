from dotenv import load_dotenv
import os

def find_md_path(dir_path):
    for root, dir, files in os.walk(dir_path): # os.walk 遍历目录下的结构
        for file in files:
            if file.endswith('.md'):
                path = os.path.join(root, file) # os.path.join 合并路径
                yield path

def get_dir_path():
    return os.getenv("RAG_DATA_DIR") # 使用 os.getenv 获取环境变量（键值对形式）


if __name__ == '__main__':
    vault_path = get_dir_path()
    paths = find_md_path(vault_path)
    for path in paths:
        print(path)