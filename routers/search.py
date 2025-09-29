"""
检索功能路由
提供图书搜索、分类浏览等检索功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, desc
from typing import List

from database import get_db
from models import Book, BorrowRecord, User
from schemas import SearchRequest, SearchResponse, BookResponse
from auth import get_current_user

router = APIRouter()

@router.post("/books", response_model=SearchResponse)
async def search_books(
    search_request: SearchRequest,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    高级图书搜索
    支持按书名、作者、ISBN、分类搜索
    """
    query = db.query(Book).filter(Book.is_active == True)
    
    if search_request.search_type == "title":
        query = query.filter(Book.title.contains(search_request.keyword))
    elif search_request.search_type == "author":
        query = query.filter(Book.author.contains(search_request.keyword))
    elif search_request.search_type == "isbn":
        query = query.filter(Book.isbn.contains(search_request.keyword))
    elif search_request.search_type == "category":
        query = query.filter(Book.category.contains(search_request.keyword))
    else:
        # 综合搜索：在所有字段中搜索
        query = query.filter(
            or_(
                Book.title.contains(search_request.keyword),
                Book.author.contains(search_request.keyword),
                Book.isbn.contains(search_request.keyword),
                Book.category.contains(search_request.keyword)
            )
        )
    
    # 获取总数
    total = query.count()
    
    # 分页获取结果
    books = query.offset(skip).limit(limit).all()
    
    return SearchResponse(books=books, total=total)

@router.get("/books/by-category/{category}")
async def get_books_by_category(
    category: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    按分类浏览图书
    """
    books = db.query(Book).filter(
        and_(
            Book.category == category,
            Book.is_active == True
        )
    ).offset(skip).limit(limit).all()
    
    total = db.query(Book).filter(
        and_(
            Book.category == category,
            Book.is_active == True
        )
    ).count()
    
    return SearchResponse(books=books, total=total)

@router.get("/books/available")
async def get_available_books(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    获取可借图书列表
    """
    books = db.query(Book).filter(
        and_(
            Book.is_active == True,
            Book.available_copies > 0
        )
    ).offset(skip).limit(limit).all()
    
    total = db.query(Book).filter(
        and_(
            Book.is_active == True,
            Book.available_copies > 0
        )
    ).count()
    
    return SearchResponse(books=books, total=total)

@router.get("/books/popular")
async def get_popular_books(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    获取热门图书（借阅次数最多）
    """
    # 统计每本书的借阅次数
    popular_books = db.query(
        Book,
        func.count(BorrowRecord.id).label('borrow_count')
    ).outerjoin(BorrowRecord).filter(
        Book.is_active == True
    ).group_by(Book.id).order_by(
        desc('borrow_count')
    ).offset(skip).limit(limit).all()
    
    # 转换为BookResponse格式
    books = [book for book, count in popular_books]
    total = db.query(Book).filter(Book.is_active == True).count()
    
    return SearchResponse(books=books, total=total)

@router.get("/books/new")
async def get_new_books(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    获取最新添加的图书
    """
    books = db.query(Book).filter(
        Book.is_active == True
    ).order_by(desc(Book.created_at)).offset(skip).limit(limit).all()
    
    total = db.query(Book).filter(Book.is_active == True).count()
    
    return SearchResponse(books=books, total=total)

@router.get("/categories")
async def get_all_categories(db: Session = Depends(get_db)):
    """
    获取所有图书分类及其统计信息
    """
    categories = db.query(
        Book.category,
        func.count(Book.id).label('book_count'),
        func.sum(Book.available_copies).label('available_count')
    ).filter(
        and_(
            Book.category.isnot(None),
            Book.is_active == True
        )
    ).group_by(Book.category).all()
    
    result = []
    for category, book_count, available_count in categories:
        result.append({
            "category": category,
            "book_count": book_count,
            "available_count": available_count or 0
        })
    
    return result

@router.get("/books/similar/{book_id}")
async def get_similar_books(
    book_id: int,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """
    获取相似图书（同作者或同分类）
    """
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图书不存在"
        )
    
    # 查找同作者或同分类的图书
    similar_books = db.query(Book).filter(
        and_(
            Book.id != book_id,
            Book.is_active == True,
            or_(
                Book.author == book.author,
                Book.category == book.category
            )
        )
    ).limit(limit).all()
    
    return similar_books

@router.get("/books/trending")
async def get_trending_books(
    days: int = 30,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    获取近期热门图书（指定天数内的借阅统计）
    """
    from datetime import datetime, timedelta
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    trending_books = db.query(
        Book,
        func.count(BorrowRecord.id).label('recent_borrows')
    ).join(BorrowRecord).filter(
        and_(
            Book.is_active == True,
            BorrowRecord.borrow_date >= start_date
        )
    ).group_by(Book.id).order_by(
        desc('recent_borrows')
    ).limit(limit).all()
    
    books = [book for book, count in trending_books]
    return books
