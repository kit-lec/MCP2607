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

    # TODO ...
    

    