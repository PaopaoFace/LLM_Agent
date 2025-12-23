"""
MCP 客户端调用程序，直接调用
1、配置 MCP 服务器脚本路径
2、配置 MCP 服务器启动参数
3、实例化 MCP 客户端对象，
4、异步执行程序
"""

import asyncio
from langchain_mcp_adapters.tools import load_mcp_tools
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# mcp 服务器脚本
server_script = r".\stdio_server.py"

#MCP 服务起参数: 启动命令、脚本路径
server_parameters = StdioServerParameters(
    command="python" if server_script.endswith(".py") else "node",
    args=[server_script],
)

# 定义MCP客户端,初始化客户端暂时为空
mcp_client = None


async def client_run():
    # MCP 客户端
    global mcp_client

    # 启动MCP服务，并通过stdio 建立通信
    async with stdio_client(server_parameters) as (read, write):
        # 创建 MCP 会话
        async with ClientSession(read, write) as session:
            await session.initialize()
            # 动态创建一个临时类 MCPClientHolder， 把session放进去，这样就可以在外部通过 mcp_client.session 调用mcp工具
            mcp_client = type("MCPClientHolder",(),{"session": session})()

            # 从session中自动获取 MCP server 提供的工具列表
            tools = await load_mcp_tools(session)
            print(f"\nGet tools list: \n{tools}")

            # 直接调用MCP 提供的工具函数 get weather
            response = await session.call_tool("get_weather", arguments={})
            print(f"\nget weather output: \n{response}")

            return
if __name__ == "__main__":
    asyncio.run(client_run())
