"""이미지 전처리 (performance-optimizer): API로 보내기 전에 크기를 줄이고, 같은 사진인지 해시로 알아본다."""
import hashlib
from pathlib import Path

from PIL import Image, ImageOps

MAX_SIDE = 1024  # 식재료 인식에 충분한 해상도. 휴대폰 원본(4032px)을 그대로 보내면 요청이 수 MB가 된다


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare_for_api(path):
    """긴 변이 MAX_SIDE를 넘으면 줄여서 JPEG로 저장하고 그 경로를 돌려준다. 이미 작으면 원본 그대로."""
    path = Path(path)
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im)  # 휴대폰 사진의 회전 정보 반영
        if max(im.size) <= MAX_SIDE and path.suffix.lower() in {'.jpg', '.jpeg', '.png'}:
            return path
        im.thumbnail((MAX_SIDE, MAX_SIDE))
        out = path.with_name(path.stem + '_api.jpg')
        im.convert('RGB').save(out, 'JPEG', quality=85)
        return out


def is_image(path):
    try:
        with Image.open(path) as im:
            im.verify()
        return True
    except Exception:
        return False
