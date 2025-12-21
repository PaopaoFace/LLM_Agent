from pydantic.v1 import BaseModel,Field
from langchain_openai import ChatOpenAI
from langchain_core.messages import ToolMessage, HumanMessage
from agent_learn.config import Config
from functioncall.c01_define_tools import llm_with_tools, ai_msg

conf = Config()
llm = ChatOpenAI(
    base_url=conf.base_url,
    api_key=conf.api_key,
    model=conf.model_name,
    temperature=0.2
)

class ADD(BaseModel):
    a:int = Field(..., description="first number")
    b:int = Field(..., description="second number")

    def invoke(self, args):
        tool_instance = self.__class__(**args)
        return tool_instance.a + tool_instance.b

class MULTIPLY(BaseModel):
    a:int = Field(..., description="first number")
    b:int = Field(..., description="second number")

    def invoke(self, args):
        tool_instance = self.__class__(**args)
        return tool_instance.a * tool_instance.b

tools = [ADD,MULTIPLY]
llm_with_tools = llm.bind_tools(tools, tool_choice="auto")


query = input(f"Question:    ")
messages = [HumanMessage(query=query)]

try:
    ai_msg = llm_with_tools(messages)
    print(ai_msg)
    messages.append(ai_msg)

    if hasattr(ai_msg, "tool_calls") and ai_msg.tool_calls:
        for tool_call in ai_msg.tool_calls:
            # 工具处理
            tool_name = {"add": ADD, "multiply": MULTIPLY}[tool_call["name"].lower()]
            # 工具实例化
            tool = tool_name(**tool_call["args"])
            tool_output = tool.invoke(tool_call["args"])
            print(f"The tool output: {tool_output}")
            messages.append(ToolMessage(content=tool_output, tool_call_id=tool_call["id"]))

            ai_msg = llm_with_tools(messages)
            print(f"The final output: {ai_msg.content}")

    else:
        print("no tool calls")
        print(f"The AI output: {ai_msg.content}")



except Exception as e:
    print(f"Error: {str(e)}")