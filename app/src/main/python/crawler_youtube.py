import json
import re
from datetime import datetime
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
    날짜 문자열을 파싱
    """
    try:
        if isinstance(date_str, (int, float)):
            return datetime.fromtimestamp(date_str).strftime("%Y-%m-%d %H:%M:%S")
        
        date_str = str(date_str).strip()
        if not date_str:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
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

def crawl_youtube(keyword, start_date=None, end_date=None, max_results=30):
    """
    YouTube에서 키워드로 검색하여 댓글 크롤링
    """
    reviews = []
    
    try:
        # YouTube 검색 페이지에서 비디오 검색
        search_url = f"https://www.youtube.com/results"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        params = {
            'search_query': keyword
        }
        
        response = requests.get(search_url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            # YouTube는 동적 콘텐츠이므로 간단한 스크래핑만 수행
            # 실제로는 YouTube Data API를 사용하는 것이 좋지만, 여기서는 간단한 방법 사용
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 비디오 링크 추출 (간단한 방법)
            video_links = []
            for link in soup.find_all('a', href=re.compile(r'/watch\?v=')):
                href = link.get('href', '')
                if href.startswith('/watch'):
                    video_id = href.split('v=')[1].split('&')[0] if 'v=' in href else None
                    if video_id and video_id not in video_links:
                        video_links.append(video_id)
                        if len(video_links) >= 5:  # 상위 5개 비디오만
                            break
            
            # 각 비디오의 댓글 크롤링 시도
            for video_id in video_links[:3]:  # 최대 3개 비디오만
                try:
                    # YouTube 댓글 API 엔드포인트 (비공식, 제한적)
                    # 실제로는 YouTube Data API v3를 사용해야 함
                    video_url = f"https://www.youtube.com/watch?v={video_id}"
                    
                    # 간단한 댓글 스크래핑 시도
                    video_response = requests.get(video_url, headers=headers, timeout=10)
                    if video_response.status_code == 200:
                        video_soup = BeautifulSoup(video_response.text, 'html.parser')
                        
                        # 댓글 텍스트 추출 시도 (YouTube 구조가 복잡하므로 제한적)
                        # 실제 운영 환경에서는 YouTube Data API 사용 권장
                        comments = []
                        for comment_div in video_soup.find_all('div', class_=re.compile(r'comment|ytd-comment')):
                            comment_text = comment_div.get_text(strip=True)
                            if comment_text and len(comment_text) > 20:
                                comments.append(comment_text)
                                if len(comments) >= 10:  # 각 비디오당 최대 10개
                                    break
                        
                        for comment in comments:
                            date_time = parse_date(datetime.now().strftime("%Y-%m-%d"), 'youtube')
                            sentiment = analyze_sentiment(comment)
                            translated = translate_to_korean(comment)
                            
                            review = {
                                'keyword': keyword,
                                'source': 'YouTube',
                                'link': video_url,
                                'date': date_time.split()[0],
                                'time': date_time.split()[1] if len(date_time.split()) > 1 else '',
                                'author': 'YouTube User',
                                'content': comment,
                                'translatedContent': translated,
                                'sentiment': sentiment
                            }
                            reviews.append(review)
                
                except Exception as e:
                    print(f"YouTube 비디오 {video_id} 크롤링 오류: {str(e)}")
                    continue
        
        # 날짜 필터링
        if start_date:
            reviews = filter_by_date(reviews, start_date, end_date)
        
    except Exception as e:
        print(f"YouTube 크롤링 오류: {str(e)}")
    
    return reviews

def main(keyword, start_date=None, end_date=None):
    """
    메인 함수: YouTube 크롤링 실행
    """
    reviews = crawl_youtube(keyword, start_date, end_date)
    return json.dumps(reviews, ensure_ascii=False)

if __name__ == '__main__':
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else 'gemini for home'
    start_date = sys.argv[2] if len(sys.argv) > 2 else None
    end_date = sys.argv[3] if len(sys.argv) > 3 else None
    print(main(keyword, start_date, end_date))

