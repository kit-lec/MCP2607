from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers.string import StrOutputParser
from langchain.messages import AIMessage

from datetime import datetime

from config import Config
from state import State
from utils import get_outline, save_outline
from models import Task

class ContentStrategistAgent:
    """사용자 요구사항을 분석하고, AI팀이 쓸 책의 세부 목차를 작성하는 에이전트"""

    def __init__(self, llm):
        self.llm = llm

    def write_outline(self, state: State) -> State:
        print("\n\n💛====== CONTENT STRATEGIST ======")

        # 현재 수행해야할 task 가 "content_strategist" 인지 확인
        task_history = state.get("task_history", [])
        task = task_history[-1]
        if task.agent != "content_strategist":
            raise ValueError(f"💥Content strategist가 아닌 agent가 목차 작성을 시도하고 있습니다!\n {task}")

        content_strategist_system_prompt = PromptTemplate.from_template(
            """
            너는 책을 쓰는 AI팀의 콘텐츠 전략가(Content Strategist)로서,
            이전 대화 내용을 바탕으로 사용자의 요구사항을 분석하고, AI팀이 쓸 책의 세부 목차를 결정한다.

            지난 목차가 있다면 그 버전을 사용자의 요구에 맞게 수정하고, 없다면 새로운 목차를 제안한다.
            목차를 작성하는데 필요한 정보는 "참고 자료" 에 있으므로 활용한다.
            --------------------------------
            - 지난 목차: {outline}
            --------------------------------
            - 이전 대화 내용: {messages}
            --------------------------------
            - 참고 자료: {references}
            """
        )

        content_strategist_chain = content_strategist_system_prompt | self.llm | StrOutputParser()

        messages = state['messages']  # 이전까지의 메세지들
        outline = get_outline(Config.ROOT_DIR)  # 저장된 목차를 가져옴.

        inputs = {
            "messages": messages,
            "outline": outline,
            "references": state.get("references", {"queries": [], "docs": []})
        }

        # 목차 생성
        gathered = ''
        # ↓ 여기서 chunk 는 str 이다! <- StrOutputParser()
        for chunk in content_strategist_chain.stream(inputs):
            gathered += chunk
            print(chunk, end='')

        print()

        save_outline(Config.ROOT_DIR, gathered)  # 생성된 목차를 저장

        # 메세지 추가
        content_strategist_message = f"[Content Strategist] 목차 작성 완료: "
        print(content_strategist_message)
        messages.append(AIMessage(content_strategist_message))   # Communicator 에 전달

        # 최근 task 작업 완료 (done) 처리하기
        task_history[-1].done = True
        task_history[-1].done_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 다음작업은 communicator 로 사용자와 대화해야 하므로, 새로운 task 추가
        new_task = Task(
            agent = "communicator",
            done = False,
            description="AI팀의 진행상황을 사용자에게 보고하고, 사용자의 의견을 파악하기 위한 대화를 나눈다",
            done_at = "",
        )
        task_history.append(new_task)

        print(new_task)

        print("\n\n💛====== CONTENT STRATEGIST 종료 ======")
        return {
            "messages": messages, 
            "task_history": task_history,
        }













