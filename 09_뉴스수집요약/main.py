from dotenv import load_dotenv
load_dotenv()

import os
import logging
import asyncio
from datetime import datetime
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from workflow import create_news_workflow
from config import Config
from state import NewsState

# ① 로거 설정 - 시스템 실행 중 발생하는 이벤트와 오류를 추적
#  : 로깅 시스템을 초기화합니다. INFO 레벨 이상의 로그를 타임스탬프와 함께 기록하도록 설정하여, 
# 시스템 실행 중 발생하는 중요한 이벤트나 오류를 추적할 수 있게 합니다. 
# ↓ 로그는 다음과 같은 형태로 남게 됩니다.

#   <시간>- <로그레벨>-<메시지> 
#   2025-07-12 00:32:59,591 - INFO - HTTP Request: POST

logging.basicConfig(
    level=logging.WARNING, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

async def main():
    """Google News AI 멀티에이전트 시스템의 메인 실행 함수"""
    print(
        """
Google News AI 멀티에이전트 시스템
RSS 수집 → AI 요약 → 카테고리 분류 → 리포트 생성
"""        
    )

    try:
        # 설정 유효성 검사 - API 키 존재여부
        if not Config.validate():
            raise ValueError("API 키가 설정되지 않았습니다.  .env 파일을 확인해주세요")

        print("\n" + "=" * 60)
        print("뉴스 처리 시작")
        print("=" * 60)

        # LLM 모델
        llm = ChatOpenAI(
            model=Config.MODEL_NAME,
            max_tokens = Config.MAX_TOKENS,
            api_key=Config.OPENAI_API_KEY,
        )

        # 워크플로우 초기화
        app = create_news_workflow(llm)

        # 초기상태 준비
        initial_state = NewsState(
            messages=[HumanMessage(content="Google News RSS 처리를 시작합니다")]
        )
        # 워크플로 실행
        final_state = await app.ainvoke(initial_state)

        # 최종 보고서 저장 및 출력
        if not final_state.get("final_report"):
            print("\n생성된 보고서가 없습니다.")
            return

        # 생성할 보고서 경로및 파일명
        os.makedirs(Config.OUTPUT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(Config.OUTPUT_DIR, f"new_report_{timestamp}.md")

        with open(filename, "w", encoding='utf-8') as f:
            f.write(final_state["final_report"])


        print("\n" + "=" * 60)
        print("처리완료")
        print("=" * 60)

        print(f"\n보고서가 저장되었습니다: {filename}")
        print(f"처리된 뉴스: {len(final_state.get('summarized_news', []))}건")
        print("\n보고서 미리보기:")
        print("-" * 60)
        print(final_state["final_report"][:500] + "...")


    # 예외처리 - '사용자중단'과 '일반오류' 구분하여 처리
    except KeyboardInterrupt:
        print("\n\n사용자에 의해 중단되었습니다.")
    except Exception as e:
        logger.exception("실행 중 오류 발생")
        print(f"\n💢오류 발생: {e}")



if __name__ == "__main__":
    asyncio.run(main())
















