from fastapi import FastAPI
from app.routers import auth, documents,chat
from app.database import engine
from app.models.user import Base

app = FastAPI(title="Doc Audit SaaS API")
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. 挂载 auth 路由
app.include_router(auth.router)
# 3. 挂载 documents 路由
app.include_router(documents.router)
app.include_router(chat.router)
@app.on_event("startup")
async def init_db():
    # 启动时自动去数据库里创建表（如果不存在的话）
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
