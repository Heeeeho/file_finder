from search_result import SearchResult
from docx import Document
from pptx import Presentation
from pypdf import PdfReader
from openpyxl import load_workbook


 # 파일 형식에 따라 문서 내용을 읽고
 # 사용자가 입력한 키워드를 검색하는 클래스
class ContentSearcher:
    # 파일 확장자를 확인하여 적절한 문서 읽기 함수를 호출
    def search(self, file_path, option):
        ext = file_path.suffix.lower().replace(".", "")

        if ext == "docx":
            lines = self.read_docx(file_path)
        elif ext == "pptx":
            lines = self.read_pptx(file_path)
        elif ext == "pdf":
            lines = self.read_pdf(file_path)
        elif ext == "xlsx":
            lines = self.read_xlsx(file_path)
        else:
            lines = self.read_text_file(file_path)

        return self.find_keyword(file_path, lines, option)

    # 일반 텍스트 파일을 읽는다.
    # UTF-8 인코딩을 우선 시도하고 실패 시 CP949로 재시도
    def read_text_file(self, file_path):
        try:
            return file_path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            try:
                return file_path.read_text(encoding="cp949").splitlines()
            except:
                return []
        except:
            return []

    # Word(.docx) 문서의 모든 문단을 읽어 반환
    def read_docx(self, file_path):
        try:
            doc = Document(file_path)
            return [p.text for p in doc.paragraphs]
        except:
            return []

    # PowerPoint(.pptx) 문서의 슬라이드 텍스트를 추출
    def read_pptx(self, file_path):
        try:
            # PowerPoint 파일 열기
            prs = Presentation(file_path)
            lines = []

            # 모든 슬라이드를 순회하며 텍스트 수집
            for slide_no, slide in enumerate(prs.slides, start=1):
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        lines.append(f"[슬라이드 {slide_no}] {shape.text}")

            return lines
        except:
            return []

    # PDF 문서의 각 페이지 텍스트를 추출
    # Excel(.xlsx) 문서는 별도 함수에서 처리
    def read_pdf(self, file_path):
        try:
            # PDF 파일 열기
            reader = PdfReader(file_path)
            lines = []

            # 페이지별로 텍스트 추출
            for page_no, page in enumerate(reader.pages, start=1):
                text = page.extract_text()

                if text:
                    for line in text.splitlines():
                        lines.append(f"[페이지 {page_no}] {line}")

            return lines
        except:
            return []

    # Excel(.xlsx) 문서의 셀 데이터를 추출
    def read_xlsx(self, file_path):
        try:
            # Excel 파일 열기
            workbook = load_workbook(file_path, data_only=True)
            lines = []

            # 모든 시트를 순회하며 셀 데이터 수집
            for sheet in workbook.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    values = [str(cell) for cell in row if cell is not None]

                    if values:
                        lines.append(
                            f"[{sheet.title}] {' '.join(values)}"
                        )

            return lines

        except:
            return []

    # 추출된 텍스트에서 키워드를 검색하고 검색 결과를 SearchResult 객체로 저장
    def find_keyword(self, file_path, lines, option):
        # 검색 결과 저장 리스트
        results = []

        # 대소문자 무시 옵션 적용
        keyword = option.keyword.lower() if option.ignore_case else option.keyword

        # 모든 문장을 순회하며 키워드 검색 수행
        for idx, line in enumerate(lines, start=1):
            target = line.lower() if option.ignore_case else line

            if keyword in target:
                # 검색 결과 객체 생성 및 저장
                results.append(
                    SearchResult(
                        file_path=file_path,
                        line_no=idx,
                        content=line.strip()
                    )
                )

        return results