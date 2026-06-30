# GitHub 上传说明

这个目录是清理后的上传包，已经排除了：

- backend/.env 和 frontend/.env
- backend/.venv
- frontend/node_modules
- __pycache__、日志、IDE 缓存

## 本地重新运行

后端：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
# 编辑 .env，填写 DeepSeek 和高德地图 Key
```

前端：

```powershell
cd frontend
npm install
copy .env.example .env
# 编辑 .env，填写高德地图 Web/JS Key
```

启动：

```powershell
powershell -ExecutionPolicy Bypass -File .\start_backend.ps1
powershell -ExecutionPolicy Bypass -File .\start_frontend.ps1
```

访问：

- http://localhost:8000/docs
- http://localhost:5173

## 重要提醒

不要把真实 API Key 提交到 GitHub。只提交 .env.example。
