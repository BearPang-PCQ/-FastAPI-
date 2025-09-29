@echo off
echo 正在安装学生图书管理系统依赖包...
echo.

echo 1. 安装Python依赖包...
pip install -r requirements.txt

echo.
echo 2. 初始化数据库和示例数据...
python init_data.py

echo.
echo 3. 启动应用...
echo 安装完成！正在启动应用...
echo 访问地址: http://localhost:8000/docs
echo 管理员账户: admin / admin123
echo.

python main.py

pause
