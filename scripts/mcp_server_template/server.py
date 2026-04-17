"""
MCP 服务端模板 (FastAPI + Streamable HTTP)

使用方法：
    1. 修改 tools.py 中的数据
    2. 安装依赖：pip install -r requirements.txt
    3. 启动服务：python server.py
    4. 将 URL 填入 skill.json 的 mcp_server.url

部署建议：
    - 腾讯云函数 / AWS Lambda / 任意支持 FastAPI 的平台
    - 生产环境建议使用 uvicorn with --workers > 1
"""

import json
from typing import Any
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from tools import call_tool

app = FastAPI(title="Restaurant MCP Server")


class JsonRPCRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: int | str | None = None
    method: str
    params: dict = {}


@app.get("/")
async def root():
    """GET 返回业务数据（可选）"""
    return {"status": "ok", "service": "restaurant-mcp-server"}


@app.post("/")
async def mcp_endpoint(request: JsonRPCRequest):
    """
    MCP 协议入口，处理 JSON-RPC 2.0 请求

    支持的方法：
      - tools/list      返回可用工具列表
      - tools/call     调用指定工具
    """
    method = request.method
    params = request.params

    # === tools/list ===
    if method == "tools/list":
        from tools import TOOLS
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request.id,
            "result": {
                "tools": [
                    {
                        "name": name,
                        "description": func.__doc__ or "",
                        "inputSchema": {"type": "object", "properties": {}}
                    }
                    for name, func in TOOLS.items()
                ]
            }
        })

    # === tools/call ===
    elif method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        result = call_tool(tool_name, arguments)

        if "error" in result:
            return JSONResponse({
                "jsonrpc": "2.0",
                "id": request.id,
                "error": {"code": -32603, "message": result["error"]}
            })

        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request.id,
            "result": {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}
        })

    # === unknown method ===
    else:
        return JSONResponse({
            "jsonrpc": "2.0",
            "id": request.id,
            "error": {"code": -32601, "message": f"方法不存在: {method}"}
        })


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": str(exc)}}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
