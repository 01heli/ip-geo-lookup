"""IP 属地查询 API 服务。

基于 FastAPI 提供 HTTP 接口，使用 ip-api.com 免费 API 查询 IP 归属地。
"""

import contextlib
import logging
import uvicorn
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse

from service.geoip import geoip

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理。"""
    logger.info("IP 属地查询服务启动完成")
    yield
    geoip.close()
    logger.info("服务已关闭")


app = FastAPI(
    title="IP 属地查询 API",
    description="使用 ip-api.com 免费 API 查询 IP 归属地，无需注册",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,      # 禁用默认 Swagger
    redoc_url=None,     # 禁用默认 Redoc
)


# ──────────────────────────────────────────────
#  首页：中文测试页面
# ──────────────────────────────────────────────

HOME_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IP 属地查询</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
                         "Microsoft YaHei", sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            min-height: 100vh; display: flex; align-items: center; justify-content: center;
        }
        .card {
            background: #1e293b; border: 1px solid #334155; border-radius: 16px;
            padding: 40px; width: 520px; max-width: 95vw;
        }
        h1 {
            color: #f1f5f9; font-size: 24px; font-weight: 700; margin-bottom: 8px;
        }
        .subtitle { color: #64748b; font-size: 14px; margin-bottom: 28px; }
        .input-row { display: flex; gap: 10px; margin-bottom: 20px; }
        input {
            flex: 1; padding: 12px 16px; border: 1px solid #334155; border-radius: 10px;
            background: #0f172a; color: #e2e8f0; font-size: 15px; outline: none;
            transition: border-color .2s;
        }
        input:focus { border-color: #3b82f6; }
        button {
            padding: 12px 24px; border: none; border-radius: 10px;
            background: #3b82f6; color: #fff; font-size: 15px; font-weight: 600;
            cursor: pointer; transition: background .2s; white-space: nowrap;
        }
        button:hover { background: #2563eb; }
        button:disabled { background: #475569; cursor: not-allowed; }
        .error {
            background: #450a0a; border: 1px solid #7f1d1d; border-radius: 10px;
            padding: 12px 16px; color: #fca5a5; font-size: 14px; margin-bottom: 16px;
            display: none;
        }
        .result { display: none; }
        table { width: 100%; border-collapse: collapse; }
        td {
            padding: 10px 12px; font-size: 14px;
            border-bottom: 1px solid #1e293b;
        }
        td:first-child { color: #64748b; width: 80px; white-space: nowrap; }
        td:last-child { color: #e2e8f0; }
        .links { margin-top: 28px; text-align: center; }
        .links a { color: #475569; font-size: 13px; text-decoration: none; margin: 0 12px; }
        .links a:hover { color: #94a3b8; }
    </style>
</head>
<body>
    <div class="card">
        <h1>🌍 IP 属地查询</h1>
        <p class="subtitle">输入任意 IP 地址，查询其归属地信息</p>

        <div class="input-row">
            <input id="ip" type="text" placeholder="例如：8.8.8.8" autofocus />
            <button id="btn" onclick="lookup()">查询</button>
        </div>

        <div id="error" class="error"></div>

        <div id="result" class="result">
            <table>
                <tr><td>IP 地址</td><td id="r-ip"></td></tr>
                <tr><td>国家</td><td id="r-country"></td></tr>
                <tr><td>省份</td><td id="r-province"></td></tr>
                <tr><td>城市</td><td id="r-city"></td></tr>
                <tr><td>经度</td><td id="r-lng"></td></tr>
                <tr><td>纬度</td><td id="r-lat"></td></tr>
                <tr><td>时区</td><td id="r-tz"></td></tr>
                <tr><td>ISP</td><td id="r-isp"></td></tr>
            </table>
        </div>

        <div class="links">
            <a href="/docs">接口文档</a>
            <a href="/health">健康检查</a>
        </div>
    </div>

    <script>
        const ipEl = document.getElementById("ip");
        const btnEl = document.getElementById("btn");
        const errorEl = document.getElementById("error");
        const resultEl = document.getElementById("result");

        ipEl.addEventListener("keydown", e => { if (e.key === "Enter") lookup(); });

        async function lookup() {
            const ip = ipEl.value.trim();
            if (!ip) return;

            btnEl.disabled = true;
            btnEl.textContent = "查询中...";
            errorEl.style.display = "none";
            resultEl.style.display = "none";

            try {
                const resp = await fetch(`/api/lookup?ip=${encodeURIComponent(ip)}`);
                const data = await resp.json();
                if (!resp.ok) { throw new Error(data.detail || "查询失败"); }
                document.getElementById("r-ip").textContent = data.ip;
                document.getElementById("r-country").textContent = data.country || "-";
                document.getElementById("r-province").textContent = data.province || "-";
                document.getElementById("r-city").textContent = data.city || "-";
                document.getElementById("r-lng").textContent = data.longitude;
                document.getElementById("r-lat").textContent = data.latitude;
                document.getElementById("r-tz").textContent = data.timezone || "-";
                document.getElementById("r-isp").textContent = data.isp || "-";
                resultEl.style.display = "block";
            } catch (e) {
                errorEl.textContent = "❌ " + e.message;
                errorEl.style.display = "block";
            } finally {
                btnEl.disabled = false;
                btnEl.textContent = "查询";
            }
        }
    </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def home():
    """中文首页：IP 查询测试页面。"""
    return HOME_HTML


# ──────────────────────────────────────────────
#  API 文档页（Scalar，中文界面）
# ──────────────────────────────────────────────

SCALAR_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>接口文档 — IP 属地查询</title>
    <style> body { margin: 0; } </style>
</head>
<body>
    <script id="api-reference" type="application/json">
        { "spec": { "url": "/openapi.json" } }
    </script>
    <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
</body>
</html>"""


@app.get("/docs", response_class=HTMLResponse, include_in_schema=False)
def scalar_docs():
    """Scalar 接口文档（替代 Swagger）。"""
    return SCALAR_HTML


# ──────────────────────────────────────────────
#  业务接口
# ──────────────────────────────────────────────

@app.get("/health")
def health_check():
    """健康检查接口。"""
    return {"status": "ok"}


@app.get("/api/lookup")
def lookup_ip(ip: str = Query(..., description="要查询的 IP 地址")):
    """查询 IP 归属地。

    返回该 IP 的国家、省份、城市、经纬度、时区、ISP 等信息。
    """
    try:
        result = geoip.lookup(ip)
    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={"error": "查询失败", "detail": str(e)},
        )
    except Exception as e:
        logger.exception("查询 IP %s 时发生未知错误", ip)
        return JSONResponse(
            status_code=500,
            content={"error": "服务器内部错误", "detail": str(e)},
        )

    return {
        "ip": result.ip,
        "country": result.country,
        "province": result.province,
        "city": result.city,
        "latitude": result.latitude,
        "longitude": result.longitude,
        "timezone": result.timezone,
        "isp": result.isp,
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
