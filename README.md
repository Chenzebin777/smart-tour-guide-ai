# smart-tour-guide-ai

A5景区导览服务 AI 数字人项目

## 项目说明

这是一个基于 Python 标准库的景区导览服务系统，免安装额外依赖。包含：

- 首页数字人导览界面
- AI 对话聊天功能
- 景区智能问答功能
- 景点列表展示
- 路线推荐展示
- 后台资料管理页面
- 景区知识库数据存储
- 可直接复制运行的示例项目

## 目录结构

- `app.py`：Python 标准库后端服务入口，支持本地问答与外部 AI 服务配置
- `templates/index.html`：前端首页
- `templates/admin.html`：后台资料管理页面
- `static/css/style.css`：样式文件
- `static/js/main.js`：前端交互脚本
- `static/js/admin.js`：后台管理脚本
- `data/store.json`：景点、路线、知识库数据
- `requirements.txt`：无需安装依赖

## 运行方式

1. 运行服务：

```bash
python3 app.py
```

2. 打开浏览器访问：

- 首页：`http://127.0.0.1:5000/`
- 后台管理：`http://127.0.0.1:5000/admin`

## 功能说明

- 首页可查看景点列表、路线推荐、知识库问题答案。
- AI 对话功能支持与数字人自然聊天。
- 后台管理支持新增景点与知识库条目，并可删除已保存的数据。
- 数据存储在 `data/store.json` 中，服务启动时自动读取。
- 可选配置外部 AI 服务（例如千问、豆包、DeepSeek），没有配置时自动使用本地知识库回答。

## 可选外部 AI 配置

项目支持通过环境变量接入千问（Qianwen）、豆包（Doubao）或 DeepSeek 服务。优先顺序为：千问 -> 豆包 -> DeepSeek。

推荐方式：

1. 复制 `.env.example` 为 `.env`
2. 填写你的千问地址和密钥
3. 直接运行：

```bash
python3 app.py
```

程序会自动读取根目录下的 `.env` 文件，无需手动 source。
示例 `.env` 变量：

```bash
QIANWEN_API_URL=https://your-qianwen-endpoint
QIANWEN_API_KEY=your-qianwen-api-key
# 可选：如果你的千问服务要求显式模型名称
# QIANWEN_MODEL=your-model-name
```

如果你不使用 `.env` 文件，可以直接在 shell 中导出：

```bash
export QIANWEN_API_URL="https://your-qianwen-endpoint"
export QIANWEN_API_KEY="your-qianwen-api-key"
```

如果你有豆包或 DeepSeek 也可以配置：

```bash
export DOUBAO_API_URL="https://your-doubao-endpoint"
export DOUBAO_API_KEY="your-doubao-key"
```

```bash
export DEEPSEEK_API_URL="https://your-deepseek-endpoint"
export DEEPSEEK_API_KEY="your-deepseek-key"
```

系统会先尝试外部 AI 服务，若外部调用失败则自动回落到本地知识库回答。

## 数据接口

- `GET /api/attractions`：获取景点列表
- `POST /api/attractions`：新增景点
- `DELETE /api/attractions/<id>`：删除景点
- `GET /api/routes`：获取路线推荐
- `GET /api/knowledge`：获取知识库数据
- `POST /api/knowledge`：新增知识库条目
- `DELETE /api/knowledge/<id>`：删除知识库条目
- `POST /api/qa`：景区问答接口
