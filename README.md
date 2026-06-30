# HelloAgents 智能旅行助手

一个基于 **HelloAgents + FastAPI + Vue 3 + 高德地图 + DeepSeek** 的智能旅行规划项目。用户输入目的地、日期、偏好和预算后，系统会自动生成旅行计划，并展示每日行程、预算明细、天气信息和景点地图。

## 功能特性

- 智能生成多日旅行计划
- 支持目的地、日期、天数、预算、交通、住宿偏好配置
- 自动生成景点、餐饮、酒店和交通建议
- 展示预算明细
- 集成高德地图展示景点位置
- 支持行程编辑和导出
- 后端使用 FastAPI，前端使用 Vue 3 + Vite

## 技术栈

```text
后端：Python / FastAPI / HelloAgents / DeepSeek API
前端：Vue 3 / TypeScript / Vite / Ant Design Vue
地图：高德地图 Web 服务 API + Web端 JS API
```

## 项目结构

```text
helloagents-trip-planner/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── agents/          # 旅行规划 Agent
│   │   ├── api/             # API 路由
│   │   ├── compat/          # 本地兼容 MCPTool 实现
│   │   ├── models/          # 数据模型
│   │   └── services/        # 高德地图、LLM、Unsplash 服务
│   ├── requirements.txt
│   └── .env.example
├── frontend/                # Vue 前端
│   ├── src/
│   ├── package.json
│   └── .env.example
├── start_backend.ps1
├── start_frontend.ps1
└── README.md
```

## 环境要求

- Python 3.10+
- Node.js 16+
- npm
- DeepSeek API Key
- 高德地图 Web 服务 Key
- 高德地图 Web端 JS API Key

## 后端配置

进入后端目录：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

编辑 `backend/.env`：

```env
LLM_MODEL_ID=deepseek-chat
LLM_API_KEY=你的 DeepSeek API Key
LLM_BASE_URL=https://api.deepseek.com/v1

AMAP_API_KEY=你的高德 Web服务 Key

HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
LOG_LEVEL=INFO

UNSPLASH_ACCESS_KEY=
UNSPLASH_SECRET_KEY=
```

## 前端配置

进入前端目录：

```powershell
cd frontend
npm install
copy .env.example .env
```

编辑 `frontend/.env`：

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_AMAP_WEB_KEY=你的高德 Web服务 Key
VITE_AMAP_WEB_JS_KEY=你的高德 Web端 JS API Key
```

## 启动项目

启动后端：

```powershell
powershell -ExecutionPolicy Bypass -File .\start_backend.ps1
```

启动前端：

```powershell
powershell -ExecutionPolicy Bypass -File .\start_frontend.ps1
```

访问：

```text
前端页面：http://localhost:5173
后端文档：http://localhost:8000/docs
```

## API Key 说明

本项目不会提交真实 `.env` 文件。请在本地复制 `.env.example` 并填写自己的密钥。

必须配置：

- DeepSeek API Key
- 高德地图 Web 服务 Key
- 高德地图 Web端 JS API Key

可选配置：

- Unsplash Access Key，用于景点图片展示；不配置也不影响核心行程规划功能。

## 说明

原教程项目依赖的 `MCPTool` 在当前 PyPI 版本的 `hello-agents` 中不可直接导入，因此本项目增加了 `backend/app/compat/mcp_tool.py` 作为兼容实现，用高德 Web API 直接完成 POI 搜索、天气查询、地理编码和路线规划。

## 致谢

- [HelloAgents](https://github.com/datawhalechina/hello-agents)
- [高德开放平台](https://lbs.amap.com/)
- [DeepSeek](https://www.deepseek.com/)
- 
