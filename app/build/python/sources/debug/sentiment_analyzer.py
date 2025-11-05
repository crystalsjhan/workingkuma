# 간단한 감정 분석 (vaderSentiment 대체)
# Android Chaquopy 호환성 문제로 인해 간단한 방식 사용

def analyze_sentiment(text):
    """
    텍스트의 감정을 간단하게 분석하여 'positive', 'negative', 'neutral' 중 하나를 반환
    """
    if not text:
        return 'neutral'
    
    text_lower = text.lower()
    
    # 긍정적인 단어들
    positive_words = ['good', 'great', 'excellent', 'amazing', 'awesome', 'love', 'best', 'perfect', 
                     'wonderful', 'fantastic', 'happy', 'satisfied', 'recommend', 'like', 'nice']
    
    # 부정적인 단어들
    negative_words = ['bad', 'terrible', 'awful', 'horrible', 'worst', 'hate', 'disappointed', 
                     'disappointing', 'poor', 'waste', 'broken', 'problem', 'issue', 'fail', 'slow']
    
    # 단어 개수 계산
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    # 감정 판단
    if positive_count > negative_count:
        return 'positive'
    elif negative_count > positive_count:
        return 'negative'
    else:
        return 'neutral'

