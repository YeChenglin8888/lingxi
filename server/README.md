# 灵犀古籍AI Server

## 项目结构

```
server/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置管理
│   ├── database.py          # MySQL 连接
│   ├── auth.py              # JWT 认证
│   ├── agent.py             # LangGraph Agent
│   ├── embedding.py         # Embedding 服务
│   ├── vector_search.py     # 向量检索
│   ├── models/              # 数据模型
│   │   └── models.py        # User, Profile, ChatSession
│   ├── routers/             # API 路由
│   │   ├── auth.py          # /auth 微信登录
│   │   ├── profiles.py      # /profiles 档案管理
│   │   ├── bazi.py          # /bazi 排盘计算
│   │   └── chat.py          # /chat 对话
│   └── services/            # 核心服务
│       ├── bazi_calculator.py  # 八字排盘算法
│       ├── calendar_converter.py # 公历农历转换
│       └── solar_time.py       # 真太阳时校正
├── docker-compose.yml       # Milvus 部署
├── requirements.txt
├── .env
└── .env.example
```

## 快速启动

### 1. 安装依赖

```bash
cd server
pip install -r requirements.txt
```

### 2. 配置环境

复制 `.env.example` 为 `.env`，填写必要配置：

```bash
# 必填
LLM_API_KEY=sk-your-key        # 百炼 API Key
MYSQL_PASSWORD=your_password   # MySQL 密码

# 可选（有默认值）
VECTOR_MODE=local              # local 或 milvus
JWT_SECRET=your-secret-key
```

### 3. 初始化数据库

确保 MySQL 已启动，创建数据库：

```sql
CREATE DATABASE lingxi_bazi CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. 启动服务

```bash
python -m uvicorn app.main:app --reload --port 8000
```

## API 接口

### 认证模块 `/auth`

| 接口 | 方法 | 说明 |
|------|------|------|
| `/auth/login/wechat` | POST | 微信小程序登录 |
| `/auth/login/dev` | POST | 开发环境登录（生成测试用户）|
| `/auth/me` | GET | 获取当前用户信息 |

### 档案管理 `/profiles`

| 接口 | 方法 | 说明 |
|------|------|------|
| `/profiles` | POST | 创建档案 |
| `/profiles` | GET | 档案列表 |
| `/profiles/{id}` | GET | 档案详情 |
| `/profiles/{id}` | PUT | 更新档案 |
| `/profiles/{id}` | DELETE | 删除档案 |

### 八字排盘 `/bazi`

| 接口 | 方法 | 说明 |
|------|------|------|
| `/bazi/calculate` | POST | 计算八字（传参数）|
| `/bazi/calculate/profile/{id}` | POST | 根据档案计算 |

### 对话模块 `/chat`

| 接口 | 方法 | 说明 |
|------|------|------|
| `/chat/sessions` | POST | 创建会话 |
| `/chat/sessions` | GET | 会话列表 |
| `/chat` | POST | 普通对话 |
| `/chat/stream` | POST | 流式对话(SSE) |

## 排盘算法说明

### 功能

- **四柱八字计算**：年柱、月柱、日柱、时柱
- **真太阳时校正**：根据经纬度调整时辰
- **公历农历转换**：支持农历输入
- **十神配置**：自动计算日主与其他干支的十神关系
- **大运流年**：计算大运周期和流年信息

### 依赖

使用 `lunar_python` 库实现历法计算：

```python
from app.services.bazi_calculator import bazi_calculator

result = bazi_calculator.calculate(
    year=1990,
    month=6,
    day=15,
    hour=12,
    minute=30,
    longitude=116.4,  # 北京
    latitude=39.9,
    gender="男"
)
```

## 向量存储模式

### Local 模式（默认）

- 加载 `data/embeddings_v2` 本地数据
- 使用 `BAAI/bge-small-zh-v1.5` 模型
- 无需额外服务，适合开发测试

### Milvus 模式

```bash
# 启动 Milvus
docker-compose up -d

# 修改 .env
VECTOR_MODE=milvus
```

## 数据库表结构

### users（用户表）
- id, openid, nickname, avatar_url, created_at

### profiles（档案表）
- id, user_id, name, gender, birth_*, bazi_cache

### chat_sessions（会话表）
- id, session_id, user_id, profile_id, last_query

### chat_messages（消息表）
- id, session_id, role, content, references

## 开发指南

### 认证流程

1. 微信登录获取 `code`
2. 调用 `/auth/login/wechat` 换取 `token`
3. 后续请求携带 `Authorization: Bearer {token}`

### 测试账号

开发环境可调用 `/auth/login/dev` 自动创建测试用户。

## 下一步

- [ ] Redis 缓存
- [ ] 安全过滤
- [ ] 测试用例
- [ ] 报告生成