# 번역 기능은 Android에서 호환성 문제로 비활성화
# 필요시 외부 API 사용 고려

def translate_to_korean(text):
    """
    번역 기능 비활성화 - 원본 텍스트 반환
    Android Chaquopy 호환성 문제로 인해 비활성화
    """
    try:
        if not text or len(text.strip()) == 0:
            return text
        
        # 번역 기능 비활성화 - 원본 텍스트 반환
        return text
    except Exception as e:
        return text

