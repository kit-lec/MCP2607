from typing import List
from typing_extensions import TypedDict

from langchain.messages import AnyMessage
# AnyMessage <=
#  AIMessage Al(모델)가 생성한 응답 메시지
#  HumanMessage 사용자(인간)가 입력한 메시지
#  SystemMessage 시스템에서 모델의 행동이나 대화의 맥락을 지정하는 메시지
#  ToolMessage   도구(tool)의 호출 결과를 나타내는 메시지

from models import Task


# 🟦 상태정의
class State(TypedDict):
    """State TypedDict 정의"""

    # 대화기록
    messages: List[AnyMessage | str]  # 'Message' 뿐 아니라 'str' 이 들어와도 처리 할수 있도록 함.

    # supervisor 가 결정한 다음 작업 (content_strategist / communicator)
    # task: str
    
    #  Task 목록을 저장.  현재 작업하는 내용을 리스트로 추가해 나갈거다.
    task_history: List[Task]

    references: dict  # 벡터검색 결과를 State 에 보관.

    