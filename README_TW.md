[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

# 🚀 Lean Engine All-in-One

[![Docker](https://img.shields.io/badge/Docker-neosun%2Flean-blue?logo=docker)](https://hub.docker.com/r/neosun/lean)
[![License](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)
[![GPU](https://img.shields.io/badge/GPU-NVIDIA-76B900?logo=nvidia)](https://developer.nvidia.com/cuda-toolkit)

**QuantConnect Lean 演算法交易引擎一體化 Docker 映像，支援 GPU 加速、現代化 Web UI、REST API 和 MCP 整合。**

## ✨ 功能特性

- 🎯 **GPU 自動選擇** - 自動選擇顯存佔用最低的 GPU
- 🌐 **現代化 Web UI** - 響應式設計，支援暗色模式和多語言 (中/英/日)
- 🔌 **REST API** - FastAPI 實現，Swagger 文檔位於 `/docs`
- 🤖 **MCP 伺服器** - Model Context Protocol，支援 AI 整合
- 📊 **即時監控** - 透過 WebSocket 即時查看 GPU 狀態和回測進度
- 🐳 **一體化部署** - 單容器包含 nginx、API 和 MCP 服務

## 🚀 快速開始

```bash
docker run -d --gpus all \
  -p 8280:80 -p 8281:8000 -p 8282:8001 \
  --name lean-engine \
  neosun/lean:latest
```

存取地址：
- **Web UI**: http://localhost:8280
- **API 文檔**: http://localhost:8281/docs
- **健康檢查**: http://localhost:8281/health

## 📦 安裝部署

### Docker Compose（推薦）

```yaml
services:
  lean:
    image: neosun/lean:latest
    container_name: lean-engine
    restart: unless-stopped
    ports:
      - "8280:80"      # Web UI
      - "8281:8000"    # REST API
      - "8282:8001"    # MCP 伺服器
    volumes:
      - ./data:/Lean/Data
      - ./results:/Lean/Results
      - ./algorithms:/Lean/Algorithms
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
```

```bash
docker compose up -d
```

## ⚙️ 配置說明

| 環境變數 | 預設值 | 說明 |
|---------|--------|------|
| `MODE` | `all` | 服務模式：`ui`、`api`、`mcp`、`all` |
| `GPU_AUTO_SELECT` | `true` | 自動選擇顯存最低的 GPU |
| `API_HOST` | `0.0.0.0` | API 綁定地址 |
| `API_PORT` | `8000` | API 連接埠 |
| `MCP_HOST` | `0.0.0.0` | MCP 綁定地址 |
| `MCP_PORT` | `8001` | MCP 連接埠 |

## 🔌 API 介面

| 介面 | 方法 | 說明 |
|------|------|------|
| `/health` | GET | 健康檢查 |
| `/api/gpu/status` | GET | GPU 狀態 |
| `/api/gpu/select` | POST | 選擇 GPU |
| `/api/algorithms` | GET | 演算法列表 |
| `/api/backtest` | POST | 執行回測 |
| `/api/jobs` | GET | 任務列表 |
| `/api/results/{id}` | GET | 取得結果 |
| `/ws` | WS | WebSocket 即時更新 |

## 🤖 MCP 工具

| 工具 | 說明 |
|------|------|
| `gpu_status` | 取得 GPU 資訊 |
| `gpu_select` | 選擇指定 GPU |
| `list_algorithms` | 列出可用演算法 |
| `run_backtest` | 執行回測 |
| `get_results` | 取得回測結果 |

## 📁 專案結構

```
docker/
├── Dockerfile           # 多階段建構
├── docker-compose.yml   # Compose 配置
├── nginx.conf           # 反向代理配置
├── supervisord.conf     # 程序管理
├── app/
│   ├── api_server.py    # FastAPI REST API
│   ├── mcp_server.py    # MCP 伺服器
│   ├── gpu_manager.py   # GPU 自動選擇
│   └── static/
│       └── index.html   # Web UI
└── .env.example         # 環境變數範本
```

## 🛠️ 技術棧

- **基礎**: QuantConnect Lean 引擎
- **執行環境**: Python 3.10+, .NET 6
- **API**: FastAPI, Uvicorn
- **GPU**: NVIDIA CUDA, pynvml
- **前端**: Tailwind CSS, Alpine.js
- **程序管理**: Supervisord, Nginx

## 📝 授權條款

Apache 2.0 - 詳見 [LICENSE](LICENSE)

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/lean-allinone&type=Date)](https://star-history.com/#neosun100/lean-allinone)

## 📱 關注公眾號

![公眾號](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)
