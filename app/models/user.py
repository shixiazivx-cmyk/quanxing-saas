from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, ForeignKey, DateTime, func, Text  # 这里加上 Text
from datetime import datetime
from pgvector.sqlalchemy import Vector  # 这里改成从 pgvector 导入

# 所有的表都要继承这个 Base
class Base(DeclarativeBase):
    pass

# 租户表（代表一家公司）
class Tenant(Base):
    __tablename__ = "tenants"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

# 用户表（属于某个租户的员工）
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), index=True)
    email: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(128))

class Document(Base):
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), index=True)
    filename: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(512))
    content: Mapped[str] = mapped_column(Text, nullable=True)  # 新增：存解析的文本
    embedding: Mapped[list[float]] = mapped_column(Vector(768), nullable=True)  # 新增：存向量
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())