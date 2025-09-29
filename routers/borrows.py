"""
借阅管理路由
处理借书、还书、逾期提醒等功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_
from datetime import datetime, timedelta

from database import get_db
from models import Book, User, BorrowRecord
from schemas import BorrowCreate, BorrowResponse, ReturnBook
from auth import get_current_user, get_admin_user

router = APIRouter()

@router.post("/borrow", response_model=BorrowResponse, status_code=status.HTTP_201_CREATED)
async def borrow_book(
    borrow: BorrowCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    借书
    """
    # 检查图书是否存在且可借
    book = db.query(Book).filter(Book.id == borrow.book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="图书不存在"
        )
    
    if not book.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="图书已下架"
        )
    
    if book.available_copies <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="图书库存不足"
        )
    
    # 检查用户是否已有该图书的未归还记录
    existing_borrow = db.query(BorrowRecord).filter(
        and_(
            BorrowRecord.user_id == current_user.id,
            BorrowRecord.book_id == borrow.book_id,
            BorrowRecord.is_returned == False
        )
    ).first()
    
    if existing_borrow:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您已借阅该图书，请先归还"
        )
    
    # 检查用户是否有逾期未还的图书
    overdue_books = db.query(BorrowRecord).filter(
        and_(
            BorrowRecord.user_id == current_user.id,
            BorrowRecord.is_returned == False,
            BorrowRecord.due_date < datetime.utcnow()
        )
    ).count()
    
    if overdue_books > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"您有 {overdue_books} 本图书逾期未还，请先归还"
        )
    
    # 创建借阅记录
    borrow_record = BorrowRecord(
        user_id=current_user.id,
        book_id=borrow.book_id,
        due_date=borrow.due_date
    )
    
    # 减少可借册数
    book.available_copies -= 1
    
    db.add(borrow_record)
    db.commit()
    db.refresh(borrow_record)
    
    return borrow_record

@router.post("/return", response_model=BorrowResponse)
async def return_book(
    return_data: ReturnBook,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    还书
    """
    # 查找借阅记录
    borrow_record = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.book), joinedload(BorrowRecord.user)
    ).filter(
        and_(
            BorrowRecord.id == return_data.record_id,
            BorrowRecord.user_id == current_user.id,
            BorrowRecord.is_returned == False
        )
    ).first()
    
    if not borrow_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="借阅记录不存在或已归还"
        )
    
    # 更新借阅记录
    borrow_record.is_returned = True
    borrow_record.return_date = datetime.utcnow()
    borrow_record.notes = return_data.notes
    
    # 检查是否逾期
    if borrow_record.due_date < datetime.utcnow():
        borrow_record.is_overdue = True
        # 计算罚金（简单规则：每天1元）
        days_overdue = (datetime.utcnow() - borrow_record.due_date).days
        borrow_record.fine_amount = days_overdue * 100  # 以分为单位
    
    # 增加可借册数
    book = db.query(Book).filter(Book.id == borrow_record.book_id).first()
    book.available_copies += 1
    
    db.commit()
    # 重新加载关联对象
    borrow_record = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.book), joinedload(BorrowRecord.user)
    ).filter(BorrowRecord.id == borrow_record.id).first()
    
    return borrow_record

@router.get("/my-borrows", response_model=list[BorrowResponse])
async def get_my_borrows(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    is_returned: bool = None
):
    """
    获取我的借阅记录
    """
    query = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.book), joinedload(BorrowRecord.user)
    ).filter(BorrowRecord.user_id == current_user.id)
    
    if is_returned is not None:
        query = query.filter(BorrowRecord.is_returned == is_returned)
    
    borrows = query.order_by(BorrowRecord.borrow_date.desc()).all()
    return borrows

@router.get("/overdue", response_model=list[BorrowResponse])
async def get_overdue_books(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取逾期图书列表
    """
    overdue_books = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.book), joinedload(BorrowRecord.user)
    ).filter(
        and_(
            BorrowRecord.user_id == current_user.id,
            BorrowRecord.is_returned == False,
            BorrowRecord.due_date < datetime.utcnow()
        )
    ).order_by(BorrowRecord.due_date.asc()).all()
    
    return overdue_books

@router.get("/all-borrows", response_model=list[BorrowResponse])
async def get_all_borrows(
    skip: int = 0,
    limit: int = 100,
    is_returned: bool = None,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    获取所有借阅记录（仅管理员）
    """
    query = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.book), joinedload(BorrowRecord.user)
    )
    
    if is_returned is not None:
        query = query.filter(BorrowRecord.is_returned == is_returned)
    
    borrows = query.offset(skip).limit(limit).order_by(BorrowRecord.borrow_date.desc()).all()
    return borrows

@router.get("/overdue-all", response_model=list[BorrowResponse])
async def get_all_overdue_books(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    获取所有逾期图书（仅管理员）
    """
    overdue_books = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.book), joinedload(BorrowRecord.user)
    ).filter(
        and_(
            BorrowRecord.is_returned == False,
            BorrowRecord.due_date < datetime.utcnow()
        )
    ).order_by(BorrowRecord.due_date.asc()).all()
    
    return overdue_books

@router.post("/extend/{record_id}")
async def extend_borrow(
    record_id: int,
    days: int = 7,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    续借图书
    """
    borrow_record = db.query(BorrowRecord).options(
        joinedload(BorrowRecord.book), joinedload(BorrowRecord.user)
    ).filter(
        and_(
            BorrowRecord.id == record_id,
            BorrowRecord.user_id == current_user.id,
            BorrowRecord.is_returned == False
        )
    ).first()
    
    if not borrow_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="借阅记录不存在或已归还"
        )
    
    # 检查是否已经逾期
    if borrow_record.due_date < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="逾期图书不能续借，请先归还"
        )
    
    # 延长借阅期限
    borrow_record.due_date += timedelta(days=days)
    
    db.commit()
    db.refresh(borrow_record)
    
    return {
        "message": f"续借成功，新的归还日期为 {borrow_record.due_date.strftime('%Y-%m-%d')}",
        "new_due_date": borrow_record.due_date
    }
