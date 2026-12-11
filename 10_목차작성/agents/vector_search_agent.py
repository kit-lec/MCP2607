from langchain_core.prompts import PromptTemplate
from langchain.messages import AIMessage

from datetime import datetime

from config import Config
from state import State
from utils import get_outline
from tools import retrieve
from models import Task

class VectorSearchAgent:
    """벡터 DB 검색을 통해 목차(outline) 작성에 필요한 정보를 확보하는 에이전트"""

    def __init__(self, llm):
        self.llm = llm

    def search(self, state: State) -> State:
        print("\n\n💙====== VECTOR SEARCH AGENT ======")
    
        tasks = state.get('task_history', [])
        task = tasks[-1]
        if task.agent != "vector_search_agent":
            raise ValueError(f"Vector Search Agent가 아닌 agent가 Vector Search Agent를 시도하고 있습니다.\n {task}")        

        vector_search_system_prompt = PromptTemplate.from_template(
            """
            너는 다른 AI Agent 들이 수행한 작업을 바탕으로,
            목차(outline) 작성에 필요한 정보를 벡터 검색을 통해 찾아내는 Agent이다.

            현재 목차(outline)을 작성하는데 필요한 정보를 확보하기 위해,
            다음 내용을 활용해 적절한 벡터 검색을 수행하라.

            - 검색 목적: {mission}
            --------------------------------
            - 과거 검색 내용: {references}
            --------------------------------
            - 이전 대화 내용: {messages}
            --------------------------------
            - 목차(outline): {outline}
            """
        )

        mission = task.description
        references = state.get("references", {"queries": [], "docs": []})
        messages = state['messages']
        outline = get_outline(Config.ROOT_DIR)

        inputs = {
            "mission": mission,
            "references": references,
            "messages": messages,
            "outline": outline,
        }

        llm_with_retriever = self.llm.bind_tools([retrieve])

        vector_search_chain = vector_search_system_prompt | llm_with_retriever

        search_plans = vector_search_chain.invoke(inputs)

        for tool_call in search_plans.tool_calls:
            print('------------------------------', tool_call)

            args = tool_call['args']
            query = args['query']

            retrieved_docs = retrieve.invoke(query)

            # 위 retriev 된 docs 도 references 에 추가한다
            references['queries'].append(query)
            references['docs'] += retrieved_docs


        # 한 문서가 여러 질문에 대한 답을 모두 포함할수도 있고
        # 벡터DB에 저장된 문서의 종류가 많이 않을수도 있다.
        # 이경우 벡터검색에서 '같은문서' 가 반복해서 나올수 있다.
        # 이를 중복 없이 처리하기 위해 page_content 를 set 를 사용해 담는다

        unique_docs = []
        unique_page_contents = set()

        for doc in references['docs']:
            if doc.page_content not in unique_page_contents:
                unique_docs.append(doc)
                unique_page_contents.add(doc.page_content)

        references['docs'] = unique_docs  # 중복없이 정리된 문서들만 담는다.

        # 검색 결과 출력 - 쿼리 출력
        print("Queries:---------------------------------")
        queries = references["queries"]
        for query in queries:
            print(query)

        # 검색 결과 출력 - 문서 청크 출력
        print("References:------------------------------")
        for doc in references['docs']:
            print(doc.page_content[:100])
            print('---------------------------')

        # task 완료 처리
        tasks[-1].done = True
        tasks[-1].done_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 새로운 task 추가
        new_task = Task(
            agent = "communicator",
            done = False,
            description="AI팀의 진행상황을 사용자에게 보고하고, 사용자의 의견을 파악하기 위한 대화를 나눈다",
            done_at = "",
        )
        tasks.append(new_task)

        # 메세지 추가
        msg_str = f"[VECTOR SEARCH AGENT] 다음 질문에 대한 검색 완료: {queries}"
        message = AIMessage(msg_str)
        print(msg_str)
        messages.append(message)


        print("\n\n💙====== VECTOR SEARCH AGENT 종료======")

        return {
            "messages":messages,
            "task_history": tasks,
            "references": references,
        }


