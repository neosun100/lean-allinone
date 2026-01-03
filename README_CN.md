[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

# 🚀 Lean Engine All-in-One

[![Docker](https://img.shields.io/badge/Docker-neosun%2Flean-blue?logo=docker)](https://hub.docker.com/r/neosun/lean)
[![License](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)
[![GPU](https://img.shields.io/badge/GPU-NVIDIA-76B900?logo=nvidia)](https://developer.nvidia.com/cuda-toolkit)

**QuantConnect Lean 算法交易引擎一体化 Docker 镜像，支持 GPU 加速、现代化 Web UI、REST API 和 MCP 集成。**

## ✨ 功能特性

- 🎯 **GPU 自动选择** - 自动选择显存占用最低的 GPU
- 🌐 **现代化 Web UI** - 响应式设计，支持暗色模式和多语言 (中/英/日)
- 🔌 **REST API** - FastAPI 实现，Swagger 文档位于 `/docs`
- 🤖 **MCP 服务器** - Model Context Protocol，支持 AI 集成
- 📊 **实时监控** - 通过 WebSocket 实时查看 GPU 状态和回测进度
- 🐳 **一体化部署** - 单容器包含 nginx、API 和 MCP 服务

## 🚀 快速开始

```bash
docker run -d --gpus all \
  -p 8280:80 -p 8281:8000 -p 8282:8001 \
  --name lean-engine \
  neosun/lean:latest
```

访问地址：
- **Web UI**: http://localhost:8280
- **API 文档**: http://localhost:8281/docs
- **健康检查**: http://localhost:8281/health

## 📦 安装部署

### Docker Compose（推荐）

```yaml
services:
  lean:
    image: neosun/lean:latest
    container_name: lean-engine
    restart: unless-stopped
    ports:
      - "8280:80"      # Web UI
      - "8281:8000"    # REST API
      - "8282:8001"    # MCP 服务器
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

## ⚙️ 配置说明

| 环境变量 | 默认值 | 说明 |
|---------|--------|------|
| `MODE` | `all` | 服务模式：`ui`、`api`、`mcp`、`all` |
| `GPU_AUTO_SELECT` | `true` | 自动选择显存最低的 GPU |
| `API_HOST` | `0.0.0.0` | API 绑定地址 |
| `API_PORT` | `8000` | API 端口 |
| `MCP_HOST` | `0.0.0.0` | MCP 绑定地址 |
| `MCP_PORT` | `8001` | MCP 端口 |

## 🔌 API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/gpu/status` | GET | GPU 状态 |
| `/api/gpu/select` | POST | 选择 GPU |
| `/api/algorithms` | GET | 算法列表 |
| `/api/backtest` | POST | 运行回测 |
| `/api/jobs` | GET | 任务列表 |
| `/api/results/{id}` | GET | 获取结果 |
| `/ws` | WS | WebSocket 实时更新 |

## 🤖 MCP 工具

| 工具 | 说明 |
|------|------|
| `gpu_status` | 获取 GPU 信息 |
| `gpu_select` | 选择指定 GPU |
| `list_algorithms` | 列出可用算法 |
| `run_backtest` | 执行回测 |
| `get_results` | 获取回测结果 |

## 📁 项目结构

```
docker/
├── Dockerfile           # 多阶段构建
├── docker-compose.yml   # Compose 配置
├── nginx.conf           # 反向代理配置
├── supervisord.conf     # 进程管理
├── app/
│   ├── api_server.py    # FastAPI REST API
│   ├── mcp_server.py    # MCP 服务器
│   ├── gpu_manager.py   # GPU 自动选择
│   └── static/
│       └── index.html   # Web UI
└── .env.example         # 环境变量模板
```

## 🛠️ 技术栈

- **基础**: QuantConnect Lean 引擎
- **运行时**: Python 3.10+, .NET 6
- **API**: FastAPI, Uvicorn
- **GPU**: NVIDIA CUDA, pynvml
- **前端**: Tailwind CSS, Alpine.js
- **进程管理**: Supervisord, Nginx

## 📝 许可证

Apache 2.0 - 详见 [LICENSE](LICENSE)

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/lean-allinone&type=Date)](https://star-history.com/#neosun100/lean-allinone)

## 📱 关注公众号

![公众号](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)
