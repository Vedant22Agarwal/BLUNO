from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage

from app.prompts import SYSTEM_PROMPT
from app.tools import TOOLS

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
)

agent = create_react_agent(
    model=llm,
    tools=TOOLS,
)


def run_agent(question: str):
    response = agent.invoke(
        {
           "messages": [
            HumanMessage(content=question),
            ]
        }
    )

    return response["messages"][-1].content