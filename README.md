# 抽象文案与配图生成器

一个基于AI的抽象文案和配图生成系统，可以根据基础词汇自动生成创意文案和相应的图像。

## 功能特点

- **智能文案生成**: 使用Claude API将基础词汇转换为抽象、富有创意的文案
- **自动配图生成**: 基于生成的文案自动创建配图（支持DALL-E和Stable Diffusion）
- **模块化设计**: 各组件可独立启用/禁用，便于定制
- **现代化界面**: 响应式Web界面，友好的用户体验
- **可扩展架构**: 支持多种AI服务和存储后端

## 技术栈

### 后端
- **框架**: FastAPI (Python)
- **AI服务**: Claude API (文案生成), DALL-E/Stable Diffusion (图像生成)
- **数据库**: PostgreSQL / SQLite
- **任务队列**: Celery + Redis
- **ORM**: SQLAlchemy + Alembic

### 前端
- **框架**: React + TypeScript
- **样式**: Tailwind CSS
- **构建工具**: Vite

### 部署
- **容器化**: Docker + Docker Compose
- **编排**: 可选Kubernetes

## 快速开始

### 环境要求
- Python 3.9+
- Node.js 16+
- Docker (可选)
- PostgreSQL (可选，默认使用SQLite)

### 安装步骤

1. **克隆仓库**
   ```bash
   git clone <repository-url>
   cd abstract-copywriting-generator
   ```

2. **配置后端**
   ```bash
   cd backend
   cp .env.example .env
   # 编辑 .env 文件，设置API密钥等配置
   ```

3. **安装Python依赖**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -e ".[dev]"
   ```

4. **安装前端依赖**
   ```bash
   cd ../frontend
   npm install
   ```

5. **启动服务**
   ```bash
   # 启动后端
   cd ../backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

   # 启动前端（新终端）
   cd ../frontend
   npm run dev
   ```

6. **访问应用**
   - 前端: http://localhost:3000
   - API文档: http://localhost:8000/docs

### Docker部署
```bash
docker-compose up -d
```

## 配置说明

通过环境变量控制功能模块：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `ENABLE_DATABASE` | 启用数据库 | `true` |
| `ENABLE_CACHE` | 启用Redis缓存 | `true` |
| `AI_PROVIDER` | AI服务提供商 | `claude` |
| `IMAGE_GENERATOR` | 图像生成器 | `dalle` |
| `STORAGE_TYPE` | 存储类型 | `local` |

## 项目结构

```
abstract-copywriting-generator/
├── backend/                    # Python后端
│   ├── app/
│   │   ├── api/               # API端点
│   │   ├── agents/            # Agent工作流
│   │   ├── services/          # 业务服务
│   │   ├── models/            # 数据模型
│   │   └── core/              # 核心配置
│   ├── tests/                 # 测试
│   └── requirements.txt       # 依赖列表
├── frontend/                  # 前端应用
│   ├── src/
│   │   ├── components/        # React组件
│   │   ├── pages/            # 页面组件
│   │   └── services/         # API客户端
│   └── package.json          # 前端依赖
└── docker-compose.yml        # Docker配置
```

## API文档

启动服务后，访问 http://localhost:8000/docs 查看完整的API文档。

主要API端点：
- `POST /api/generate` - 生成文案和图像
- `GET /api/history` - 获取生成历史
- `GET /api/health` - 健康检查

## 开发指南

### 代码规范
- 使用Black进行代码格式化
- 使用isort进行导入排序
- 遵循PEP 8规范

### 运行测试
```bash
cd backend
pytest
```

### 数据库迁移
```bash
cd backend
alembic revision --autogenerate -m "迁移描述"
alembic upgrade head
```

## 许可证

MIT

## 贡献

欢迎提交Issue和Pull Request。

## 支持

如有问题，请查看 [Issue Tracker](https://github.com/yourusername/abstract-copywriting-generator/issues)。