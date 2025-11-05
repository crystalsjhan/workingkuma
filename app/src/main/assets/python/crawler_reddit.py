import json
import re
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import requests
try:
    from .sentiment_analyzer import analyze_sentiment
    from .translator import translate_to_korean
except ImportError:
    from sentiment_analyzer import analyze_sentiment
    from translator import translate_to_korean

def parse_date(date_str, source):
    """
    날짜 문자열을 파싱하여 표준 형식으로 변환
    """
    try:
        # Reddit 형식: "2024-01-15 10:30:00" 또는 Unix timestamp
        # 간단한 파싱 로직
        if isinstance(date_str, (int, float)):
            return datetime.fromtimestamp(date_str).strftime("%Y-%m-%d %H:%M:%S")
        
        # 문자열 형식 처리
        date_str = str(date_str).strip()
        if not date_str:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 다양한 형식 시도
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%d/%m/%Y"
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                continue
        
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    except:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def filter_by_date(reviews, start_date, end_date=None):
    """
    날짜 범위로 리뷰 필터링
    """
    if not start_date:
        return reviews
    
    try:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d") if end_date else datetime.now()
        
        filtered = []
        for review in reviews:
            try:
                review_date_str = review.get('date', '')
                review_dt = datetime.strptime(review_date_str.split()[0], "%Y-%m-%d")
                
                if start_dt <= review_dt <= end_dt:
                    filtered.append(review)
            except:
                continue
        
        return filtered
    except:
        return reviews

def crawl_reddit(keyword, start_date=None, end_date=None, max_results=50):
    """
    Reddit에서 키워드로 검색하여 리뷰 크롤링
    """
    reviews = []
    
    try:
        # Reddit API 사용 (무료, 인증 불필요)
        url = f"https://www.reddit.com/search.json"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        params = {
            'q': keyword,
            'limit': max_results,
            'sort': 'relevance'
        }
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'data' in data and 'children' in data['data']:
                for item in data['data']['children']:
                    post = item.get('data', {})
                    
                    title = post.get('title', '')
                    selftext = post.get('selftext', '')
                    content = title + ' ' + selftext
                    
                    if not content.strip():
                        continue
                    
                    # 댓글도 크롤링
                    permalink = post.get('permalink', '')
                    full_link = f"https://www.reddit.com{permalink}"
                    
                    # 댓글 크롤링
                    comments_url = f"https://www.reddit.com{permalink}.json"
                    comments_response = requests.get(comments_url, headers=headers, timeout=10)
                    
                    if comments_response.status_code == 200:
                        comments_data = comments_response.json()
                        if len(comments_data) > 1 and 'data' in comments_data[1]:
                            for comment_item in comments_data[1]['data'].get('children', [])[:5]:  # 상위 5개 댓글만
                                comment_data = comment_item.get('data', {})
                                comment_body = comment_data.get('body', '')
                                
                                if comment_body and len(comment_body) > 20:  # 최소 길이 체크
                                    created_utc = comment_data.get('created_utc', 0)
                                    date_time = parse_date(created_utc, 'reddit')
                                    
                                    sentiment = analyze_sentiment(comment_body)
                                    translated = translate_to_korean(comment_body)
                                    
                                    review = {
                                        'keyword': keyword,
                                        'source': 'Reddit',
                                        'link': full_link,
                                        'date': date_time.split()[0],
                                        'time': date_time.split()[1] if len(date_time.split()) > 1 else '',
                                        'author': comment_data.get('author', 'Unknown'),
                                        'content': comment_body,
                                        'translatedContent': translated,
                                        'sentiment': sentiment
                                    }
                                    reviews.append(review)
                    
                    # 포스트 자체도 리뷰로 추가
                    if len(selftext) > 20:
                        created_utc = post.get('created_utc', 0)
                        date_time = parse_date(created_utc, 'reddit')
                        
                        sentiment = analyze_sentiment(content)
                        translated = translate_to_korean(content)
                        
                        review = {
                            'keyword': keyword,
                            'source': 'Reddit',
                            'link': full_link,
                            'date': date_time.split()[0],
                            'time': date_time.split()[1] if len(date_time.split()) > 1 else '',
                            'author': post.get('author', 'Unknown'),
                            'content': content,
                            'translatedContent': translated,
                            'sentiment': sentiment
                        }
                        reviews.append(review)
        
        # 날짜 필터링
        if start_date:
            reviews = filter_by_date(reviews, start_date, end_date)
        
    except Exception as e:
        print(f"Reddit 크롤링 오류: {str(e)}")
    
    return reviews

def main(keyword, start_date=None, end_date=None):
    """
    메인 함수: Reddit 크롤링 실행
    """
    reviews = crawl_reddit(keyword, start_date, end_date)
    return json.dumps(reviews, ensure_ascii=False)

if __name__ == '__main__':
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else 'gemini for home'
    start_date = sys.argv[2] if len(sys.argv) > 2 else None
    end_date = sys.argv[3] if len(sys.argv) > 3 else None
    print(main(keyword, start_date, end_date))

