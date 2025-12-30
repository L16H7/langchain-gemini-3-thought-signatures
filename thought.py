import argparse
import dotenv
import os
from langchain.tools import BaseTool
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from tools import GetTemperature, SetTemperature, CheckHumidity

dotenv.load_dotenv()


def get_model() -> ChatGoogleGenerativeAI:
    """Get or ceate small LLM instance"""
    return ChatGoogleGenerativeAI(
        model=os.getenv("LLM_MODEL", "gemini-3-flash-preview"),
        temperature=0.1,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        include_thoughts=True,
    )


def get_tool_by_name(tools: list[BaseTool], name: str) -> BaseTool | None:
    for tool in tools:
        if tool.name == name:
            return tool
    return None


def print_generation(response):
    if isinstance(response.content, str):
        print("[Response]:", response.content)
        return

    for content in response.content:
        if content.get("type") == "thinking":
            print("[Thought]:", content.get("thinking"))
            print("\n")
        elif content.get("type") == "text":
            print("[Response]:", content.get("text"))
            print("\n")
        else:
            continue


def run(thought_signature: bool = False):
    if thought_signature:
        print("Running with Thought Signature enabled.")
    else:
        print("Running without Thought Signature.")

    llm = get_model()
    tools = [GetTemperature(), SetTemperature(), CheckHumidity()]
    llm = llm.bind_tools(tools)

    system_message = SystemMessage(
        content="You are a helpful assistant that manages room temperature. You are getting the tools to get and set the temperature as needed. You are given `get_temperature`, `set_temperature`, `check_humidity` tools."
    )
    prompt = HumanMessage(
        content="What is the current room temperature and if it is above 30, set it to 22 degrees Celsius. If you set the temperature, check the humidity after you have confirmed the temperature is set."
    )

    input_messages = [system_message, prompt]
    response = llm.invoke(input_messages)

    print_generation(response)
    while response.tool_calls:
        for tool_call in response.tool_calls:
            tool = get_tool_by_name(tools, tool_call.get("name"))

            if tool:
                if thought_signature:
                    ai_message = AIMessage(
                        content="",
                        tool_calls=[tool_call],
                        additional_kwargs=response.additional_kwargs,
                    )
                else:
                    ai_message = AIMessage(content="", tool_calls=[tool_call])

                input_messages.append(ai_message)

                print("------------------")
                print(f"Executing tool: {tool.name}")
                tool_result = tool.invoke(tool_call.get("args", {}))
                print(f"Tool result: {tool_result}")
                print("------------------\n")

                tool_message = ToolMessage(
                    tool_call_id=tool_call.get("id"), content=str(tool_result)
                )
                input_messages.append(tool_message)

        response = llm.invoke(input_messages)
        print_generation(response)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run temperature management LLM.")
    parser.add_argument(
        "--thought-signature",
        type=bool,
        default=False,
        help="Enable thought signature.",
    )
    args = parser.parse_args()
    run(args.thought_signature)
