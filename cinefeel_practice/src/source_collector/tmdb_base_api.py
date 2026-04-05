import requests
import json
from typing import Dict, Any, Optional
from ..config import config
from .tmdb_config import TMDBConfig


class TMDBBaseAPI:
    """TMDB API 호출을 위한 기본 클래스"""
    
    def __init__(self):
        """TMDB API 클라이언트 초기화"""
        self.api_key = config.get_tmdb_api_key()
        self.base_url = config.get_tmdb_base_url()
        self.session = requests.Session()
        
        # 기본 헤더 설정
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def _make_request(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        TMDB API 요청을 수행합니다.
        
        Args:
            endpoint: API 엔드포인트 (예: '/movie/popular')
            params: 요청 파라미터
            
        Returns:
            API 응답 데이터
        """
        if params is None:
            params = {}
        
        # API 키 추가
        params['api_key'] = self.api_key
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"TMDB API 요청 실패: {e}")
    
    def get_movie_popular(self, page: int = None, language: str = None) -> Dict[str, Any]:
        """인기 영화 목록을 가져옵니다."""
        params = TMDBConfig.get_movie_list_params(page, language)
        return self._make_request('/movie/popular', params)
    
    def get_movie_top_rated(self, page: int = None, language: str = None) -> Dict[str, Any]:
        """평점이 높은 영화 목록을 가져옵니다."""
        params = TMDBConfig.get_movie_list_params(page, language)
        return self._make_request('/movie/top_rated', params)
    
    def get_movie_now_playing(self, page: int = None, language: str = None) -> Dict[str, Any]:
        """현재 상영 중인 영화 목록을 가져옵니다."""
        params = TMDBConfig.get_movie_list_params(page, language)
        return self._make_request('/movie/now_playing', params)
    
    def get_movie_details(self, movie_id: int, language: str = None) -> Dict[str, Any]:
        """영화 상세 정보를 가져옵니다."""
        params = TMDBConfig.get_movie_detail_params(language)
        return self._make_request(f'/movie/{movie_id}', params)
    
    def search_movies(self, query: str, page: int = None, language: str = None) -> Dict[str, Any]:
        """영화를 검색합니다."""
        params = TMDBConfig.get_search_params(query, page)
        if language:
            params['language'] = language
        return self._make_request('/search/movie', params)
    
    def get_genres(self, language: str = None) -> Dict[str, Any]:
        """영화 장르 목록을 가져옵니다."""
        if language is None:
            language = TMDBConfig.DEFAULT_LANGUAGE
        params = {'language': language}
        return self._make_request('/genre/movie/list', params)
    
    def get_movie_credits(self, movie_id: int, language: str = 'ko-KR') -> Dict[str, Any]:
        """영화의 출연진 정보를 가져옵니다."""
        params = {
            'language': language
        }
        return self._make_request(f'/movie/{movie_id}/credits', params)
    
    def get_movie_videos(self, movie_id: int, language: str = None) -> Dict[str, Any]:
        """영화의 비디오 정보를 가져옵니다."""
        if language is None:
            language = TMDBConfig.DEFAULT_LANGUAGE
        params = {'language': language}
        return self._make_request(f'/movie/{movie_id}/videos', params)
    
    def get_movie_images(self, movie_id: int, language: str = None) -> Dict[str, Any]:
        """영화의 이미지 정보를 가져옵니다 (스틸컷, 포스터, 배경 등)."""
        if language is None:
            language = TMDBConfig.DEFAULT_LANGUAGE
        params = {'language': language}
        return self._make_request(f'/movie/{movie_id}/images', params)
    
    def get_movie_backdrops(self, movie_id: int, language: str = None) -> Dict[str, Any]:
        """영화의 배경 이미지들을 가져옵니다."""
        if language is None:
            language = TMDBConfig.DEFAULT_LANGUAGE
        params = {'language': language}
        return self._make_request(f'/movie/{movie_id}/images', params)
    
    def get_movie_posters(self, movie_id: int, language: str = None) -> Dict[str, Any]:
        """영화의 포스터 이미지들을 가져옵니다."""
        if language is None:
            language = TMDBConfig.DEFAULT_LANGUAGE
        params = {'language': language}
        return self._make_request(f'/movie/{movie_id}/images', params)
    
    def get_image_url(self, file_path: str, size: str = None) -> str:
        """이미지 URL을 구성합니다."""
        if size is None:
            size = TMDBConfig.DEFAULT_IMAGE_SIZE
        
        base_url = "https://image.tmdb.org/t/p"
        return f"{base_url}/{size}{file_path}"
    
    def get_poster_url(self, file_path: str, size: str = None) -> str:
        """포스터 이미지 URL을 구성합니다."""
        if size is None:
            size = TMDBConfig.POSTER_SIZE
        return self.get_image_url(file_path, size)
    
    def get_backdrop_url(self, file_path: str, size: str = None) -> str:
        """배경 이미지 URL을 구성합니다."""
        if size is None:
            size = TMDBConfig.BACKDROP_SIZE
        return self.get_image_url(file_path, size)
    
    def get_profile_url(self, file_path: str, size: str = None) -> str:
        """프로필 이미지 URL을 구성합니다."""
        if size is None:
            size = TMDBConfig.PROFILE_SIZE
        return self.get_image_url(file_path, size)
    
    def get_trailer_url(self, video_data: Dict[str, Any]) -> str:
        """예고편 URL을 구성합니다."""
        site = video_data.get('site', '')
        key = video_data.get('key', '')
        
        if site == 'YouTube':
            return f"https://www.youtube.com/watch?v={key}"
        elif site == 'Vimeo':
            return f"https://vimeo.com/{key}"
        else:
            return key  # 직접 URL인 경우
    
    def get_movie_reviews(self, movie_id: int, page: int = 1, language: str = 'ko-KR') -> Dict[str, Any]:
        """영화의 리뷰를 가져옵니다."""
        params = {
            'page': page,
            'language': language
        }
        return self._make_request(f'/movie/{movie_id}/reviews', params)
    
    def get_tv_popular(self, page: int = 1, language: str = 'ko-KR') -> Dict[str, Any]:
        """인기 TV 시리즈 목록을 가져옵니다."""
        params = {
            'page': page,
            'language': language
        }
        return self._make_request('/tv/popular', params)
    
    def get_tv_top_rated(self, page: int = 1, language: str = 'ko-KR') -> Dict[str, Any]:
        """평점이 높은 TV 시리즈 목록을 가져옵니다."""
        params = {
            'page': page,
            'language': language
        }
        return self._make_request('/tv/top_rated', params)
    
    def get_tv_details(self, tv_id: int, language: str = 'ko-KR') -> Dict[str, Any]:
        """TV 시리즈 상세 정보를 가져옵니다."""
        params = {
            'language': language
        }
        return self._make_request(f'/tv/{tv_id}', params)
    
    def search_tv(self, query: str, page: int = 1, language: str = 'ko-KR') -> Dict[str, Any]:
        """TV 시리즈를 검색합니다."""
        params = {
            'query': query,
            'page': page,
            'language': language
        }
        return self._make_request('/search/tv', params)
    
    def get_person_details(self, person_id: int, language: str = 'ko-KR') -> Dict[str, Any]:
        """인물 정보를 가져옵니다."""
        params = {
            'language': language
        }
        return self._make_request(f'/person/{person_id}', params)
    
    def search_person(self, query: str, page: int = 1, language: str = 'ko-KR') -> Dict[str, Any]:
        """인물을 검색합니다."""
        params = {
            'query': query,
            'page': page,
            'language': language
        }
        return self._make_request('/search/person', params)


# 사용 예시
if __name__ == "__main__":
    # TMDB API 클라이언트 생성
    tmdb = TMDBBaseAPI()
    
    try:
        # 인기 영화 목록 가져오기
        popular_movies = tmdb.get_movie_popular()
        print(f"인기 영화 수: {len(popular_movies.get('results', []))}")
        
        # 영화 검색
        search_results = tmdb.search_movies("인터스텔라")
        print(f"검색 결과 수: {len(search_results.get('results', []))}")
        
    except Exception as e:
        print(f"오류 발생: {e}") 