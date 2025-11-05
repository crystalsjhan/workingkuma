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
        
        # Amazon 날짜 형식 처리
        if 'on' in date_str.lower():
            parts = date_str.lower().split('on')
            if len(parts) > 1:
                date_str = parts[1].strip()
        
        formats = [
            "%B %d, %Y",
            "%b %d, %Y",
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

def crawl_amazon(keyword, start_date=None, end_date=None, max_results=30):
    """
    Amazon에서 키워드로 검색하여 리뷰 크롤링
    """
    reviews = []
    
    try:
        # Amazon 검색
        search_url = f"https://www.amazon.com/s"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9'
        }
        
        params = {
            'k': keyword,
            'ref': 'sr_gb'
        }
        
        response = requests.get(search_url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 제품 링크 추출
            product_links = []
            for link in soup.find_all('a', href=re.compile(r'/dp/|/gp/product/')):
                href = link.get('href', '')
                if '/dp/' in href or '/gp/product/' in href:
                    if href.startswith('/'):
                        href = 'https://www.amazon.com' + href
                    if href not in product_links:
                        product_links.append(href.split('?')[0].split('#')[0])
                        if len(product_links) >= 3:  # 상위 3개 제품만
                            break
            
            # 각 제품의 리뷰 페이지 크롤링
            for product_url in product_links:
                try:
                    # 리뷰 페이지 URL 구성
                    product_id = product_url.split('/dp/')[1].split('/')[0] if '/dp/' in product_url else None
                    if not product_id:
                        continue
                    
                    reviews_url = f"https://www.amazon.com/product-reviews/{product_id}/ref=cm_cr_dp_d_show_all_btm"
                    
                    reviews_response = requests.get(reviews_url, headers=headers, timeout=10)
                    
                    if reviews_response.status_code == 200:
                        reviews_soup = BeautifulSoup(reviews_response.text, 'html.parser')
                        
                        # 리뷰 추출
                        review_divs = reviews_soup.find_all('div', {'data-hook': 'review'})
                        
                        for review_div in review_divs[:max_results]:
                            try:
                                # 리뷰 텍스트
                                review_text_elem = review_div.find('span', {'data-hook': 'review-body'})
                                review_text = review_text_elem.get_text(strip=True) if review_text_elem else ''
                                
                                if not review_text or len(review_text) < 20:
                                    continue
                                
                                # 작성자
                                author_elem = review_div.find('span', class_=re.compile(r'author'))
                                author = author_elem.get_text(strip=True) if author_elem else 'Amazon Customer'
                                
                                # 날짜
                                date_elem = review_div.find('span', {'data-hook': 'review-date'})
                                date_str = date_elem.get_text(strip=True) if date_elem else ''
                                date_time = parse_date(date_str, 'amazon')
                                
                                # 별점에서 감정 추정 (간단한 방법)
                                rating_elem = review_div.find('i', {'data-hook': 'review-star-rating'})
                                rating = 0
                                if rating_elem:
                                    rating_text = rating_elem.get_text(strip=True)
                                    rating_match = re.search(r'(\d+)', rating_text)
                                    if rating_match:
                                        rating = int(rating_match.group(1))
                                
                                sentiment = analyze_sentiment(review_text)
                                translated = translate_to_korean(review_text)
                                
                                review = {
                                    'keyword': keyword,
                                    'source': 'Amazon',
                                    'link': reviews_url,
                                    'date': date_time.split()[0],
                                    'time': date_time.split()[1] if len(date_time.split()) > 1 else '',
                                    'author': author,
                                    'content': review_text,
                                    'translatedContent': translated,
                                    'sentiment': sentiment
                                }
                                reviews.append(review)
                            
                            except Exception as e:
                                print(f"Amazon 리뷰 파싱 오류: {str(e)}")
                                continue
                
                except Exception as e:
                    print(f"Amazon 제품 {product_url} 크롤링 오류: {str(e)}")
                    continue
        
        # 날짜 필터링
        if start_date:
            reviews = filter_by_date(reviews, start_date, end_date)
        
    except Exception as e:
        print(f"Amazon 크롤링 오류: {str(e)}")
    
    return reviews

def main(keyword, start_date=None, end_date=None):
    """
    메인 함수: Amazon 크롤링 실행
    """
    reviews = crawl_amazon(keyword, start_date, end_date)
    return json.dumps(reviews, ensure_ascii=False)

if __name__ == '__main__':
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else 'alexa'
    start_date = sys.argv[2] if len(sys.argv) > 2 else None
    end_date = sys.argv[3] if len(sys.argv) > 3 else None
    print(main(keyword, start_date, end_date))

