from zhipuai import ZhipuAI
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.models.user import Document
from pypdf import PdfReader
import docx

# 初始化智谱客户端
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
    """调用智谱 API 获取向量"""
    try:
        response = client.embeddings.create(
            model="embedding-3",
            input=text,
            dimensions=768
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"❗ 智谱向量化接口报错: {e}")
        raise e

async def search_similar_documents(query: str, tenant_id: int, session: AsyncSession, limit: int = 3):
    """把用户的问题向量化，去数据库里找最相似的片段"""
    # 1. 把问题变成向量
    query_embedding = await get_embedding(query)
    if not query_embedding:
        return []

    # 2. 用 pgvector 的余弦距离算子（<=>）进行排序，并限制只能查当前租户的数据
    stmt = (
        select(Document)
        .where(Document.tenant_id == tenant_id)
        .order_by(Document.embedding.cosine_distance(query_embedding))
        .limit(limit)
    )
    
    result = await session.execute(stmt)
    return result.scalars().all()

async def generate_answer(query: str, context_docs: list) -> str:
    """把检索到的原文和用户提问一起发给大模型"""
    if not context_docs:
        return "抱歉，没有找到相关的文档信息。"

    # 1. 拼接背景知识
    context_text = "\n\n".join([doc.content for doc in context_docs])
    
    # 2. 构造提示词（Prompt）
    prompt = f"""
    你是一个专业的企业文档审计助手。请根据以下提供的文档内容回答用户的问题。
    如果文档中没有相关信息，请直接回答“根据现有文档，我找不到相关答案”，绝不要编造。
    
    【参考文档】：
    {context_text}
    
    【用户问题】：
    {query}
    """
    
    # 3. 调用智谱对话模型（这里用免费且速度快的 glm-5.3-flash）
    try:
        response = client.chat.completions.create(
            model="glm-5.3-flash", 
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"❌ 大模型生成报错: {e}")
        return "抱歉，大模型服务暂时不可用，请稍后再试。"
def extract_text_from_pdf(file_path: str) -> str:
    """读取 PDF 文件内容"""
    text = ""
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        print(f"PDF解析报错: {e}")
    return text

def extract_text_from_docx(file_path: str) -> str:
    """读取 Word 文件内容"""
    text = ""
    try:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Word解析报错: {e}")
    return text