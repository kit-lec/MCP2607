from dotenv import load_dotenv
load_dotenv()

from datetime import datetime

from langchain_openai import ChatOpenAI
from langchain.messages import HumanMessage, SystemMessage

from config import Config
from state import State
from workflow import create_book_writer_workflow

from utils import save_state

def main():
    """책 목차 작성 AI팀의 메인 실행 함수"""

    llm = ChatOpenAI(model=Config.MODEL_NAME)
    graph = create_book_writer_workflow(llm)

    # 초기상태 준비
    state = State(
        messages=[
            SystemMessage(
                f"""
            너희 AI들은 사용자의 요구에 맞는 책을 쓰는 작가팀이다.
            사용자가 사용하는 언어로 대화하라.

            현재시각은 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}이다.

            """
            ),
        ],
        task_history = [],
    )


    # 사용자의 입력을 받아 graph 실행
    while True:
        user_input = input("\n👤User\t: ").strip()

        if user_input.lower() in ["exit", "quit", "q"]:
            print("Goodbye!")
            break

        state['messages'].append(HumanMessage(user_input))
        state = graph.invoke(state)

        print('\n------------------------ MESSAGE COUNT\t', len(state['messages']))

        save_state(Config.ROOT_DIR, state)  

if __name__ == "__main__":
    main()















