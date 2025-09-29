"""
学生图书管理系统 - 主应用文件
作者: AI助手
功能: 提供图书借阅管理的完整API服务
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import uvicorn

from database import get_db, engine, Base
from models import User, Book, BorrowRecord
from schemas import *
from auth import verify_token, get_current_user
from routers import users, books, borrows, search, statistics

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 创建FastAPI应用
app = FastAPI(
    title="学生图书管理系统",
    description="一个简单易用的图书借阅管理系统",
    version="1.0.0"
)

# 安全配置
security = HTTPBearer()

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# 注册路由
app.include_router(users.router, prefix="/api/users", tags=["用户管理"])
app.include_router(books.router, prefix="/api/books", tags=["图书管理"])
app.include_router(borrows.router, prefix="/api/borrows", tags=["借阅管理"])
app.include_router(search.router, prefix="/api/search", tags=["检索功能"])
app.include_router(statistics.router, prefix="/api/statistics", tags=["统计报表"])

@app.get("/")
async def root():
    """根路径 - 重定向到Web界面"""
    from fastapi.responses import FileResponse
    return FileResponse("static/index.html")

@app.get("/api")
async def api_info():
    """API信息"""
    return {
        "message": "欢迎使用学生图书管理系统API！",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
