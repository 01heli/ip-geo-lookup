"""IP 地理信息查询服务。

默认使用 ip-api.com 免费 API（无需注册、无需下载）。
对私网/保留地址在本地直接识别，不消耗 API 配额。
"""

import ipaddress
import logging
from dataclasses import dataclass
from typing import Optional, Tuple

import httpx

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
#  数据模型
# ──────────────────────────────────────────────

@dataclass
class GeoInfo:
    """IP 归属地信息。"""

    ip: str
    country: str = ""
    province: str = ""
    city: str = ""
    latitude: float = 0.0
    longitude: float = 0.0
    timezone: str = ""
    isp: str = ""


# ──────────────────────────────────────────────
#  本地识别：私有 / 保留 / 特殊用途地址
# ──────────────────────────────────────────────

# (网段, 标签, 中文描述)
_SPECIAL_NETS: list[Tuple[str, str, str]] = [
    # 私网
    ("10.0.0.0/8",     "私网地址",     "A 类私网地址，常见于公司/学校内网"),
    ("172.16.0.0/12",  "私网地址",     "B 类私网地址，常见于云环境/容器网络"),
    ("192.168.0.0/16", "私网地址",     "C 类私网地址，常见于家庭/办公局域网"),
    # 回环
    ("127.0.0.0/8",    "回环地址",     "本机回环地址 (localhost)"),
    ("::1/128",         "回环地址",     "IPv6 本机回环地址 (localhost)"),
    # 链路本地
    ("169.254.0.0/16", "链路本地地址", "自动配置地址，设备未获取到 DHCP IP 时使用"),
    ("fe80::/10",       "链路本地地址", "IPv6 链路本地地址"),
    # 其他保留
    ("0.0.0.0/8",      "保留地址",     "IANA 保留，表示本网络或任意地址"),
    ("100.64.0.0/10",  "运营商NAT地址", "CGNAT (Carrier-Grade NAT)，运营商级 NAT 地址"),
    ("224.0.0.0/4",    "组播地址",     "IP 组播 (Multicast) 地址"),
    ("240.0.0.0/4",    "保留地址",     "E 类保留地址，供未来使用"),
    ("fc00::/7",        "唯一本地地址", "IPv6 私网地址 (Unique Local Address)"),
    ("fd00::/8",        "唯一本地地址", "IPv6 私网地址 (Unique Local Address)"),
]


def _classify_special(ip_str: str) -> Optional[GeoInfo]:
    """检查 IP 是否属于私有/保留地址，是则返回中文说明，否则返回 None。"""
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return None

    for cidr, label, desc in _SPECIAL_NETS:
        if ip in ipaddress.ip_network(cidr):
            return GeoInfo(
                ip=ip_str,
                country="本地网络",
                province=label,
                city="",
                latitude=0.0,
                longitude=0.0,
                timezone="",
                isp=desc,
            )
    return None


# ──────────────────────────────────────────────
#  ip-api.com 查询
# ──────────────────────────────────────────────

class IPAPILookup:
    """基于 ip-api.com 免费 API 的 IP 查询。

    私网/保留地址在本地识别，不消耗 API 配额。
    免费版限制：每分钟 45 次请求。
    """

    BASE_URL = "http://ip-api.com/json/{ip}"

    def __init__(self) -> None:
        self._client: Optional[httpx.Client] = None

    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            self._client = httpx.Client(timeout=httpx.Timeout(5.0))
        return self._client

    def lookup(self, ip: str) -> GeoInfo:
        """查询 IP 归属地。

        私有/保留地址本地识别，公网地址走 ip-api.com 查询。
        """
        # 1. 先本地识别特殊地址
        local = _classify_special(ip)
        if local is not None:
            return local

        # 2. 公网地址走外部 API
        try:
            resp = self.client.get(
                self.BASE_URL.format(ip=ip),
                params={
                    "lang": "zh-CN",
                    "fields": "status,message,country,regionName,city,lat,lon,timezone,isp,query",
                },
            )
            resp.raise_for_status()
            data = resp.json()
        except httpx.TimeoutException:
            raise ValueError(f"查询 IP {ip} 超时，请稍后重试")
        except httpx.HTTPError as e:
            raise ValueError(f"请求 ip-api.com 失败: {e}")

        if data.get("status") != "success":
            raise ValueError(data.get("message", "未知错误"))

        return GeoInfo(
            ip=data.get("query", ip),
            country=data.get("country", ""),
            province=data.get("regionName", ""),
            city=data.get("city", ""),
            latitude=data.get("lat", 0.0),
            longitude=data.get("lon", 0.0),
            timezone=data.get("timezone", ""),
            isp=data.get("isp", ""),
        )

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None


# 模块级实例
geoip = IPAPILookup()
