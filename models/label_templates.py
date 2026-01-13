# Prompt templates for AI-driven location inference
TEMPLATES = {
    # 국가 수준으로 간단한 장소 추론
    "country_simple": (
        "이 사진이 촬영된 나라 이름을 알려주세요. (나라 이름이 답변의 가장 앞에 오도록 해주세요)"
    ),
    # 최대한 구체적인 장소(도시 또는 명소) 추론
    "location_detailed": (
        "다음 여행 사진이 촬영된 장소를 가능한 구체적으로 알려주세요."
    ),
    # 도시 수준의 간단한 장소 추론
    "location_simple": (
        "이 사진의 촬영 도시를 알려주세요."
    ),
    # 랜드마크나 특징적 명소 식별
    "location_landmark": (
        "이 사진 속에서 보이는 랜드마크나 특징적인 명소를 알려주세요."
    ),
}

# 예시 사용법:
# from models.label_templates import TEMPLATES
# prompt = TEMPLATES['location_detailed']
# messages = [
#     {"type": "text", "text": prompt},
#     {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
# ]