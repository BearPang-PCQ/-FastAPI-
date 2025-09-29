"""
数据库配置和连接
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# 数据库URL - 使用SQLite数据库（适合初学者）
DATABASE_URL = "sqlite:///./library.db"

# 创建数据库引擎
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False}  # SQLite特有配置
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基础模型类
Base = declarative_base()

def get_db():
    """
    获取数据库会话
    这是一个依赖函数，用于在API路由中获取数据库连接
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
