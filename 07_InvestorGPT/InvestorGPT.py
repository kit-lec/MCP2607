import os
import time
from dotenv import load_dotenv

load_dotenv()

print(f'✅ {os.path.basename( __file__ )} 실행됨 {time.strftime('%Y-%m-%d %H:%M:%S')}')  # 실행파일명, 현재시간출력
print(f'\tOPENAI_API_KEY={os.getenv("OPENAI_API_KEY")[:20]}...') # OPENAI_API_KEY 필요!
alpha_vantage_api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
print(f'\tALPHA_VANTAGE_API_KEY={alpha_vantage_api_key[:5]}...')

#─────────────────────────────────────────────────────────────────────────────────────────
import streamlit as st
from langchain.messages import HumanMessage, SystemMessage
from langchain_openai.chat_models.base import ChatOpenAI

# ────────────────────────────────────────
# 🎃 LLM 로직
# ────────────────────────────────────────
llm = ChatOpenAI(
    temperature=0.1, 
    model='gpt-4o',
)

# ────────────────────────────────────────
# ♒ Tools & Agent
# ────────────────────────────────────────

from Tools import agent

# ────────────────────────────────────────
# 🍇 file load & cache
# ────────────────────────────────────────



# ────────────────────────────────────────
# ⭕ Streamlit 로직
# ────────────────────────────────────────
st.set_page_config(
    page_title="InvestorGPT",
    page_icon="💼",
)

st.markdown(
    """
    # InvestorGPT
            
    Welcome to InvestorGPT.
            
    Write down the name of a company and our Agent will do the research for you.
"""
)

company = st.text_input("Write the name of the company you are interested on.")

if company:
    result = agent.invoke({
        "messages": [
            SystemMessage(
                content = """
                You are a hedge fund manager.           
                You evaluate a company and provide your opinion and reasons why the stock is a buy or not.    
                Consider the performance of a stock, the company overview and the company income statement.           
                Be assertive in your judgement and recommend the stock or advise the user against it.
                """
            ),
            HumanMessage(content = company),
        ],
    })

    st.write(result['messages'][-1].content.replace('$', r"\$"))