import os

import config


def find_md_rel_path(root_path):
    for root, dir, files in os.walk(root_path): # os.walk 遍历目录下的结构
        for file in files:
            if file.endswith('.md'):
                full_path = os.path.join(root, file)
                yield os.path.relpath(full_path, root_path)

if __name__ == '__main__':
    paths = find_md_rel_path(config.TEST_DATA_ROOT)
    for path in paths:
        print(path)
