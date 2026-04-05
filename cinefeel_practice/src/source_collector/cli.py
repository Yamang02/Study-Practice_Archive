#!/usr/bin/env python3
"""
source_collector CLI 진입점
"""

import sys
import os
from pathlib import Path
from typing import List, Dict, Any

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.source_collector import TMDBBaseAPI
from .downloader import download_youtube_video, get_available_formats
from .movie_manager import MovieManager
from .movie import Movie


def select_api() -> str:
    """API 선택 CLI"""
    print("\n" + "="*50)
    print("🎬 영화 예고편 수집기")
    print("="*50)
    print("\n사용할 API를 선택하세요:")
    print("1. TMDB (예고편)")
    print("2. 유튜브 링크 직접 입력")
    print("3. 레지스트리 관리")
    print("0. 종료")
    
    while True:
        try:
            choice = input("\n> ").strip()
            if choice == "0":
                print("프로그램을 종료합니다.")
                sys.exit(0)
            elif choice == "1":
                return "tmdb"
            elif choice == "2":
                return "youtube"
            elif choice == "3":
                return "registry"
            else:
                print("❌ 잘못된 선택입니다. 1, 2, 3 또는 0을 입력해주세요.")
        except KeyboardInterrupt:
            print("\n\n프로그램을 종료합니다.")
            sys.exit(0)


def search_movies(tmdb: TMDBBaseAPI) -> Dict[str, Any]:
    """영화 검색 CLI"""
    print("\n" + "="*50)
    print("🔍 영화 검색")
    print("="*50)
    
    while True:
        try:
            query = input("\n검색할 영화 제목을 입력하세요: ").strip()
            if not query:
                print("❌ 영화 제목을 입력해주세요.")
                continue
            
            print(f"\n🔍 '{query}' 검색 중...")
            results = tmdb.search_movies(query)
            
            if not results.get('results'):
                print("❌ 검색 결과가 없습니다. 다른 제목으로 검색해보세요.")
                continue
            
            return results
            
        except KeyboardInterrupt:
            print("\n\n프로그램을 종료합니다.")
            sys.exit(0)


def format_movie_info(movie: Dict[str, Any], tmdb: TMDBBaseAPI, movie_manager: MovieManager = None) -> str:
    """영화 정보를 포맷팅합니다: {영화제목}(개봉년도)_{감독}, {주연배우}"""
    title = movie.get('title', 'N/A')
    release_date = movie.get('release_date', '')
    year = release_date[:4] if release_date else 'N/A'
    
    # 감독과 주연배우 정보 가져오기
    movie_id = movie.get('id')
    director = "N/A"
    main_actors = []
    
    try:
        credits = tmdb.get_movie_credits(movie_id)
        
        # 감독 찾기
        crew = credits.get('crew', [])
        directors = [person for person in crew if person.get('job') == 'Director']
        if directors:
            director = directors[0].get('name', 'N/A')
        
        # 주연배우 찾기 (상위 3명)
        cast = credits.get('cast', [])
        main_actors = [person.get('name', 'N/A') for person in cast[:3]]
        
    except Exception as e:
        print(f"⚠️ 출연진 정보를 가져오는 중 오류: {e}")
    
    # 포맷팅
    movie_info = f"{title}({year})_{director}"
    if main_actors:
        movie_info += f", {', '.join(main_actors)}"
    
    return movie_info


def display_movie_list(movies: List[Dict[str, Any]], tmdb: TMDBBaseAPI, movie_manager: MovieManager) -> int:
    """영화 목록을 표시하고 선택받습니다"""
    print(f"\n📋 검색 결과 ({len(movies)}개):")
    print("-" * 50)
    
    for idx, movie in enumerate(movies, 1):
        movie_info = format_movie_info(movie, tmdb, movie_manager)
        print(f"[{idx}] {movie_info}")
    
    print("\n" + "="*50)
    
    while True:
        try:
            choice = input("영화 번호를 선택하세요 (0: 다시 검색): ").strip()
            if choice == "0":
                return -1
            
            choice_num = int(choice)
            if 1 <= choice_num <= len(movies):
                return choice_num - 1
            else:
                print(f"❌ 1~{len(movies)} 사이의 숫자를 입력해주세요.")
                
        except ValueError:
            print("❌ 숫자를 입력해주세요.")
        except KeyboardInterrupt:
            print("\n\n프로그램을 종료합니다.")
            sys.exit(0)


def check_trailers(tmdb: TMDBBaseAPI, movie_id: int, movie_title: str) -> List[Dict[str, Any]]:
    """예고편 소스 확인"""
    print(f"\n🎥 '{movie_title}' 예고편 확인 중...")
    
    try:
        videos = tmdb.get_movie_videos(movie_id)
        all_videos = videos.get('results', [])
        
        # 예고편만 필터링 (YouTube, Vimeo 등)
        trailers = [v for v in all_videos if v.get('type') == 'Trailer']
        
        if not trailers:
            print("❌ 예고편이 없습니다.")
            return []
        
        print(f"✅ 예고편 {len(trailers)}개 발견!")
        
        # 한국어 예고편 우선
        korean_trailers = [v for v in trailers if v.get('iso_639_1') == 'ko']
        if korean_trailers:
            print("🇰🇷 한국어 예고편이 있습니다.")
            return korean_trailers[:3]  # 상위 3개
        
        # 영어 예고편
        english_trailers = [v for v in trailers if v.get('iso_639_1') == 'en']
        if english_trailers:
            print("🇺🇸 영어 예고편이 있습니다.")
            return english_trailers[:3]
        
        # 기타 예고편
        print("🌍 기타 언어 예고편이 있습니다.")
        return trailers[:3]
        
    except Exception as e:
        print(f"❌ 예고편 정보를 가져오는 중 오류: {e}")
        return []


def manage_registry(movie_manager: MovieManager) -> None:
    """레지스트리 관리 CLI"""
    print("\n" + "="*50)
    print("📋 레지스트리 관리")
    print("="*50)
    
    while True:
        print("\n사용 가능한 기능:")
        print("1. 레지스트리 요약 보기")
        print("2. 최근 등록된 영화 보기")
        print("3. 영화 검색")
        print("4. 전체 영화 목록 보기")
        print("5. CSV로 내보내기")
        print("0. 메인 메뉴로 돌아가기")
        
        try:
            choice = input("\n> ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                movie_manager.registry.print_registry_summary()
            elif choice == "2":
                count = input("몇 개의 영화를 보시겠습니까? (기본: 5): ").strip()
                count = int(count) if count.isdigit() else 5
                movie_manager.registry.print_recent_movies(count)
            elif choice == "3":
                query = input("검색할 영화명 또는 감독명을 입력하세요: ").strip()
                if query:
                    results = movie_manager.registry.search_movies(query)
                    if results:
                        print(f"\n🔍 검색 결과 ({len(results)}개):")
                        for movie in results:
                            print(f"   [{movie['internal_id']:04d}] {movie['title']} - {movie['director']}")
                    else:
                        print("❌ 검색 결과가 없습니다.")
            elif choice == "4":
                movies = movie_manager.registry.list_all_movies()
                if movies:
                    print(f"\n📋 전체 영화 목록 ({len(movies)}개):")
                    for movie in movies:
                        print(f"   [{movie['internal_id']:04d}] {movie['title']} - {movie['director']}")
                else:
                    print("❌ 등록된 영화가 없습니다.")
            elif choice == "5":
                movie_manager.registry.export_to_csv()
            else:
                print("❌ 잘못된 선택입니다.")
                
        except KeyboardInterrupt:
            print("\n\n메인 메뉴로 돌아갑니다.")
            break
        except Exception as e:
            print(f"❌ 오류 발생: {e}")


def download_trailer(trailer: Dict[str, Any], movie: Movie, movie_manager: MovieManager) -> bool:
    """예고편 다운로드"""
    try:
        # 내부 ID 할당 확인
        internal_id = movie_manager.assign_internal_id(movie)
        
        # 다음 사용 가능한 번호 찾기
        next_number = movie_manager.get_next_available_number(internal_id, "_trailer", "mp4", movie)
        
        # 표준화된 파일 경로 생성
        filepath = movie_manager.get_video_path(internal_id, next_number, movie)
        
        # YouTube URL 생성
        site = trailer.get('site', '')
        key = trailer.get('key', '')
        
        if site == 'YouTube':
            url = f"https://www.youtube.com/watch?v={key}"
            print(f"\n📥 예고편 다운로드 중...")
            print(f"📁 저장 위치: {filepath}")
            print(f"🎬 영화: {movie.title} (내부 ID: {internal_id:04d})")
            print(f"📝 파일명: {filepath.name}")
            
            # 사용 가능한 화질 옵션 확인
            print(f"\n🔍 사용 가능한 화질 옵션 확인 중...")
            formats = get_available_formats(url)
            
            quality = 'best'  # 기본값
            if formats:
                print(f"\n📊 사용 가능한 화질 (통합 스트림):")
                for i, fmt in enumerate(formats[:10], 1):  # 상위 10개만 표시
                    filesize_mb = fmt['filesize'] / (1024 * 1024) if fmt['filesize'] else 0
                    print(f"  {i}. {fmt['height']}p ({fmt['ext']}) - {filesize_mb:.1f}MB")
                
                if len(formats) > 10:
                    print(f"  ... 외 {len(formats) - 10}개 더")
                
                # 비디오 전용 스트림 옵션 추가
                print(f"\n🎬 비디오 전용 스트림 (얼굴 분석용):")
                video_only_formats = get_available_formats(url, progressive_only=False)
                if video_only_formats:
                    # 비디오 전용 스트림만 필터링 (오디오 없는 것들)
                    video_only = [f for f in video_only_formats if not f.get('is_progressive', True)]
                    # 파일 크기가 있는 것들만 표시 (실제 다운로드 가능한 것들)
                    valid_video_only = [f for f in video_only if f.get('filesize', 0) > 0]
                    for i, fmt in enumerate(valid_video_only[:5], len(formats) + 1):  # 기존 번호 다음부터
                        filesize_mb = fmt['filesize'] / (1024 * 1024) if fmt['filesize'] else 0
                        print(f"  {i}. {fmt['height']}p ({fmt['ext']}) - {filesize_mb:.1f}MB [비디오만]")
                
                print(f"\n화질을 선택하세요:")
                print(f"  - Enter: 최고 화질 (best)")
                print(f"  - 1-{len(formats)}: 통합 스트림 선택")
                if video_only_formats:
                    video_only = [f for f in video_only_formats if not f.get('is_progressive', True)]
                    valid_video_only = [f for f in video_only if f.get('filesize', 0) > 0]
                    if valid_video_only:
                        print(f"  - {len(formats)+1}-{len(formats)+len(valid_video_only)}: 비디오 전용 스트림 (얼굴 분석용)")
                print(f"  - 직접 입력: 'best', 'worst', 'best[height<=720]' 등")
                
                choice = input("\n> ").strip()
                if choice.isdigit():
                    choice_num = int(choice)
                    if 1 <= choice_num <= len(formats):
                        # 통합 스트림 선택
                        selected_format = formats[choice_num - 1]
                        quality = selected_format['format_id']
                        print(f"✅ 선택된 화질: {selected_format['height']}p (통합 스트림)")
                    elif video_only_formats:
                        video_only = [f for f in video_only_formats if not f.get('is_progressive', True)]
                        valid_video_only = [f for f in video_only if f.get('filesize', 0) > 0]
                        if len(formats) < choice_num <= len(formats) + len(valid_video_only):
                            # 비디오 전용 스트림 선택
                            selected_format = valid_video_only[choice_num - len(formats) - 1]
                            quality = selected_format['format_id']
                            print(f"✅ 선택된 화질: {selected_format['height']}p (비디오 전용)")
                        else:
                            print(f"❌ 잘못된 번호입니다. 1-{len(formats) + len(valid_video_only)} 사이의 숫자를 입력하세요.")
                            quality = 'best'
                    else:
                        print(f"❌ 잘못된 번호입니다. 1-{len(formats)} 사이의 숫자를 입력하세요.")
                        quality = 'best'
                elif choice:
                    quality = choice
                    print(f"✅ 선택된 화질: {quality}")
                else:
                    print(f"✅ 기본 최고 화질 사용")
            
            success = download_youtube_video(url, str(filepath), quality)
            if success:
                # 예고편 정보를 Movie 객체에 추가
                movie.add_trailer(trailer)
                print("✅ 다운로드 완료!")
                return True
            else:
                print("❌ 다운로드 실패!")
                return False
        else:
            print(f"❌ 지원하지 않는 사이트: {site}")
            return False
            
    except Exception as e:
        print(f"❌ 다운로드 중 오류: {e}")
        return False


def download_youtube_direct(url: str, movie_manager: MovieManager) -> bool:
    """유튜브 링크 직접 다운로드"""
    try:
        # 비디오 정보 확인
        print(f"\n🔍 비디오 정보 확인 중...")
        from .downloader import get_video_info
        video_info = get_video_info(url)
        
        if not video_info:
            print("❌ 비디오 정보를 가져올 수 없습니다.")
            return False
        
        print(f"📺 제목: {video_info['title']}")
        print(f"👤 업로더: {video_info['uploader']}")
        print(f"⏱️ 길이: {video_info['duration']}초")
        
        # 영화 정보 입력받기
        print(f"\n📝 영화 정보를 입력해주세요:")
        title = input("영화 제목: ").strip()
        if not title:
            title = video_info['title']  # 기본값으로 비디오 제목 사용
        
        year = input("개봉년도 (선택사항): ").strip()
        director = input("감독 (선택사항): ").strip()
        
        # Movie 객체 생성
        from .movie import Movie
        movie = Movie(
            title=title,
            year=year if year else None,
            director=director if director else None,
            source_id=f"youtube_{video_info.get('upload_date', 'unknown')}",
            source="youtube"
        )
        
        # MovieManager에 추가하여 내부 ID 할당
        movie_manager.add_movie(movie)
        internal_id = movie.internal_id
        
        # 다음 사용 가능한 번호 찾기
        next_number = movie_manager.get_next_available_number(internal_id, "_trailer", "mp4", movie)
        
        # 표준화된 파일 경로 생성
        filepath = movie_manager.get_video_path(internal_id, next_number, movie)
        
        print(f"\n📥 비디오 다운로드 중...")
        print(f"📁 저장 위치: {filepath}")
        print(f"🎬 영화: {movie.title} (내부 ID: {internal_id:04d})")
        print(f"📝 파일명: {filepath.name}")
        
        # 사용 가능한 화질 옵션 확인
        print(f"\n🔍 사용 가능한 화질 옵션 확인 중...")
        formats = get_available_formats(url)
        
        quality = 'best'  # 기본값
        if formats:
            print(f"\n📊 사용 가능한 화질 (통합 스트림):")
            for i, fmt in enumerate(formats[:10], 1):  # 상위 10개만 표시
                filesize_mb = fmt['filesize'] / (1024 * 1024) if fmt['filesize'] else 0
                print(f"  {i}. {fmt['height']}p ({fmt['ext']}) - {filesize_mb:.1f}MB")
            
            if len(formats) > 10:
                print(f"  ... 외 {len(formats) - 10}개 더")
            
            # 비디오 전용 스트림 옵션 추가
            print(f"\n🎬 비디오 전용 스트림 (얼굴 분석용):")
            video_only_formats = get_available_formats(url, progressive_only=False)
            if video_only_formats:
                # 비디오 전용 스트림만 필터링 (오디오 없는 것들)
                video_only = [f for f in video_only_formats if not f.get('is_progressive', True)]
                # 파일 크기가 있는 것들만 표시 (실제 다운로드 가능한 것들)
                valid_video_only = [f for f in video_only if f.get('filesize', 0) > 0]
                for i, fmt in enumerate(valid_video_only[:5], len(formats) + 1):  # 기존 번호 다음부터
                    filesize_mb = fmt['filesize'] / (1024 * 1024) if fmt['filesize'] else 0
                    print(f"  {i}. {fmt['height']}p ({fmt['ext']}) - {filesize_mb:.1f}MB [비디오만]")
            
            print(f"\n화질을 선택하세요:")
            print(f"  - Enter: 최고 화질 (best)")
            print(f"  - 1-{len(formats)}: 통합 스트림 선택")
            if video_only_formats:
                video_only = [f for f in video_only_formats if not f.get('is_progressive', True)]
                valid_video_only = [f for f in video_only if f.get('filesize', 0) > 0]
                if valid_video_only:
                    print(f"  - {len(formats)+1}-{len(formats)+len(valid_video_only)}: 비디오 전용 스트림 (얼굴 분석용)")
            print(f"  - 직접 입력: 'best', 'worst', 'best[height<=720]' 등")
            
            choice = input("\n> ").strip()
            if choice.isdigit():
                choice_num = int(choice)
                if 1 <= choice_num <= len(formats):
                    # 통합 스트림 선택
                    selected_format = formats[choice_num - 1]
                    quality = selected_format['format_id']
                    print(f"✅ 선택된 화질: {selected_format['height']}p (통합 스트림)")
                elif video_only_formats:
                    video_only = [f for f in video_only_formats if not f.get('is_progressive', True)]
                    valid_video_only = [f for f in video_only if f.get('filesize', 0) > 0]
                    if len(formats) < choice_num <= len(formats) + len(valid_video_only):
                        # 비디오 전용 스트림 선택
                        selected_format = valid_video_only[choice_num - len(formats) - 1]
                        quality = selected_format['format_id']
                        print(f"✅ 선택된 화질: {selected_format['height']}p (비디오 전용)")
                    else:
                        print(f"❌ 잘못된 번호입니다. 1-{len(formats) + len(valid_video_only)} 사이의 숫자를 입력하세요.")
                        quality = 'best'
                else:
                    print(f"❌ 잘못된 번호입니다. 1-{len(formats)} 사이의 숫자를 입력하세요.")
                    quality = 'best'
            elif choice:
                quality = choice
                print(f"✅ 선택된 화질: {quality}")
            else:
                print(f"✅ 기본 최고 화질 사용")
        
        success = download_youtube_video(url, str(filepath), quality)
        if success:
            print("✅ 다운로드 완료!")
            return True
        else:
            print("❌ 다운로드 실패!")
            return False
            
    except Exception as e:
        print(f"❌ 다운로드 중 오류: {e}")
        return False


def handle_youtube_input(movie_manager: MovieManager) -> None:
    """유튜브 링크 입력 처리"""
    print("\n" + "="*50)
    print("🎥 유튜브 링크 직접 입력")
    print("="*50)
    
    while True:
        try:
            url = input("\n유튜브 링크를 입력하세요 (0: 메인 메뉴로): ").strip()
            
            if url == "0":
                break
            
            if not url:
                print("❌ 링크를 입력해주세요.")
                continue
            
            # YouTube URL 검증
            if "youtube.com" not in url and "youtu.be" not in url:
                print("❌ 유효한 YouTube 링크가 아닙니다.")
                continue
            
            # 다운로드 실행
            success = download_youtube_direct(url, movie_manager)
            
            if success:
                # 계속할지 묻기
                continue_choice = input("\n다른 링크를 입력하시겠습니까? (y/n): ").strip().lower()
                if continue_choice not in ['y', 'yes', 'ㅇ']:
                    break
            else:
                print("다시 시도해주세요.")
                
        except KeyboardInterrupt:
            print("\n\n메인 메뉴로 돌아갑니다.")
            break
        except Exception as e:
            print(f"❌ 오류 발생: {e}")
            print("다시 시도해주세요.")





def main():
    """메인 CLI 워크플로우"""
    try:
        # MovieManager 생성 (모든 기능에서 공통 사용)
        movie_manager = MovieManager(api_source="tmdb")
        
        # 메인 루프
        while True:
            # 1. API 선택
            api_choice = select_api()
            
            # 2. 레지스트리 관리
            if api_choice == "registry":
                manage_registry(movie_manager)
                continue
            
            # 3. 유튜브 링크 직접 입력
            if api_choice == "youtube":
                handle_youtube_input(movie_manager)
                continue
            
            # 4. TMDB API 클라이언트 생성
            if api_choice == "tmdb":
                print("\n🔧 TMDB API 클라이언트 초기화 중...")
                tmdb = TMDBBaseAPI()
                print("✅ API 클라이언트 생성 완료!")
            
            # 5. 영화 검색 루프
            while True:
                # 영화 검색
                results = search_movies(tmdb)
                movies = results.get('results', [])
                
                # 영화 목록 표시 및 선택
                choice_idx = display_movie_list(movies, tmdb, movie_manager)
                if choice_idx == -1:
                    continue  # 다시 검색
                
                selected_movie_data = movies[choice_idx]
                movie_id = selected_movie_data.get('id')
                movie_title = selected_movie_data.get('title', 'N/A')
                
                # Movie 객체 생성
                try:
                    credits = tmdb.get_movie_credits(movie_id)
                    movie = Movie.from_tmdb_dict(selected_movie_data, credits)
                except Exception as e:
                    print(f"⚠️ 출연진 정보를 가져오는 중 오류: {e}")
                    movie = Movie.from_tmdb_dict(selected_movie_data)
                
                # 영화 정보를 MovieManager에 추가
                movie_manager.add_movie(movie)
                
                # 4. 예고편 소스 확인
                trailers = check_trailers(tmdb, movie_id, movie_title)
                if not trailers:
                    print("\n다른 영화를 선택하거나 다시 검색해주세요.")
                    continue
                
                # 5. 예고편 다운로드
                print(f"\n📋 사용 가능한 예고편:")
                for idx, trailer in enumerate(trailers, 1):
                    print(f"  {idx}. {trailer.get('name', 'N/A')} ({trailer.get('site', 'N/A')})")
                
                # 예고편 선택
                while True:
                    try:
                        trailer_choice = input(f"\n다운로드할 예고편 번호를 선택하세요 (1~{len(trailers)}): ").strip()
                        trailer_idx = int(trailer_choice) - 1
                        if 0 <= trailer_idx < len(trailers):
                            break
                        else:
                            print(f"❌ 1~{len(trailers)} 사이의 숫자를 입력해주세요.")
                    except ValueError:
                        print("❌ 숫자를 입력해주세요.")
                
                selected_trailer = trailers[trailer_idx]
                success = download_trailer(selected_trailer, movie, movie_manager)
                
                if success:
                    # 계속할지 묻기
                    continue_choice = input("\n다른 영화를 검색하시겠습니까? (y/n): ").strip().lower()
                    if continue_choice not in ['y', 'yes', 'ㅇ']:
                        print("프로그램을 종료합니다.")
                        break
                else:
                    print("다시 시도해주세요.")
    
    except KeyboardInterrupt:
        print("\n\n프로그램을 종료합니다.")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        print("프로그램을 종료합니다.")


if __name__ == "__main__":
    main() 