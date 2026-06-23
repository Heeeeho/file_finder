# 검색 결과 정보를 저장하는 클래스
# 검색된 파일 경로, 위치, 내용을 보관
class SearchResult:
    def __init__(self, file_path, line_no, content):
        # 검색된 파일 경로
        self.file_path = file_path
        # 검색어가 발견된 위치
        self.line_no = line_no
        # 검색된 문장 내용
        self.content = content