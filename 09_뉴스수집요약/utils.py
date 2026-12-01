from datetime import datetime, timedelta
import re

def clean_html(html_text: str) -> str:
    """HTML 태그 제거"""

    if not html_text: 
        return ""

    # ① 정규표현식으로 HTML 태그 제거: <태그명>내용</태그명> 패턴 매칭   
    #  (예시)
    #     입력: "<div>안녕하세요 <span>여러분</span> 반갑습니다</div>"
    #     출력: '안녕하세요 여러분 반갑습니다'
    clean_text = re.sub("<.*?>", "", html_text)

    # 연속된 공백은 하나의 공백으로 정리
    #    HTML 태그를 제거한 후에는 불규칙한 공백이 남게 됩니다. 
    #    \s+ 패턴은 연속된 모든 종류의 공백 문자를 찾아서 하나의 스페이스로 바꾸는 데 사용합니다
    #    (예시: "안녕 \n\n 하세요" "안녕 하세요").    
    clean_text = re.sub(r"\s+", " ", clean_text).strip()
    return clean_text

# 긴 ~ 뉴스 내용을 미리보기로 보여줄때 사용.
def truncate_text(text: str, max_length: int = 500) -> str:
    """텍스트를 적절한 길이로 자르기"""
    if not text or len(text) <= max_length:
        return text

    return text[:max_length] + "..."

# RSS 피드의 날짜는 보통 RFC-822 형식(예시: "Mon, 25 Dec 2023 10:30:00 GMT")으로 제공. ← 끝에 시간대 정보가 포함된다.
# 여기에 9시간 더해주면 한국시간 된다.
def convert_gmt_to_kst(gmt_time_str: str) -> str:
    """GMT시간을 KST로 변환합니다"""
    KST_OFFSET_HOURS = 9
    gmt_time = datetime.strptime(gmt_time_str, "%a, %d %b %Y %H:%M:%S GMT")
    kst_time = gmt_time + timedelta(hours=KST_OFFSET_HOURS)
    return kst_time.strftime("%Y-%m-%d %H:%M:%S")  # "2026-12-01 21:13:45" 형식의 문자열로 리턴.

# 테스트
if __name__ == "__main__":
    print(clean_html("   <div>호랑이가 <b>담</b>을 넘거간다... </div>   "))
    print(convert_gmt_to_kst("Mon, 25 Dec 2023 10:30:00 GMT"))

