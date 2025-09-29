"""
统计与报表功能路由
提供各种统计数据和报表功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc, text
from datetime import datetime, timedelta
from typing import List, Dict

from database import get_db
from models import Book, User, BorrowRecord
from schemas import StatisticsResponse
from auth import get_current_user, get_admin_user

router = APIRouter()

@router.get("/overview", response_model=StatisticsResponse)
async def get_overview_statistics(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    获取系统概览统计（仅管理员）
    """
    # 基本统计
    total_books = db.query(Book).filter(Book.is_active == True).count()
    total_users = db.query(User).filter(User.is_active == True).count()
    total_borrows = db.query(BorrowRecord).count()
    
    # 逾期统计
    overdue_books = db.query(BorrowRecord).filter(
        and_(
            BorrowRecord.is_returned == False,
            BorrowRecord.due_date < datetime.utcnow()
        )
    ).count()
    
    # 热门图书（借阅次数最多的前5本）
    popular_books_query = db.query(
        Book.title,
        Book.author,
        func.count(BorrowRecord.id).label('borrow_count')
    ).outerjoin(BorrowRecord).filter(
        Book.is_active == True
    ).group_by(Book.id).order_by(
        desc('borrow_count')
    ).limit(5).all()
    
    popular_books = [
        {
            "title": book.title,
            "author": book.author,
            "borrow_count": count
        }
        for book, count in popular_books_query
    ]
    
    # 分类统计
    category_stats_query = db.query(
        Book.category,
        func.count(Book.id).label('book_count'),
        func.sum(Book.available_copies).label('available_count')
    ).filter(
        and_(
            Book.category.isnot(None),
            Book.is_active == True
        )
    ).group_by(Book.category).all()
    
    category_stats = [
        {
            "category": category,
            "book_count": book_count,
            "available_count": available_count or 0
        }
        for category, book_count, available_count in category_stats_query
    ]
    
    return StatisticsResponse(
        total_books=total_books,
        total_users=total_users,
        total_borrows=total_borrows,
        overdue_books=overdue_books,
        popular_books=popular_books,
        category_stats=category_stats
    )

@router.get("/public-overview")
async def get_public_overview(db: Session = Depends(get_db)):
    """
    公共概览统计（无需管理员）：返回基础总数，便于首页展示。
    """
    total_books = db.query(Book).filter(Book.is_active == True).count()
    total_users = db.query(User).filter(User.is_active == True).count()
    total_borrows = db.query(BorrowRecord).count()
    overdue_books = db.query(BorrowRecord).filter(
        BorrowRecord.is_returned == False,
        BorrowRecord.due_date < datetime.utcnow()
    ).count()
    return {
        "total_books": total_books,
        "total_users": total_users,
        "total_borrows": total_borrows,
        "overdue_books": overdue_books,
        "popular_books": [],
        "category_stats": []
    }

@router.get("/borrow-ranking")
async def get_borrow_ranking(
    limit: int = 10,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    获取图书借阅排行榜（仅管理员）
    """
    ranking = db.query(
        Book.title,
        Book.author,
        Book.category,
        func.count(BorrowRecord.id).label('borrow_count'),
        Book.available_copies
    ).outerjoin(BorrowRecord).filter(
        Book.is_active == True
    ).group_by(Book.id).order_by(
        desc('borrow_count')
    ).limit(limit).all()
    
    result = []
    for i, (title, author, category, count, available) in enumerate(ranking, 1):
        result.append({
            "rank": i,
            "title": title,
            "author": author,
            "category": category,
            "borrow_count": count,
            "available_copies": available
        })
    
    return result

@router.get("/overdue-statistics")
async def get_overdue_statistics(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    获取逾期统计详情（仅管理员）
    """
    # 逾期图书详情
    overdue_details = db.query(
        BorrowRecord.id,
        User.username,
        User.full_name,
        Book.title,
        Book.author,
        BorrowRecord.borrow_date,
        BorrowRecord.due_date,
        BorrowRecord.fine_amount
    ).join(User).join(Book).filter(
        and_(
            BorrowRecord.is_returned == False,
            BorrowRecord.due_date < datetime.utcnow()
        )
    ).order_by(BorrowRecord.due_date.asc()).all()
    
    # 逾期统计汇总
    overdue_summary = db.query(
        func.count(BorrowRecord.id).label('total_overdue'),
        func.sum(BorrowRecord.fine_amount).label('total_fine'),
        func.avg(
            func.julianday(datetime.utcnow()) - func.julianday(BorrowRecord.due_date)
        ).label('avg_overdue_days')
    ).filter(
        and_(
            BorrowRecord.is_returned == False,
            BorrowRecord.due_date < datetime.utcnow()
        )
    ).first()
    
    return {
        "summary": {
            "total_overdue": overdue_summary.total_overdue or 0,
            "total_fine": overdue_summary.total_fine or 0,
            "avg_overdue_days": round(overdue_summary.avg_overdue_days or 0, 1)
        },
        "details": [
            {
                "record_id": record_id,
                "username": username,
                "full_name": full_name,
                "book_title": title,
                "book_author": author,
                "borrow_date": (borrow_date.isoformat() if borrow_date else None),
                "due_date": (due_date.isoformat() if due_date else None),
                "fine_amount": fine_amount or 0
            }
            for record_id, username, full_name, title, author, borrow_date, due_date, fine_amount in overdue_details
        ]
    }

@router.get("/inventory-statistics")
async def get_inventory_statistics(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    获取库存统计（仅管理员）
    """
    # 总体库存统计
    total_stats = db.query(
        func.count(Book.id).label('total_books'),
        func.sum(Book.total_copies).label('total_copies'),
        func.sum(Book.available_copies).label('available_copies'),
        func.sum(Book.total_copies - Book.available_copies).label('borrowed_copies')
    ).filter(Book.is_active == True).first()
    
    # 按分类的库存统计
    category_inventory = db.query(
        Book.category,
        func.count(Book.id).label('book_count'),
        func.sum(Book.total_copies).label('total_copies'),
        func.sum(Book.available_copies).label('available_copies'),
        func.sum(Book.total_copies - Book.available_copies).label('borrowed_copies')
    ).filter(
        and_(
            Book.category.isnot(None),
            Book.is_active == True
        )
    ).group_by(Book.category).all()
    
    # 库存不足的图书（可借册数为0）
    out_of_stock = db.query(Book).filter(
        and_(
            Book.is_active == True,
            Book.available_copies == 0
        )
    ).all()
    
    return {
        "total": {
            "total_books": total_stats.total_books or 0,
            "total_copies": total_stats.total_copies or 0,
            "available_copies": total_stats.available_copies or 0,
            "borrowed_copies": total_stats.borrowed_copies or 0,
            "utilization_rate": round(
                (total_stats.borrowed_copies or 0) / (total_stats.total_copies or 1) * 100, 2
            )
        },
        "by_category": [
            {
                "category": category,
                "book_count": book_count,
                "total_copies": total_copies or 0,
                "available_copies": available_copies or 0,
                "borrowed_copies": borrowed_copies or 0
            }
            for category, book_count, total_copies, available_copies, borrowed_copies in category_inventory
        ],
        "out_of_stock": [
            {
                "id": book.id,
                "title": book.title,
                "author": book.author,
                "total_copies": book.total_copies,
                "available_copies": book.available_copies
            }
            for book in out_of_stock
        ]
    }

@router.get("/user-statistics")
async def get_user_statistics(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    获取用户统计（仅管理员）
    """
    # 用户基本统计
    user_stats = db.query(
        func.count(User.id).label('total_users'),
        func.count(User.id).filter(User.is_active == True).label('active_users'),
        func.count(User.id).filter(User.is_admin == True).label('admin_users'),
        func.count(User.id).filter(User.is_admin == False).label('student_users')
    ).first()
    
    # 活跃用户（有借阅记录的用户）
    active_borrowers = db.query(func.count(func.distinct(BorrowRecord.user_id))).scalar()
    
    # 借阅最多的用户
    top_borrowers = db.query(
        User.username,
        User.full_name,
        func.count(BorrowRecord.id).label('borrow_count')
    ).join(BorrowRecord).group_by(User.id).order_by(
        desc('borrow_count')
    ).limit(10).all()
    
    return {
        "basic_stats": {
            "total_users": user_stats.total_users or 0,
            "active_users": user_stats.active_users or 0,
            "admin_users": user_stats.admin_users or 0,
            "student_users": user_stats.student_users or 0,
            "active_borrowers": active_borrowers or 0
        },
        "top_borrowers": [
            {
                "username": username,
                "full_name": full_name,
                "borrow_count": count
            }
            for username, full_name, count in top_borrowers
        ]
    }

@router.get("/monthly-report")
async def get_monthly_report(
    year: int = None,
    month: int = None,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    获取月度报告（仅管理员）
    """
    if not year:
        year = datetime.now().year
    if not month:
        month = datetime.now().month
    
    # 当月借阅统计
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)
    
    monthly_borrows = db.query(BorrowRecord).filter(
        and_(
            BorrowRecord.borrow_date >= start_date,
            BorrowRecord.borrow_date < end_date
        )
    ).count()
    
    # 当月归还统计
    monthly_returns = db.query(BorrowRecord).filter(
        and_(
            BorrowRecord.return_date >= start_date,
            BorrowRecord.return_date < end_date
        )
    ).count()
    
    # 当月新增图书
    monthly_new_books = db.query(Book).filter(
        and_(
            Book.created_at >= start_date,
            Book.created_at < end_date
        )
    ).count()
    
    # 当月新增用户
    monthly_new_users = db.query(User).filter(
        and_(
            User.created_at >= start_date,
            User.created_at < end_date
        )
    ).count()
    
    return {
        "period": f"{year}年{month}月",
        "borrows": monthly_borrows,
        "returns": monthly_returns,
        "new_books": monthly_new_books,
        "new_users": monthly_new_users,
        "net_borrows": monthly_borrows - monthly_returns
    }
