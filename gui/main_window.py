import sqlite3
import logging
from pathlib import Path

from PyQt5.QtWidgets import (
    QMainWindow, QLabel, QListWidget, QPushButton,
    QHBoxLayout, QVBoxLayout, QWidget, QFileDialog
)

from utils import (
    scan_photos,
    get_exif_location,
    reverse_geocode,
    encode_image_to_base64,
    infer_location_via_ai
)
from gui.dialogs import show_warning, show_info, ask_confirmation
from utils.config import DB_PATH


def init_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS photos (
                path TEXT PRIMARY KEY,
                label TEXT,
                guessed INTEGER DEFAULT 0,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
    except Exception as e:
        logging.error(f"DB init error: {e}")
    finally:
        conn.close()


def normalize_label(label: str) -> str:
    """단순 정제: ','로 분리하여 첫 부분만 사용"""
    return label.split(',')[0] if label else 'Unknown'


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("여행 사진 자동 분류기")
        self.setGeometry(200, 200, 800, 600)

        self.base_dir = None
        self.preview_tasks = []  # List of tuples (source_path, dest_folder)

        init_db()
        self.init_ui()

    def init_ui(self):
        # 설명 레이블
        self.label = QLabel("폴더를 선택하고 '미리보기'를 클릭하세요.")

        # 분류 결과 목록(미리보기 & 이동 내역)
        self.list_widget = QListWidget()

        # 버튼
        self.btn_select = QPushButton("폴더 선택")
        self.btn_preview = QPushButton("미리보기")
        self.btn_confirm = QPushButton("이동 및 저장")
        self.btn_confirm.setEnabled(False)

        self.btn_select.clicked.connect(self.select_folder)
        self.btn_preview.clicked.connect(self.preview_classify)
        self.btn_confirm.clicked.connect(self.confirm_classify)

        # 레이아웃
        top_layout = QHBoxLayout()
        top_layout.addWidget(self.btn_select)
        top_layout.addWidget(self.btn_preview)
        top_layout.addWidget(self.btn_confirm)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addLayout(top_layout)
        layout.addWidget(self.list_widget)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def select_folder(self):
        path = QFileDialog.getExistingDirectory(self, "사진 폴더 선택")
        if path:
            self.base_dir = path
            self.label.setText(f"기준 폴더: {path}")
            self.list_widget.clear()
            self.btn_confirm.setEnabled(False)
        else:
            show_warning(self, "선택 취소", "폴더가 선택되지 않았습니다.")

    def preview_classify(self):
        if not self.base_dir:
            show_warning(self, "오류", "먼저 폴더를 선택하세요.")
            return

        self.preview_tasks.clear()
        self.list_widget.clear()

        for photo_path in scan_photos(self.base_dir):
            # EXIF 기반 위치 추출
            lat, lon = get_exif_location(photo_path)
            if lat is not None and lon is not None:
                place = reverse_geocode(lat, lon)
            else:
                place = infer_location_via_ai(photo_path)

            if not place:
                place = "Unknown"
            place = normalize_label(place)

            self.preview_tasks.append((photo_path, place))
            self.list_widget.addItem(f"{Path(photo_path).name} → {place}")

        if self.preview_tasks:
            self.btn_confirm.setEnabled(True)
            show_info(self, "미리보기 완료", "분류할 목록이 준비되었습니다. 이동 및 저장 버튼을 눌러주세요.")
        else:
            show_warning(self, "알림", "분류할 사진이 없습니다.")

    def confirm_classify(self):
        # 사용자 확인
        if not ask_confirmation(self, "확인", "선택된 사진을 해당 폴더로 이동하고 저장하시겠습니까? 이 작업은 되돌릴 수 없습니다."):
            return

        self.list_widget.clear()

        for src, place in self.preview_tasks:
            try:
                dst_dir = Path(self.base_dir) / place
                dst_dir.mkdir(exist_ok=True)
                new_path = dst_dir / Path(src).name
                Path(src).rename(new_path)

                # DB 저장
                with sqlite3.connect(DB_PATH) as conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT OR IGNORE INTO photos (path, label, guessed) VALUES (?, ?, ?)",
                        (str(new_path), place, 1)
                    )
                    conn.commit()

                self.list_widget.addItem(f"{Path(src).name} → {place}")

            except Exception as e:
                logging.error(f"파일 이동 실패 {src} -> {place}: {e}")
                self.list_widget.addItem(f"오류: {Path(src).name}")

        self.btn_confirm.setEnabled(False)
        show_info(self, "완료", "사진 이동 및 저장이 완료되었습니다.")