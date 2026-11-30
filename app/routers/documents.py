from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import os
import shutil
import asyncio  # 新增：用于异步休眠
from app.database import get_session
from app.models.user import User, Document
from app.core.security import get_current_user
from app.services.rag_service import (
    extract_text_from_txt, 
    extract_text_from_pdf, 
    extract_text_from_docx, 
    chunk_text, 
    get_embedding
)
from sqlalchemy import select

router = APIRouter(prefix="/documents", tags=["documents"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    # 1. 文件类型校验
    if not file.filename.endswith(('.txt', '.pdf', '.docx')):
        raise HTTPException(400, "Only TXT, PDF, DOCX files are allowed")

    file_location = f"{UPLOAD_DIR}/{current_user.tenant_id}_{file.filename}"
    
    # 2. 保存文件到本地
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 3. 根据后缀调用不同的解析函数
    text_content = ""
    try:
        if file.filename.endswith('.txt'):
            text_content = extract_text_from_txt(file_location)
        elif file.filename.endswith('.pdf'):
            text_content = extract_text_from_pdf(file_location)
        elif file.filename.endswith('.docx'):
            text_content = extract_text_from_docx(file_location)
    except Exception as e:
        raise HTTPException(500, f"文件解析失败: {str(e)}")

    if not text_content.strip():
        raise HTTPException(400, "无法从该文件中提取有效文本，请检查文件是否损坏或为纯图片扫描件。")

    # 4. 核心：把长文本切分成多个小块
    chunks = chunk_text(text_content)
    chunks_count = 0
    
    # 5. 遍历每一个小块，生成向量并独立入库
    for i, chunk in enumerate(chunks):
        if not chunk.strip():
            continue
            
        embedding_vector = await get_embedding(chunk)
        
        doc_record = Document(
            tenant_id=current_user.tenant_id,
            filename=f"{file.filename} (块 {i+1})", 
            file_path=file_location,
            content=chunk, 
            embedding=embedding_vector 
        )
        session.add(doc_record)
        chunks_count += 1
        
        # 新增：每次请求后强制休息 0.5 秒，防止网络拥堵或代理拒绝连接
        await asyncio.sleep(0.5)
        
    await session.commit()

    # 6. 返回结果
    return {
        "message": f"File processed successfully into {chunks_count} chunks", 
        "filename": file.filename,
        "chunks_count": chunks_count
    }
@router.get("/list")
async def list_documents(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """获取当前租户已上传的文档列表（去重后的文件名）"""
    stmt = select(Document.filename).where(Document.tenant_id == current_user.tenant_id).distinct()
    result = await session.execute(stmt)
    filenames = result.scalars().all()
    return {"documents": filenames}