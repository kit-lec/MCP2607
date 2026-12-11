from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

from state import State
from agents import (
    CommunicatorAgent,
    ContentStrategistAgent,
    SupervisorAgent,
    supervisor_router,
    VectorSearchAgent,
    WebSearchAgent,
)

def create_book_writer_workflow(llm: ChatOpenAI) -> StateGraph:
    """책 목차 작성 워크플로우 생성
    """

    # 에이전트 인스턴스 생성
    communicator = CommunicatorAgent(llm)
    content_strategist = ContentStrategistAgent(llm)
    supervisor = SupervisorAgent(llm)
    vector_search_agent = VectorSearchAgent(llm)
    web_search_agent = WebSearchAgent(llm)

    # 워크플로우
    graph_builder = StateGraph(State)

    # 노드 등록
    graph_builder.add_node("communicator", communicator.communicate)
    graph_builder.add_node("content_strategist", content_strategist.write_outline)
    graph_builder.add_node("supervisor", supervisor.decide)
    graph_builder.add_node("vector_search_agent", vector_search_agent.search)
    graph_builder.add_node("web_search_agent", web_search_agent.search)

    # 에지 설정
    graph_builder.add_edge(START, "supervisor")
    graph_builder.add_conditional_edges(
        "supervisor",
        supervisor_router,
        {
            "content_strategist": "content_strategist",
            "communicator": "communicator",
            "vector_search_agent": "vector_search_agent",
            "web_search_agent": "web_search_agent",
        }
    )
    graph_builder.add_edge("content_strategist", "communicator")
    graph_builder.add_edge("web_search_agent", "vector_search_agent")
    graph_builder.add_edge("vector_search_agent", "communicator")
    graph_builder.add_edge("communicator", END)


    return graph_builder.compile()