# 学生图书管理系统

一个基于FastAPI开发的简单易用的图书借阅管理系统，适合初学者学习和使用。

## 功能特性

### 核心功能模块

#### 用户管理
- 学生注册、登录
- 管理员账号管理
- 用户信息修改
- 账户状态管理

#### 图书管理
- 图书信息录入（书名、作者、ISBN、分类、数量等）
- 图书查询与修改
- 图书下架
- 库存管理

#### 借阅管理
- 借书登记
- 还书登记
- 续借功能
- 逾期提醒
- 罚金计算

#### 检索功能
- 按书名/作者/ISBN/分类搜索
- 分类浏览
- 热门图书推荐
- 相似图书推荐

#### 统计与报表
- 图书借阅排行榜
- 逾期统计
- 库存统计
- 用户统计
- 月度报告

## 技术栈

### 后端
- **框架**: FastAPI
- **数据库**: SQLite (适合初学者)
- **ORM**: SQLAlchemy
- **认证**: JWT Token
- **密码加密**: bcrypt
- **数据验证**: Pydantic

### 前端
- **HTML5**: 语义化标签
- **CSS3**: 现代样式和响应式设计
- **JavaScript ES6+**: 模块化编程
- **Font Awesome**: 图标库
- **AJAX**: 异步数据交互

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动应用

```bash
python main.py
```

或者使用uvicorn：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. 访问应用

**Web界面（推荐）:**
```bash
python start_web.py
```
然后访问: http://localhost:8000

**API接口:**
- API文档: http://localhost:8000/docs
- 系统首页: http://localhost:8000
- 健康检查: http://localhost:8000/health

## API使用说明

### 认证

大部分API需要认证，请在请求头中添加：

```
Authorization: Bearer <your_token>
```

### 主要API端点

#### 用户管理
- `POST /api/users/register` - 用户注册
- `POST /api/users/login` - 用户登录
- `GET /api/users/me` - 获取当前用户信息
- `PUT /api/users/me` - 更新用户信息

#### 图书管理
- `GET /api/books/` - 获取图书列表
- `POST /api/books/` - 添加图书（管理员）
- `GET /api/books/{book_id}` - 获取图书详情
- `PUT /api/books/{book_id}` - 更新图书信息（管理员）

#### 借阅管理
- `POST /api/borrows/borrow` - 借书
- `POST /api/borrows/return` - 还书
- `GET /api/borrows/my-borrows` - 我的借阅记录
- `GET /api/borrows/overdue` - 逾期图书

#### 搜索功能
- `POST /api/search/books` - 高级搜索
- `GET /api/search/books/by-category/{category}` - 按分类浏览
- `GET /api/search/books/available` - 可借图书
- `GET /api/search/books/popular` - 热门图书

#### 统计报表
- `GET /api/statistics/overview` - 系统概览（管理员）
- `GET /api/statistics/borrow-ranking` - 借阅排行榜
- `GET /api/statistics/overdue-statistics` - 逾期统计
- `GET /api/statistics/inventory-statistics` - 库存统计

## 数据库结构

### 用户表 (users)
- id: 主键
- username: 用户名（唯一）
- email: 邮箱（唯一）
- hashed_password: 加密密码
- full_name: 真实姓名
- student_id: 学号（唯一）
- is_admin: 是否管理员
- is_active: 是否激活

### 图书表 (books)
- id: 主键
- title: 书名
- author: 作者
- isbn: ISBN号（唯一）
- category: 分类
- publisher: 出版社
- total_copies: 总册数
- available_copies: 可借册数
- is_active: 是否在架

### 借阅记录表 (borrow_records)
- id: 主键
- user_id: 用户ID（外键）
- book_id: 图书ID（外键）
- borrow_date: 借书日期
- due_date: 应还日期
- return_date: 实际还书日期
- is_returned: 是否已还
- is_overdue: 是否逾期
- fine_amount: 罚金

## 开发说明

### 项目结构
```
├── main.py              # 主应用文件
├── database.py          # 数据库配置
├── models.py            # 数据模型
├── schemas.py           # Pydantic模式
├── auth.py              # 认证模块
├── init_data.py         # 初始化数据
├── start_web.py         # Web启动脚本
├── run.py               # 普通启动脚本
├── test_api.py          # API测试脚本
├── requirements.txt     # 依赖包
├── static/              # Web界面文件
│   ├── index.html       # 主页面
│   ├── css/
│   │   └── style.css    # 样式文件
│   └── js/
│       ├── api.js       # API调用模块
│       └── app.js       # 应用逻辑
├── routers/             # 路由模块
│   ├── users.py         # 用户管理
│   ├── books.py         # 图书管理
│   ├── borrows.py       # 借阅管理
│   ├── search.py        # 搜索功能
│   └── statistics.py    # 统计报表
├── README.md            # 项目说明
└── WEB_GUIDE.md         # Web界面使用指南
```

### 代码特点
- 结构清晰，易于理解
- 详细的注释说明
- 完善的错误处理
- 规范的API设计
- 适合初学者学习

## 注意事项

1. 这是学习项目，生产环境使用需要加强安全性
2. 默认使用SQLite数据库，适合开发和小规模使用
3. JWT密钥需要更换为更安全的随机字符串
4. 建议添加更多的数据验证和错误处理

## 扩展功能建议

- 添加图书封面图片上传
- 实现邮件通知功能
- 添加图书推荐算法
- 实现移动端API
- 添加数据备份功能
- 实现更复杂的权限管理

## 许可证

MIT License
