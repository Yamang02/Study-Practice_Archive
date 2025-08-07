#!/usr/bin/env python3
"""
영화 정보를 담는 클래스
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Movie:
    """영화 정보를 담는 데이터 클래스"""
    
    # 필수 정보
    title: str
    director: Optional[str] = None
    year: Optional[str] = None
    
    # 내부 ID (이 프로젝트에서 부여)
    internal_id: Optional[int] = None
    
    # 미디어 리스트
    trailers: List[dict] = field(default_factory=list)
    stillcuts: List[dict] = field(default_factory=list)
    
    # 원본 API 정보 (참고용)
    source_id: Optional[str] = None
    source: Optional[str] = None  # 'tmdb', 'youtube' 등
    source_data: Optional[dict] = None
    
    def get_display_info(self) -> str:
        """표시용 영화 정보 생성"""
        if self.director:
            return f"{self.title}_{self.director}"
        return self.title
    
    def add_trailer(self, trailer_data: dict) -> None:
        """예고편 추가"""
        self.trailers.append(trailer_data)
    
    def add_stillcut(self, stillcut_data: dict) -> None:
        """스틸컷 추가"""
        self.stillcuts.append(stillcut_data)
    
    def get_trailer_count(self) -> int:
        """예고편 개수 반환"""
        return len(self.trailers)
    
    def get_stillcut_count(self) -> int:
        """스틸컷 개수 반환"""
        return len(self.stillcuts)
    
    @classmethod
    def from_tmdb_dict(cls, movie_data: dict, credits_data: Optional[dict] = None) -> 'Movie':
        """
        TMDB API 응답 딕셔너리로부터 Movie 객체 생성
        
        Args:
            movie_data: TMDB 영화 데이터
            credits_data: TMDB 출연진 데이터 (선택사항)
            
        Returns:
            Movie 객체
        """
        # 기본 정보 추출
        title = movie_data.get('title', 'N/A')
        source_id = str(movie_data.get('id'))
        
        # 개봉년도 추출
        release_date = movie_data.get('release_date', '')
        year = release_date[:4] if release_date else None
        
        # 감독 정보 추출
        director = None
        if credits_data:
            crew = credits_data.get('crew', [])
            directors = [person for person in crew if person.get('job') == 'Director']
            if directors:
                director = directors[0].get('name')
        
        # source_data에 api_source 정보 추가
        if movie_data:
            movie_data['api_source'] = 'tmdb'
        
        return cls(
            title=title,
            director=director,
            year=year,
            source_id=source_id,
            source='tmdb',
            source_data=movie_data
        ) 