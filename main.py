import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

from search_option import SearchOption
from file_finder import FileFinder
from content_searcher import ContentSearcher

import threading
import time
import traceback
import sys
from datetime import datetime
from pathlib import Path


class FileSearchApp:
    """
    문서 검색 프로그램의 GUI 클래스
    사용자가 폴더, 검색어, 확장자, 대소문자 옵션을 선택하고
    버튼 클릭으로 검색을 실행할 수 있도록 한다.
    """

    def __init__(self, root):
        # 기본 창 설정
        self.root = root
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.root.title("DocFinder - 멀티 포맷 문서 검색기")
        self.root.geometry("1120x820")
        self.root.minsize(1000, 760)
        # 운영체제별 기본 폰트 설정
        self.default_font = "Malgun Gothic" if sys.platform.startswith("win") else "SF Pro Display"
        self.mono_font = "Consolas" if sys.platform.startswith("win") else "Menlo"
        # 앱 실행 중 발생한 오류를 기록할 로그 파일 경로
        # 배포 후에는 실행 파일 위치가 쓰기 불가능한 경로일 수 있으므로
        # 사용자 문서 폴더 아래에 로그를 저장한다.
        log_dir = Path.home() / "Documents" / "DocFinder"
        log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file_path = log_dir / "docfinder_error_log.txt"

        # macOS/Windows 공통 복사 단축키 설정
        # Edit > Copy는 동작하지만 Cmd+C가 전달되지 않는 경우가 있어 앱 전체 단축키로 보완한다.
        self.root.bind_all("<Command-KeyPress-c>", self.copy_focused_selection)
        self.root.bind_all("<Command-KeyPress-C>", self.copy_focused_selection)
        self.root.bind_all("<Control-KeyPress-c>", self.copy_focused_selection)
        self.root.bind_all("<Control-KeyPress-C>", self.copy_focused_selection)

        # 사용 가능한 확장자 목록
        self.extension_list = [
            "txt", "docx", "pptx", "pdf", "xlsx", "md"
        ]

        # 화면에서 사용할 변수 설정
        self.folder_path_var = tk.StringVar()
        self.keyword_var = tk.StringVar()
        self.ignore_case_var = tk.StringVar(value="y (무시)")
        self.extension_vars = {
            ext: tk.BooleanVar(value=True)
            for ext in self.extension_list
        }


        # UI 디자인 스타일 설정
        self.setup_style()

        # 화면 구성
        self.create_widgets()
        # __init__ 메서드 마지막 줄이나 create_widgets 하단에 추가

    def setup_style(self):
        self.root.configure(bg="#eef2ff")

    def create_widgets(self):
        """화면에 표시될 모든 위젯을 생성한다."""
        # 전체 컨테이너
        container = ctk.CTkFrame(self.root, fg_color="#eef2ff", corner_radius=0)
        container.pack(fill="both", expand=True, padx=0, pady=0)

        # 입력 카드 영역
        input_card = ctk.CTkFrame(
            container,
            corner_radius=20,
            fg_color="#ffffff"
        )
        input_card.pack(fill="x", padx=40, pady=(28, 12))
        input_card.grid_columnconfigure(0, weight=1)
        input_card.grid_columnconfigure(1, weight=0)

        # 입력 카드 내부 여백을 만들기 위한 패딩값
        inner_pad_x = 28
        inner_pad_y = 12

        # 폴더 선택 영역
        folder_label = ctk.CTkLabel(input_card, text="검색할 폴더", font=(self.default_font, 12, "bold"))
        folder_label.grid(row=0, column=0, columnspan=2, sticky="w", padx=inner_pad_x, pady=(inner_pad_y, 6))

        folder_entry = ctk.CTkEntry(
            input_card,
            textvariable=self.folder_path_var,
            height=42,
            corner_radius=12,
            placeholder_text="검색할 폴더를 선택하세요",
            fg_color="#f8fafc",
            border_color="#d1d5db",
            border_width=1
        )
        folder_entry.grid(row=1, column=0, sticky="ew", padx=(inner_pad_x, 12), pady=(0, 8))

        folder_button = ctk.CTkButton(
            input_card,
            text="폴더 선택",
            height=42,
            width=150,
            corner_radius=12,
            command=self.select_folder
        )
        folder_button.grid(row=1, column=1, sticky="ew", padx=(0, inner_pad_x), pady=(0, 8))

        # 검색어 입력 영역
        keyword_label = ctk.CTkLabel(input_card, text="검색어", font=(self.default_font, 12, "bold"))
        keyword_label.grid(row=2, column=0, columnspan=2, sticky="w", padx=inner_pad_x, pady=(10, 6))

        keyword_entry = ctk.CTkEntry(
            input_card,
            textvariable=self.keyword_var,
            height=42,
            corner_radius=12,
            placeholder_text="검색어 입력",
            fg_color="#f8fafc",
            border_color="#d1d5db",
            border_width=1
        )
        keyword_entry.grid(row=3, column=0, columnspan=2, sticky="ew", padx=inner_pad_x, pady=(0, 14))

        # 확장자 섹션 라벨
        extension_label = ctk.CTkLabel(
            input_card,
            text="파일 형식 선택",
            font=(self.default_font, 12, "bold"),
            text_color="#111827"
        )
        extension_label.grid(row=4, column=0, columnspan=2, sticky="w", padx=inner_pad_x, pady=(0, 6))

        # 확장자 필터 영역
        extension_frame = ctk.CTkFrame(
            input_card,
            corner_radius=15,
            fg_color="#f9fafb"
        )
        extension_frame.grid(row=5, column=0, columnspan=2, sticky="ew", padx=inner_pad_x, pady=(0, 12))

        for idx, ext in enumerate(self.extension_list):
            check = ctk.CTkCheckBox(
                extension_frame,
                text=ext.upper(),
                variable=self.extension_vars[ext]
            )
            check.grid(
                row=0,
                column=idx,
                sticky="w",
                padx=14,
                pady=10
            )

        # 대소문자 옵션 영역
        option_label = ctk.CTkLabel(input_card, text="대소문자 무시", font=(self.default_font, 12, "bold"))
        option_label.grid(row=6, column=0, sticky="w", padx=inner_pad_x, pady=(0, 6))

        ignore_case_combo = ctk.CTkComboBox(
            input_card,
            values=["y (무시)", "n (구분)"],
            variable=self.ignore_case_var,
            width=180,
            height=38,
            corner_radius=12,
            fg_color="#f8fafc",
            border_color="#d1d5db",
            button_color="#dbeafe",
            button_hover_color="#bfdbfe",
            dropdown_fg_color="#ffffff",
            dropdown_hover_color="#eff6ff",
            text_color="#111827",
            state="readonly"
        )
        ignore_case_combo.grid(row=7, column=0, sticky="w", padx=inner_pad_x, pady=(0, inner_pad_y))

        # 실행 버튼
        self.run_button = ctk.CTkButton(
            input_card,
            text="검색 실행",
            height=44,
            width=170,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            corner_radius=14,
            command=self.start_search
        )
        self.run_button.grid(row=7, column=1, sticky="e", padx=(0, inner_pad_x), pady=(0, inner_pad_y))

        # 상태 표시 영역
        self.status_var = tk.StringVar(value="대기 중")
        status_label = ctk.CTkLabel(
            container,
            textvariable=self.status_var,
            font=(self.default_font, 12)
        )
        status_label.pack(anchor="w", padx=40, pady=(0, 6))

        # 결과 출력 영역
        result_header = ctk.CTkFrame(container, fg_color="#eef2ff", corner_radius=0)
        result_header.pack(fill="x", padx=40, pady=(4, 8))

        result_label = ctk.CTkLabel(
            result_header,
            text="검색 결과",
            font=(self.default_font, 18, "bold"),
            text_color="#111827"
        )
        result_label.pack(side="left")

        copy_button = ctk.CTkButton(
            result_header,
            text="📋 결과 복사",
            width=120,
            height=32,
            corner_radius=10,
            fg_color="#374151",
            hover_color="#1f2937",
            command=self.copy_result_text
        )
        copy_button.pack(side="right")

        self.result_text = ctk.CTkTextbox(
            container,
            corner_radius=18,
            font=(self.mono_font, 12),
            fg_color="#ffffff",
            border_width=1,
            border_color="#e5e7eb",
            wrap="none"
        )
        self.result_text.pack(fill="both", expand=True, padx=40, pady=(0, 18))
        # CTkTextbox 내부 Text 위젯 저장
        # 선택 영역 복사는 별도 단축키를 강제로 구현하지 않고 기본 기능을 사용한다.
        self.result_text_widget = self.result_text._textbox
        

    def select_folder(self):
        """운영체제 폴더 선택 팝업을 열어 검색 경로를 선택한다."""
        selected_path = filedialog.askdirectory(title="검색할 폴더 선택")

        if selected_path:
            self.folder_path_var.set(selected_path)
            self.status_var.set("폴더가 선택되었습니다.")

    def start_search(self):
        """검색 실행 전 입력값을 검증하고 별도 스레드에서 검색을 시작한다."""
        root_path = self.folder_path_var.get().strip()
        keyword = self.keyword_var.get().strip()
        extensions = [
            ext for ext, selected in self.extension_vars.items()
            if selected.get()
        ]

        if not root_path:
            messagebox.showwarning("입력 오류", "검색할 폴더를 선택해주세요.")
            return

        if not keyword:
            messagebox.showwarning("입력 오류", "검색어를 입력해주세요.")
            return

        if not extensions:
            messagebox.showwarning("입력 오류", "검색할 확장자를 하나 이상 선택해주세요.")
            return

        # 검색 중 버튼 비활성화
        self.run_button.configure(state="disabled")
        self.status_var.set("검색 중입니다...")
        self.clear_result()
        self.write_result("검색을 시작합니다...\n")
        self.write_result(f"디버그 로그 파일: {self.log_file_path}\n")

        # UI 멈춤 방지를 위해 별도 스레드에서 검색 수행
        search_thread = threading.Thread(
            target=self.run_search,
            args=(root_path, keyword, extensions),
            daemon=True
        )
        search_thread.start()
        

    def run_search(self, root_path, keyword, extensions):
        """실제 파일 탐색 및 키워드 검색을 수행한다."""
        try:
            ignore_case = self.ignore_case_var.get().startswith("y")

            option = SearchOption(
                root_path=root_path,
                keyword=keyword,
                extensions=extensions,
                ignore_case=ignore_case
            )

            finder = FileFinder()
            searcher = ContentSearcher()

            start_time = time.time()
            files = finder.find_files(option)

            all_results = []

            for idx, file in enumerate(files, start=1):
                # 현재 검색 중인 파일 상태 표시
                self.root.after(
                    0,
                    self.status_var.set,
                    f"검색 중... {idx}/{len(files)} - {file.name}"
                )

                try:
                    results = searcher.search(file, option)
                    all_results.extend(results)
                except Exception as file_error:
                    error_message = (
                        f"[파일 검색 오류]\n"
                        f"파일: {file}\n"
                        f"오류: {file_error}\n"
                    )
                    all_results.append(
                        type(
                            "ErrorResult",
                            (),
                            {
                                "file_path": file,
                                "line_no": "ERROR",
                                "content": error_message
                            }
                        )()
                    )

            end_time = time.time()

            # 검색 결과 출력
            self.root.after(
                0,
                self.show_search_result,
                files,
                all_results,
                end_time - start_time
            )

        except Exception as e:
            # 예외 발생 시 UI에 에러 메시지 표시
            self.root.after(0, self.show_error, e)

    def show_search_result(self, files, all_results, elapsed_time):
        """검색 결과를 화면에 출력한다."""
        self.clear_result()

        if not all_results:
            self.write_result("검색 결과가 없습니다.\n")
        else:
            for result in all_results:
                self.write_result("\n--------------------\n")
                self.write_result(f"파일: {result.file_path}\n")
                self.write_result(f"위치: {result.line_no}\n")
                self.write_result(f"내용: {result.content}\n")

        self.write_result("\n====================\n")
        self.write_result(f"검색한 파일 수: {len(files)}\n")
        self.write_result(f"검색 결과 수: {len(all_results)}\n")
        self.write_result(f"소요 시간: {elapsed_time:.2f}초\n")

        self.status_var.set("검색 완료")
        self.run_button.configure(state="normal")


    def copy_focused_selection(self, event=None):
        """현재 포커스된 입력창 또는 결과창의 선택 영역을 클립보드에 복사한다."""
        focus_widget = self.root.focus_get()

        # 결과창 또는 입력창 등 현재 포커스된 Text/Entry 계열 위젯에서 선택 영역 복사 시도
        try:
            selected_text = focus_widget.get("sel.first", "sel.last")
        except Exception:
            try:
                selected_text = focus_widget.selection_get()
            except Exception:
                return None

        if not selected_text:
            return None

        self.root.clipboard_clear()
        self.root.clipboard_append(selected_text)
        self.root.update()

        # 결과창에서 복사한 경우에만 상태 문구 갱신
        if focus_widget == self.result_text_widget:
            self.status_var.set("선택한 검색 결과가 클립보드에 복사되었습니다.")

        return "break"
        

    def show_error(self, error):
        """프로그램 실행 중 발생한 에러를 화면과 로그 파일에 표시한다."""
        error_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        error_trace = traceback.format_exc()

        debug_message = (
            "오류가 발생했습니다.\n\n"
            f"발생 시간: {error_time}\n"
            f"에러 종류: {type(error).__name__}\n"
            f"에러 내용: {error}\n\n"
            "아래 내용은 디버깅용 상세 정보입니다.\n"
            "앱 배포 후 문제가 발생하면 이 내용을 확인하면 됩니다.\n\n"
            "===== DEBUG TRACEBACK =====\n"
            f"{error_trace}\n"
        )

        self.clear_result()
        self.write_result(debug_message)

        try:
            with open(self.log_file_path, "a", encoding="utf-8") as log_file:
                log_file.write("\n" + "=" * 80 + "\n")
                log_file.write(debug_message)
        except Exception:
            self.write_result("\n로그 파일 저장 중 추가 오류가 발생했습니다.\n")

        self.status_var.set("오류 발생 - 검색 결과 창에서 상세 내용을 확인하세요")
        self.run_button.configure(state="normal")
        
        messagebox.showerror(
            "실행 오류",
            "오류가 발생했습니다. 검색 결과 창에 상세 디버깅 정보를 표시했습니다."
        )

    def clear_result(self):
        """검색 결과 화면을 초기화한다."""
        self.result_text.delete("1.0", "end")

    def write_result(self, text):
        """검색 결과 화면에 텍스트를 추가한다."""
        self.result_text.insert("end", text)
        self.result_text.see("end")



    def copy_result_text(self):
        """검색 결과창의 전체 내용을 클립보드에 복사한다."""
        # 중요: CustomTkinter 위젯 대신 내부 실제 Text 위젯(_textbox)에서 텍스트를 가져옵니다.
        result_text = self.result_text_widget.get("1.0", "end-1c").strip()

        if not result_text:
            messagebox.showinfo("복사 안내", "복사할 검색 결과가 없습니다.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(result_text)
        
        # OS 클립보드에 데이터가 완전히 전달되도록 이벤트를 업데이트합니다.
        self.root.update() 
        
        self.status_var.set("검색 결과가 클립보드에 복사되었습니다.")
        messagebox.showinfo("복사 완료", "검색 결과가 클립보드에 복사되었습니다.")



if __name__ == "__main__":
    root = ctk.CTk()
    app = FileSearchApp(root)
    root.mainloop()