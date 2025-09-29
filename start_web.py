"""
启动Web应用
同时启动FastAPI后端和提供Web界面
"""

import uvicorn
import webbrowser
import time
import threading
import os

def open_browser():
    """延迟打开浏览器"""
    time.sleep(2)  # 等待服务器启动
    webbrowser.open('http://localhost:8000')

def main():
    """主函数"""
    print("=" * 50)
    print("学生图书管理系统 - Web版本")
    print("=" * 50)
    print()
    
    # 检查静态文件是否存在
    if not os.path.exists("static/index.html"):
        print("错误: 找不到Web界面文件")
        print("请确保static目录下有index.html文件")
        return
    
    print("正在启动服务器...")
    print("Web界面地址: http://localhost:8000")
    print("API文档地址: http://localhost:8000/docs")
    print()
    print("默认账户:")
    print("  管理员: admin / admin123")
    print("  学生: student001 / student123")
    print()
    print("按 Ctrl+C 停止服务器")
    print("=" * 50)
    
    # 在新线程中打开浏览器
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # 启动FastAPI服务器
    try:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n服务器已停止")

if __name__ == "__main__":
    main()
