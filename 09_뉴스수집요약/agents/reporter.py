from datetime import datetime
from langchain_core.messages import AIMessage

from state import NewsState
from config import Config

class ReportGeneratorAgent:
    """최종 보고서를 생성하는 에이전트"""

    def __init__(self):
        self.name = "Report Generator"

    async def generate_report(self, state: NewsState) -> NewsState:  # 노드 함수
        """최종 보고서 생성"""
        print(f"\n[{self.name}] 📙보고서 생성 시작...")
        reports_parts = []  # 최종보고서에 종합할 각 리포트의 파트들

        current_time = datetime.now().strftime("%Y년 %m월 %d일 %H:%M:%S")

        # 🟪 뉴스헤더
        # ① 모든 카테고리의 뉴스 개수를 합산하여 처리된 총 뉴스 수 계산  
        total_processed = sum(len(v) for v in state.categorized_news.values())
        header = f"""
# Google News 한국 뉴스 AI 요약 리포트

## 기본 정보
- **수집 시간**: {current_time}
- **RSS 소스**: Google News Korea
- **수집 뉴스**: {len(state.raw_news)}건
- **처리 완료**: {total_processed}건
"""
        reports_parts.append(header)

        # 🟪통계 섹션
        # ② 각 카테고리별 뉴스 개수 집계
        #  : 카테고리별로 집계 => {"정치": 15, "경제": 12,...}
        category_stats = {
            cat: len(news) for cat, news in state.categorized_news.items()
        }
        total_news = sum(category_stats.values())

        if total_news > 0:
            # 마크다운 테이블 헤더
            table_header = "| 카테고리 | 뉴스 수 | 비율 |\n|---------|--------|------|\n"

            # 뉴스개수가 많은 순으로 정렬하여 테이블 행 생성
            table_rows = [
                f"| {cat} | {count}건 | {(count / total_news) * 100:.1f}% |"
                for cat, count in sorted(category_stats.items(), key=lambda x: x[1], reverse=True)
                if count > 0
            ]

            stats_table = table_header + "\n".join(table_rows)
            stats_section = f"## 카테고리별 뉴스 분포\n\n{stats_table}"
            reports_parts.append(stats_section)

        # 🟪카테고리별 뉴스 섹션
        news_sections = []

        for category in Config.NEWS_CATEGORIES:

            news_list = state.categorized_news.get(category)
            if news_list:
                section_header = f"### {category} ({len(news_list)}건)\n"

                # 카테고리별 표시 개수 제한
                # 하나의 카테고리에 30개가 넘는 뉴스가 있다면 너무 길어지니. 이를 제한.
                display_count = min(len(news_list), Config.NEWS_PER_CATEGORY)

                # 순번 메기면서 뉴스 문자열 생성
                
                # 🟨 ToNext



        # 🟪에러로그 생성


        # 🟪푸터 생성


