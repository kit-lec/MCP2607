from dotenv import load_dotenv
load_dotenv()

from tavily import TavilyClient
import trafilatura
from langchain_core.tools import tool
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from datetime import datetime
import json

from config import Config

# RAG 설정
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

# Embedding
embedding = OpenAIEmbeddings(model="text-embedding-3-large")

# 벡터DB 저장경로
persistent_directory = f"{Config.DATA_DIR}/chroma_store"

# Chroma 생성
vectorstore = Chroma(
    persist_directory=persistent_directory,
    embedding_function=embedding,
)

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


def web_page_to_document(web_page):

    if len(web_page['raw_content']) > len(web_page['content']):
        page_content = web_page['raw_content']
    else:
        page_content = web_page['content']

    # Document 로 변환
    document = Document(
        page_content=page_content,
        metadata = {
            'title': web_page['title'],
            'source': web_page['url'],
        }
    )

    return document

def web_page_json_to_documents(json_file):
    """json 파일을 읽어 Document list 로 리턴"""
    with open(json_file, "r", encoding='utf-8') as f:
        resources = json.load(f)

    documents = []

    for web_page in resources:
        document = web_page_to_document(web_page)
        documents.append(document)

    return documents

def split_documents(documents, chunk_size=1000, chunk_overlap=100):
    print('Splitting documents...')
    print(f"{len(documents)}개의 문서를 {chunk_size}자 크기로 중첩 {chunk_overlap}자로 분할합니다.\n")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )

    splits = text_splitter.split_documents(documents)

    print(f"총 {len(splits)}개의 문서로 분할되었습니다.")
    # input()  # 확인용
    return splits

def documents_to_chroma(documents, chunk_size=1000, chunk_overlap=100):
    """documents 를 Chroma DB 에 저장
        ★documents 의 url 들과 이미 벡터DB 에 있는 url 들을 비교해서
        중복되지 않은 새로운 Document 만 벡터DB에 추가
    """
    print("Documents 를 Chroma DB 에 저장합니다")

    # documents 의 url 가져오기
    urls = [document.metadata['source'] for document in documents]

    # 이미 vectorstore 에 저장된 url 가져오기
    stored_metadatas = vectorstore._collection.get()['metadatas']
    stored_web_urls = [metadata['source']  for metadata in stored_metadatas]

    # 기존 벡터DB 에 없었던 새로운 url 만 남기기
    new_urls = set(urls) - set(stored_web_urls)

    # 새로운 urls 에 대한 documents 만 남기기
    new_documents = []

    for document in documents:
        if document.metadata['source'] in new_urls:
            new_documents.append(document)
            print(document.metadata)

    # 새로운 documents 를 Chroma DB 에 저장
    splits = split_documents(new_documents, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    if splits:
        vectorstore.add_documents(splits)
    else:
        print("No new urls to process")

def add_web_pages_json_to_chroma(json_file, chunk_size=1000, chunk_overlap=100):
    """json 파일에서 documents 를 만들고, Chroma DB 에 저장"""
    documents = web_page_json_to_documents(json_file)
    documents_to_chroma(documents, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

@tool
def retrieve(query: str, top_k: int=5):
    """
    주어진 query 에 대해 벡터 검색을 수행하고, 결과를 리턴.
    """
    retriever = vectorstore.as_retriever(search_kwargs={"k": top_k})
    retrieved_docs = retriever.invoke(query)

    return retrieved_docs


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
    # results, resources_json_path = web_search.invoke("HYBE 와 JYP 의 경영전략과 기업 문화를 비교하는 내용으로 목차를 써줘")
    # print(results)
    # print(resources_json_path)

    # result = load_web_page("https://eiec.kdi.re.kr/publish/columnView.do?cidx=15029&ccode=&pp=20&pg=&sel_year=2025&sel_month=01")
    # print(result)

    # documents = web_page_json_to_documents(f'{Config.DATA_DIR}/resources_2026_1210_214214.json')
    # print(documents[-1])
    # splits = split_documents(documents)
    # print(splits)

    # add_web_pages_json_to_chroma(f"{Config.DATA_DIR}/resources_2026_1210_214214.json")

    retrieved_docs = retrieve.invoke({"query": "HYBE 의 기업문화"})
    print(retrieved_docs)

