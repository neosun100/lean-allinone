#!/usr/bin/env python3
"""
Lean MCP Server - Model Context Protocol for AI integration
"""
import os
import json
import asyncio
from typing import Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from gpu_manager import GPUManager

server = Server("lean-mcp")
gpu_manager = GPUManager()
gpu_manager.initialize()

# Tools
@server.list_tools()
async def list_tools():
    return [
        Tool(
            name="gpu_status",
            description="Get GPU status and memory usage",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="gpu_select",
            description="Auto-select GPU with least memory usage",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="list_algorithms",
            description="List available trading algorithms",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="run_backtest",
            description="Run a backtest with specified algorithm",
            inputSchema={
                "type": "object",
                "properties": {
                    "algorithm": {"type": "string", "description": "Algorithm name"},
                    "language": {"type": "string", "enum": ["Python", "CSharp"], "default": "Python"},
                    "start_date": {"type": "string", "description": "Start date (YYYY-MM-DD)"},
                    "end_date": {"type": "string", "description": "End date (YYYY-MM-DD)"},
                    "cash": {"type": "number", "default": 100000}
                },
                "required": ["algorithm"]
            }
        ),
        Tool(
            name="get_results",
            description="Get backtest results",
            inputSchema={
                "type": "object",
                "properties": {
                    "job_id": {"type": "string", "description": "Job ID"}
                },
                "required": ["job_id"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "gpu_status":
        result = gpu_manager.get_status()
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    
    elif name == "gpu_select":
        gpu_id = gpu_manager.select_best_gpu()
        info = gpu_manager.get_gpu_info(gpu_id) if gpu_id is not None else None
        return [TextContent(type="text", text=json.dumps({"selected_gpu": gpu_id, "info": info}, indent=2))]
    
    elif name == "list_algorithms":
        from pathlib import Path
        algo_path = Path(os.getenv("LEAN_ALGORITHMS_FOLDER", "/Lean/Algorithms"))
        algorithms = []
        if algo_path.exists():
            for f in algo_path.glob("**/*.py"):
                algorithms.append({"name": f.stem, "language": "Python"})
            for f in algo_path.glob("**/*.cs"):
                algorithms.append({"name": f.stem, "language": "CSharp"})
        return [TextContent(type="text", text=json.dumps({"algorithms": algorithms}, indent=2))]
    
    elif name == "run_backtest":
        import httpx
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "http://localhost:8000/api/backtest",
                json={
                    "algorithm_name": arguments["algorithm"],
                    "algorithm_language": arguments.get("language", "Python"),
                    "start_date": arguments.get("start_date"),
                    "end_date": arguments.get("end_date"),
                    "cash": arguments.get("cash", 100000)
                }
            )
            return [TextContent(type="text", text=resp.text)]
    
    elif name == "get_results":
        import httpx
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"http://localhost:8000/api/results/{arguments['job_id']}")
            return [TextContent(type="text", text=resp.text)]
    
    return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
