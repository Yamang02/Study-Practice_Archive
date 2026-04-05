"""
TMDB API 전용 설정 관리 클래스
"""


class TMDBConfig:
    """TMDB API 전용 설정 관리 클래스"""
    
    # 기본 언어 설정
    DEFAULT_LANGUAGE = 'ko-KR'
    FALLBACK_LANGUAGE = 'ko'
    
    # 국가 설정
    DEFAULT_REGION = 'KR'
    DEFAULT_COUNTRY = 'ko'
    
    # 페이지네이션 설정
    DEFAULT_PAGE_SIZE = 10
    MAX_PAGE_SIZE = 10
    DEFAULT_PAGE = 1
    
    # 검색 설정
    DEFAULT_SEARCH_REGION = 'KR'
    DEFAULT_INCLUDE_ADULT = False
    
    # 이미지 설정
    DEFAULT_IMAGE_SIZE = 'w500'
    BACKDROP_SIZE = 'w1280'
    POSTER_SIZE = 'w500'
    PROFILE_SIZE = 'w185'
    
    # 캐시 설정
    CACHE_DURATION = 3600  # 1시간
    
    # Rate Limiting 설정
    REQUESTS_PER_SECOND = 10
    REQUESTS_PER_DAY = 1000
    
    # 한국 영화 필터링 설정
    KOREAN_LANGUAGE_CODE = 'ko'
    KOREAN_REGION_CODE = 'KR'
    
    # 기본 정렬 설정
    DEFAULT_SORT_BY = 'popularity.desc'
    
    # 검색 결과 제한
    DEFAULT_SEARCH_LIMIT = 10
    MAX_SEARCH_RESULTS = 10
    
    @classmethod
    def get_default_params(cls) -> dict:
        """기본 API 파라미터를 반환합니다."""
        return {
            'language': cls.DEFAULT_LANGUAGE,
            'region': cls.DEFAULT_REGION,
            'page': cls.DEFAULT_PAGE,
            'include_adult': cls.DEFAULT_INCLUDE_ADULT
        }
    
    @classmethod
    def get_search_params(cls, query: str, page: int = None) -> dict:
        """검색용 API 파라미터를 반환합니다."""
        if page is None:
            page = cls.DEFAULT_PAGE
            
        return {
            'query': query,
            'language': cls.DEFAULT_LANGUAGE,
            'region': cls.DEFAULT_REGION,
            'page': page,
            'include_adult': cls.DEFAULT_INCLUDE_ADULT
        }
    
    @classmethod
    def get_movie_list_params(cls, page: int = None, language: str = None) -> dict:
        """영화 목록용 API 파라미터를 반환합니다."""
        if page is None:
            page = cls.DEFAULT_PAGE
        if language is None:
            language = cls.DEFAULT_LANGUAGE
            
        return {
            'language': language,
            'region': cls.DEFAULT_REGION,
            'page': page,
            'include_adult': cls.DEFAULT_INCLUDE_ADULT
        }
    
    @classmethod
    def get_movie_detail_params(cls, language: str = None) -> dict:
        """영화 상세정보용 API 파라미터를 반환합니다."""
        if language is None:
            language = cls.DEFAULT_LANGUAGE
            
        return {
            'language': language,
            'append_to_response': 'credits,videos,images,reviews'
        } 