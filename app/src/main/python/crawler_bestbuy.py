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

def crawl_bestbuy(keyword, start_date=None, end_date=None, max_results=30):
    """
    BestBuy에서 키워드로 검색하여 리뷰 크롤링
    """
    reviews = []
    
    try:
        # BestBuy 검색
        search_url = f"https://www.bestbuy.com/site/searchpage.jsp"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9'
        }
        
        params = {
            'st': keyword,
            'intl': 'nosplash'
        }
        
        response = requests.get(search_url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 제품 링크 추출
            product_links = []
            for link in soup.find_all('a', href=re.compile(r'/site/.*/p\.html')):
                href = link.get('href', '')
                if '/site/' in href and '/p.html' in href:
                    if href.startswith('/'):
                        href = 'https://www.bestbuy.com' + href
                    if href not in product_links:
                        product_links.append(href)
                        if len(product_links) >= 3:  # 상위 3개 제품만
                            break
            
            # 각 제품의 리뷰 페이지 크롤링
            for product_url in product_links:
                try:
                    # 리뷰 섹션 찾기
                    product_response = requests.get(product_url, headers=headers, timeout=10)
                    
                    if product_response.status_code == 200:
                        product_soup = BeautifulSoup(product_response.text, 'html.parser')
                        
                        # 리뷰 섹션 찾기
                        review_sections = product_soup.find_all('div', class_=re.compile(r'review|comment'))
                        
                        for review_section in review_sections[:max_results]:
                            try:
                                # 리뷰 텍스트
                                review_text_elem = review_section.find('p', class_=re.compile(r'review|comment|text'))
                                if not review_text_elem:
                                    review_text_elem = review_section.find('div', class_=re.compile(r'review|comment|text'))
                                
                                review_text = review_text_elem.get_text(strip=True) if review_text_elem else ''
                                
                                if not review_text or len(review_text) < 20:
                                    continue
                                
                                # 작성자
                                author_elem = review_section.find('span', class_=re.compile(r'author|name|user'))
                                author = author_elem.get_text(strip=True) if author_elem else 'BestBuy Customer'
                                
                                # 날짜
                                date_elem = review_section.find('time') or review_section.find('span', class_=re.compile(r'date'))
                                date_str = date_elem.get_text(strip=True) if date_elem else ''
                                if not date_str and date_elem:
                                    date_str = date_elem.get('datetime', '')
                                
                                date_time = parse_date(date_str, 'bestbuy')
                                
                                sentiment = analyze_sentiment(review_text)
                                translated = translate_to_korean(review_text)
                                
                                review = {
                                    'keyword': keyword,
                                    'source': 'BestBuy',
                                    'link': product_url,
                                    'date': date_time.split()[0],
                                    'time': date_time.split()[1] if len(date_time.split()) > 1 else '',
                                    'author': author,
                                    'content': review_text,
                                    'translatedContent': translated,
                                    'sentiment': sentiment
                                }
                                reviews.append(review)
                            
                            except Exception as e:
                                print(f"BestBuy 리뷰 파싱 오류: {str(e)}")
                                continue
                
                except Exception as e:
                    print(f"BestBuy 제품 {product_url} 크롤링 오류: {str(e)}")
                    continue
        
        # 날짜 필터링
        if start_date:
            reviews = filter_by_date(reviews, start_date, end_date)
        
    except Exception as e:
        print(f"BestBuy 크롤링 오류: {str(e)}")
    
    return reviews

def main(keyword, start_date=None, end_date=None):
    """
    메인 함수: BestBuy 크롤링 실행
    """
    reviews = crawl_bestbuy(keyword, start_date, end_date)
    return json.dumps(reviews, ensure_ascii=False)

if __name__ == '__main__':
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else 'alexa'
    start_date = sys.argv[2] if len(sys.argv) > 2 else None
    end_date = sys.argv[3] if len(sys.argv) > 3 else None
    print(main(keyword, start_date, end_date))

