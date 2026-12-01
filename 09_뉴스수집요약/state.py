# typing.Annotated는 파이썬 타입 힌트에 ‘추가 메타데이터’를 붙일 수 있게 해주는 기능
#   x: Annotated[int, "positive"] = 10
#   타입 자체에 영향을 주지 않지만, 프레임워크나 툴이 이 정보를 읽어 활용할 수 있습니다.
from typing import Annotated, Any
from pydantic import BaseModel, ConfigDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class NewsState(BaseModel):
    """뉴스 처리 상태를 관리"""

    # Pydantic 이 모르는 타입을 허용
    #   Pydantic에서 허용하는 타입(str, int, dict, datetime 등) 이외의 타입을 필드로 선언하면 에러가 납니다. 
    #   NewsState에서는 BaseMessage 타입을 사용하는데 해당 타입은 Pydantic이 모르는 타입입니다. 
    #   그러므로 arbitrary_types_allowed=True 설정을 추가하여 Pydantic이 모르는 타입을 허용해야 합니다.

    model_config = ConfigDict(arbitrary_types_allowed=True)

    # 대화의 이력을 저장
    #    Annotated[타입, 리듀서] 패턴을 사용하면 add_messages() 리듀서가 새 메시지를 자동으로 기존 리스트에 추가합니다. 
    messages: Annotated[list[BaseMessage], add_messages] = []

    # raw_news 필드에는 
    #    RSS 피드에서 수집한 원시 뉴스 데이터(들)을 list[dict] 형태로 저장. 
    #    각 뉴스는 dict 형태로 저장됩니다 {제목:..., 링크:..., 설명:..., 등..}. 
    #    초깃값은 빈 리스트입니다.
    raw_news: list[dict[str, Any]] = []

    # summarized_news 필드에는 
    #   AI가 요약한 뉴스 데이터를 저장합니다. 
    #   원시 뉴스 에 '요약 정보'가 '추가'된 형태입니다. 
    #   요약 과정을 거친 후의 데이터를 보관합니다.    
    summarized_news: list[dict[str, Any]] = []

    # categorized_news 에는 카테고리별로 분류된 뉴스를 저장합니다. 
    #   자료형이 조금 복잡합니다만, 
    #   카테고리별로 뉴스 데이터가 리스트[딕셔너리] 형태로 들어가게 될겁니다
    categorized_news: dict[str, list[dict[str, Any]]] = {}

    # 최종 생성될 문자열.  마크다운 형식의 리포트가 저장될 거다.
    final_report: str = ""

    # 워크플로 실행 중 발생되는 에러를 기록
    # 리듀서 패턴을 사용하지 않고 직접 append() 함수로 추가할겁니다.
    error_log: list[str] = []

    