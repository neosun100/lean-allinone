[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

# 🚀 Lean Engine All-in-One

[![Docker](https://img.shields.io/badge/Docker-neosun%2Flean-blue?logo=docker)](https://hub.docker.com/r/neosun/lean)
[![License](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)
[![GPU](https://img.shields.io/badge/GPU-NVIDIA-76B900?logo=nvidia)](https://developer.nvidia.com/cuda-toolkit)

**QuantConnect Lean アルゴリズム取引エンジンのオールインワン Docker イメージ。GPU サポート、モダン Web UI、REST API、MCP 統合を搭載。**

## ✨ 機能

- 🎯 **GPU 自動選択** - メモリ使用量が最も少ない GPU を自動選択
- 🌐 **モダン Web UI** - レスポンシブデザイン、ダークモード、多言語対応 (英/中/日)
- 🔌 **REST API** - FastAPI 実装、Swagger ドキュメントは `/docs`
- 🤖 **MCP サーバー** - Model Context Protocol、AI 統合対応
- 📊 **リアルタイム監視** - WebSocket で GPU 状態とバックテスト進捗を確認
- 🐳 **オールインワン** - nginx、API、MCP を単一コンテナで提供

## 🚀 クイックスタート

```bash
docker run -d --gpus all \
  -p 8280:80 -p 8281:8000 -p 8282:8001 \
  --name lean-engine \
  neosun/lean:latest
```

アクセス先：
- **Web UI**: http://localhost:8280
- **API ドキュメント**: http://localhost:8281/docs
- **ヘルスチェック**: http://localhost:8281/health

## 📦 インストール

### Docker Compose（推奨）

```yaml
services:
  lean:
    image: neosun/lean:latest
    container_name: lean-engine
    restart: unless-stopped
    ports:
      - "8280:80"      # Web UI
      - "8281:8000"    # REST API
      - "8282:8001"    # MCP サーバー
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

## ⚙️ 設定

| 環境変数 | デフォルト | 説明 |
|---------|-----------|------|
| `MODE` | `all` | サービスモード：`ui`、`api`、`mcp`、`all` |
| `GPU_AUTO_SELECT` | `true` | メモリ最小の GPU を自動選択 |
| `API_HOST` | `0.0.0.0` | API バインドアドレス |
| `API_PORT` | `8000` | API ポート |
| `MCP_HOST` | `0.0.0.0` | MCP バインドアドレス |
| `MCP_PORT` | `8001` | MCP ポート |

## 🔌 API エンドポイント

| エンドポイント | メソッド | 説明 |
|---------------|---------|------|
| `/health` | GET | ヘルスチェック |
| `/api/gpu/status` | GET | GPU ステータス |
| `/api/gpu/select` | POST | GPU 選択 |
| `/api/algorithms` | GET | アルゴリズム一覧 |
| `/api/backtest` | POST | バックテスト実行 |
| `/api/jobs` | GET | ジョブ一覧 |
| `/api/results/{id}` | GET | 結果取得 |
| `/ws` | WS | WebSocket リアルタイム更新 |

## 🤖 MCP ツール

| ツール | 説明 |
|-------|------|
| `gpu_status` | GPU 情報取得 |
| `gpu_select` | GPU 選択 |
| `list_algorithms` | アルゴリズム一覧 |
| `run_backtest` | バックテスト実行 |
| `get_results` | 結果取得 |

## 📁 プロジェクト構成

```
docker/
├── Dockerfile           # マルチステージビルド
├── docker-compose.yml   # Compose 設定
├── nginx.conf           # リバースプロキシ設定
├── supervisord.conf     # プロセス管理
├── app/
│   ├── api_server.py    # FastAPI REST API
│   ├── mcp_server.py    # MCP サーバー
│   ├── gpu_manager.py   # GPU 自動選択
│   └── static/
│       └── index.html   # Web UI
└── .env.example         # 環境変数テンプレート
```

## 🛠️ 技術スタック

- **ベース**: QuantConnect Lean エンジン
- **ランタイム**: Python 3.10+, .NET 6
- **API**: FastAPI, Uvicorn
- **GPU**: NVIDIA CUDA, pynvml
- **フロントエンド**: Tailwind CSS, Alpine.js
- **プロセス管理**: Supervisord, Nginx

## 📝 ライセンス

Apache 2.0 - [LICENSE](LICENSE) を参照

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/lean-allinone&type=Date)](https://star-history.com/#neosun100/lean-allinone)

## 📱 公式アカウント

![WeChat](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)
