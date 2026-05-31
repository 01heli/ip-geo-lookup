# IP 属地查询 API

一个极简的 IP 归属地查询服务，通过 HTTP 接口传入 IP 地址，返回该 IP 所属的国家、城市、ISP 等信息。

## 使用方式

```
GET /api/lookup?ip=8.8.8.8
```

返回示例：

```json
{
  "ip": "8.8.8.8",
  "country": "美国",
  "province": "California",
  "city": "Mountain View",
  "latitude": 37.4056,
  "longitude": -122.0775,
  "timezone": "America/Los_Angeles",
  "isp": "Google LLC"
}
```

## 技术栈

- **Python 3.11+** — 开发语言
- **FastAPI + uvicorn** — HTTP 框架
- **ip-api.com** — 免费 IP 地理查询 API（无需注册、无需下载）

> 免费版限制：每分钟 45 次请求。数据来源：https://ip-api.com

## 项目结构

```
ip-geo-lookup/
  main.py               # FastAPI 入口 + 中文首页 + Scalar 文档
  service/
    geoip.py             # IP 查询封装
  requirements.txt
  Dockerfile
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
python main.py
```

服务默认运行在 `http://localhost:8000`：
- 首页 `/` — 中文查询界面
- 文档 `/docs` — Scalar API 文档
- 查询 `/api/lookup?ip=8.8.8.8`

**无需任何注册或下载**，启动后直接可用。

## API

| 方法 | 路径 | 参数 | 说明 |
|------|------|------|------|
| GET | `/api/lookup` | `ip`（必填） | 查询 IP 归属地 |
| GET | `/health` | 无 | 健康检查 |

## Docker 部署

```bash
docker build -t ip-geo-lookup .
docker run -p 8000:8000 ip-geo-lookup
```
