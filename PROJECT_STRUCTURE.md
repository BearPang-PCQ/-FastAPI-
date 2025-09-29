# 项目结构说明

```
学生图书管理系统/
├── main.py                 # 主应用文件，FastAPI应用入口
├── database.py             # 数据库配置和连接
├── models.py               # SQLAlchemy数据模型
├── schemas.py              # Pydantic数据验证模式
├── auth.py                 # 认证和授权模块
├── init_data.py            # 初始化数据脚本
├── run.py                  # 启动脚本
├── test_api.py             # API测试脚本
├── requirements.txt        # Python依赖包
├── README.md               # 项目说明文档
├── PROJECT_STRUCTURE.md    # 项目结构说明
├── install.bat             # Windows安装脚本
├── install.sh              # Linux/Mac安装脚本
└── routers/                # 路由模块目录
    ├── __init__.py         # 路由包初始化
    ├── users.py            # 用户管理路由
    ├── books.py            # 图书管理路由
    ├── borrows.py          # 借阅管理路由
    ├── search.py           # 搜索功能路由
    └── statistics.py       # 统计报表路由
```

## 核心模块说明

### 1. 主应用层 (main.py)
- FastAPI应用实例
- 路由注册
- 中间件配置
- 启动配置

### 2. 数据层
- **database.py**: 数据库连接和会话管理
- **models.py**: 数据表结构定义
- **schemas.py**: API数据验证和序列化

### 3. 业务逻辑层
- **auth.py**: 用户认证和权限管理
- **routers/**: 各功能模块的API路由

### 4. 功能模块

#### 用户管理 (routers/users.py)
- 用户注册/登录
- 用户信息管理
- 权限控制

#### 图书管理 (routers/books.py)
- 图书增删改查
- 库存管理
- 分类管理

#### 借阅管理 (routers/borrows.py)
- 借书/还书
- 续借功能
- 逾期处理

#### 搜索功能 (routers/search.py)
- 多条件搜索
- 分类浏览
- 推荐系统

#### 统计报表 (routers/statistics.py)
- 数据统计
- 报表生成
- 趋势分析

## 数据流说明

```
用户请求 → FastAPI路由 → 业务逻辑处理 → 数据库操作 → 返回响应
    ↓
认证验证 → 权限检查 → 数据验证 → ORM操作 → 数据序列化
```

## 技术架构

```
┌─────────────────┐
│   前端界面      │  (可扩展)
└─────────────────┘
         │
┌─────────────────┐
│   FastAPI API   │  (RESTful接口)
└─────────────────┘
         │
┌─────────────────┐
│   业务逻辑层    │  (路由处理)
└─────────────────┘
         │
┌─────────────────┐
│   数据访问层    │  (SQLAlchemy ORM)
└─────────────────┘
         │
┌─────────────────┐
│   SQLite数据库  │  (数据存储)
└─────────────────┘
```

## 开发建议

1. **初学者友好**: 代码结构清晰，注释详细
2. **模块化设计**: 各功能模块独立，易于维护
3. **错误处理**: 完善的异常处理机制
4. **数据验证**: 使用Pydantic进行数据验证
5. **安全性**: JWT认证，密码加密
6. **可扩展性**: 易于添加新功能模块

## 学习路径

1. 先理解数据模型 (models.py, schemas.py)
2. 学习数据库操作 (database.py)
3. 理解认证机制 (auth.py)
4. 学习API路由设计 (routers/)
5. 掌握FastAPI框架特性 (main.py)
6. 实践部署和测试 (run.py, test_api.py)
