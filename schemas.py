"""
数据模式定义 - Pydantic模型
用于API请求和响应的数据验证和序列化
"""

from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

# 基础模式
class BaseSchema(BaseModel):
    """基础模式类"""
    class Config:
        from_attributes = True  # 允许从ORM对象创建

# 用户相关模式
class UserBase(BaseSchema):
    """用户基础信息"""
    username: str
    email: EmailStr
    full_name: str
    student_id: Optional[str] = None

class UserCreate(UserBase):
    """创建用户请求"""
    password: str

class UserLogin(BaseSchema):
    """用户登录请求"""
    username: str
    password: str

class UserResponse(UserBase):
    """用户信息响应"""
    id: int
    is_admin: bool
    is_active: bool
    created_at: datetime

class UserUpdate(BaseSchema):
    """更新用户信息请求"""
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    student_id: Optional[str] = None

# 图书相关模式
class BookBase(BaseSchema):
    """图书基础信息"""
    title: str
    author: str
    isbn: str
    category: Optional[str] = None
    publisher: Optional[str] = None
    publish_date: Optional[datetime] = None
    total_copies: int = 1
    description: Optional[str] = None

class BookCreate(BookBase):
    """创建图书请求"""
    pass

class BookUpdate(BaseSchema):
    """更新图书信息请求"""
    title: Optional[str] = None
    author: Optional[str] = None
    isbn: Optional[str] = None
    category: Optional[str] = None
    publisher: Optional[str] = None
    publish_date: Optional[datetime] = None
    total_copies: Optional[int] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class BookResponse(BookBase):
    """图书信息响应"""
    id: int
    available_copies: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

# 借阅相关模式
class BorrowCreate(BaseSchema):
    """借书请求"""
    book_id: int
    due_date: datetime

class BorrowResponse(BaseSchema):
    """借阅记录响应"""
    id: int
    user_id: int
    book_id: int
    borrow_date: datetime
    due_date: datetime
    return_date: Optional[datetime]
    is_returned: bool
    is_overdue: bool
    fine_amount: int
    notes: Optional[str]
    # 嵌套返回，便于前端直接展示
    user: Optional['UserResponse'] = None
    book: Optional['BookResponse'] = None

class ReturnBook(BaseSchema):
    """还书请求"""
    record_id: int
    notes: Optional[str] = None

# 搜索相关模式
class SearchRequest(BaseSchema):
    """搜索请求"""
    keyword: str
    search_type: str  # title, author, isbn, category

class SearchResponse(BaseSchema):
    """搜索结果响应"""
    books: List[BookResponse]
    total: int

# 统计相关模式
class StatisticsResponse(BaseSchema):
    """统计信息响应"""
    total_books: int
    total_users: int
    total_borrows: int
    overdue_books: int
    popular_books: List[dict]
    category_stats: List[dict]

# 认证相关模式
class Token(BaseSchema):
    """认证令牌"""
    access_token: str
    token_type: str

class TokenData(BaseSchema):
    """令牌数据"""
    username: Optional[str] = None
