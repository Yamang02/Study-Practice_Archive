#!/usr/bin/env python3
"""
영화 정보 및 파일 관리 모듈
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
from .movie import Movie
from .movie_registry import MovieRegistry


class MovieManager:
    """영화 정보 및 파일 관리 클래스"""
    
    def __init__(self, api_source: str = "tmdb"):
        """
        MovieManager 초기화
        
        Args:
            api_source: API 소스 이름 (예: "tmdb", "omdb" 등)
        """
        self.api_source = api_source
        self.movies: Dict[int, Movie] = {}  # 영화 정보 캐시
        self.registry = MovieRegistry()  # 영화 레지스트리
        self.result_dir = Path(__file__).parent / "result"
        self.video_dir = self.result_dir / "video"
        self.photo_dir = self.result_dir / "photo"
        
        # 디렉토리 생성
        self.video_dir.mkdir(parents=True, exist_ok=True)
        self.photo_dir.mkdir(parents=True, exist_ok=True)
    
    def get_api_source_for_movie(self, movie: Movie) -> str:
        """
        영화의 API 소스를 결정합니다.
        
        Args:
            movie: Movie 객체
            
        Returns:
            API 소스 문자열
        """
        if movie.source:
            return movie.source
        return self.api_source
    
    def add_movie(self, movie: Movie) -> None:
        """
        영화 정보를 캐시에 추가하고 레지스트리에 등록
        
        Args:
            movie: Movie 객체
        """
        # 레지스트리에 등록하여 ID 할당
        internal_id = self.registry.register_movie(movie)
        
        # 캐시에 추가
        self.movies[internal_id] = movie
    
    def get_movie(self, internal_id: int) -> Optional[Movie]:
        """
        영화 정보를 가져옴
        
        Args:
            internal_id: 내부 영화 ID
            
        Returns:
            Movie 객체 또는 None
        """
        return self.movies.get(internal_id)
    
    def get_movie_by_source_id(self, source_id: str) -> Optional[Movie]:
        """
        원본 API ID로 영화 정보를 가져옴
        
        Args:
            source_id: 원본 API의 영화 ID
            
        Returns:
            Movie 객체 또는 None
        """
        for movie in self.movies.values():
            if movie.source_id == source_id:
                return movie
        return None
    
    def assign_internal_id(self, movie: Movie) -> int:
        """
        영화에 내부 ID 할당 (레지스트리 사용)
        
        Args:
            movie: Movie 객체
            
        Returns:
            할당된 내부 ID
        """
        if movie.internal_id is None:
            # 레지스트리에서 ID 할당
            movie.internal_id = self.registry.register_movie(movie)
        return movie.internal_id
    
    def format_filename(self, internal_id: int, suffix: str, extension: str, number: int = 1, movie: Movie = None) -> str:
        """
        표준화된 파일명 생성 (ID를 앞에 배치)
        
        Args:
            internal_id: 내부 영화 ID
            suffix: 파일 접미사 ("_trailer" 또는 "_stillcut")
            extension: 파일 확장자 (예: "mp4", "jpg")
            number: 파일 번호 (같은 타입의 여러 파일이 있을 경우)
            movie: Movie 객체 (소스 결정용)
            
        Returns:
            포맷된 파일명
        """
        # 영화의 소스에 따라 API 소스 결정
        api_source = self.get_api_source_for_movie(movie) if movie else self.api_source
        
        if suffix == "_trailer":
            # 비디오 파일: {id}_{api_source}_trailer_{number}
            filename = f"{internal_id:04d}_{api_source}_trailer_{number:02d}.{extension}"
        elif suffix == "_stillcut":
            # 사진 파일: {id}_{api_source}_stillcut_{number}
            filename = f"{internal_id:04d}_{api_source}_stillcut_{number:02d}.{extension}"
        else:
            # 기타 파일: {id}_{api_source}_{suffix}_{number}
            filename = f"{internal_id:04d}_{api_source}{suffix}_{number:02d}.{extension}"
        
        return filename
    
    def get_next_available_number(self, internal_id: int, suffix: str, extension: str, movie: Movie = None) -> int:
        """
        다음 사용 가능한 파일 번호를 찾음
        
        Args:
            internal_id: 내부 영화 ID
            suffix: 파일 접미사
            extension: 파일 확장자
            movie: Movie 객체 (소스 결정용)
            
        Returns:
            다음 사용 가능한 번호
        """
        if suffix == "_trailer":
            target_dir = self.video_dir
        elif suffix == "_stillcut":
            target_dir = self.photo_dir
        else:
            target_dir = self.result_dir
        
        # 영화의 소스에 따라 API 소스 결정
        api_source = self.get_api_source_for_movie(movie) if movie else self.api_source
        
        # 기존 파일들 확인
        existing_files = []
        for file_path in target_dir.glob(f"{internal_id:04d}_{api_source}{suffix}_*.{extension}"):
            try:
                # 파일명에서 번호 추출
                filename = file_path.stem
                parts = filename.split('_')
                if len(parts) >= 4:
                    number_part = parts[-1]
                    if number_part.isdigit():
                        existing_files.append(int(number_part))
            except:
                continue
        
        if not existing_files:
            return 1
        
        return max(existing_files) + 1
    
    def get_video_path(self, internal_id: int, number: int = 1, movie: Movie = None) -> Path:
        """
        비디오 파일 경로 생성
        
        Args:
            internal_id: 내부 영화 ID
            number: 파일 번호
            movie: Movie 객체 (소스 결정용)
            
        Returns:
            비디오 파일 경로
        """
        filename = self.format_filename(internal_id, "_trailer", "mp4", number, movie)
        return self.video_dir / filename
    
    def get_photo_path(self, internal_id: int, number: int = 1, movie: Movie = None) -> Path:
        """
        사진 파일 경로 생성 (향후 확장을 위해 유지)
        
        Args:
            internal_id: 내부 영화 ID
            number: 파일 번호
            movie: Movie 객체 (소스 결정용)
            
        Returns:
            사진 파일 경로
        """
        filename = self.format_filename(internal_id, "_stillcut", "jpg", number, movie)
        return self.photo_dir / filename
    
    def list_movie_files(self, internal_id: int, movie: Movie = None) -> Dict[str, list]:
        """
        특정 영화의 모든 파일 목록 반환
        
        Args:
            internal_id: 내부 영화 ID
            movie: Movie 객체 (소스 결정용)
            
        Returns:
            파일 목록 딕셔너리 {"video": [...], "photo": [...]}
        """
        files = {"video": [], "photo": []}
        
        # 영화의 소스에 따라 API 소스 결정
        api_source = self.get_api_source_for_movie(movie) if movie else self.api_source
        
        # 비디오 파일들
        video_pattern = f"{internal_id:04d}_{api_source}_trailer_*.mp4"
        for file_path in self.video_dir.glob(video_pattern):
            files["video"].append(file_path)
        
        # 사진 파일들
        photo_pattern = f"{internal_id:04d}_{api_source}_stillcut_*.jpg"
        for file_path in self.photo_dir.glob(photo_pattern):
            files["photo"].append(file_path)
        
        return files
    
    def cleanup_empty_directories(self) -> None:
        """빈 디렉토리 정리"""
        if not any(self.video_dir.iterdir()):
            try:
                self.video_dir.rmdir()
            except:
                pass
        
        if not any(self.photo_dir.iterdir()):
            try:
                self.photo_dir.rmdir()
            except:
                pass
        
        if not any(self.result_dir.iterdir()):
            try:
                self.result_dir.rmdir()
            except:
                pass 