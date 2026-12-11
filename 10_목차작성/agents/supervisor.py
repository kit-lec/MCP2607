from langchain_core.prompts import PromptTemplate
from langchain.messages import AIMessage
from langchain_core.output_parsers.string import StrOutputParser

from config import Config
from state import State
from utils import get_outline
from models import Task

class SupervisorAgent:
    """AI 팀의 작업을 관리하고, 다음에 어떤 agent가 무슨 작업을 해야 하는지 결정하는 에이전트"""

    def __init__(self, llm):
        self.llm = llm


    def decide(self, state: State) -> State:
        print("\n\n💚====== SUPERVISOR ======")

        supervisor_system_prompt = PromptTemplate.from_template(
            """
            너는 AI 팀의 supervisor로서 AI 팀의 작업을 관리하고 지도한다.
            사용자가 원하는 책을 써야 한다는 최종 목표를 염두에 두고,
            사용자의 요구를 달성하기 위해 현재 해야할 일이 무엇인지 결정한다.

            supervisor가 활용할 수 있는 agent는 다음과 같다.    
            - content_strategist: 사용자의 요구사항이 명확해졌을 때 사용한다. AI 팀의 콘텐츠 전략을 결정하고, 전체 책의 목차(outline)를 작성한다.
            - communicator: AI 팀에서 해야 할 일을 스스로 판단할 수 없을 때 사용한다. 사용자에게 진행상황을 사용자에게 보고하고, 다음 지시를 물어본다.
            - web_search_agent: 웹 검색을 통해 목차(outline) 작성에 필요한 정보를 확보한다.
            - vector_search_agent: 벡터DB 검색을 통해 목차(outline) 작성에 필요한 정보를 확보한다.

            아래 내용을 고려하여, 현재 해야할 일이 무엇인지, 사용할 수 있는 agent를 단답으로 말하라.

            ------------------------------------------
            previous_outline: {outline}
            ------------------------------------------
            messages:
            {messages}
            """
        )

        # Task 필드에 맞춰 내용을 생성하도록 체인을 구성.
        supervisor_chain = supervisor_system_prompt | self.llm.with_structured_output(Task)

        messages = state.get("messages", [])

        inputs = {
            "messages": messages,
            "outline": get_outline(Config.ROOT_DIR),
        }

        # 체인호출결과는 Task! 
        task = supervisor_chain.invoke(inputs)
        # 이를 state 의 task_history 에 추가
        task_history = state.get("task_history", [])
        task_history.append(task)

        supervisor_message = AIMessage(f"[Supervisor] {task}")
        messages.append(supervisor_message)
        print(supervisor_message.content)
        
        print("\n\n💚====== SUPERVISOR ====== 종료")

        return {
            "messages": messages,
            "task_history": task_history,
        }


# supervisor's route , 위 task 에 따라 라우팅
def supervisor_router(state: State):
    task = state['task_history'][-1]  # 가장 최근에 추가된 task
    return task.agent  # "communicator" 혹은 "content_strategist"
























