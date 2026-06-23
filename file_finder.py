from pathlib import Path


# 지정된 폴더를 탐색하여 검색 조건에 맞는 파일 목록을 수집하는 클래스
class FileFinder:
    # 검색 경로를 탐색하여 지정된 확장자 파일 목록을 반환
    def find_files(self, option):
        # 사용자로부터 입력받은 검색 경로 설정
        root = Path(option.root_path)

        # 경로가 존재하지 않을 경우 예외 발생
        if not root.exists():
            raise FileNotFoundError("폴더가 존재하지 않습니다.")

        # 검색된 파일 목록 저장
        result = []

        # 하위 폴더를 포함하여 모든 파일 탐색
        for file in root.rglob("*"):
            # 폴더가 아닌 실제 파일만 처리
            if file.is_file():
                # 파일 확장자 추출 및 소문자 변환
                ext = file.suffix.replace(".", "").lower()

                # 사용자가 지정한 확장자와 일치하는 경우 저장
                if ext in option.extensions:
                    result.append(file)

        # 조건에 맞는 파일 목록 반환
        return result
    