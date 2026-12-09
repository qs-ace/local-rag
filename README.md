# local-rag

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)

一个**完全离线**运行的本地 Markdown 知识库问答工具。

它把你的 Markdown 笔记切块、向量化，存进 Chroma，然后通过命令行提问：先用 bge-m3 把问题向量化并检索最相关的片段，再把片段和问题拼成 prompt 交给本地大模型，流式输出答案并标注引用来源。全程不联网、数据不出本机。

## 特性

- **完全离线**：Ollama 本地推理，没有云端 API 依赖
- **标题感知切块**：把 Markdown 的层级路径（`计算机网络 > 传输层 > TCP 三次握手`）同时写进块内容和元数据，检索结果可溯源
- **增量同步**：用 md5 状态文件记录每个文件，只处理新增/修改的文件，并自动清理已从磁盘删除的文件
- **细节处理**：代码块内的 `#` 不会被误判为标题；Obsidian 的 `![[图片]]` 语法在入库前剔除
- **阈值过滤**：最相关片段相似度低于 `MIN_SIMILARITY` 时直接回答"资料中没有找到相关内容"，不强行编造
- **双 collection**：`-t` 用仓库自带的 `samples/` 调试，正式索引走你自己的笔记目录，互不污染
- **流式输出**：答案逐字返回，长回答不用干等

## 工作流程

```
                  ┌──────────────┐
  notes/*.md ───▶ │ vault_path   │ 递归找出所有 .md
                  └──────┬───────┘
                         ▼
                  ┌──────────────┐
   Markdown ─────▶│ chunker      │ 按标题切块、剥离图片、保护代码块
                  └──────┬───────┘
                         ▼
                  ┌──────────────┐
   文本块 ───────▶│ llm.embed    │ bge-m3 → 1024 维向量
                  └──────┬───────┘
                         ▼
                  ┌──────────────┐
                  │ vector_db    │ Chroma（cosine）
                  └──────┬───────┘
                         ▼
  提问 ─▶ embed ─▶ top-k 检索 ─▶ query.build_prompt ─▶ qwen3.5 流式回答 + 来源
```

| 模块 | 职责 |
|---|---|
| `vault_path.py` | 递归扫描目录，产出相对路径 |
| `chunker.py` | Markdown 切块：标题层级、超长段落二次切分、代码块保护 |
| `llm.py` | 封装 Ollama：`embed()` 与 `chat_stream()` |
| `vector_database.py` | Chroma 集合的增删查，相似度 = `1 - cosine_distance` |
| `sync.py` | 增量同步：比对 md5、更新/删除、维护状态文件 |
| `query.py` | 拼装 prompt，约束模型"只依据资料回答" |
| `cli.py` | 子命令入口：`ask` / `sync` |
| `config.py` | 路径、模型名、切块大小、检索参数 |

## 环境要求

- Python **3.11+**（本项目在 3.13 上开发验证）
- [uv](https://docs.astral.sh/uv/)（依赖与虚拟环境管理）
- [Ollama](https://ollama.com/) 本地服务，并拉取两个模型：

```bash
ollama pull bge-m3
ollama pull qwen3.5:9b
```

> 显存说明：演示环境是 RTX 4060 Laptop（8 GB 显存）。bge-m3 约 1.2 GB、qwen3.5:9b 约 6.6 GB，**两个模型无法同时常驻显存**。本工具的流程是"先嵌入、后生成"，天然错峰，所以 8 GB 显存也能跑；如果想更保险，可以设置 `OLLAMA_MAX_LOADED_MODELS=1`。

## 快速开始

```bash
git clone https://github.com/qs-ace/local-rag.git
cd local-rag
uv sync
```

确认 Ollama 在运行（`ollama serve`，或已作为后台服务启动），然后用仓库自带的示例文档建立索引：

```bash
uv run cli.py sync -t -r
# 新增文件 2 个，更新 0 个，跳过 0 个，删除 0 个

uv run cli.py ask "TCP 为什么要三次握手，两次不行吗" -t
```

真实输出（`-t` 模式检索 `samples/计算机网络.md`）：

```text
TCP 采用三次握手是为了让双方都确认对方的收发能力正常 [1]。如果只用两次，服务端无法确认客户端真的收到了自己的 SYN，而且历史遗留的重复连接请求可能让服务端白白建立连接 [1]。
--- 参考来源 ---
[1] 计算机网络.md > 计算机网络 > 传输层 > TCP 三次握手
[2] 计算机网络.md > 计算机网络 > 传输层 > TCP 四次挥手
```

只想看检索结果、不调用大模型时加 `--no-llm`：

```text
[1] 相似度 0.779
计算机网络.md
计算机网络 > 传输层 > TCP 三次握手
建立连接需要三步，目的是让双方都确认对方的收发能力正常：
...
```

## 使用你自己的笔记

```bash
# 1. 复制配置模板，把 RAG_DATA_DIR 改成你的笔记目录
cp .env.example .env            # Windows PowerShell: Copy-Item .env.example .env

# 2. 建索引（首次会调用 bge-m3 嵌入，耗时取决于笔记数量）
uv run cli.py sync

# 3. 提问
uv run cli.py ask "什么是虚拟环境"
```

`.env` 只用于正式索引的数据源；`-t/--test` 模式固定读取仓库里的 `samples/`，方便别人克隆后立刻验证，不会碰你的个人笔记。

## 命令行

```bash
uv run cli.py ask <问题> [--no-llm] [-t]
uv run cli.py sync [--reset] [-t]
```

| 参数 | 作用 |
|---|---|
| `-t, --test` | 使用 `samples/` 和测试 collection，不碰正式索引 |
| `--no-llm` | 只做检索并打印命中片段与相似度，不调用大模型 |
| `-r, --reset` | 同步前清空 collection 和状态文件，全量重建 |

## 配置项

都在 `config.py`，按需修改：

| 配置 | 默认值 | 说明 |
|---|---|---|
| `EMBED_MODEL` | `bge-m3:latest` | 嵌入模型，输出 1024 维 |
| `CHAT_MODEL` | `qwen3.5:9b` | 生成模型 |
| `CHUNK_SIZE` | `500` | 单块最大字符数（标题会额外拼在前面） |
| `TOP_K` | `5` | 检索返回的片段数 |
| `MIN_SIMILARITY` | `0.58` | 相似度阈值，低于它的片段不参与回答 |
| `COLLECTION` / `TEST_COLLECTION` | `md_bge_m3` / `md_bge_m3_test` | Chroma 集合名，状态文件随之独立 |

## 切块与检索策略

- **按标题切**：遇到 `#`~`######` 开头的行就结束当前块；同时维护从 `#` 到当前层的标题路径，拼成 `A > B > C` 写进块内容和 `metadata.header`
- **超长块二次切分**：整块超过 `CHUNK_SIZE` 时按行累加切分，尽量保持段落完整
- **标题参与检索**：切好的块会把标题路径拼在正文前面一起嵌入，这样"TCP 三次握手"这类问题的召回率明显更高
- **相似度过滤**：Chroma 使用 cosine 空间，`similarity = 1 - distance`；低于阈值的片段会被丢弃，检索不到任何内容时如实回答"资料中没有找到相关内容"

## 项目结构

```text
local-rag/
├── cli.py              # 命令行入口（ask / sync）
├── config.py           # 所有可调参数
├── chunker.py          # Markdown 切块
├── vault_path.py       # 递归扫描 .md
├── llm.py              # Ollama 封装
├── vector_database.py  # Chroma 存取
├── sync.py             # 增量同步
├── query.py            # prompt 拼装
├── samples/            # 示例文档，供 -t 模式使用
├── pyproject.toml
├── uv.lock             # 锁文件，保证环境可复现
└── .env.example        # 配置模板
```

本地运行产生的 `db/`（Chroma 数据）、`.env`（你的真实配置）和 `data/`（个人笔记）都已被 `.gitignore` 忽略。

## 已知限制

- 只支持 **Markdown**，PDF / Word 未做
- 只有**纯向量 top-k 检索**，没有 BM25 混合检索、没有 rerank
- 单轮问答，没有多轮对话上下文
- 只有命令行，没有 Web UI
- 同步过程没有事务，若中途失败可能出现"文件已删、新块未入库"的短暂不一致；重跑 `sync` 即可修复
- prompt 和回答都是中文

## Roadmap

- [ ] 混合检索（BM25 + 向量）与 rerank
- [ ] 多轮对话
- [ ] PDF / docx 解析
- [ ] 简单的 Web UI
- [ ] 单元测试与 CI

## License

[MIT](LICENSE)
