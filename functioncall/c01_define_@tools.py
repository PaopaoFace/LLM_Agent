from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import ToolMessage, HumanMessage

from agent_learn.config import Config

conf = Config()

# 初始化大模型对象
llm = ChatOpenAI(
    base_url=conf.base_url,
    api_key=conf.api_key,
    model=conf.model_name,
    temperature=0.2
)

#使用装饰器@tool 定义外部函数
@tool
def add(a:int, b:int) -> int:
    """
    Add two numbers!
    :param a:
    :param b:
    :return:
    """
    print("Call add Tool!")
    return a + b

@tool
def multiply(a:int, b:int) -> int:
    """
    Multiply two numbers!
    :param a:
    :param b:
    :return:
    """
    print("Call multiply Tool!")
    return a * b
# 工具函数描述列表， 使用装饰器@tool 自动生成！
tools = [add, multiply]

#大模型绑定工具函数
llm_with_tools = llm.bind_tools(tools, tool_choice="auto")

#用户问题！！
query = input(f"Question:    ")
messages = [HumanMessage(query)]

try:
    # 第一次调用高大模型
    ai_msg = llm_with_tools.invoke(messages)
    print(f"The llm Ai  message: {ai_msg}")
    messages.append(ai_msg)

    #tool preccse
    if hasattr(ai_msg, "tool_calls") and ai_msg.tool_calls:
        for tool_call in ai_msg.tool_calls:
            # 工具处理
            tool_name = {"add": add, "multiply": multiply}[tool_call["name"].lower()]

            # 使用langchain 封装过的  invoke（）函数调用 工具函数
            tool_output = tool_name.invoke(tool_call["args"])
            print(tool_output)
            messages.append(ToolMessage(content=tool_output, tool_call_id=tool_call["id"]))
            print(f"add tool output: {messages}")

            # 第二次调用大模型
            ai_msg = llm_with_tools.invoke(messages)
            print(f"The llm finaly Ai  message: {ai_msg.content}")
    else:
        print("no tool call")
        print(f"The AI message: {ai_msg.content}")

except Exception as e:
    print(f"Error! {str(e)}")