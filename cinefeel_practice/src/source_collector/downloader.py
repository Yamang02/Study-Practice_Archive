#!/usr/bin/env python3
"""
비디오 다운로드 유틸리티
"""

import os
import sys
from pathlib import Path
from typing import Optional


def download_youtube_video(url: str, filepath: str, quality: str = 'best') -> bool:
    """
    YouTube 비디오를 다운로드합니다.
    
    Args:
        url: YouTube URL
        filepath: 저장할 파일 경로
        quality: 화질 설정 ('best', 'worst', 'best[height<=720]', 'best[height<=1080]' 등)
        
    Returns:
        bool: 다운로드 성공 여부
    """
    try:
        # yt-dlp가 설치되어 있는지 확인
        try:
            import yt_dlp
        except ImportError:
            print("❌ yt-dlp가 설치되어 있지 않습니다.")
            print("📦 설치 명령어: pip install yt-dlp")
            return False
        
        # 저장 디렉토리 생성
        save_dir = Path(filepath).parent
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # yt-dlp 설정
        ydl_opts = {
            'format': quality,  # 사용자가 지정한 화질 또는 기본값 'best'
            'outtmpl': str(filepath),
            'quiet': False,
            'no_warnings': False,
            'progress_hooks': [progress_hook],
        }
        
        # 다운로드 실행
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        # 파일이 실제로 생성되었는지 확인
        if Path(filepath).exists():
            file_size = Path(filepath).stat().st_size
            if file_size > 0:
                return True
            else:
                print("❌ 다운로드된 파일이 비어있습니다.")
                return False
        else:
            print("❌ 파일이 생성되지 않았습니다.")
            return False
            
    except Exception as e:
        print(f"❌ 다운로드 중 오류: {e}")
        return False


def progress_hook(d):
    """다운로드 진행률 표시"""
    if d['status'] == 'downloading':
        try:
            total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
            downloaded = d.get('downloaded_bytes', 0)
            
            if total > 0:
                percent = (downloaded / total) * 100
                print(f"\r📥 다운로드 중... {percent:.1f}%", end='', flush=True)
        except:
            pass
    elif d['status'] == 'finished':
        print(f"\n✅ 다운로드 완료: {d['filename']}")


def download_with_pytube(url: str, filepath: str) -> bool:
    """
    pytube를 사용하여 YouTube 비디오를 다운로드합니다. (대안)
    
    Args:
        url: YouTube URL
        filepath: 저장할 파일 경로
        
    Returns:
        bool: 다운로드 성공 여부
    """
    try:
        # pytube가 설치되어 있는지 확인
        try:
            from pytube import YouTube
        except ImportError:
            print("❌ pytube가 설치되어 있지 않습니다.")
            print("📦 설치 명령어: pip install pytube")
            return False
        
        # 저장 디렉토리 생성
        save_dir = Path(filepath).parent
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # YouTube 객체 생성
        yt = YouTube(url)
        
        # 최고 품질의 mp4 스트림 선택
        stream = yt.streams.filter(progressive=True, file_extension='mp4').order_by('resolution').desc().first()
        
        if not stream:
            print("❌ 적절한 스트림을 찾을 수 없습니다.")
            return False
        
        print(f"📥 다운로드 중: {yt.title}")
        print(f"📏 해상도: {stream.resolution}")
        print(f"📊 파일 크기: {stream.filesize_mb:.1f} MB")
        
        # 다운로드 실행
        stream.download(output_path=save_dir, filename=Path(filepath).name)
        
        # 파일 확인
        if Path(filepath).exists():
            return True
        else:
            print("❌ 파일이 생성되지 않았습니다.")
            return False
            
    except Exception as e:
        print(f"❌ 다운로드 중 오류: {e}")
        return False


def get_video_info(url: str) -> Optional[dict]:
    """
    비디오 정보를 가져옵니다.
    
    Args:
        url: YouTube URL
        
    Returns:
        dict: 비디오 정보 또는 None
    """
    try:
        import yt_dlp
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                'title': info.get('title', 'N/A'),
                'duration': info.get('duration', 0),
                'uploader': info.get('uploader', 'N/A'),
                'view_count': info.get('view_count', 0),
                'upload_date': info.get('upload_date', 'N/A'),
            }
            
    except Exception as e:
        print(f"❌ 비디오 정보를 가져오는 중 오류: {e}")
        return None


def get_available_formats(url: str, progressive_only: bool = True) -> Optional[list]:
    """
    사용 가능한 화질 옵션을 가져옵니다.
    
    Args:
        url: YouTube URL
        progressive_only: True면 통합 스트림만, False면 모든 스트림 포함
        
    Returns:
        list: 사용 가능한 포맷 목록 또는 None
    """
    try:
        import yt_dlp
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            formats = info.get('formats', [])
            
            # 사용 가능한 포맷 정보 정리
            available_formats = []
            for fmt in formats:
                if fmt.get('height') and fmt.get('ext'):
                    # 비디오와 오디오가 모두 있는 포맷만 선택 (통합 스트림)
                    has_video = fmt.get('vcodec') and fmt.get('vcodec') != 'none'
                    has_audio = fmt.get('acodec') and fmt.get('acodec') != 'none'
                    
                    # progressive_only 옵션에 따라 필터링
                    if progressive_only:
                        # 통합 스트림만 포함 (비디오+오디오)
                        if has_video and has_audio:
                            format_info = {
                                'format_id': fmt.get('format_id', 'N/A'),
                                'height': fmt.get('height', 0),
                                'ext': fmt.get('ext', 'N/A'),
                                'filesize': fmt.get('filesize', 0),
                                'format_note': fmt.get('format_note', ''),
                                'vcodec': fmt.get('vcodec', 'N/A'),
                                'acodec': fmt.get('acodec', 'N/A'),
                                'is_progressive': True,  # 통합 스트림 표시
                            }
                            available_formats.append(format_info)
                    else:
                        # 모든 스트림 포함 (비디오가 있는 것만)
                        if has_video:
                            format_info = {
                                'format_id': fmt.get('format_id', 'N/A'),
                                'height': fmt.get('height', 0),
                                'ext': fmt.get('ext', 'N/A'),
                                'filesize': fmt.get('filesize', 0),
                                'format_note': fmt.get('format_note', ''),
                                'vcodec': fmt.get('vcodec', 'N/A'),
                                'acodec': fmt.get('acodec', 'N/A'),
                                'is_progressive': has_video and has_audio,  # 통합 스트림 여부
                            }
                            available_formats.append(format_info)
            
            # 해상도별로 정렬
            available_formats.sort(key=lambda x: x['height'], reverse=True)
            return available_formats
            
    except Exception as e:
        print(f"❌ 사용 가능한 포맷을 가져오는 중 오류: {e}")
        return None


def download_image(url: str, filepath: str) -> bool:
    """
    이미지를 다운로드합니다.
    
    Args:
        url: 이미지 URL
        filepath: 저장할 파일 경로
        
    Returns:
        bool: 다운로드 성공 여부
    """
    try:
        import requests
        
        # 저장 디렉토리 생성
        save_dir = Path(filepath).parent
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # 이미지 다운로드
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        # 파일 저장
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        # 파일 확인
        if Path(filepath).exists():
            file_size = Path(filepath).stat().st_size
            if file_size > 0:
                return True
            else:
                print("❌ 다운로드된 파일이 비어있습니다.")
                return False
        else:
            print("❌ 파일이 생성되지 않았습니다.")
            return False
            
    except Exception as e:
        print(f"❌ 이미지 다운로드 중 오류: {e}")
        return False


def download_video_with_audio(url: str, video_format_id: str, filepath: str) -> bool:
    """
    비디오 전용 스트림을 다운로드하고 오디오와 병합합니다.
    
    Args:
        url: YouTube URL
        video_format_id: 비디오 포맷 ID
        filepath: 저장할 파일 경로
        
    Returns:
        bool: 다운로드 성공 여부
    """
    try:
        import yt_dlp
        
        # 저장 디렉토리 생성
        save_dir = Path(filepath).parent
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # yt-dlp 설정 (비디오 + 오디오 병합)
        ydl_opts = {
            'format': f'{video_format_id}+bestaudio/best',  # 비디오 + 최고 품질 오디오
            'outtmpl': str(filepath),
            'quiet': False,
            'no_warnings': False,
            'progress_hooks': [progress_hook],
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',
            }],
        }
        
        # 다운로드 실행
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        # 파일이 실제로 생성되었는지 확인
        if Path(filepath).exists():
            file_size = Path(filepath).stat().st_size
            if file_size > 0:
                return True
            else:
                print("❌ 다운로드된 파일이 비어있습니다.")
                return False
        else:
            print("❌ 파일이 생성되지 않았습니다.")
            return False
            
    except Exception as e:
        print(f"❌ 다운로드 중 오류: {e}")
        return False


def check_dependencies() -> bool:
    """
    필요한 의존성이 설치되어 있는지 확인합니다.
    
    Returns:
        bool: 모든 의존성이 설치되어 있으면 True
    """
    missing_deps = []
    
    # yt-dlp 확인
    try:
        import yt_dlp
    except ImportError:
        missing_deps.append("yt-dlp")
    
    # pytube 확인 (대안)
    try:
        import pytube
    except ImportError:
        missing_deps.append("pytube")
    
    # requests 확인
    try:
        import requests
    except ImportError:
        missing_deps.append("requests")
    
    if missing_deps:
        print("❌ 다음 패키지들이 설치되어 있지 않습니다:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\n📦 설치 명령어:")
        print("  pip install yt-dlp pytube requests")
        return False
    
    return True


if __name__ == "__main__":
    # 테스트
    if len(sys.argv) != 3:
        print("사용법: python downloader.py <YouTube_URL> <저장_경로>")
        sys.exit(1)
    
    url = sys.argv[1]
    filepath = sys.argv[2]
    
    if check_dependencies():
        print(f"🔍 비디오 정보 확인 중...")
        info = get_video_info(url)
        if info:
            print(f"제목: {info['title']}")
            print(f"업로더: {info['uploader']}")
            print(f"길이: {info['duration']}초")
        
        print(f"\n📥 다운로드 시작...")
        success = download_youtube_video(url, filepath)
        
        if success:
            print("✅ 다운로드 성공!")
        else:
            print("❌ 다운로드 실패!")
    else:
        print("❌ 필요한 의존성이 설치되어 있지 않습니다.") 