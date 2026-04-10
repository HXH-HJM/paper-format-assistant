# 论文格式助手 - 原文档保护机制

## 项目概述

这是一个完整的论文格式助手网站，实现了**原文档内容保护功能**，确保格式化操作不会影响用户的原始文档。

## 核心特性

- **原文档保护**：上传的文档保存在 `uploads/` 目录，格式化操作只在内存中进行，原文档绝对不被修改
- **双预览对比**：同时显示原文档和格式化后的文档，方便用户对比效果
- **异步任务处理**：使用 FastAPI BackgroundTasks 处理格式化任务，不阻塞主线程
- **完整格式化规则**：支持字体、段落、页面布局等多种格式化选项

## 技术栈

### 后端
- **FastAPI** - 现代 Python Web 框架
- **python-docx** - Word 文档处理
- **Pydantic** - 数据验证

### 前端
- **Vue 3** - 渐进式 JavaScript 框架
- **Element Plus** - UI 组件库
- **docx-preview** - Word 文档预览
- **Axios** - HTTP 客户端

## 项目结构

```
paper-format/
├── app/                          # 后端应用
│   ├── main.py                   # FastAPI 主应用
│   ├── config.py                 # 配置文件
│   ├── models.py                 # 数据模型
│   ├── routers/                  # API 路由
│   │   ├── upload.py            # 文件上传
│   │   ├── format.py            # 格式化任务
│   │   └── download.py          # 文件下载
│   ├── services/                 # 业务服务
│   │   ├── file_storage.py      # 文件存储（核心保护机制）
│   │   └── document_formatter.py # 文档格式化
│   └── utils/                    # 工具函数
│       └── security.py          # 安全工具
├── frontend/                    # 前端应用
│   ├── src/
│   │   ├── App.vue              # 主组件
│   │   └── main.ts              # 入口文件
│   ├── package.json
│   └── vite.config.ts
├── uploads/                      # 原文档存储（只写不删）
├── outputs/                      # 格式化结果存储
├── demo.py                       # 演示脚本
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── docker-compose.prod.yml
```

## 原文档保护机制详解

### 设计原则

1. **只读原文档**：上传后的文档保存在 `uploads/` 目录，所有操作只读不写
2. **内存中处理**：使用 `python-docx` 读取文档后在内存中执行格式化
3. **新文件输出**：格式化结果保存到 `outputs/` 目录，与原文档完全分离
4. **UUID 命名**：使用 UUID 生成唯一文件名，避免文件名冲突

### 核心代码

#### 文件存储服务 (`app/services/file_storage.py`)

```python
async def save_original_document(file, user_id):
    """保存原文档 - 只写不覆盖"""
    file_id = generate_file_id()  # UUID
    save_path = uploads_dir / f"{file_id}.docx"
    
    # 写入磁盘（绝对不修改）
    with open(save_path, "wb") as f:
        f.write(content)
    
    return file_id, str(save_path)
```

#### 文档格式化服务 (`app/services/document_formatter.py`)

```python
def format_document(self, original_file_path):
    """格式化文档 - 不修改原文件"""
    # 读取原文档（只读，原文件不变）
    doc = Document(original_file_path)
    
    # 在内存中处理格式化
    self._apply_formatting(doc)
    
    # 保存到内存缓冲区
    output_buffer = io.BytesIO()
    doc.save(output_buffer)
    
    # 返回 bytes（可保存到任意位置）
    return output_buffer.getvalue()
```

### 目录结构

```
storage/
├── uploads/                      # 原文档目录
│   ├── user_xxx/
│   │   └── original/
│   │       ├── abc123.docx      # 原文档（永远不修改）
│   │       └── def456.docx
│   └── anonymous/
│
└── outputs/                      # 格式化结果目录
    ├── user_xxx/
    │   └── formatted/
    │       ├── formatted_abc123.docx  # 新文件
    │       └── formatted_def456.docx
    └── anonymous/
```

## 快速开始

### 方式一：Docker Compose（推荐）

```bash
# 克隆项目
cd paper-format

# 启动所有服务
docker-compose up -d

# 访问应用
# 前端: http://localhost:3000
# 后端 API: http://localhost:8000
# API 文档: http://localhost:8000/docs
```

### 方式二：本地开发

#### 后端

```bash
# 进入后端目录
cd paper-format

# 安装依赖
pip install -r requirements.txt

# 启动后端
python -m uvicorn app.main:app --reload --port 8000
```

#### 前端

```bash
# 新开终端，进入前端目录
cd paper-format/frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 方式三：运行演示

```bash
cd paper-format
python demo.py
```

## API 接口

### 文件上传

```
POST /api/upload
- 上传原文档，返回文件ID和存储路径
- 原文档保存到 uploads/ 目录
```

### 文档格式化

```
POST /api/format/{file_id}
- 启动格式化任务
- 原文档不被修改，格式化结果保存到 outputs/

GET /api/task/{task_id}
- 查询任务状态
```

### 文件下载

```
GET /api/download/original/{file_id}
- 下载原文档（只读访问）

GET /api/download/formatted/{output_id}
- 下载格式化后的文档
```

## 前端使用说明

1. **上传文档**：拖拽或点击上传 .docx 文件
2. **配置规则**：设置字体、段落、页面等格式化规则
3. **开始格式化**：点击"开始格式化"按钮
4. **对比预览**：左侧显示原文档，右侧显示格式化结果
5. **下载结果**：格式化完成后可下载新文件，原文档保持不变

## 安全特性

- 原文档使用 UUID 命名，避免文件名冲突
- 文件存储在独立目录，与代码分离
- 支持用户隔离（通过 X-User-ID 头）
- 文件大小限制（默认 50MB）

## 扩展功能

### 添加 Celery 异步任务（生产环境）

```python
# requirements.txt 添加
celery==5.3.4
redis==5.0.1

# 任务函数
@celery_app.task
def format_document_task(original_path, format_rules, output_dir):
    """Celery 异步格式化任务"""
    formatter = DocumentFormatter(format_rules)
    result = formatter.format_document(original_path)
    # 保存到 output_dir
    return output_id
```

### 添加用户认证

```python
# 使用 JWT 认证
from fastapi import Security
from fastapi.security import HTTPBearer

security = HTTPBearer()

@router.post("/upload")
async def upload_document(
    file: UploadFile,
    token: str = Security(security)
):
    # 验证 token 获取 user_id
    user_id = verify_token(token)
    # 保存文件
    return await file_storage.save_original_document(file, user_id)
```

## 注意事项

1. **原文档保护**：所有上传的原文档都会被永久保存，不会被覆盖或删除
2. **清理策略**：定期清理 `outputs/` 目录中的过期文件
3. **存储配额**：可配置用户存储空间限制
4. **备份建议**：重要文档建议用户自行备份

## License

MIT License
