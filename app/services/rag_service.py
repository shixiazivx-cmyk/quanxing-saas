from zhipuai import ZhipuAI
from app.config import settings

client = ZhipuAI(api_key=settings.zhipu_api_key)

def extract_text_from_txt(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def chunk_text(text: str, chunk_size: int = 200, overlap: int = 20) -> list[str]:
    """把长文本切分成固定大小的小块。200个字符比较安全。"""
    chunks = []
    for i in range(0, len(text), chunk_size - overlap):
        chunks.append(text[i:i + chunk_size])
    return chunks

async def get_embedding(text: str) -> list[float]:
    """调用智谱 API 获取向量（现在只传一小段）"""
    try:
        response = client.embeddings.create(
            model="embedding-3",
            input=text,
            dimensions=768
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"❗ 智谱向量化接口报错: {e}")
        raise e  # 把报错抛出去，让前端能看到真实原因