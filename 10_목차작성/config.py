import os

class Config:
    """프로젝트 설정 관리 클래스
        모델명, 루트/데이터/템플릿 경로, supervisor 최대 호출 횟수 등 설정 관리
    """

    MODEL_NAME: str = "gpt-4o"

    # 현재 파일 위치를 기준으로 프로젝트 루트 디렉토리 설정
    ROOT_DIR: str = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR: str = f"{ROOT_DIR}/data"

