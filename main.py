import sys
from PyQt5.QtWidgets import QApplication
from gui import MainWindow

def main():
    """
    애플리케이션 진입점: PyQt5 QApplication 생성 및 MainWindow 표시
    """
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()