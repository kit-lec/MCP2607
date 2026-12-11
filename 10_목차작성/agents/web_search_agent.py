from langchain_core.prompts import PromptTemplate
from langchain.messages import AIMessage

from datetime import datetime

from config import Config
from state import State
from models import Task
from utils import get_outline
from tools import web_search, add_web_pages_json_to_chroma

class WebSearchAgent:
    """웹 검색을 통해 목차(outline) 작성에 필요한 정보를 확보하는 에이전트"""

    def __init__(self, llm):
        self.llm = llm

    def search(self, state: State) -> State:
        print("\n\n🤎====== WEB SEARCH AGENT ======")

        # 작업 리스트 가져와서 web_search_agent 가 할 일인지 확인하기
        tasks = state.get("task_history", [])
        task = tasks[-1]

        if task.agent != "web_search_agent":
            raise ValueError(f"Web Search Agent가 아닌 agent가 Web Search Agent를 시도하고 있습니다.\n {task}")

        web_search_system_prompt = PromptTemplate.from_template(
            """
            너는 다른 AI Agent 들이 수행한 작업을 바탕으로,
            목차(outline) 작성에 필요한 정보를 웹 검색을 통해 찾아내는 Web Search Agent이다.

            현재 부족한 정보를 검색하고, 복합적인 질문은 나눠서 검색하라.

            - 검색 목적: {mission}
            --------------------------------
            - 과거 검색 내용: {references}
            --------------------------------
            - 이전 대화 내용: {messages}
            --------------------------------
            - 목차(outline): {outline}
            --------------------------------
            - 현재 시각 : {current_time}
            """            
        )

        messages = state.get("messages", [])

        inputs = {
            "mission": task.description,
            "references": state.get("references", {"queries": [], "docs": []}),
            "messages": messages,
            "outline": get_outline(Config.ROOT_DIR),
            "current_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        llm_with_web_search = self.llm.bind_tools([web_search])

        web_search_chain = web_search_system_prompt | llm_with_web_search

        search_plans = web_search_chain.invoke(inputs)

        
        queries = []  # 검색 결과를 계속 추가할거다.

        for tool_call in search_plans.tool_calls:
            print('-------- web search --------', tool_call)
            args = tool_call["args"]

            queries.append(args["query"])

            # 검색, 결과는 -> JSON파일
            _, json_path = web_search.invoke(args)
            print('json_path:', json_path)

            # JSON 파일을 Chroma 에 추가
            add_web_pages_json_to_chroma(json_path)


        # task 완료
        tasks[-1].done = True
        tasks[-1].done_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # 새로운 task 추가
        task_desc = "AI팀이 쓸 책의 세부 목차를 결정하기 위한 정보를 벡터 검색을 통해 찾아낸다."
        task_desc += f"  다음 항목이 새로 추가되었다\n: {queries}"

        new_task = Task(
            agent = "vector_search_agent",
            done=False,
            description=task_desc,
            done_at="",
        )
        tasks.append(new_task)

        # 메세지 추가
        msg_str = f"[WEB SEARCH AGENT] 다음 질문에 대한 검색 완료: {queries}"
        messages.append(AIMessage(msg_str))

        print("\n\n🤎====== WEB SEARCH AGENT 종료 ======")

        return {
            "messages": messages,
            "task_history": tasks,
        }









