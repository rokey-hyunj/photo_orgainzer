import os
from typing import Iterator


def scan_photos(base_dir: str) -> Iterator[str]:
    """
    주어진 디렉터리를 재귀적으로 탐색하여 이미지 파일 경로를 반환합니다.
    지원 확장자: .jpg, .jpeg, .png

    :param base_dir: 탐색할 최상위 디렉터리 경로
    :return: 이미지 파일 경로 스트림
    """
    for root, _, files in os.walk(base_dir):
        for file in files:
            if file.lower().endswith((".jpg", ".jpeg", ".png")):
                yield os.path.join(root, file)