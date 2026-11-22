from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import os
import shutil
from app.database import get_session
from app.models.user import User, Document
from app.core.security import get_current_user

router = APIRouter(prefix="/documents", tags=["documents"])

# 确保上传目录存在
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    # 1. 简单校验文件类型
    if not file.filename.endswith(('.pdf', '.txt', '.docx')):
        raise HTTPException(400, "Only PDF, TXT, DOCX files are allowed")

    # 2. 保存文件到本地（加上租户ID前缀，防止不同公司的同名文件互相覆盖）
    file_location = f"{UPLOAD_DIR}/{current_user.tenant_id}_{file.filename}"
    
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 3. 将记录写入数据库
    doc_record = Document(
        tenant_id=current_user.tenant_id,
        filename=file.filename,
        file_path=file_location
    )
    session.add(doc_record)
    await session.commit()

    return {"message": "File uploaded successfully", "filename": file.filename, "file_path": file_location}