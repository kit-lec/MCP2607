import os

class Config:
    """프로젝트 설정 관리 클래스"""

    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    MODEL_NAME: str = "gpt-4o"
    MAX_TOKENS: int = 150

    # ③ API 호출을 효율적으로 하기 위한 배치 크기를 설정
    #  : 뉴스를 분류하고 요약할 때 LLM에게 요청을 하게 됩니다. 이 작업을 순차적으로 진행하면 
    # 굉장히 오랜 시간이 걸리므로 작업을 '동시에 진행'할 수 있도록 코드를 작성했습니다. 
    # '동시에 작업'할 수 있는 스레드 개수를 BATCH_SIZE로 정합니다.    
    BATCH_SIZE: int = 10

    # 뉴스를 분류할 카테고리 목록을 정의
    NEWS_CATEGORIES: list[str] = [
        "정치",
        "경제",
        "사회",
        "문화/연예",
        "IT/과학",
        "스포츠",
        "국제",
        "생활/건강",
        "기타",  # <- 위 카테고리로 분류되지 않은 뉴스들은 '기타' 로 분류        
    ]

    NEWS_PER_CATEGORY: int = 30   # 카테고리별 표시할 뉴스 개수

    # 현재 파일의 위치를 기준으로 프로젝트 루트 디렉토리 설정.
    ROOT_DIR: str = os.path.dirname(os.path.abspath(__file__))

    # 출력파일들을 저장할 디렉토리 설정
    OUTPUT_DIR: str = f"{ROOT_DIR}/outputs"

    # 설정의 유효성을 검사하는 클래스 메소드
    @classmethod
    def validate(cls) -> bool:
        """설정 유효성 검사"""
        if not cls.OPENAI_API_KEY:
            print("💢OpenAI API 키가 설정되지 않았습니다")
            print("  환경변수 OPENAI_API_KEY 를 설정하거나 실행 시 입력하세요")
            return False

        return True



