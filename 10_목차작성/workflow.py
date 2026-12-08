from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

from state import State
from agents import (
    CommunicatorAgent,
)

def create_book_writer_workflow(llm: ChatOpenAI) -> StateGraph:
    """책 목차 작성 워크플로우 생성
    """

    # 에이전트 인스턴스 생성
    communicator = CommunicatorAgent(llm)

    # 워크플로우
    graph_builder = StateGraph(State)

    # 노드 등록
    graph_builder.add_node("communicator", communicator.communicate)

    # 에지 설정
    graph_builder.add_edge(START, "communicator")
    graph_builder.add_edge("communicator", END)


    return graph_builder.compile()