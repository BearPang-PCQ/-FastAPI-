"""
启动脚本
提供多种启动方式
"""

import uvicorn
import sys
import os

def run_dev():
    """开发模式启动"""
    print("启动开发服务器...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

def run_prod():
    """生产模式启动"""
    print("启动生产服务器...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        workers=4,
        log_level="warning"
    )

def init_data():
    """初始化数据"""
    print("初始化数据库和示例数据...")
    os.system("python init_data.py")

def show_help():
    """显示帮助信息"""
    print("""
学生图书管理系统启动脚本

使用方法:
    python run.py [命令]

命令:
    dev      - 开发模式启动 (默认)
    prod     - 生产模式启动
    init     - 初始化数据库和示例数据
    help     - 显示此帮助信息

示例:
    python run.py dev     # 开发模式
    python run.py init    # 初始化数据
    python run.py prod    # 生产模式
    """)

def main():
    """主函数"""
    if len(sys.argv) < 2:
        command = "dev"
    else:
        command = sys.argv[1].lower()
    
    if command == "dev":
        run_dev()
    elif command == "prod":
        run_prod()
    elif command == "init":
        init_data()
    elif command == "help":
        show_help()
    else:
        print(f"未知命令: {command}")
        show_help()

if __name__ == "__main__":
    main()
