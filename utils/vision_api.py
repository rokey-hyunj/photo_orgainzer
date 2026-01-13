import base64
import logging
import os
from openai import OpenAI
from dotenv import load_dotenv
from models.label_templates import TEMPLATES

# 환경 변수 로드
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# OpenAI 클라이언트 초기화
client = OpenAI(api_key=OPENAI_API_KEY)

# OpenAI API에 요청할 TEXT 프롬프트
prompt = TEMPLATES['country_simple']


def encode_image_to_base64(image_path: str) -> str:
    """
    이미지 파일을 Base64 문자열로 인코딩합니다.
    :param image_path: 인코딩할 이미지 파일 경로
    :return: Base64로 인코딩된 문자열
    """
    try:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    except Exception as e:
        logging.error(f"Failed to encode image {image_path} to base64: {e}")
        return ""


def infer_location_via_ai(image_path: str) -> str:
    """
    OpenAI Vision API를 통해 이미지의 촬영 위치(여행지)를 추론합니다.
    :param image_path: 추론할 이미지 파일 경로
    :return: 추론된 장소 문자열 (실패 시 빈 문자열)
    """
    b64 = encode_image_to_base64(image_path)
    if not b64:
        return ""

    messages = [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
    ]
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": messages}]
        )
        return response.choices[0].message.content.strip().split(",")[0]
    except Exception as e:
        logging.error(f"Vision API inference error for {image_path}: {e}")
        return ""