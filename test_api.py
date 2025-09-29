"""
API测试脚本
用于测试系统的基本功能
"""

import requests
import json
from datetime import datetime, timedelta

# API基础URL
BASE_URL = "http://localhost:8000"

def test_health():
    """测试健康检查"""
    print("测试健康检查...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    print()

def test_register():
    """测试用户注册"""
    print("测试用户注册...")
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "test123",
        "full_name": "测试用户",
        "student_id": "2023999"
    }
    
    response = requests.post(f"{BASE_URL}/api/users/register", json=user_data)
    print(f"状态码: {response.status_code}")
    if response.status_code == 201:
        print("注册成功!")
        print(f"用户信息: {response.json()}")
    else:
        print(f"注册失败: {response.json()}")
    print()

def test_login():
    """测试用户登录"""
    print("测试用户登录...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    response = requests.post(f"{BASE_URL}/api/users/login", json=login_data)
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        print("登录成功!")
        token_data = response.json()
        print(f"令牌: {token_data['access_token'][:20]}...")
        return token_data['access_token']
    else:
        print(f"登录失败: {response.json()}")
        return None

def test_get_books(token):
    """测试获取图书列表"""
    print("测试获取图书列表...")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    
    response = requests.get(f"{BASE_URL}/api/books/", headers=headers)
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        books = response.json()
        print(f"获取到 {len(books)} 本图书")
        if books:
            print(f"第一本书: {books[0]['title']} - {books[0]['author']}")
    else:
        print(f"获取图书失败: {response.json()}")
    print()

def test_search_books():
    """测试搜索图书"""
    print("测试搜索图书...")
    search_data = {
        "keyword": "Python",
        "search_type": "title"
    }
    
    response = requests.post(f"{BASE_URL}/api/search/books", json=search_data)
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"搜索到 {result['total']} 本相关图书")
        for book in result['books'][:3]:  # 显示前3本
            print(f"  - {book['title']} - {book['author']}")
    else:
        print(f"搜索失败: {response.json()}")
    print()

def test_borrow_book(token):
    """测试借书"""
    if not token:
        print("跳过借书测试（需要登录）")
        return
    
    print("测试借书...")
    headers = {"Authorization": f"Bearer {token}"}
    
    # 先获取一本可借的图书
    books_response = requests.get(f"{BASE_URL}/api/books/", headers=headers)
    if books_response.status_code == 200:
        books = books_response.json()
        available_books = [book for book in books if book['available_copies'] > 0]
        
        if available_books:
            book_id = available_books[0]['id']
            borrow_data = {
                "book_id": book_id,
                "due_date": (datetime.now() + timedelta(days=30)).isoformat()
            }
            
            response = requests.post(f"{BASE_URL}/api/borrows/borrow", json=borrow_data, headers=headers)
            print(f"状态码: {response.status_code}")
            if response.status_code == 201:
                print("借书成功!")
                print(f"借阅记录: {response.json()}")
            else:
                print(f"借书失败: {response.json()}")
        else:
            print("没有可借的图书")
    print()

def test_statistics(token):
    """测试统计功能"""
    if not token:
        print("跳过统计测试（需要管理员权限）")
        return
    
    print("测试统计功能...")
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.get(f"{BASE_URL}/api/statistics/overview", headers=headers)
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        stats = response.json()
        print("系统统计信息:")
        print(f"  总图书数: {stats['total_books']}")
        print(f"  总用户数: {stats['total_users']}")
        print(f"  总借阅数: {stats['total_borrows']}")
        print(f"  逾期图书: {stats['overdue_books']}")
    else:
        print(f"获取统计信息失败: {response.json()}")
    print()

def main():
    """主测试函数"""
    print("=" * 50)
    print("学生图书管理系统 API 测试")
    print("=" * 50)
    print()
    
    try:
        # 测试基本功能
        test_health()
        
        # 测试用户功能
        test_register()
        token = test_login()
        
        # 测试图书功能
        test_get_books(token)
        test_search_books()
        
        # 测试借阅功能
        test_borrow_book(token)
        
        # 测试统计功能
        test_statistics(token)
        
        print("=" * 50)
        print("测试完成！")
        print("=" * 50)
        
    except requests.exceptions.ConnectionError:
        print("错误: 无法连接到服务器")
        print("请确保应用正在运行: python main.py")
    except Exception as e:
        print(f"测试过程中出现错误: {e}")

if __name__ == "__main__":
    main()
