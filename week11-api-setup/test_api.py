#!/usr/bin/env python3
"""API 연동 테스트: 이미지 인식(Gemma)과 텍스트 생성(DeepSeek)을 한 번씩 호출한다.

실행: python3 test_api.py [이미지 경로]   (기본: sample_fridge.png)
성공하면 OpenRouter 홈페이지 → 프로필 → Activity 에서 호출 기록을 확인할 수 있다.
"""
import sys
from pathlib import Path

import openrouter as orr


def main():
    image = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('sample_fridge.png')
    try:
        key = orr.get_api_key()
    except orr.OpenRouterError as e:
        print('✗', e)
        return 1
    print(f'API 키 확인: {orr.masked(key)}')

    ok = True
    print(f'\n[1] 이미지 인식 — {orr.VISION_MODEL}')
    try:
        print(orr.describe_image(image, '이 사진에 보이는 식재료를 한국어로 쉼표로 구분해 나열해 줘.'))
    except orr.OpenRouterError as e:
        ok = False
        print('✗', e)

    print(f'\n[2] 텍스트 생성 — {orr.TEXT_MODEL}')
    try:
        print(orr.ask('달걀, 대파, 밥으로 만들 수 있는 요리 한 가지를 두 문장으로 알려 줘.'))
    except orr.OpenRouterError as e:
        ok = False
        print('✗', e)

    print('\n✓ API 연동 테스트 성공' if ok else '\n✗ 일부 테스트 실패 — 위 메시지를 확인하세요')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
