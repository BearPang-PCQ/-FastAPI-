"""
数据库模型定义
定义了用户、图书、借阅记录等数据表结构
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class User(Base):
    """用户表 - 存储学生和管理员信息"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(100), nullable=False)
    full_name = Column(String(100), nullable=False)
    student_id = Column(String(20), unique=True, index=True)  # 学号
    is_admin = Column(Boolean, default=False)  # 是否为管理员
    is_active = Column(Boolean, default=True)  # 账户是否激活
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联关系
    borrow_records = relationship("BorrowRecord", back_populates="user")

class Book(Base):
    """图书表 - 存储图书信息"""
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)  # 书名
    author = Column(String(100), nullable=False, index=True)  # 作者
    isbn = Column(String(20), unique=True, index=True)  # ISBN号
    category = Column(String(50), index=True)  # 分类
    publisher = Column(String(100))  # 出版社
    publish_date = Column(DateTime)  # 出版日期
    total_copies = Column(Integer, default=1)  # 总册数
    available_copies = Column(Integer, default=1)  # 可借册数
    description = Column(Text)  # 图书描述
    is_active = Column(Boolean, default=True)  # 是否在架
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联关系
    borrow_records = relationship("BorrowRecord", back_populates="book")

class BorrowRecord(Base):
    """借阅记录表 - 存储借书还书信息"""
    __tablename__ = "borrow_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    borrow_date = Column(DateTime, default=datetime.utcnow)  # 借书日期
    due_date = Column(DateTime, nullable=False)  # 应还日期
    return_date = Column(DateTime)  # 实际还书日期
    is_returned = Column(Boolean, default=False)  # 是否已还
    is_overdue = Column(Boolean, default=False)  # 是否逾期
    fine_amount = Column(Integer, default=0)  # 罚金（分）
    notes = Column(Text)  # 备注
    
    # 关联关系
    user = relationship("User", back_populates="borrow_records")
    book = relationship("Book", back_populates="borrow_records")
