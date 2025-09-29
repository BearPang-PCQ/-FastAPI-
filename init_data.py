"""
初始化数据脚本
用于创建初始的管理员账户和示例数据
"""

from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, User, Book, BorrowRecord
from auth import get_password_hash
from datetime import datetime, timedelta
import random
import string
import argparse

def create_tables():
    """创建数据库表"""
    Base.metadata.create_all(bind=engine)

def create_admin_user():
    """创建管理员用户"""
    db = SessionLocal()
    try:
        # 检查是否已存在管理员
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            print("管理员用户已存在")
            return
        
        # 创建管理员用户
        admin_user = User(
            username="admin",
            email="admin@library.com",
            hashed_password=get_password_hash("admin123"),
            full_name="系统管理员",
            student_id="ADMIN001",
            is_admin=True,
            is_active=True
        )
        
        db.add(admin_user)
        db.commit()
        print("管理员用户创建成功: admin / admin123")
        
    except Exception as e:
        print(f"创建管理员用户失败: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_books():
    """创建示例图书数据"""
    db = SessionLocal()
    try:
        # 检查是否已有图书数据
        book_count = db.query(Book).count()
        if book_count > 0:
            print("图书数据已存在")
            return
        
        # 示例图书数据
        sample_books = [
            {
                "title": "Python编程：从入门到实践",
                "author": "Eric Matthes",
                "isbn": "9787115428028",
                "category": "计算机科学",
                "publisher": "人民邮电出版社",
                "publish_date": datetime(2016, 7, 1),
                "total_copies": 5,
                "description": "一本适合初学者的Python编程教程"
            },
            {
                "title": "数据结构与算法分析",
                "author": "Mark Allen Weiss",
                "isbn": "9787111407010",
                "category": "计算机科学",
                "publisher": "机械工业出版社",
                "publish_date": datetime(2012, 8, 1),
                "total_copies": 3,
                "description": "经典的数据结构与算法教材"
            },
            {
                "title": "百年孤独",
                "author": "加西亚·马尔克斯",
                "isbn": "9787544253994",
                "category": "文学",
                "publisher": "南海出版公司",
                "publish_date": datetime(2011, 6, 1),
                "total_copies": 4,
                "description": "魔幻现实主义文学的代表作"
            },
            {
                "title": "人类简史",
                "author": "尤瓦尔·赫拉利",
                "isbn": "9787508660752",
                "category": "历史",
                "publisher": "中信出版社",
                "publish_date": datetime(2014, 11, 1),
                "total_copies": 3,
                "description": "从认知革命到科学革命的人类发展史"
            },
            {
                "title": "经济学原理",
                "author": "曼昆",
                "isbn": "9787300115730",
                "category": "经济学",
                "publisher": "北京大学出版社",
                "publish_date": datetime(2009, 4, 1),
                "total_copies": 2,
                "description": "经济学入门经典教材"
            },
            {
                "title": "深度学习",
                "author": "Ian Goodfellow",
                "isbn": "9787115461476",
                "category": "人工智能",
                "publisher": "人民邮电出版社",
                "publish_date": datetime(2017, 7, 1),
                "total_copies": 2,
                "description": "深度学习领域的权威教材"
            },
            {
                "title": "三体",
                "author": "刘慈欣",
                "isbn": "9787536692930",
                "category": "科幻小说",
                "publisher": "重庆出版社",
                "publish_date": datetime(2008, 1, 1),
                "total_copies": 6,
                "description": "雨果奖获奖作品，中国科幻小说代表作"
            },
            {
                "title": "JavaScript高级程序设计",
                "author": "Nicholas C. Zakas",
                "isbn": "9787115275790",
                "category": "计算机科学",
                "publisher": "人民邮电出版社",
                "publish_date": datetime(2012, 3, 1),
                "total_copies": 4,
                "description": "前端开发必读的JavaScript教程"
            }
        ]
        
        # 创建图书记录
        for book_data in sample_books:
            book = Book(
                title=book_data["title"],
                author=book_data["author"],
                isbn=book_data["isbn"],
                category=book_data["category"],
                publisher=book_data["publisher"],
                publish_date=book_data["publish_date"],
                total_copies=book_data["total_copies"],
                available_copies=book_data["total_copies"],
                description=book_data["description"]
            )
            db.add(book)
        
        db.commit()
        print(f"成功创建 {len(sample_books)} 本示例图书")
        
    except Exception as e:
        print(f"创建示例图书失败: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_students():
    """创建示例学生用户"""
    db = SessionLocal()
    try:
        # 检查是否已有学生用户
        student_count = db.query(User).filter(User.is_admin == False).count()
        if student_count > 0:
            print("学生用户已存在")
            return
        
        # 示例学生数据
        sample_students = [
            {
                "username": "student001",
                "email": "student001@university.edu",
                "password": "student123",
                "full_name": "张三",
                "student_id": "2023001"
            },
            {
                "username": "student002",
                "email": "student002@university.edu",
                "password": "student123",
                "full_name": "李四",
                "student_id": "2023002"
            },
            {
                "username": "student003",
                "email": "student003@university.edu",
                "password": "student123",
                "full_name": "王五",
                "student_id": "2023003"
            }
        ]
        
        # 创建学生用户
        for student_data in sample_students:
            student = User(
                username=student_data["username"],
                email=student_data["email"],
                hashed_password=get_password_hash(student_data["password"]),
                full_name=student_data["full_name"],
                student_id=student_data["student_id"],
                is_admin=False,
                is_active=True
            )
            db.add(student)
        
        db.commit()
        print(f"成功创建 {len(sample_students)} 个示例学生用户")
        print("学生登录信息:")
        for student in sample_students:
            print(f"  用户名: {student['username']}, 密码: {student['password']}")
        
    except Exception as e:
        print(f"创建示例学生用户失败: {e}")
        db.rollback()
    finally:
        db.close()

# ------------------ 随机数据生成功能 ------------------

def _random_isbn(existing_isbns: set[str]) -> str:
    """生成不重复的伪ISBN（13位数字，非真实校验）。"""
    while True:
        isbn = ''.join(random.choices(string.digits, k=13))
        if isbn not in existing_isbns:
            existing_isbns.add(isbn)
            return isbn

def _random_choice_weighted(items: list[str]) -> str:
    return random.choice(items)

def generate_random_books(count: int = 20):
    """随机生成图书数据。"""
    if count <= 0:
        print("随机图书数量需大于0，已跳过")
        return
    db = SessionLocal()
    try:
        categories = [
            "计算机科学", "人工智能", "文学", "历史", "经济学", "哲学", "心理学", "教育", "艺术", "科幻小说"
        ]
        publishers = [
            "人民邮电出版社", "机械工业出版社", "中信出版社", "清华大学出版社", "北京大学出版社", "上海译文出版社"
        ]
        author_first = ["张", "李", "王", "刘", "陈", "杨", "赵", "黄", "周", "吴"]
        author_last = ["伟", "芳", "娜", "敏", "静", "刚", "磊", "军", "洋", "超"]
        title_prefix = ["入门", "精要", "实战", "指南", "原理", "案例", "从零开始", "快速上手", "进阶", "大全"]
        title_subject = [
            "Python", "JavaScript", "数据结构", "算法", "机器学习", "深度学习", "数据库", "网络", "操作系统", "编译原理",
            "文学赏析", "世界历史", "经济学", "心理学", "摄影", "绘画", "写作", "演讲", "科幻作品"
        ]

        # 收集已有ISBN，避免重复
        existing_isbns = {b.isbn for b in db.query(Book.isbn).all() if b.isbn}

        created = 0
        for _ in range(count):
            author = random.choice(author_first) + random.choice(author_last)
            subject = random.choice(title_subject)
            title = f"{subject}{random.choice(title_prefix)}"
            category = random.choice(categories)
            publisher = random.choice(publishers)
            publish_date = datetime(
                year=random.randint(2000, datetime.now().year),
                month=random.randint(1, 12),
                day=random.randint(1, 28)
            )
            total_copies = random.randint(1, 8)
            isbn = _random_isbn(existing_isbns)

            book = Book(
                title=title,
                author=author,
                isbn=isbn,
                category=category,
                publisher=publisher,
                publish_date=publish_date,
                total_copies=total_copies,
                available_copies=total_copies,
                description=f"{subject}相关内容，适合{random.choice(['初学者','进阶读者','自学者'])}。"
            )
            db.add(book)
            created += 1

        db.commit()
        print(f"随机创建图书 {created} 本")
    except Exception as e:
        print(f"随机创建图书失败: {e}")
        db.rollback()
    finally:
        db.close()

def generate_random_students(count: int = 30):
    """随机生成学生用户。"""
    if count <= 0:
        print("随机学生数量需大于0，已跳过")
        return
    db = SessionLocal()
    try:
        # 现有用户名/学号集合
        existing_usernames = {u.username for u in db.query(User.username).all()}
        existing_student_ids = {u.student_id for u in db.query(User.student_id).all() if u.student_id}

        family_names = ["赵","钱","孙","李","周","吴","郑","王","冯","陈","褚","卫","蒋","沈","韩","杨","朱","秦","尤","许"]
        given_names = ["伟","芳","娜","敏","静","杰","磊","军","勇","艳","超","涛","明","丽","强","霞","平","刚","鹏","华"]

        created = 0
        for i in range(count):
            # 生成不重复用户名
            while True:
                username = "stu" + ''.join(random.choices(string.digits, k=6))
                if username not in existing_usernames:
                    existing_usernames.add(username)
                    break
            # 生成不重复学号
            while True:
                student_id = '2023' + ''.join(random.choices(string.digits, k=4))
                if student_id not in existing_student_ids:
                    existing_student_ids.add(student_id)
                    break

            full_name = random.choice(family_names) + random.choice(given_names)
            email = f"{username}@university.edu"
            password_hash = get_password_hash("student123")

            user = User(
                username=username,
                email=email,
                hashed_password=password_hash,
                full_name=full_name,
                student_id=student_id,
                is_admin=False,
                is_active=True
            )
            db.add(user)
            created += 1

        db.commit()
        print(f"随机创建学生用户 {created} 个（默认密码: student123）")
    except Exception as e:
        print(f"随机创建学生失败: {e}")
        db.rollback()
    finally:
        db.close()

def generate_random_borrows(count: int = 50, overdue_ratio: float = 0.25):
    """随机生成借阅记录，自动维护库存，可包含部分逾期记录。"""
    if count <= 0:
        print("随机借阅数量需大于0，已跳过")
        return
    db = SessionLocal()
    try:
        users: list[User] = db.query(User).filter(User.is_active == True, User.is_admin == False).all()
        books: list[Book] = db.query(Book).filter(Book.is_active == True).all()
        if not users or not books:
            print("用户或图书数据不足，无法生成借阅记录")
            return

        created = 0
        attempts = 0
        max_attempts = count * 5

        while created < count and attempts < max_attempts:
            attempts += 1
            user = random.choice(users)
            # 选择仍有库存的图书
            candidates = [b for b in books if b.available_copies > 0]
            if not candidates:
                break
            book = random.choice(candidates)

            # 随机借阅日期：过去180天内
            borrow_date = datetime.utcnow() - timedelta(days=random.randint(0, 180))
            # 借期：14-45天
            loan_days = random.randint(14, 45)
            due_date = borrow_date + timedelta(days=loan_days)

            is_returned = random.random() < 0.6  # 60% 已归还
            return_date = None
            is_overdue = False
            fine_amount = 0

            if is_returned:
                # 返回日期在借期内或稍微逾期
                delta = random.randint(-3, 10)
                return_date = due_date + timedelta(days=max(delta, 0))
                if return_date > due_date:
                    is_overdue = True
                    fine_days = (return_date - due_date).days
                    fine_amount = max(fine_days, 0) * 100
            else:
                # 未归还，部分设置为逾期
                if random.random() < overdue_ratio:
                    # 让其确实逾期
                    due_date = min(due_date, datetime.utcnow() - timedelta(days=random.randint(1, 20)))
                    is_overdue = True

            record = BorrowRecord(
                user_id=user.id,
                book_id=book.id,
                borrow_date=borrow_date,
                due_date=due_date,
                return_date=return_date,
                is_returned=is_returned,
                is_overdue=is_overdue,
                fine_amount=fine_amount,
            )
            db.add(record)

            # 更新库存
            if is_returned:
                # 借出再归还，对当前库存无影响
                pass
            else:
                book.available_copies -= 1
                if book.available_copies < 0:
                    book.available_copies = 0

            created += 1

        db.commit()
        print(f"随机创建借阅记录 {created} 条")
    except Exception as e:
        print(f"随机创建借阅记录失败: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    """主函数与命令行入口"""
    parser = argparse.ArgumentParser(description="图书管理系统数据初始化/随机数据生成")
    parser.add_argument("--init", action="store_true", help="执行基础初始化（表、管理员、示例图书与学生）")
    parser.add_argument("--random-books", type=int, default=0, help="随机生成N本图书")
    parser.add_argument("--random-students", type=int, default=0, help="随机生成N个学生")
    parser.add_argument("--random-borrows", type=int, default=0, help="随机生成N条借阅记录")
    parser.add_argument("--overdue-ratio", type=float, default=0.25, help="随机借阅中逾期比例(0-1)")
    args = parser.parse_args()

    if not any([args.init, args.random_books, args.random_students, args.random_borrows]):
        print("未提供参数，执行默认初始化方案。等同于: --init")
        args.init = True

    if args.init:
        print("正在初始化图书管理系统...")
        print("1. 创建数据库表...")
        create_tables()
        print("2. 创建管理员用户...")
        create_admin_user()
        print("3. 创建示例图书...")
        create_sample_books()
        print("4. 创建示例学生用户...")
        create_sample_students()
        print("基础初始化完成。\n")

    if args.random_books and args.random_books > 0:
        generate_random_books(args.random_books)
    if args.random_students and args.random_students > 0:
        generate_random_students(args.random_students)
    if args.random_borrows and args.random_borrows > 0:
        generate_random_borrows(args.random_borrows, overdue_ratio=max(0.0, min(1.0, args.overdue_ratio)))

    print("\n操作完成！")
    print("默认账户信息:")
    print("管理员: admin / admin123")
    print("示例学生: student001 / student123 等")
    print("\n示例用法:")
    print("  python init_data.py --init")
    print("  python init_data.py --random-books 50")
    print("  python init_data.py --random-students 100")
    print("  python init_data.py --random-borrows 200 --overdue-ratio 0.3")

if __name__ == "__main__":
    main()
