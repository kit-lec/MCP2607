# 파이썬에서는 디렉터리가 패키지임을 나타내기 위해 초기화 파일 __init__.py를 사용합니다. 
# 파이썬 3.5부터는 이 파일이 없어도 패키지로 인식되지만, 
# agent 패키지 내의 클래스를 간결하게 임포트하려면 __init__.py 파일을 사용하는 것이 좋습니다.

from .collector import RSSCollectorAgent
from .summarizer import NewsSummarizerAgent
from .organizer import NewsOrganizerAgent
from .reporter import ReportGeneratorAgent

__all__ = [
    "RSSCollectorAgent",
    "NewsSummarizerAgent",
    "NewsOrganizerAgent",
    "ReportGeneratorAgent",
]

# __all__ 변수는 파이썬의 특수 변수로, 이 패키지에서 공개적으로 제공할 API 목록을 명시합니다. 
# 다른 모듈에서 from agents import * 형태로 임포트할 때 실제로 가져올 수 있는 항목들을 제한하는 역할을 함 
# 여기서는 4개의 에이전트 클래스만 공개 API로 지정하고 있습니다. 

# ★초기화 파일에 이렇게 정의되어 있으므로 다른 파일에서 
# from agents import RSSCollectorAgent 와 같은 간결한 방식으로 필요한 에이전트를 임포트할 수 있습니다.
# 원래는 from agents.collector import RSSCollectorAgent  <- 이렇게 import 해야 했었다
