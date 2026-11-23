from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import os
import shutil
from app.database import get_session
from app.models.user import User, Document
from app.core.security import get_current_user
# 导入刚才写好的 RAG 服务
from app.services.rag_service import extract_text_from_txt, chunk_text, get_embedding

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

    text_content = ""
    embedding_vector = None
    
    # 3. 如果是 TXT，解析并向量化（目前仅支持 TXT，PDF 以后再弄）
    if file.filename.endswith('.txt'):
        try:
            # 读取全文
            text_content = extract_text_from_txt(file_location)
            # 切分文本（目前只要第一块做向量化测试）
            chunks = chunk_text(text_content)
            if chunks:
                embedding_vector = await get_embedding(chunks[0])
        except Exception as e:
            raise HTTPException(500, f"Text processing failed: {str(e)}")

    # 4. 写入数据库
    doc_record = Document(
        tenant_id=current_user.tenant_id,
        filename=file.filename,
        file_path=file_location,
        content=text_content,
        embedding=embedding_vector
    )
    session.add(doc_record)
    await session.commit()

    # 5. 返回结果（给前端看提取长度和向量维度）
    return {
        "message": "File uploaded and processed successfully", 
        "filename": file.filename,
        "text_length": len(text_content),
        "vector_dimension": len(embedding_vector) if embedding_vector else 0
    }