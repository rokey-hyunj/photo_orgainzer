import exifread
import requests
import logging

from pathlib import Path
from typing import Tuple, Optional

# 기본 리버스 지오코딩 URL (OpenStreetMap Nominatim)
GEOCODE_URL = "https://nominatim.openstreetmap.org/reverse"
HEADERS = {"User-Agent": "photo-organizer/1.0"}


def get_exif_location(image_path: str) -> Tuple[Optional[float], Optional[float]]:
    """
    이미지 파일의 EXIF 메타데이터에서 GPS 위도/경도 정보를 추출합니다.
    - 성공 시 (lat, lon) 반환
    - 정보 없거나 실패 시 (None, None) 반환
    """
    try:
        with open(image_path, 'rb') as f:
            tags = exifread.process_file(f, details=False)
        lat_tag = tags.get('GPS GPSLatitude')
        lon_tag = tags.get('GPS GPSLongitude')
        lat_ref = tags.get('GPS GPSLatitudeRef')
        lon_ref = tags.get('GPS GPSLongitudeRef')
        if not lat_tag or not lon_tag or not lat_ref or not lon_ref:
            return None, None

        def _to_degrees(tag):
            # tag.values: [deg, min, sec]
            d, m, s = [float(x.num) / float(x.den) for x in tag.values]
            return d + (m / 60.0) + (s / 3600.0)

        lat = _to_degrees(lat_tag)
        lon = _to_degrees(lon_tag)
        # 북위/남위, 동경/서경 반영
        if lat_ref.values[0] in ('S', 's'):
            lat = -lat
        if lon_ref.values[0] in ('W', 'w'):
            lon = -lon
        return lat, lon

    except Exception as e:
        logging.warning(f"EXIF read failed for {Path(image_path).name}: {e}")
        return None, None


def reverse_geocode(lat: float, lon: float, zoom: int = 5) -> Optional[str]:
    """
    위도/경도 정보를 이용해 리버스 지오코딩을 수행, 도시 또는 지역 이름을 반환합니다.
    - zoom: 응답되는 정보의 상세 레벨 (값이 클수록 세부 정보)
    - 실패 시 None 반환
    """
    try:
        params = {
            'lat': lat,
            'lon': lon,
            'format': 'json',
            'zoom': zoom,
            'addressdetails': 1
        }
        resp = requests.get(GEOCODE_URL, params=params, headers=HEADERS, timeout=5)
        resp.raise_for_status()
        data = resp.json().get('address', {})
        return data.get('country')
    except Exception as e:
        logging.warning(f"Reverse geocode failed for ({lat}, {lon}): {e}")
    return None