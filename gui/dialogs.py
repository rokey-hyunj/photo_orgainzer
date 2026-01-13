from PyQt5.QtWidgets import QMessageBox


def show_info(parent, title: str, message: str) -> None:
    """
    정보 메시지 박스를 표시합니다.
    :param parent: 부모 위젯
    :param title: 대화상자 제목
    :param message: 표시할 메시지 내용
    """
    QMessageBox.information(parent, title, message)


def show_warning(parent, title: str, message: str) -> None:
    """
    경고 메시지 박스를 표시합니다.
    :param parent: 부모 위젯
    :param title: 대화상자 제목
    :param message: 표시할 메시지 내용
    """
    QMessageBox.warning(parent, title, message)


def show_error(parent, title: str, message: str) -> None:
    """
    치명적 오류 메시지 박스를 표시합니다.
    :param parent: 부모 위젯
    :param title: 대화상자 제목
    :param message: 표시할 메시지 내용
    """
    QMessageBox.critical(parent, title, message)


def ask_confirmation(parent, title: str, message: str) -> bool:
    """
    예/아니오 질문 대화상자를 표시하고, 사용자가 '예'를 선택하면 True를 반환합니다.
    :param parent: 부모 위젯
    :param title: 대화상자 제목
    :param message: 질문 내용
    :return: 사용자가 예를 선택하면 True, 아니면 False
    """
    reply = QMessageBox.question(
        parent,
        title,
        message,
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.No
    )
    return reply == QMessageBox.Yes