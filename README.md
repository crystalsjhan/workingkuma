# 제품 리뷰 크롤링 Android 앱

## 프로젝트 개요

제품명을 입력하면 Reddit, YouTube, Amazon, BestBuy 등 다양한 웹사이트에서 리뷰를 크롤링하고, 감정 분석 및 번역 후 날짜별 긍정/부정 그래프를 표시하는 Android 앱입니다.

## 주요 기능

- 제품명으로 다양한 웹사이트에서 리뷰 크롤링
- 날짜 범위 필터링 (시작 날짜만 또는 시작+종료 날짜)
- 감정 분석 (긍정/부정/중립)
- 영문 리뷰 자동 한글 번역
- 날짜별 긍정/부정 리뷰 수 그래프 표시
- 리뷰 상세 정보 확인 (출처, 작성자, 날짜, 링크 등)

## 기술 스택

- **Android**: Kotlin, Android SDK
- **Python**: Chaquopy를 통해 Android에서 Python 실행
- **크롤링**: BeautifulSoup4, requests
- **감정 분석**: vaderSentiment
- **번역**: googletrans
- **그래프**: MPAndroidChart

## 빌드 방법

1. Android Studio에서 프로젝트를 엽니다
2. Gradle 동기화를 수행합니다
3. Python 의존성이 자동으로 설치됩니다 (Chaquopy)
4. 앱을 빌드하고 실행합니다

## 사용 방법

1. 제품명 입력 (예: "gemini for home", "alexa+")
2. 시작 날짜 선택 (필수)
3. 종료 날짜 선택 (선택사항)
4. 검색 버튼 클릭하여 크롤링 시작
5. 리뷰 목록 확인 및 그래프 보기

## 참고사항

- 웹 크롤링은 각 웹사이트의 정책에 따라 제한될 수 있습니다
- 일부 웹사이트는 동적 콘텐츠를 사용하므로 크롤링이 제한적일 수 있습니다
- Python 라이브러리는 Chaquopy를 통해 Android 앱에 포함됩니다

