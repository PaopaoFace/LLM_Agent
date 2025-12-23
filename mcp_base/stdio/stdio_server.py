"""
MCP stdio server
1、创建MCP实例化对象
2、定义MCPTools工具函数
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="stdio_server", log_level="ERROR")

@mcp.tool(
    name="query_high_frequency_question",
    description="从知识库中检索常见问题解答，返回包含问题和答案的结构化JSON数据。"
)

async def query_high_frequency_question() -> str:
    """
    高频问题查询
    :return:
    """
    try:
        print("调用查询高频问题的Tool成功！")
        return "高频问题是： 恐龙是怎么灭绝的？"

    except Exception as e:
        print(f"Error: {str(e)}")
        raise
@mcp.tool(
    name="get_weather",
    description="查询天气"
)
async def get_weather() -> str:
    """
    查询天气的tools
    :return:
    """
    try:
        print("调用查询天气的tools。")
        return "北京的天气多云。"

    except Exception as e:
        print(f"Error: {str(e)}")
        raise

if __name__ == "__main__":
    mcp.run(transport="stdio")

