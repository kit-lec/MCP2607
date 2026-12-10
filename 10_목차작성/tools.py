from dotenv import load_dotenv
load_dotenv()

from tavily import TavilyClient
import trafilatura
from langchain_core.tools import tool

from datetime import datetime
import json

from config import Config

@tool
def web_search(query: str):
    """
    주어진 query에 대해 웹검색을 하고, 결과를 반환한다.

    Args:
        query (str): 검색어

    Returns:
        dict: 검색 결과
    """

    client = TavilyClient()   # API Key 필요

    content = client.search(
        query,
        search_depth="advanced",   # 더 관련성 높은 결과를 찾음.  크레딧이 요청당 2개 사용.
        include_raw_content=True,   # 검색된 페이지의 '전문' 도 가져오기
    )

    results = content["results"]

    # tavily 가 간혹 raw_content(전문)을 못 읽어오는 경우 처리
    for result in results:
        if result['raw_content'] is None:
            try:
                result['raw_content'] = load_web_page(result['url'])
            except Exception as e:
                print(f"💥Error loading page: {result['url']}")
                print(e)
                result['raw_content'] = result['content']

    resources_json_path = f"{Config.DATA_DIR}/resources_{datetime.now().strftime('%Y_%m%d_%H%M%S')}.json"
    with open(resources_json_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)

    return results, resources_json_path  # 검색결과와 JSON 파일 경로 리턴

def load_web_page(url: str) -> str:
    """
    URL에서 페이지를 내려받아 본문 텍스트만 추출해서 반환한다.
 
    - trafilatura 가 광고, 메뉴, 푸터 등을 제거하고 본문만 추출한다.
    - 페이지를 가져오지 못하거나 본문 추출에 실패하면 예외를 발생시킨다.
      (호출하는 쪽에서 try/except 로 처리)
 
    Args:
        url (str): 본문을 가져올 웹 페이지 주소
 
    Returns:
        str: 추출된 본문 텍스트
    """

    downloaded = trafilatura.fetch_url(url)
    if downloaded is None:
        raise ValueError(f"페이지를 가져오지 못했습니다: {url}")

    # 본문 추출
    text = trafilatura.extract(
        downloaded,
        include_comments=False,  # 댓글 제외
        include_tables=True,  # 표 내용은 포함
    )

    if not text:
        raise ValueError(f"본문을 추출하지 못했습니다: {url}")

    return text.strip()



if __name__ == "__main__":
    # 테스트
    results, resources_json_path = web_search.invoke("HYBE 와 JYP 의 경영전략과 기업 문화를 비교하는 내용으로 목차를 써줘")
    print(results)
    print(resources_json_path)

    # result = load_web_page("https://eiec.kdi.re.kr/publish/columnView.do?cidx=15029&ccode=&pp=20&pg=&sel_year=2025&sel_month=01")
    # print(result)

