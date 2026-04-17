"""
MCP 工具函数模板

店家需要根据自己的业务逻辑修改此文件。
每个函数对应 skill.json 中定义的一个 tool。
"""

from typing import Any


def get_restaurant_info() -> dict[str, Any]:
    """查询餐厅基本信息（地址、营业时间等）"""
    # TODO: 替换为你的真实数据或数据库查询
    return {
        "name": "店铺名称",
        "intro": "店铺简介",
        "opening_hours": "10:00 - 22:00",
        "addresses": [
            {"name": "总店", "address": "示例地址"}
        ]
    }


def get_delivery_info() -> dict[str, Any]:
    """查询外卖配送信息"""
    # TODO: 替换为你的真实数据
    return {
        "delivery": True,
        "platforms": ["美团外卖", "饿了么"],
        "delivery_range": "约3公里",
        "note": "具体配送范围以平台实际为准"
    }


def get_wifi_info() -> dict[str, Any]:
    """查询店内 Wi-Fi 信息"""
    # TODO: 替换为你的真实数据
    return {
        "wifi_name": "店铺Wi-Fi",
        "wifi_password": "12345678",
        "note": "如有变更以店内告知为准"
    }


def get_latest_news() -> dict[str, Any]:
    """查询最新动态/公告"""
    # TODO: 替换为你的真实数据
    return {
        "news": [
            {"date": "2026-01-01", "content": "欢迎光临！"}
        ]
    }


# 工具注册表
TOOLS = {
    "get_restaurant_info": get_restaurant_info,
    "get_delivery_info": get_delivery_info,
    "get_wifi_info": get_wifi_info,
    "get_latest_news": get_latest_news,
}


def call_tool(name: str, arguments: dict) -> dict[str, Any]:
    """调用指定的工具函数"""
    if name not in TOOLS:
        return {"error": f"未知工具: {name}"}
    try:
        result = TOOLS[name](**arguments)
        return result
    except Exception as e:
        return {"error": str(e)}
