from dotenv import load_dotenv
load_dotenv()

import os
import requests
from langchain_openai.chat_models.base import ChatOpenAI
from langchain.agents import create_agent
from langchain_core.tools.base import BaseTool
from pydantic import BaseModel, Field
from typing import Type
from ddgs import DDGS  # Duck Duck Go Search 검색엔진
import yfinance as yf

print(f'\tOPENAI_API_KEY={os.getenv("OPENAI_API_KEY")[:20]}')
alpha_vantage_api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
print(f'\t✅ALPHA_VANTAGE_API_KEY={alpha_vantage_api_key[:5]}...')

llm = ChatOpenAI(model='gpt-4o-mini', temperature=0.1)

# ANSI 코드 출력용
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
RESET = "\033[0m"

# ──────────────────────────────────────────────────────────────
# 회사 심볼
# ─────────────────────────────────────────────────────────────

def ddg_search(query, max_results=5):
    # DDGS().text() 는 {"title", "href", "body"} 딕셔너리 리스트를 반환한다.
    results = DDGS().text(query, max_results=max_results)
    return "\n\n".join(
        f"{result['title']}\n{result['body']}\n({result['href']})"
        for result in results
    )

# pydantic 모델로 매개변수 스키마 정의
class StockMarketSymbolSearchToolArgsSchema(BaseModel):
    query: str = Field(
        description="The query you will search for. Example query: Stock Market Symbol for Apple Company"
    )

class StockMarketSymbolSearchTool(BaseTool):
    name: Type[str] = "StockMarketSymbolSearchTool"   # 📌Tool 이름은 띄어쓰기 안됨!
    description: Type[str] = """
        Use this tool to find the stock market symbol for a company.
        It takes a query as an argument.
        """

    # tool 호출시 실행되는 함수
    def _run(self, query):
        print('🟧StockMarketSymbolSearchTool 호출] query=', f"{RED}{query}{RESET}")
        result = ddg_search(query)
        print(f"\n🟧StockMarketSymbolSearchTool 호출 결과\n{GREEN}{result}{RESET}")
        return result

# @tool 을 사용하여 더욱 간단하게 tool 정의 가능.
# StockMarketSymbolSearchTool 을 @tool 로 정의
from langchain.tools import tool

@tool(
        name_or_callable="StockMarketSymbolSearchTool",  # tool 이름
        description="""   
        Use this tool to find the stock market symbol for a company.
        It takes a query as an argument.    
        """,   # @tool 의 description 은 함수의 docstring 보다 우선시 됨.
        args_schema=StockMarketSymbolSearchToolArgsSchema,
)
def search_stock_symbol(query):
    """
    Use this tool to find the stock market symbol for a company.
    It takes a query as an argument.
    """
    # ↑ 함수의 docstring 이 tool의 description 역할을 한다!

    print('🟧 search_stock_symbol 호출] query=', f"{RED}{query}{RESET}")
    result = ddg_search(query)
    print(f"\n🟧 search_stock_symbol 호출 결과\n{GREEN}{result}{RESET}")
    return result

# ──────────────────────────────────────────────────────────────
# 회사 개요 tool
# ──────────────────────────────────────────────────────────────

class CompanySymbolArgsSchema(BaseModel):
    symbol: str = Field(description="Stock symbol of the company.Example: AAPL,TSLA")


class CompanyOverviewTool(BaseTool):
    name: Type[str] = "CompanyOverview"
    description: Type[str] = """
    Use this to get an overview of the financials of the company.
    You should enter a stock symbol.
    """ 

    args_schema: Type[CompanySymbolArgsSchema] = CompanySymbolArgsSchema

    def _run(self, symbol):
        print('🟪CompanyOverviewTool 호출 symbol=', f"{RED}{symbol}{RESET}")

        # AlphaVantage 사용
        # r = requests.get(f"https://www.alphavantage.co/query?function=OVERVIEW&symbol={symbol}&apikey={alpha_vantage_api_key}")
        # result = r.json()   
        
        # yahoo finance 사용
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info  # dict 형태의 회사 개요/기초정보

            if not info or (info.get("currentPrice") is None and info.get("regularMarketPrice") is None):
                return f"💢Error: No overview data found for symbol '{symbol}'"

            result = {
                # 식별/분류 정보
                "symbol": info.get("symbol", symbol),
                "name": info.get("longName") or info.get("shortName"),
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "country": info.get("country"),
                "currency": info.get("currency"),
                # 규모/주식 수
                "marketCap": info.get("marketCap"),  # 시가총액 (현재가 x 발행주식수)
                "sharesOutstanding": info.get("sharesOutstanding"),  # 발행주식수

                # 밸류에이션
                "trailingPE": info.get("trailingPE"),
                "forwardPE": info.get("forwardPE"),
                "trailingEps": info.get("trailingEps"),
                "forwardEps": info.get("forwardEps"),

                # 배당/위헙/가격범위
                "dividendYield": info.get("dividendYield"), # 배당수익률
                "beta": info.get("beta"),   # 시장대비변동성
                "fiftyTwoWeekHigh": info.get("fiftyTwoWeekHigh"),
                "fiftyTwoWeekLow": info.get("fiftyTwoWeekLow"),

                # 수익성/매출
                "profitMargins": info.get("profitMargins"),  # 순이익률
                "returnOnEquity": info.get("returnOnEquity"),
                "totalRevenue": info.get("totalRevenue"),  # 최근 12개월 총매출
                "grossMargins": info.get("grossMargins"),  # 매출총이익률

                # 사업개요
                "description": info.get("longBusinessSummary"),

            }

        except Exception as e:
            return f"💢Error while fetching company overview for {symbol}: {e}"

        print(f"\n🟪CompanyOverviewTool 호출 결과\n{GREEN}{result}{RESET}")
        return result

# ──────────────────────────────────────────────────────────────
# ✅ 손익계산서 툴 — yfinance 로 교체 (API Key 불필요, rate-limit 없음)
# ──────────────────────────────────────────────────────────────

class CompanyIncomeStatementTool(BaseTool):
    name: Type[str] = "CompanyIncomeStatement"
    description: Type[str] = """
    Use this to get the annual income statement of a company (via Yahoo Finance).
    You should enter a stock symbol.
    Returns a list of yearly income statement records (Revenue, Gross Profit,
    Operating Income, Net Income, EPS 등).
    """
    
    args_schema: Type[CompanySymbolArgsSchema] = CompanySymbolArgsSchema

    def _run(self, symbol):
        print('🟩CompanyIncomeStatementTool(yfinance) 호출 symbol=', f"{RED}{symbol}{RESET}")

        try:
            ticker = yf.Ticker(symbol)
            # 연산 손익 계산서 (DataFrame: rows=항목, columns=연도)
            df = ticker.income_stmt  

            if df is None or df.empty:
                return f"💢ERROR: No income statement data found for symbol '{symbol}'."

            df_t = df.T   # 연도가 행이 되도록 전치.
            df_t.index = df_t.index.astype(str)  # Timestamp -> str

            records = []
            for year, row in df_t.iterrows():
                record = {"fiscalDateEnding": year}
                for key, value in row.items():
                    # NaN 값은 None 으로 정리
                    if value is None or (isinstance(value, float) and value != value):
                        record[str(key)] = None
                    else:
                        record[str(key)] = value

                records.append(record)

            print(f"\n🟩CompanyIncomeStatementTool 호출결과 ({len(records)} years)\n{GREEN}{records}{RESET}")
            return records
        
        except Exception as e:
            return f"💢Error while fetching income statement for {symbol}: {e}"

# ──────────────────────────────────────────────────────────────
# ✅ 주가 정보 툴 — yfinance 로 교체 (주봉 weekly performance)
# ──────────────────────────────────────────────────────────────
class CompanyStockPerformanceTool(BaseTool):
    name: Type[str] = "CompanyStockPerformance"
    description: Type[str] = """
    Use this to get the recent weekly stock performance of a company (via Yahoo Finance).
    You should enter a stock symbol.
    Returns the last ~6 months of weekly OHLCV bars and summary stats.
    """
    args_schema: Type[CompanySymbolArgsSchema] = CompanySymbolArgsSchema

    def _run(self, symbol):
        print('🟨CompanyStockPerformanceTool(yfinance) 호출] symbol=', f"{RED}{symbol}{RESET}")

        try:
            ticker = yf.Ticker(symbol)

            # 주봉(weekly) 데이터, 최근 6개월
            hist = ticker.history(period="6mo", interval="1wk", auto_adjust=False)

            if hist is None or hist.empty:
                return f"💢Error: No price history found for symbol '{symbol}'."

            # 최근 12주만 가져오기
            hist = hist.tail(12)

            weekly_bars = []
            for ts, row in hist.iterrows():
                weekly_bars.append({
                    "data": ts.strftime("%Y-%m-%d"),
                    "open": round(float(row["Open"]), 4),
                    "high": round(float(row["High"]), 4),
                    "low": round(float(row["Low"]), 4),
                    "close": round(float(row["Close"]), 4),
                    "volume": int(row["Volume"]),                    
                })

            # 성과 요약정보 추가
            first_close = weekly_bars[0]['close']
            last_close = weekly_bars[-1]['close']
            change_pct = ((last_close - first_close) / first_close) * 100.0

            result = {
                "symbol": symbol,
                "interval": "1 week",
                "weeks_returned": len(weekly_bars),
                "summary": {
                    "first_close": first_close,
                    "last_close": last_close,
                    "period_change_pct": round(change_pct, 2),
                    "period_high": round(float(hist["High"].max()), 4),
                    "period_low": round(float(hist["Low"].min()), 4),
                },
                "weekly_bars": weekly_bars,
            }

            print(f"\n🟨CompanyStockPerformanceTool 호출 결과\n{GREEN}{result}{RESET}")
            return result


        except Exception as e:
            return f"💢ERROR while fetching stock performance for {symbol}: {e}"


agent = create_agent(
    model=llm,
    tools=[
        # StockMarketSymbolSearchTool(),    # <- 이 툴은 회사의 주식 심볼을 알아내는데 사용
        search_stock_symbol,    # @tool 로 정의한 함수는 Tool 객체로 변환됨!

        CompanyOverviewTool(),    # <- 이 툴은 회사의 개요정보를 알아오는데 사용되어야 한다
        CompanyIncomeStatementTool(),   # <- 이 툴은 회사의 손익계산서 정보를 알아오는데 사용되어야 한다.        
        CompanyStockPerformanceTool(),  # <- 이 툴은 회사의 주가 정보를 알아오는데 사용되어야 한다.
    ],
)

prompt = """
    Give me financial information on Cloudflare's stock,
    considering its financials, income statements and stock performance
    and help me analyze if it's a potential good investment.
"""

if __name__ == "__main__":
    # print(f"좋아하는 색은 {RED}빨강색{RESET} {BLUE}파랑색{RESET} {YELLOW}노랑색{RESET} {GREEN}초록색{RESET} 임다")

    # print(ddg_search("엔비디아 의 stock symbol 을 알려줘"))

    result = agent.invoke({
        "messages": [{"role": "user", "content": prompt}],
    })

    print('📌', result['messages'][-1].content)
