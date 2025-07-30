#!/usr/bin/env python3
"""
CineFeel Object Detection CLI

사용자가 source_collector의 result에서 소스를 선택하고
MediaPipe 설정을 확인/변경할 수 있는 인터랙티브 CLI
"""

import argparse
import sys
import json
from pathlib import Path
from typing import List, Dict, Any

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.source_collector.movie_manager import MovieManager
from src.object_detection import DetectionConfig, MediaProcessor, DetectionResultManager, DeepfacePreparator


class ObjectDetectionCLI:
    def __init__(self):
        self.config = DetectionConfig()
        self.movie_manager = MovieManager()
        
    def show_banner(self):
        """CLI 배너 출력"""
        print("=" * 60)
        print("🎬 CineFeel Object Detection CLI")
        print("=" * 60)
        print()
    
    def list_available_sources(self) -> List[Path]:
        """source_collector의 result에서 사용 가능한 소스 목록 출력"""
        print("📁 사용 가능한 소스 목록:")
        print("-" * 40)
        
        sources = []
        
        # 비디오 파일 목록
        video_files = list(self.movie_manager.video_dir.glob("*.mp4"))
        if video_files:
            print(f"\n🎥 비디오 파일 ({len(video_files)}개):")
            for i, video in enumerate(video_files, 1):
                print(f"  {i}. {video.name}")
                sources.append(video)
        
        # 이미지 파일 목록
        photo_files = list(self.movie_manager.photo_dir.glob("*.jpg")) + \
                     list(self.movie_manager.photo_dir.glob("*.png"))
        if photo_files:
            print(f"\n🖼️  이미지 파일 ({len(photo_files)}개):")
            for i, photo in enumerate(photo_files, 1):
                print(f"  {len(sources) + i}. {photo.name}")
                sources.append(photo)
        
        if not sources:
            print("❌ 사용 가능한 소스가 없습니다.")
            print("   source_collector를 먼저 실행하여 소스를 수집하세요.")
            return []
        
        return sources
    
    def select_source(self) -> Path:
        """사용자가 소스 선택"""
        sources = self.list_available_sources()
        if not sources:
            return None
        
        while True:
            try:
                choice = input(f"\n선택할 소스 번호를 입력하세요 (1-{len(sources)}): ").strip()
                if not choice:
                    print("❌ 번호를 입력해주세요.")
                    continue
                
                index = int(choice) - 1
                if 0 <= index < len(sources):
                    selected_source = sources[index]
                    print(f"✅ 선택된 소스: {selected_source.name}")
                    return selected_source
                else:
                    print(f"❌ 1-{len(sources)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
    
    def show_current_config(self):
        """현재 MediaPipe 설정 출력"""
        print("\n⚙️  현재 MediaPipe 설정:")
        print("-" * 40)
        
        config_dict = {
            "얼굴 탐지 모델": self.config.face_detection_model,
            "얼굴 탐지 신뢰도": f"{self.config.face_detection_confidence:.2f}",
            "최소 얼굴 크기": f"{self.config.min_face_size}px",
            "Deepface 준비 신뢰도": f"{self.config.deepface_ready_confidence:.2f}",
            "얼굴 품질 임계값": f"{self.config.face_quality_threshold:.2f}",
            # "최대 얼굴 기울기": f"{self.config.max_face_rotation}도",
            "결과 디렉토리": str(self.config.result_dir),
            "이미지 결과 디렉토리": str(self.config.img_dir),
            "JSON 결과 디렉토리": str(self.config.json_dir),
            "주석 비디오 디렉토리": str(self.config.annotated_videos_dir),
            "주석 이미지 디렉토리": str(self.config.annotated_images_dir),
        }
        
        for key, value in config_dict.items():
            print(f"  {key}: {value}")
    
    def configure_settings(self):
        """MediaPipe 설정 변경"""
        print("\n🔧 설정 변경:")
        print("-" * 40)
        
        while True:
            print("\n변경할 설정을 선택하세요:")
            print("1. 얼굴 탐지 신뢰도")
            print("2. 최소 얼굴 크기")
            print("3. Deepface 준비 신뢰도")
            print("4. 얼굴 품질 임계값")
            # print("5. 최대 얼굴 기울기")
            print("6. 설정 저장")
            print("0. 설정 변경 취소")
            
            choice = input("\n선택 (0-6): ").strip()
            
            if choice == "0":
                print("❌ 설정 변경을 취소했습니다.")
                break
            elif choice == "1":
                self._configure_face_detection_confidence()
            elif choice == "2":
                self._configure_min_face_size()
            elif choice == "3":
                self._configure_deepface_ready_confidence()
            elif choice == "4":
                self._configure_face_quality_threshold()
            # elif choice == "5":
            #     self._configure_max_face_rotation()
            elif choice == "6":
                self._save_config()
                break
            else:
                print("❌ 올바른 번호를 입력해주세요.")
    
    def _configure_face_detection_confidence(self):
        """얼굴 탐지 신뢰도 설정"""
        while True:
            try:
                value = float(input(f"얼굴 탐지 신뢰도 (현재: {self.config.face_detection_confidence:.2f}, 0.0-1.0): "))
                if 0.0 <= value <= 1.0:
                    self.config.face_detection_confidence = value
                    print(f"✅ 얼굴 탐지 신뢰도가 {value:.2f}로 설정되었습니다.")
                    break
                else:
                    print("❌ 0.0-1.0 사이의 값을 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
    
    def _configure_min_face_size(self):
        """최소 얼굴 크기 설정"""
        while True:
            try:
                value = int(input(f"최소 얼굴 크기 (현재: {self.config.min_face_size}px, 10-200): "))
                if 10 <= value <= 200:
                    self.config.min_face_size = value
                    print(f"✅ 최소 얼굴 크기가 {value}px로 설정되었습니다.")
                    break
                else:
                    print("❌ 10-200 사이의 값을 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
    
    def _configure_deepface_ready_confidence(self):
        """Deepface 준비 신뢰도 설정"""
        while True:
            try:
                value = float(input(f"Deepface 준비 신뢰도 (현재: {self.config.deepface_ready_confidence:.2f}, 0.0-1.0): "))
                if 0.0 <= value <= 1.0:
                    self.config.deepface_ready_confidence = value
                    print(f"✅ Deepface 준비 신뢰도가 {value:.2f}로 설정되었습니다.")
                    break
                else:
                    print("❌ 0.0-1.0 사이의 값을 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
    
    def _configure_face_quality_threshold(self):
        """최소 얼굴 품질 설정"""
        while True:
            try:
                value = float(input(f"얼굴 품질 임계값 (현재: {self.config.face_quality_threshold:.2f}, 0.0-1.0): "))
                if 0.0 <= value <= 1.0:
                    self.config.face_quality_threshold = value
                    print(f"✅ 얼굴 품질 임계값이 {value:.2f}로 설정되었습니다.")
                    break
                else:
                    print("❌ 0.0-1.0 사이의 값을 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
    
    # def _configure_max_face_rotation(self):
    #     """최대 얼굴 기울기 설정"""
    #     while True:
    #         try:
    #             value = float(input(f"최대 얼굴 기울기 (현재: {self.config.max_face_rotation}도, 0-90): "))
    #             if 0 <= value <= 90:
    #                 self.config.max_face_rotation = value
    #                 print(f"✅ 최대 얼굴 기울기가 {value}도로 설정되었습니다.")
    #                 break
    #             else:
    #                 print("❌ 0-90 사이의 값을 입력해주세요.")
    #         except ValueError:
    #             print("❌ 올바른 숫자를 입력해주세요.")
    
    def _save_config(self):
        """설정을 파일로 저장"""
        config_file = self.config.result_dir / "detection_config.json"
        try:
            self.config.save_config(config_file)
            print(f"✅ 설정이 {config_file}에 저장되었습니다.")
        except Exception as e:
            print(f"❌ 설정 저장 중 오류: {e}")
    
    def process_source(self, source_path: Path):
        """선택된 소스 처리"""
        print(f"\n🚀 소스 처리 시작: {source_path.name}")
        print("-" * 40)
        
        try:
            # movie_id 추출 (파일명에서)
            movie_id_str = source_path.stem.split('_')[0] # Assuming format like 0001_filename
            movie_id = int(movie_id_str) if movie_id_str.isdigit() else 0

            # 미디어 프로세서 초기화
            processor = MediaProcessor(self.config)
            
            # 파일 타입에 따른 처리
            if source_path.suffix.lower() in ['.mp4', '.avi', '.mov']:
                print("📹 비디오 파일 처리 중...")
                detections = processor.process_video(
                    video_path=source_path,
                    movie_id=movie_id
                )
            else:
                print("🖼️  이미지 파일 처리 중...")
                detections = processor.process_image(
                    image_path=source_path,
                    movie_id=movie_id
                )
            
            # 결과 저장
            result_manager = DetectionResultManager(self.config)
            
            # 영화 ID별 JSON 디렉토리 생성
            json_output_dir = self.config.json_dir / f"{movie_id:04d}"
            json_output_dir.mkdir(parents=True, exist_ok=True)

            # 탐지 결과 JSON 저장
            detection_file = json_output_dir / f"{source_path.stem}_detections.json"
            result_manager.save_detection_results(detections, detection_file)
            
            # 분석 리포트 생성
            report_file = json_output_dir / f"{source_path.stem}_report.json"
            # prepared_data가 아직 정의되지 않았으므로 기본값 0 사용
            result_manager.create_analysis_report(detections, report_file, 0)
            
            # 주석이 추가된 미디어 저장
            if self.config.save_annotated_video or self.config.save_annotated_images:
                processor.create_annotated_media(source_path, detections, movie_id)

            # [DEBUG] 탐지 결과 확인
            print(f"[DEBUG] Detections dictionary keys: {detections.keys()}")
            face_count = len(detections.get('face_detections', []))
            print(f"[DEBUG] MediaProcessor가 반환한 얼굴 수: {face_count}")

            # 모든 얼굴 크롭 저장 (Deepface 준비와 별도로)
            if detections.get('face_detections'):
                print("\n💾 모든 얼굴 크롭 저장...")
                saved_crops = processor.save_face_crops(
                    source_path,
                    detections['face_detections'],
                    movie_id
                )
                print(f"저장된 얼굴 크롭: {len(saved_crops)}개")

            # Deepface 준비
            prepared_data = None
            input_list_file = None
            deepface_prepared_count = 0 # deepface_prepared_count 초기화
            
            if detections.get('face_detections'):
                print("\n🔍 Deepface 분석 준비 중...")
                
                try:
                    deepface_prep = DeepfacePreparator(self.config)
                    
                    # Deepface 요구사항 검증
                    validation = deepface_prep.validate_deepface_requirements(detections['face_detections'])
                    
                    # Deepface 준비된 얼굴 데이터 생성
                    prepared_data = deepface_prep.prepare_face_data(
                        detections['face_detections'],
                        source_path,
                        movie_id
                    )
                    
                    # Deepface 입력 리스트 생성
                    input_list_file = json_output_dir / f"{source_path.stem}_deepface_input.json"
                    deepface_prep.create_deepface_input_list(prepared_data, input_list_file)
                    
                except Exception as e:
                    print(f"Deepface 준비 중 오류: {e}")
                    prepared_data = None
            
            # 결과 요약
            deepface_prepared_count = 0
            if prepared_data and 'summary' in prepared_data and 'total_prepared' in prepared_data['summary']:
                deepface_prepared_count = prepared_data['summary']['total_prepared']
            
            # 결과 출력
            summary = result_manager.get_result_summary(detections, deepface_prepared_count)
            
            print(f"\n✅ 처리 완료!")
            print(f"📊 결과 요약:")
            print(f"  - 총 얼굴: {summary['summary']['total_faces']}")
            print(f"  - Deepface 준비 얼굴: {summary['summary']['deepface_ready_faces']}")
            print(f"  - 고신뢰도 얼굴: {summary['summary']['high_confidence_faces']}")
            print(f"  - 분석 준비 상태: {'예' if summary['analysis_ready'] else '아니오'}")
            
            print(f"\n📁 결과 파일:")
            print(f"  - 탐지 결과: {detection_file}")
            print(f"  - 분석 리포트: {report_file}")
            if prepared_data:
                print(f"  - Deepface 입력: {input_list_file}")
                print(f"  - 전체 얼굴 크롭: {self.config.img_dir / f'{movie_id:04d}' / 'all_faces'}")
                print(f"  - Deepface 준비 얼굴: {self.config.img_dir / f'{movie_id:04d}' / 'deepface_ready'}")
            if source_path.suffix.lower() in ['.mp4', '.avi', '.mov']:
                print(f"  - 주석 비디오: {self.config.annotated_videos_dir / f'{movie_id:04d}'}")
            else:
                print(f"  - 주석 이미지: {self.config.annotated_images_dir / f'{movie_id:04d}'}")
            
            if not detections.get('face_detections'):
                print("❌ 얼굴이 탐지되지 않았습니다.")
                
        except Exception as e:
            print(f"❌ 처리 중 오류 발생: {e}")
    
    def run(self):
        """CLI 메인 실행"""
        self.show_banner()
        
        while True:
            print("\n메뉴를 선택하세요:")
            print("1. 소스 목록 보기")
            print("2. 소스 선택 및 처리")
            print("3. 현재 설정 보기")
            print("4. 설정 변경")
            print("5. 설정 파일에서 로드")
            print("0. 종료")
            
            choice = input("\n선택 (0-5): ").strip()
            
            if choice == "0":
                print("👋 CineFeel Object Detection CLI를 종료합니다.")
                break
            elif choice == "1":
                self.list_available_sources()
            elif choice == "2":
                source = self.select_source()
                if source:
                    self.process_source(source)
            elif choice == "3":
                self.show_current_config()
            elif choice == "4":
                self.configure_settings()
            elif choice == "5":
                config_file = self.config.result_dir / "detection_config.json"
                if config_file.exists():
                    try:
                        self.config = DetectionConfig.load_config(config_file)
                        print(f"✅ 설정을 {config_file}에서 로드했습니다.")
                    except Exception as e:
                        print(f"❌ 설정 로드 중 오류: {e}")
                else:
                    print(f"❌ 설정 파일이 없습니다: {config_file}")
            else:
                print("❌ 올바른 번호를 입력해주세요.")


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description="CineFeel Object Detection CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  python cli_object_detection.py                    # 인터랙티브 모드
  python cli_object_detection.py --help            # 도움말
        """
    )
    
    args = parser.parse_args()
    
    try:
        cli = ObjectDetectionCLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\n👋 사용자에 의해 중단되었습니다.")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 