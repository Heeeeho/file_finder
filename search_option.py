# 사용자가 입력한 검색 조건을 저장하는 클래스
# 검색 경로, 검색어, 확장자, 대소문자 옵션을 관리
class SearchOption:
    def __init__(self, root_path, keyword, extensions, ignore_case=True):
        # 검색 대상 폴더 경로
        self.root_path = root_path
        # 사용자가 입력한 검색어
        self.keyword = keyword
        # 검색 대상 확장자 목록
        self.extensions = extensions
        # 대소문자 무시 여부
        self.ignore_case = ignore_case