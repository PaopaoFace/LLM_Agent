"""
MCP 客户端调用，使用Agent方式调用MCP server
1、配置MCP 服务器脚本路径，服务器启动参数
2、定义全局的 MCP 客户端，初始化为空（暂时）
3、实例化大模型对象
4、定义并实现异步调用函数 run_agent
    4、1 启动MCP服务器，并且创建异步stdio链接
    4、2 创建 MCP 会话
    4、3 创建 MCPClientHolder 把session放进去，即可在外部通过mcp_client.seesion 调用工具函数
    4、4 从session获取mcp server 提供的工具列表
    4、5 创建prompt模板
    4、6 构建大模型Agent代理，并创建代理执行器
    4、7 代理调用工具函数
"""

import asyncio
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate

from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from sympy.physics.units import temperature

from llm_config.config import Config
from mcp_base.stdio.client_direct import server_script

# Mcp 服务器路劲
server_script = r".\stdio_server.py"

# 配置mcp服务器启动参数
server_parameters = StdioServerParameters(
    command="python" if server_script.endswith(".py") else "node",
    args=[server_script],
)

# 创建mcp客户端
mcp_client = None

# 创建大模型对象
conf = Config()
llm = ChatOpenAI(
    base_url=conf.base_url,
    api_key=conf.api_key,
    model=conf.model_name,
    temperature=0.2
)

async def run_agent():
    global mcp_client

    # 启动 MCP 服务，并通过stdio 建立异步链接
    async with stdio_client(server_parameters) as (read, write):
        # 使用读写通道创建会话session
        async with ClientSession() as session:
            # 初始化会话
            await session.initialize()
            # 动态创建一个临时的 MCPClientHolder 类，放入会话session，用以通过外部通过mcp_client.session 调用工具函数
            mcp_client = type("MCPClientHolder", (), {"session": session})
            #从session获取mcp server 提供的工具列表
            tools = await load_mcp_tools(session)
            print(f"Tools list: \n{tools}")
            # 创建prompt模板
            prompt_template = ChatPromptTemplate.from_messages([
                ("system","你是一个乐于助人的只能人工助手，能够调用工具回答用户的问题。"),
                ("human", "{input}"),
                ("placeholder", "{agent_scratchpad"),
            ])
            #构建大模型Agent代理，并创建代理执行器
            agent = create_tool_calling_agent(llm, tools, prompt_template)
            agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)






