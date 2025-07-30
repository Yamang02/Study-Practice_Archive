import os
from typing import Optional
from dotenv import load_dotenv


class Config:
    """애플리케이션 설정 관리 클래스"""
    
    def __init__(self):
        """설정 초기화"""
        self._load_environment()
    
    def _load_environment(self):
        """환경 변수 로드"""
        # .env 파일 로드
        project_root = os.path.dirname(os.path.dirname(__file__))
        env_file = os.path.join(project_root, '.env')
        load_dotenv(env_file)
    
    def get_tmdb_api_key(self) -> str:
        """TMDB API 키를 반환합니다."""
        api_key = os.getenv('TMDB_API_KEY')
        if not api_key:
            raise ValueError("TMDB_API_KEY 환경 변수가 설정되지 않았습니다. .env 파일을 확인하거나 환경 변수를 설정하세요.")
        return api_key
    
    def get_tmdb_base_url(self) -> str:
        """TMDB API 기본 URL을 반환합니다."""
        return "https://api.themoviedb.org/3"
    
    def get_tmdb_image_base_url(self) -> str:
        """TMDB 이미지 기본 URL을 반환합니다."""
        return "https://image.tmdb.org/t/p"
    
    def get_download_path(self) -> str:
        """다운로드 경로를 반환합니다."""
        return os.getenv('DOWNLOAD_PATH', os.path.join(os.path.dirname(os.path.dirname(__file__)), 'downloads'))
    
    def get_cache_duration(self) -> int:
        """캐시 지속 시간을 반환합니다 (초 단위)."""
        return int(os.getenv('CACHE_DURATION', '3600'))
    
    def get_max_requests_per_second(self) -> int:
        """초당 최대 요청 수를 반환합니다."""
        return int(os.getenv('MAX_REQUESTS_PER_SECOND', '10'))
    
    def get_max_requests_per_day(self) -> int:
        """일일 최대 요청 수를 반환합니다."""
        return int(os.getenv('MAX_REQUESTS_PER_DAY', '1000'))


# 전역 설정 인스턴스 생성
config = Config() 