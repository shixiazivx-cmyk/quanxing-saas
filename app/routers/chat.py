from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_session
from app.models.user import User
from app.core.security import get_current_user
# 引入我们刚刚写的两个函数
from app.services.rag_service import search_similar_documents, generate_answer

router = APIRouter(prefix="/chat", tags=["chat"])

class SearchRequest(BaseModel):
    query: str

@router.post("/search")
async def search(
    req: SearchRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    # 1. 向量检索：去数据库里找最相关的文档片段
    docs = await search_similar_documents(
        query=req.query, 
        tenant_id=current_user.tenant_id, 
        session=session
    )
    
    # 如果完全没有搜到相关的文档，直接返回提示
    if not docs:
        return {
            "query": req.query, 
            "answer": "根据现有文档，我找不到相关答案。",
            "source_files": []
        }
    
    # 2. 大模型生成：把用户的提问和检索到的原文喂给 AI
    answer = await generate_answer(req.query, docs)
    
    # 3. 返回最终结果（包含回答来源的文档名）
    return {
        "query": req.query,
        "answer": answer,
        "source_files": list(set([doc.filename for doc in docs])) # 提取来源文件名并去重
    }