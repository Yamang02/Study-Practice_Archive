#!/usr/bin/env python3
"""
영화 ID와 영화명을 연결하는 레지스트리 모듈
"""

import json
import os
from pathlib import Path
from typing import Dict, Optional, List
from .movie import Movie


class MovieRegistry:
    """영화 ID와 영화명을 관리하는 레지스트리 클래스"""
    
    def __init__(self, registry_file: str = "movie_registry.json"):
        """
        MovieRegistry 초기화
        
        Args:
            registry_file: 레지스트리 JSON 파일명
        """
        self.registry_file = Path(__file__).parent / registry_file
        self.registry: Dict[int, Dict] = {}
        self.load_registry()
    
    def load_registry(self) -> None:
        """레지스트리 파일을 로드합니다."""
        try:
            if self.registry_file.exists():
                with open(self.registry_file, 'r', encoding='utf-8') as f:
                    self.registry = json.load(f)
                # 문자열 키를 정수로 변환
                self.registry = {int(k): v for k, v in self.registry.items()}
            else:
                self.registry = {}
        except Exception as e:
            print(f"⚠️ 레지스트리 로드 중 오류: {e}")
            self.registry = {}
    
    def save_registry(self) -> None:
        """레지스트리를 파일에 저장합니다."""
        try:
            with open(self.registry_file, 'w', encoding='utf-8') as f:
                json.dump(self.registry, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ 레지스트리 저장 중 오류: {e}")
    
    def get_next_id(self) -> int:
        """다음 사용 가능한 ID를 반환합니다."""
        if not self.registry:
            return 1
        return max(self.registry.keys()) + 1
    
    def register_movie(self, movie: Movie) -> int:
        """
        영화를 레지스트리에 등록하고 ID를 할당합니다.
        
        Args:
            movie: Movie 객체
            
        Returns:
            할당된 내부 ID
        """
        # 이미 등록된 영화인지 확인 (source_id로)
        for internal_id, movie_info in self.registry.items():
            if movie_info.get('source_id') == movie.source_id:
                movie.internal_id = internal_id
                return internal_id
        
        # 새로운 ID 할당
        internal_id = self.get_next_id()
        movie.internal_id = internal_id
        
        # 레지스트리에 추가
        self.registry[internal_id] = {
            'title': movie.title,
            'director': movie.director,
            'source_id': movie.source_id,
            'api_source': movie.source_data.get('api_source', 'unknown') if movie.source_data else 'unknown',
            'trailer_count': len(movie.trailers),
            'stillcut_count': len(movie.stillcuts)
        }
        
        # 파일에 저장
        self.save_registry()
        return internal_id
    
    def get_movie_info(self, internal_id: int) -> Optional[Dict]:
        """
        내부 ID로 영화 정보를 가져옵니다.
        
        Args:
            internal_id: 내부 영화 ID
            
        Returns:
            영화 정보 딕셔너리 또는 None
        """
        return self.registry.get(internal_id)
    
    def get_movie_by_source_id(self, source_id: str) -> Optional[int]:
        """
        원본 API ID로 내부 ID를 가져옵니다.
        
        Args:
            source_id: 원본 API의 영화 ID
            
        Returns:
            내부 ID 또는 None
        """
        for internal_id, movie_info in self.registry.items():
            if movie_info.get('source_id') == source_id:
                return internal_id
        return None
    
    def update_movie(self, internal_id: int, movie: Movie) -> None:
        """
        영화 정보를 업데이트합니다.
        
        Args:
            internal_id: 내부 영화 ID
            movie: Movie 객체
        """
        if internal_id in self.registry:
            self.registry[internal_id].update({
                'title': movie.title,
                'director': movie.director,
                'trailer_count': len(movie.trailers),
                'stillcut_count': len(movie.stillcuts)
            })
            self.save_registry()
    
    def list_all_movies(self) -> List[Dict]:
        """
        모든 등록된 영화 목록을 반환합니다.
        
        Returns:
            영화 정보 리스트
        """
        movies = []
        for internal_id, movie_info in self.registry.items():
            movie_info['internal_id'] = internal_id
            movies.append(movie_info)
        
        # ID 순으로 정렬
        movies.sort(key=lambda x: x['internal_id'])
        return movies
    
    def search_movies(self, query: str) -> List[Dict]:
        """
        영화명으로 영화를 검색합니다.
        
        Args:
            query: 검색어
            
        Returns:
            검색 결과 리스트
        """
        query = query.lower()
        results = []
        
        for internal_id, movie_info in self.registry.items():
            title = movie_info.get('title', '').lower()
            director = movie_info.get('director', '').lower()
            
            if query in title or query in director:
                movie_info['internal_id'] = internal_id
                results.append(movie_info)
        
        return results
    
    def get_statistics(self) -> Dict:
        """
        레지스트리 통계를 반환합니다.
        
        Returns:
            통계 정보 딕셔너리
        """
        total_movies = len(self.registry)
        total_trailers = sum(movie_info.get('trailer_count', 0) for movie_info in self.registry.values())
        total_stillcuts = sum(movie_info.get('stillcut_count', 0) for movie_info in self.registry.values())
        
        return {
            'total_movies': total_movies,
            'total_trailers': total_trailers,
            'total_stillcuts': total_stillcuts,
            'average_trailers_per_movie': total_trailers / total_movies if total_movies > 0 else 0,
            'average_stillcuts_per_movie': total_stillcuts / total_movies if total_movies > 0 else 0
        }
    
    def export_to_csv(self, csv_file: str = "movie_registry.csv") -> None:
        """
        레지스트리를 CSV 파일로 내보냅니다.
        
        Args:
            csv_file: CSV 파일명
        """
        try:
            import csv
            
            csv_path = Path(__file__).parent / csv_file
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # 헤더 작성
                writer.writerow(['ID', 'Title', 'Director', 'Source ID', 'API Source', 'Trailer Count', 'Stillcut Count'])
                
                # 데이터 작성
                for internal_id, movie_info in self.registry.items():
                    writer.writerow([
                        internal_id,
                        movie_info.get('title', ''),
                        movie_info.get('director', ''),
                        movie_info.get('source_id', ''),
                        movie_info.get('api_source', ''),
                        movie_info.get('trailer_count', 0),
                        movie_info.get('stillcut_count', 0)
                    ])
            
            print(f"✅ 레지스트리가 {csv_path}로 내보내졌습니다.")
            
        except ImportError:
            print("❌ CSV 내보내기를 위해 csv 모듈이 필요합니다.")
        except Exception as e:
            print(f"❌ CSV 내보내기 중 오류: {e}")
    
    def print_registry_summary(self) -> None:
        """레지스트리 요약을 출력합니다."""
        stats = self.get_statistics()
        print(f"\n📊 영화 레지스트리 요약:")
        print(f"   총 영화 수: {stats['total_movies']}개")
        print(f"   총 예고편 수: {stats['total_trailers']}개")
        print(f"   총 스틸컷 수: {stats['total_stillcuts']}개")
        print(f"   영화당 평균 예고편: {stats['average_trailers_per_movie']:.1f}개")
        print(f"   영화당 평균 스틸컷: {stats['average_stillcuts_per_movie']:.1f}개")
    
    def print_recent_movies(self, count: int = 5) -> None:
        """
        최근 등록된 영화들을 출력합니다.
        
        Args:
            count: 출력할 영화 수
        """
        movies = self.list_all_movies()
        recent_movies = movies[-count:] if len(movies) >= count else movies
        
        print(f"\n🎬 최근 등록된 영화 ({len(recent_movies)}개):")
        for movie in recent_movies:
            print(f"   [{movie['internal_id']:04d}] {movie['title']} - {movie['director']}")
            print(f"       예고편: {movie['trailer_count']}개, 스틸컷: {movie['stillcut_count']}개") 