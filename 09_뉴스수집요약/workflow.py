from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

from state import NewsState

from agents import (
    RSSCollectorAgent,
    NewsSummarizerAgent,
    NewsOrganizerAgent,
    ReportGeneratorAgent,
)

# from agents.collector import RSSCollectorAgent
# from agents.summarizer import NewsSummarizerAgent
# from agents.organizer import NewsOrganizerAgent
# from agents.reporter import ReportGeneratorAgent


def create_news_workflow(llm: ChatOpenAI = None) -> StateGraph:
    """뉴스 처리 워크플로우 생성 - RSS수집 → aI요약 → 카테고리 분류 → 보고서 생성"""

    # 각 작업을 담당할 4개의 에이전트 인스턴스 생성
    collector = RSSCollectorAgent()
    summarizer = NewsSummarizerAgent(llm)
    organizer = NewsOrganizerAgent(llm)
    reporter = ReportGeneratorAgent()

    # 워크플로우 그래프 생성
    workflow = StateGraph(NewsState)

    # 노드 등록
    workflow.add_node("collect", collector.collect_rss)
    workflow.add_node("summarize", summarizer.summarize_news)
    workflow.add_node("organize", organizer.organize_news)
    workflow.add_node("report", reporter.generate_report)

    # 엣지 설정. 실행순서 
    workflow.set_entry_point("collect")  # 시작점 설정
    workflow.add_edge("collect", "summarize") 
    workflow.add_edge("summarize", "organize") 
    workflow.add_edge("organize", "report") 
    workflow.add_edge("report", END) 

    return workflow.compile()













