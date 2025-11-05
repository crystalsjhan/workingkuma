import json
import sys
import os

# Python 경로 확인
def test_python():
    """Python 환경 테스트"""
    try:
        import sys
        print(f"Python version: {sys.version}")
        print(f"Python path: {sys.path}")
        return True
    except Exception as e:
        print(f"Python test failed: {e}")
        return False

def crawl_all_sources(keyword, start_date=None, end_date=None):
    """
    모든 소스에서 리뷰 크롤링
    """
    all_reviews = []
    
    try:
        # Reddit 크롤링 시도
        try:
            from crawler_reddit import crawl_reddit
            print("Reddit 크롤링 중...")
            reddit_reviews = crawl_reddit(keyword, start_date, end_date)
            all_reviews.extend(reddit_reviews)
        except Exception as e:
            print(f"Reddit 크롤링 실패: {e}")
        
        # YouTube 크롤링 시도
        try:
            from crawler_youtube import crawl_youtube
            print("YouTube 크롤링 중...")
            youtube_reviews = crawl_youtube(keyword, start_date, end_date)
            all_reviews.extend(youtube_reviews)
        except Exception as e:
            print(f"YouTube 크롤링 실패: {e}")
        
        # Amazon 크롤링 시도
        try:
            from crawler_amazon import crawl_amazon
            print("Amazon 크롤링 중...")
            amazon_reviews = crawl_amazon(keyword, start_date, end_date)
            all_reviews.extend(amazon_reviews)
        except Exception as e:
            print(f"Amazon 크롤링 실패: {e}")
        
        # BestBuy 크롤링 시도
        try:
            from crawler_bestbuy import crawl_bestbuy
            print("BestBuy 크롤링 중...")
            bestbuy_reviews = crawl_bestbuy(keyword, start_date, end_date)
            all_reviews.extend(bestbuy_reviews)
        except Exception as e:
            print(f"BestBuy 크롤링 실패: {e}")
            
    except Exception as e:
        print(f"크롤링 중 오류: {e}")
    
    return all_reviews

def main(keyword, start_date=None, end_date=None):
    """
    메인 함수: 모든 소스 크롤링 실행
    """
    # Python 환경 테스트
    test_python()
    
    reviews = crawl_all_sources(keyword, start_date, end_date)
    return json.dumps(reviews, ensure_ascii=False)

if __name__ == '__main__':
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else 'gemini for home'
    start_date = sys.argv[2] if len(sys.argv) > 2 else None
    end_date = sys.argv[3] if len(sys.argv) > 3 else None
    print(main(keyword, start_date, end_date))
