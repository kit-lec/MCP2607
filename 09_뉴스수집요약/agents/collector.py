# 구글 뉴스 API 제공하는 URL 들어가보면 뉴스원본 URL 로 바뀐다 (리다이렉션)
# 이를 위해 약간의 트릭(?) 사용.

# RSS 피드의 기사를 읽을때 30개 이상이 되는 경우 많다.  비동기, 동시성 처리 진행.

# RSS는 "Really Simple Syndication"(또는 Rich Site Summary)의 약자로, 
# 웹사이트가 새로 올린 콘텐츠를 자동으로 받아볼 수 있게 해주는 표준 형식입니다.
# 쉽게 말하면, 여러 뉴스 사이트나 블로그를 일일이 방문하지 않아도, 그 사이트들의 새 글을 한곳에서 모아 볼 수 있게 해주는 기술입니다.

import json
import re
import asyncio
from typing import Optional

import httpx
import feedparser
import trafilatura
from bs4 import BeautifulSoup

from utils import convert_gmt_to_kst
from state import NewsState

# 구글 뉴스 API 관련 상수 정의 : 구글 뉴스 서비스와 통신하기 위한 기본 URL들을 상수로 정의합니다.
#  _/DotsSplashUi/data/batchexecute 는 구글의 내부 API 엔드포인트로, 공식적으로 문서화되지 않은 API입니다. 
# KOREA_PARAMS= 는 한국어(hl=ko), 한국 지역(gl=KR), 한국 콘텐츠 ID(ceid=KR:ko)를 지정하는 파라미터입니다.
GOOGLE_NEWS_BASE_URL = "https://news.google.com"
GOOGLE_NEWS_API_URL = f"{GOOGLE_NEWS_BASE_URL}/_/DotsSplashUi/data/batchexecute"
KOREA_PARAMS = "&hl=ko&gl=KR&ceid=KR:ko"


class RSSCollectorAgent:
    """RSS 피드를 수집하는 에이전트"""

    def __init__(self):
        self.name = "RSS Collector"
        # 한국 구글 뉴스 RSS 피드 URL 구성
        self.rss_url = f"{GOOGLE_NEWS_BASE_URL}/rss?{KOREA_PARAMS[1:]}"
        self.feed = None

    def load_feed(self) -> None:
        """RSS 피드를 로드합니다"""
        # feedparser를 사용하여 RSS XML 파싱:
        # feedparser는 RSS/Atom 피드를 파싱하는 파이썬 라이브러리입니다. 
        # XML 형식의 RSS 피드를 파싱하여 파이썬 객체로 변환해줍니다. 
        # feedparser가 없다면 httpx를 사용하여 XML을 가져오고, 다시 파싱하는 과정을 거쳐야 하는데 이를 단순하게 해줍니다.
        self.feed = feedparser.parse(self.rss_url)

    async def extract_article_url(self, google_news_url: str) -> Optional[str]:  # 실제 기사 URL 리턴
        """
        ③ Stack Overflow 솔루션 활용
        참조: https://stackoverflow.com/questions/79388897/how-to-scrape-google-rssfeed-links/79388987#79388987
        Google News는 JavaScript를 사용하여 페이지를 리다이렉션 시키므로 내부 API를 직접 호출하여 우회
        """    
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(google_news_url)
                soup = BeautifulSoup(response.text, 'html.parser')

                #실제기사 url 정보를 담고 있는 c-wiz 요소 추출
                data_element = soup.select_one("c-wiz[data-p]")
                if not data_element:
                    return None

                # 구글 내부 API 요청 payload 구성
                raw_data = data_element.get("data-p")
                json_data = json.loads(raw_data.replace("%.@.", '["garturlreq",'))
                payload = {
                    "f.req": json.dumps(
                        [
                            [
                                [
                                    "Fbv4je",
                                    json.dumps(json_data[:-6] + json_data[-2:]),
                                    "null",
                                    "generic",
                                ]
                            ]
                        ]
                    )                    
                }

                headers = {
                    "content-type": "application/x-www-form-urlencoded;charset=UTF-8",
                    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",                    
                }

                # 구글 내부 API 호출. 실제 기사 URL 추출
                api_response = await client.post(GOOGLE_NEWS_API_URL, headers=headers, data=payload)

                cleaned_response = api_response.text.replace(")]}'", "")
                response_data = json.loads(cleaned_response)
                article_url = json.loads(response_data[0][2])[1]
                return article_url

            except Exception:
                return None

    @staticmethod
    def extract_chosun_content(html_content):
        """조선일보 기사 내용을 특별 처리"""

        pattern = r"Fusion\.globalContent\s*=\s*({.*?});"

        match = re.search(pattern, html_content, re.DOTALL)

        if match:
            try:
                content_data = json.loads(match.group(1))
                texts = []

                if "content_elements" in content_data:
                    for element in content_data['content_elements']:
                        if element.get("type") == "text" and "content" in element:
                            texts.append(element["content"])

                return "\n\n".join(texts)

            except json.JSONDecodeError:
                pass

        return ""

    async def parse_entry(self, entry) -> dict[str, Optional[str]]:
        """RSS 피드 항목을 파싱합니다"""

        google_news_url = entry.link + KOREA_PARAMS

        # 실제 기사 URL 추출 및 내용 수입
        original_url = await self.extract_article_url(google_news_url)

        content = ""
        if original_url:
            downloaded = trafilatura.fetch_url(original_url)

            if downloaded:
                if (
                    # 조선일보는 특별한 파싱 로직 적용
                    "m.health.chosun.com" not in original_url
                    and "chosun.com" in original_url
                ):
                    content = self.extract_chosun_content(downloaded)
                else:
                    # 일반 기사 추출.  한국어 텍스트 추출에 최적화, 댓글, 이미지, 링크 등 불필요한 요소 제외
                    content = trafilatura.extract(
                        downloaded,
                        include_comments=False,
                        include_images=False,
                        include_links=False,
                        target_language="ko",
                    )

        # 파싱된 뉴스 정보를 dict로 전환
        return {
            "title": entry.title,
            "published_kst": convert_gmt_to_kst(entry.published),
            "source": entry.source.get("title", "Unknown"),
            "google_news_url": google_news_url,
            "original_url": original_url,
            "content": content or "",
        }

    async def collect_rss(self, state: NewsState) -> NewsState:  # 나중에 workflow 의 node 로 사용될거다.
        """RSS 피드를 수집하고 상태를 업데이트 한다"""
        print(f"\n[{self.name}] 🟠 RSS 피드 수집 시작 ")

        try:
            if not self.feed:
                self.load_feed()

            # 비동기로 모든 엔트리 동시 처리

            tasks = [self.parse_entry(entry) for entry in self.feed.entries]
            raw_news = await asyncio.gather(*tasks, return_exceptions=True)

            # 수집된 뉴스를 상태 객체에 저장
            state.raw_news = [
                result
                for result in raw_news
                if not isinstance(result, Exception)  # 실패한 결과만 빼고 상태 업데이트
            ]

            print(f"[{self.name}] 🟠총 {len(state.raw_news)} 개의 뉴스 기사 수집 완료")

        except Exception as e:
            print(f"💢 RSS 피드 수집 중 오류 발생: {e}")
            state.error_log.append(f"RSSCollectorAgent: {str(e)}")

        return state