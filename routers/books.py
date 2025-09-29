"""
图书管理路由
处理图书的增删改查、分类管理等功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import get_db
from models import Book, User
from schemas import BookCreate, BookResponse, BookUpdate
from auth import get_current_user, get_admin_user

router = APIRouter()

@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    book: BookCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    添加新图书（仅管理员）
    """
    # 检查ISBN是否已存在
    if db.query(Book).filter(Book.isbn == book.isbn).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ISBN号已存在"
        )
    
    # 创建新图书
    db_book = Book(
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        category=book.category,
        publisher=book.publisher,
        publish_date=book.publish_date,
        total_copies=book.total_copies,
        available_copies=book.total_copies,  # 初始时所有图书都可借
        description=book.description
    )
    
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    
    return db_book

@router.get("/", response_model=list[BookResponse])
async def get_books(
    skip: int = 0,
    limit: int = 100,
    category: str = None,
    is_active: bool = True,
    db: Session = Depends(get_db)
):
    """
    获取图书列表
    支持按分类筛选和分页
    """
    query = db.query(Book)
    
    # 按分类筛选
    if category:
        query = query.filter(Book.category == category)
    
    # 按状态筛选
    query = query.filter(Book.is_active == is_active)
    
    books = query.offset(skip).limit(limit).all()
    return books

@router.get("/{book_id}", response_model=BookResponse)
async def get_book(book_id: int, db: Session = Depends(get_db)):
    """
    获取特定图书详情
    """
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图书不存在"
        )
    return book

@router.put("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: int,
    book_update: BookUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    更新图书信息（仅管理员）
    """
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图书不存在"
        )
    
    # 检查ISBN是否被其他图书使用
    if book_update.isbn and book_update.isbn != book.isbn:
        if db.query(Book).filter(Book.isbn == book_update.isbn).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="ISBN号已被其他图书使用"
            )
        book.isbn = book_update.isbn
    
    # 更新其他字段
    if book_update.title:
        book.title = book_update.title
    if book_update.author:
        book.author = book_update.author
    if book_update.category:
        book.category = book_update.category
    if book_update.publisher:
        book.publisher = book_update.publisher
    if book_update.publish_date:
        book.publish_date = book_update.publish_date
    if book_update.total_copies is not None:
        # 更新总册数时，需要调整可借册数
        old_total = book.total_copies
        book.total_copies = book_update.total_copies
        # 可借册数 = 原可借册数 + (新总册数 - 原总册数)
        book.available_copies += (book_update.total_copies - old_total)
        # 确保可借册数不为负数
        if book.available_copies < 0:
            book.available_copies = 0
    if book_update.description:
        book.description = book_update.description
    if book_update.is_active is not None:
        book.is_active = book_update.is_active
    
    db.commit()
    db.refresh(book)
    
    return book

@router.delete("/{book_id}")
async def delete_book(
    book_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    删除图书（软删除，仅管理员）
    """
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图书不存在"
        )
    
    # 检查是否有未归还的借阅记录
    from models import BorrowRecord
    active_borrows = db.query(BorrowRecord).filter(
        BorrowRecord.book_id == book_id,
        BorrowRecord.is_returned == False
    ).count()
    
    if active_borrows > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无法删除图书，还有 {active_borrows} 本未归还"
        )
    
    # 软删除：将图书标记为不活跃
    book.is_active = False
    db.commit()
    
    return {"message": "图书已下架"}

@router.get("/categories/list")
async def get_categories(db: Session = Depends(get_db)):
    """
    获取所有图书分类列表
    """
    categories = db.query(Book.category).filter(
        Book.category.isnot(None),
        Book.is_active == True
    ).distinct().all()
    
    return [cat[0] for cat in categories if cat[0]]

@router.get("/search/simple")
async def simple_search(
    keyword: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    简单搜索图书
    支持按书名、作者、ISBN搜索
    """
    books = db.query(Book).filter(
        Book.is_active == True,
        or_(
            Book.title.contains(keyword),
            Book.author.contains(keyword),
            Book.isbn.contains(keyword)
        )
    ).offset(skip).limit(limit).all()
    
    return books
