import re

import config

image_pattern = re.compile(r'!\[\[[^\]]*\]\]')

def strip_images(text):
    return image_pattern.sub('', text)


def md_split(md_text:str, max_len:int=config.CHUNK_SIZE):
    lines = md_text.splitlines()
    header_pattern = re.compile(r'^(#{1,6})\s+(.*)$') # 第二个捕获组中用 . 一直捕获到结尾，如果用 \w 遇到空格会失败
    current_headers = {}
    current_content = []
    blocks = []
    switch = False

    def flush(): # 合并 current_content 

        if not current_content:
            return
        
        else:
            content = "\n".join(current_content).strip()
            if content: # 排除只有标题没有内容的情况
                blocks.append({
                    "content": content,
                    "header": " > ".join(current_headers.values()),
                })
            current_content.clear()

    for line in lines:
        
        if line.strip().startswith('```'): # strip() 是创建一个新的字符串，而不是修改原本的
            switch = not switch

        if not switch:
            m = header_pattern.match(line) # 匹配到返回捕获的结果，未匹配到返回 None
            
            if m:
                flush() # 遇到标题就合并之前的内容
                header_level = len(m.group(1))
                title = m.group(2).strip()
                for k in list(current_headers.keys()): # 对字典操作的方法（注意字典不能边遍历边修改）
                    if k >= header_level:
                        del current_headers[k]
                current_headers[header_level] = title
            else:
                current_content.append(strip_images(line))

        else:
            current_content.append(line)

    flush() # 最后一段内容

    final_blocks = []

    for block in blocks:
        header = block['header']
        content:str = block['content']
        final_content = ''
        if len(content) <= max_len:
            final_blocks.append(block)
        else:
            block_lines = content.splitlines()
            for block_line in block_lines:
                if len(final_content) + len(block_line) <= max_len:
                    final_content += block_line + '\n'
                else:
                    if final_content:
                        final_blocks.append({
                            'content': final_content,
                            'header': header,
                        })
                    final_content = block_line
            
            if final_content:
                final_blocks.append({
                    'content': final_content,
                    'header': header,
                })

    for b in final_blocks:
        if b["header"]:
            b["content"] = b["header"] + "\n" + b["content"]

    return final_blocks


if __name__ == '__main__': 
    from os import path as osp

    from vault_path import find_md_rel_path

    root_path = config.TEST_DATA_ROOT
    rel_paths = find_md_rel_path(root_path)

    for rel_path in rel_paths:
        print(rel_path)
        path = osp.join(root_path, rel_path)
        print(path)
        with open(path, 'r', encoding='utf-8') as f:
            md_text = f.read()
            blocks = md_split(md_text)
            print(blocks[:10])
