import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ---------- 路径 ----------
PROJECT_ROOT = Path(__file__).resolve().parent

DB_DIR     = PROJECT_ROOT / "db"

def state_path(collection):
    return DB_DIR / f"index_{collection}.json" # 每个 collection 的状态文件独立

#  数据源：实际目录写在 .env 
DATA_ROOT      = os.getenv("RAG_DATA_DIR")
TEST_DATA_ROOT = PROJECT_ROOT / "samples"   # 仓库自带的示例文档，-t 模式用

# ---------- 模型 ----------
EMBED_MODEL = "bge-m3:latest"
CHAT_MODEL  = "qwen3.5:9b"

# ---------- 向量库 ----------
COLLECTION      = "md_bge_m3"
TEST_COLLECTION = "md_bge_m3_test"

# ---------- 切块 ----------
CHUNK_SIZE    = 500

# ---------- 检索 ----------
TOP_K = 5
MIN_SIMILARITY = 0.58