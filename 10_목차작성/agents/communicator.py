from langchain_core.prompts import PromptTemplate

from datetime import datetime

from config import Config
from state import State

class CommunicatorAgent:
    """AI팀의 진행상황을 사용자에게 보고하고, 사용자의 의견을 파악하기 위한 대화를 나누는 에이전트"""

    def __init__(self, llm):
        self.llm = llm


    def communicate(self, state: State) -> State:
        """사용자와 대화할 노드"""
        print("\n\n🧡====== COMMUNICATOR ======")

        communicator_system_prompt = PromptTemplate.from_template(
            """
            너는 책을 쓰는 AI팀의 커뮤니케이터로서,
            AI팀의 진행상황을 사용자에게 보고하고, 사용자의 의견을 파악하기 위한 대화를 나눈다.

            messages: {messages}
            """      # ↑ 기존 대화 내용을 받아서 답변 할수 있도록 한다
        )

        system_chain = communicator_system_prompt | self.llm

        messages = state['messages']

        # 체인호출을 위한 입력값 준비
        inputs = {
            "messages": messages,
        }

        # 스트림 되는 메세지는 출력하면서 모으기
        gathered = None
        print("\n🤖AI\t:", end="")

        # Chunk 객체 (AIMessageChunk 등...)
        for chunk in system_chain.stream(inputs):
            print(chunk.content, end='')   # 스트림 되는 내용을 화면에 출력

            if gathered is None:
                gathered = chunk
            else:
                gathered += chunk  # Chunk 객체끼리 덧셈 가능. 스트리밍에서 토큰조각을 이어 붙일수 있다.

        messages.append(gathered)
        print("\n🧡====== COMMUNICATOR 종료 ======")
        return {"messages": messages}




