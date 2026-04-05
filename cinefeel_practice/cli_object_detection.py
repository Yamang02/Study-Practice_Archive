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
from src.object_detection import DetectionConfig, MediaProcessor, DetectionResultManager, DeepfacePreparator, IntegratedFaceProcessor
from src.object_detection.util import ask_save_config


class ObjectDetectionCLI:
    def __init__(self, skip_annotation: bool = False):
        self.config = DetectionConfig()
        self.movie_manager = MovieManager()
        self.skip_annotation = skip_annotation
        
        # skip_annotation이 True이면 설정에서 annotation 비활성화
        if self.skip_annotation:
            self.config.save_annotated_video = False
            self.config.save_annotated_images = False
        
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
            "주석 비디오 저장": "✅ 활성화" if self.config.save_annotated_video else "❌ 비활성화",
            "주석 이미지 저장": "✅ 활성화" if self.config.save_annotated_images else "❌ 비활성화",
            "얼굴 크롭 저장": "✅ 활성화" if self.config.save_face_crops else "❌ 비활성화",
            "탐지 JSON 저장": "✅ 활성화" if self.config.save_detection_json else "❌ 비활성화",
            # "최대 얼굴 기울기": f"{self.config.max_face_rotation}도",
        }
        
        for key, value in config_dict.items():
            print(f"  {key}: {value}")
        
        print(f"\n  프레임 간격: {self.config.frame_interval}초")
        print(f"  배치 크기: {self.config.batch_size}")
        print(f"  GPU 사용: {'✅ 활성화' if self.config.enable_gpu else '❌ 비활성화'}")
        
        if self.skip_annotation:
            print(f"\n⚠️  주석 생성이 비활성화되어 있습니다 (--skip-annotation 옵션)")
    
    def configure_settings(self):
        """설정 변경 메뉴"""
        while True:
            print("\n🔧 설정 변경 메뉴:")
            print("1. 얼굴 탐지 신뢰도 변경")
            print("2. 최소 얼굴 크기 변경")
            print("3. Deepface 준비 신뢰도 변경")
            print("4. 얼굴 품질 임계값 변경")
            print("5. 주석 미디어 저장 설정")
            print("6. 얼굴 크롭 저장 설정")
            print("7. 탐지 JSON 저장 설정")
            print("8. 프레임 간격 변경")
            print("9. 배치 크기 변경")
            print("10. GPU 사용 설정")
            print("11. 설정 저장")
            print("0. 이전 메뉴로")
            
            choice = input("\n선택 (0-11): ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self._configure_face_detection_confidence()
            elif choice == "2":
                self._configure_min_face_size()
            elif choice == "3":
                self._configure_deepface_ready_confidence()
            elif choice == "4":
                self._configure_face_quality_threshold()
            elif choice == "5":
                self._configure_annotation_settings()
            elif choice == "6":
                self._configure_face_crops_setting()
            elif choice == "7":
                self._configure_detection_json_setting()
            elif choice == "8":
                self._configure_frame_interval()
            elif choice == "9":
                self._configure_batch_size()
            elif choice == "10":
                self._configure_gpu_setting()
            elif choice == "11":
                self._save_config()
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
                    
                    # 설정 자동 저장
                    ask_save_config(self._save_config)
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
                    
                    # 설정 자동 저장
                    ask_save_config(self._save_config)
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
                    
                    # 설정 자동 저장
                    ask_save_config(self._save_config)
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
                    
                    # 설정 자동 저장
                    ask_save_config(self._save_config)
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
    
    def _configure_annotation_settings(self):
        """주석 미디어 저장 설정 변경"""
        print(f"\n📹 현재 주석 비디오 저장: {'✅ 활성화' if self.config.save_annotated_video else '❌ 비활성화'}")
        print(f"🖼️  현재 주석 이미지 저장: {'✅ 활성화' if self.config.save_annotated_images else '❌ 비활성화'}")
        
        if self.skip_annotation:
            print("\n⚠️  --skip-annotation 옵션이 활성화되어 있어 주석 생성이 비활성화됩니다.")
            print("   주석 생성을 활성화하려면 CLI를 다시 실행하세요.")
            return
        
        choice = input("\n주석 미디어 저장을 활성화하시겠습니까? (y/n): ").strip().lower()
        
        if choice in ['y', 'yes', '예']:
            self.config.save_annotated_video = True
            self.config.save_annotated_images = True
            print("✅ 주석 미디어 저장이 활성화되었습니다.")
            
            # 설정 자동 저장
            ask_save_config(self._save_config)
        elif choice in ['n', 'no', '아니오']:
            self.config.save_annotated_video = False
            self.config.save_annotated_images = False
            print("❌ 주석 미디어 저장이 비활성화되었습니다.")
            
            # 설정 자동 저장
            ask_save_config(self._save_config)
        else:
            print("❌ y 또는 n을 입력해주세요.")
    
    def _configure_face_crops_setting(self):
        """얼굴 크롭 저장 설정 변경"""
        print(f"\n👤 현재 얼굴 크롭 저장: {'✅ 활성화' if self.config.save_face_crops else '❌ 비활성화'}")
        
        choice = input("\n얼굴 크롭 저장을 활성화하시겠습니까? (y/n): ").strip().lower()
        
        if choice in ['y', 'yes', '예']:
            self.config.save_face_crops = True
            print("✅ 얼굴 크롭 저장이 활성화되었습니다.")
            
            # 설정 자동 저장
            ask_save_config(self._save_config)
        elif choice in ['n', 'no', '아니오']:
            self.config.save_face_crops = False
            print("❌ 얼굴 크롭 저장이 비활성화되었습니다.")
            
            # 설정 자동 저장
            ask_save_config(self._save_config)
        else:
            print("❌ y 또는 n을 입력해주세요.")
    
    def _configure_detection_json_setting(self):
        """탐지 JSON 저장 설정 변경"""
        print(f"\n📄 현재 탐지 JSON 저장: {'✅ 활성화' if self.config.save_detection_json else '❌ 비활성화'}")
        
        choice = input("\n탐지 JSON 저장을 활성화하시겠습니까? (y/n): ").strip().lower()
        
        if choice in ['y', 'yes', '예']:
            self.config.save_detection_json = True
            print("✅ 탐지 JSON 저장이 활성화되었습니다.")
            
            # 설정 자동 저장
            ask_save_config(self._save_config)
        elif choice in ['n', 'no', '아니오']:
            self.config.save_detection_json = False
            print("❌ 탐지 JSON 저장이 비활성화되었습니다.")
            
            # 설정 자동 저장
            ask_save_config(self._save_config)
        else:
            print("❌ y 또는 n을 입력해주세요.")
    
    def _configure_frame_interval(self):
        """프레임 간격 설정 변경"""
        print(f"\n⏱️  현재 프레임 간격: {self.config.frame_interval}초")
        
        try:
            new_interval = float(input("새로운 프레임 간격을 입력하세요 (초): ").strip())
            if new_interval > 0:
                self.config.frame_interval = new_interval
                print(f"✅ 프레임 간격이 {new_interval}초로 변경되었습니다.")
                
                # 설정 자동 저장
                ask_save_config(self._save_config)
            else:
                print("❌ 0보다 큰 값을 입력해주세요.")
        except ValueError:
            print("❌ 올바른 숫자를 입력해주세요.")
    
    def _configure_batch_size(self):
        """배치 크기 설정 변경"""
        print(f"\n📦 현재 배치 크기: {self.config.batch_size}")
        
        try:
            new_batch_size = int(input("새로운 배치 크기를 입력하세요: ").strip())
            if new_batch_size > 0:
                self.config.batch_size = new_batch_size
                print(f"✅ 배치 크기가 {new_batch_size}로 변경되었습니다.")
                
                # 설정 자동 저장
                ask_save_config(self._save_config)
            else:
                print("❌ 0보다 큰 값을 입력해주세요.")
        except ValueError:
            print("❌ 올바른 숫자를 입력해주세요.")
    
    def _configure_gpu_setting(self):
        """GPU 사용 설정 변경"""
        print(f"\n🖥️  현재 GPU 사용: {'✅ 활성화' if self.config.enable_gpu else '❌ 비활성화'}")
        
        choice = input("\nGPU 사용을 활성화하시겠습니까? (y/n): ").strip().lower()
        
        if choice in ['y', 'yes', '예']:
            self.config.enable_gpu = True
            print("✅ GPU 사용이 활성화되었습니다.")
            
            # 설정 자동 저장
            ask_save_config(self._save_config)
        elif choice in ['n', 'no', '아니오']:
            self.config.enable_gpu = False
            print("❌ GPU 사용이 비활성화되었습니다.")
            
            # 설정 자동 저장
            ask_save_config(self._save_config)
        else:
            print("❌ y 또는 n을 입력해주세요.")
    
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
        
        if self.skip_annotation:
            print("⚠️  주석 생성이 비활성화되어 있습니다 (--skip-annotation 옵션)")
        
        try:
            # movie_id 추출 (파일명에서)
            movie_id_str = source_path.stem.split('_')[0] # Assuming format like 0001_filename
            movie_id = int(movie_id_str) if movie_id_str.isdigit() else 0

            # 처리 방식 선택
            print("\n🔧 처리 방식 선택:")
            print("1. 통합 처리 (모델별 최적화 + 품질 정보 포함 Annotation) - 권장")
            print("2. 기존 방식 (단계별 처리)")
            
            choice = input("선택 (1-2, 기본값: 1): ").strip()
            if not choice:
                choice = "1"
            
            if choice == "1":
                # 통합 처리
                self._process_source_integrated(source_path, movie_id)
            else:
                # 기존 방식
                self._process_source_legacy(source_path, movie_id)
                
        except Exception as e:
            print(f"❌ 처리 중 오류 발생: {e}")
    
    def _process_source_integrated(self, source_path: Path, movie_id: int):
        """통합 처리 방식"""
        print("\n🚀 통합 얼굴 처리 시작...")
        
        # 통합 얼굴 처리기 초기화
        integrated_processor = IntegratedFaceProcessor(self.config)
        
        # 대상 모델 선택
        target_models = self._select_target_models()
        
        # 통합 처리 실행
        results = integrated_processor.process_faces_integrated(
            source_path, movie_id, target_models
        )
        
        # 결과 저장
        self._save_integrated_results(results, source_path, movie_id)
        
        # 결과 요약 출력
        self._print_integrated_results_summary(results, movie_id)
    
    def _process_source_legacy(self, source_path: Path, movie_id: int):
        """기존 처리 방식"""
        print("\n🔄 기존 방식으로 처리 중...")
        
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
        if self.config.save_detection_json:
            detection_file = json_output_dir / f"{source_path.stem}_detections.json"
            result_manager.save_detection_results(detections, detection_file)
            print(f"✅ 탐지 결과 저장: {detection_file}")
        
        # 분석 리포트 생성
        report_file = json_output_dir / f"{source_path.stem}_report.json"
        
        # 주석이 추가된 미디어 저장 (skip_annotation이 False일 때만)
        if not self.skip_annotation and (self.config.save_annotated_video or self.config.save_annotated_images):
            print("🎨 주석 미디어 생성 중...")
            processor.create_annotated_media(source_path, detections, movie_id)
        elif self.skip_annotation:
            print("⏭️  주석 미디어 생성 건너뜀 (--skip-annotation 옵션)")

        # 얼굴 크롭 저장
        if self.config.save_face_crops:
            print("👤 얼굴 크롭 저장 중...")
            processor.save_face_crops(source_path, detections.get("face_detections", []), movie_id)
        else:
            print("⏭️  얼굴 크롭 저장 건너뜀")

        # Deepface 준비 - 변수 초기화
        prepared_data = None
        input_list_file = None
        deepface_prepared_count = 0
        
        if detections.get('face_detections'):
            print("\n🔍 Deepface 분석 준비 중...")
            deepface_prep = DeepfacePreparator(self.config)
            
            # Deepface 요구사항 검증
            validation = deepface_prep.validate_deepface_requirements(detections['face_detections'])
            
            # Deepface 조건 엄격도 선택
            print("\n🔍 Deepface 조건 엄격도 선택:")
            strictness_levels = self.config.get_strictness_levels()
            
            for i, level in enumerate(strictness_levels, 1):
                description = self.config.get_strictness_description(level)
                print(f"{i}. {level.title()} - {description}")
            
            while True:
                strictness_choice = input(f"선택 (1-{len(strictness_levels)}, 기본값: 3): ").strip()
                if not strictness_choice:
                    strictness_choice = "3"
                
                try:
                    choice_idx = int(strictness_choice) - 1
                    if 0 <= choice_idx < len(strictness_levels):
                        selected_level = strictness_levels[choice_idx]
                        break
                    else:
                        print(f"❌ 1-{len(strictness_levels)} 사이의 번호를 입력해주세요.")
                except ValueError:
                    print("❌ 올바른 숫자를 입력해주세요.")
            
            # 엄격도 설정 적용
            if self.config.set_strictness_level(selected_level):
                description = self.config.get_strictness_description(selected_level)
                print(f"✅ Deepface 조건 엄격도: {selected_level.title()} - {description}")
            else:
                print("❌ 엄격도 레벨 설정에 실패했습니다.")
            
            # 모델별 최적화 옵션 선택
            print("\n🔧 모델별 최적화 옵션 선택:")
            print("1. 기본 방식 (deepface_ready 폴더)")
            print("2. 하이브리드 방식 (크롭된 얼굴 + 바운딩 박스 메타데이터)")
            print("3. 모델별 최적화 (ready/Facenet512, ready/ArcFace 등)")
            
            while True:
                choice = input("선택 (1-3, 기본값: 3): ").strip()
                if not choice:
                    choice = "3"
                
                if choice in ["1", "2", "3"]:
                    break
                else:
                    print("❌ 1, 2 또는 3을 입력해주세요.")
            
            # 선택된 방식으로 데이터 준비
            if choice == "1":
                # 기본 방식
                prepared_data = deepface_prep.prepare_face_data(
                    detections['face_detections'],
                    source_path,
                    movie_id
                )
                input_list_file = json_output_dir / f"{source_path.stem}_deepface_input.json"
                deepface_prep.create_deepface_input_list(prepared_data, input_list_file)
            elif choice == "2":
                # 하이브리드 방식
                prepared_data = deepface_prep.prepare_face_data_hybrid(
                    detections['face_detections'],
                    source_path,
                    movie_id,
                    include_bbox_info=True
                )
                input_list_file = json_output_dir / f"{source_path.stem}_deepface_input_with_context.json"
                deepface_prep.create_deepface_input_with_context(prepared_data, input_list_file)
            else:
                # 모델별 최적화 방식
                prepared_data = self._prepare_model_optimized_data(
                    deepface_prep, detections['face_detections'], source_path, movie_id, json_output_dir
                )
        
        # 결과 요약 (모델별 최적화 방식인 경우)
        if isinstance(prepared_data, dict) and 'summary' in prepared_data:
            deepface_prepared_count = prepared_data['summary']['total_prepared']
        elif isinstance(prepared_data, dict) and any(isinstance(v, dict) and 'prepared_faces' in v for v in prepared_data.values()):
            # 모델별 최적화 결과인 경우
            total_faces = sum(len(model_data['prepared_faces']) for model_data in prepared_data.values())
            deepface_prepared_count = total_faces
        else:
            deepface_prepared_count = 0
        
        # 분석 리포트 생성 (deepface_prepared_count가 계산된 후)
        result_manager.create_analysis_report(detections, report_file, deepface_prepared_count)
    
    def _select_target_models(self) -> List[str]:
        """사용자가 통합 처리에 사용할 모델을 선택하도록 합니다."""
        print("\n🔧 통합 처리에 사용할 모델을 선택하세요:")
        supported_models = self.config.get_supported_models()
        for i, model in enumerate(supported_models, 1):
            description = self.config.get_model_description(model)
            print(f"{i}. {model} - {description}")
        
        while True:
            try:
                model_choices = input(f"모델 번호를 쉼표로 구분하여 입력 (1-{len(supported_models)}): ").strip()
                if not model_choices:
                    # 기본값으로 모든 모델 사용
                    return supported_models
                
                choice_indices = [int(x.strip()) - 1 for x in model_choices.split(',')]
                if all(0 <= idx < len(supported_models) for idx in choice_indices):
                    return [supported_models[idx] for idx in choice_indices]
                else:
                    print(f"❌ 1-{len(supported_models)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
    
    def _save_integrated_results(self, results: Dict[str, Any], source_path: Path, movie_id: int):
        """통합 처리 결과를 저장합니다."""
        json_output_dir = self.config.json_dir / f"{movie_id:04d}"
        json_output_dir.mkdir(parents=True, exist_ok=True)

        # 통합 결과 JSON 저장
        integrated_result_file = json_output_dir / f"{source_path.stem}_integrated_results.json"
        
        # JSON 직렬화를 위해 numpy 배열과 Path 객체를 변환
        serializable_results = self._make_json_serializable(results)
        
        with open(integrated_result_file, 'w', encoding='utf-8') as f:
            json.dump(serializable_results, f, indent=2, ensure_ascii=False)
        print(f"✅ 통합 결과 저장: {integrated_result_file}")

        # 탐지 결과 JSON 저장 (기존 형식과 호환)
        if self.config.save_detection_json:
            detections = results.get("detections", {})
            detection_file = json_output_dir / f"{source_path.stem}_detections.json"
            result_manager = DetectionResultManager(self.config)
            result_manager.save_detection_results(detections, detection_file)
            print(f"✅ 탐지 결과 저장: {detection_file}")

        # 분석 리포트 생성
        report_file = json_output_dir / f"{source_path.stem}_integrated_report.json"
        result_manager = DetectionResultManager(self.config)
        
        # 얼굴 개수 계산
        optimized_results = results.get("optimized_results", {})
        total_optimized_faces = sum(
            result.get("face_count", 0) for result in optimized_results.values()
        )
        
        result_manager.create_analysis_report(results.get("detections", {}), report_file, total_optimized_faces)
        print(f"✅ 분석 리포트 저장: {report_file}")
    
    def _make_json_serializable(self, obj):
        """JSON 직렬화를 위해 객체를 변환합니다."""
        import numpy as np
        
        if isinstance(obj, dict):
            return {key: self._make_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._make_json_serializable(item) for item in obj]
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, Path):
            return str(obj)
        elif hasattr(obj, '__dict__'):
            return self._make_json_serializable(obj.__dict__)
        else:
            return obj

    def _print_integrated_results_summary(self, results: Dict[str, Any], movie_id: int):
        """통합 처리 결과를 요약하여 출력합니다."""
        print("\n📊 통합 처리 결과 요약:")
        print("-" * 40)
        
        if not results:
            print("❌ 통합 처리 결과가 없습니다.")
            return

        # 얼굴 탐지 결과
        detections = results.get("detections", {})
        face_detections = detections.get("face_detections", [])
        total_faces = len(face_detections)
        
        # 모델별 최적화 결과
        optimized_results = results.get("optimized_results", {})
        total_optimized_faces = sum(
            result.get("face_count", 0) for result in optimized_results.values()
        )
        
        # 메타데이터
        metadata = results.get("metadata", {})
        
        print(f"🔍 탐지된 얼굴: {total_faces}개")
        print(f"⚙️ 최적화된 얼굴: {total_optimized_faces}개")
        print(f"🎯 처리된 모델: {len(optimized_results)}개")
        
        # 모델별 통계
        if optimized_results:
            print("\n📈 모델별 통계:")
            for model_name, result in optimized_results.items():
                face_count = result.get("face_count", 0)
                print(f"  - {model_name}: {face_count}개 얼굴")
        
        # Annotation 결과
        annotated_media = results.get("annotated_media", {})
        if annotated_media:
            print(f"\n🎨 생성된 Annotation:")
            for media_type, path in annotated_media.items():
                print(f"  - {media_type}: {Path(path).name}")
        
        print(f"\n✅ 통합 처리 완료!")
        print(f"📁 결과 위치: {self.config.result_dir / f'{movie_id:04d}'}")

    def _prepare_model_optimized_data(self, deepface_prep, face_detections, source_path, movie_id, json_output_dir):
        """모델별 최적화된 데이터 준비"""
        print("\n🎯 모델별 최적화 설정:")
        
        # 지원하는 모델 목록 표시
        supported_models = self.config.get_supported_models()
        print(f"지원하는 모델: {', '.join(supported_models)}")
        
        # 모델 선택
        print("\n📋 최적화할 모델 선택:")
        print("1. 모든 모델")
        print("2. 특정 모델 선택")
        
        while True:
            choice = input("선택 (1-2, 기본값: 1): ").strip()
            if not choice:
                choice = "1"
            
            if choice in ["1", "2"]:
                break
            else:
                print("❌ 1 또는 2를 입력해주세요.")
        
        if choice == "1":
            # 모든 모델 선택
            target_models = supported_models
            print(f"✅ 모든 모델 선택: {', '.join(target_models)}")
        else:
            # 특정 모델 선택
            print("\n🔧 최적화할 모델을 선택하세요:")
            for i, model in enumerate(supported_models, 1):
                description = self.config.get_model_description(model)
                print(f"{i}. {model} - {description}")
            
            while True:
                try:
                    model_choices = input(f"모델 번호를 쉼표로 구분하여 입력 (1-{len(supported_models)}): ").strip()
                    if not model_choices:
                        target_models = [supported_models[0]]  # 기본값
                        break
                    
                    choice_indices = [int(x.strip()) - 1 for x in model_choices.split(',')]
                    if all(0 <= idx < len(supported_models) for idx in choice_indices):
                        target_models = [supported_models[idx] for idx in choice_indices]
                        break
                    else:
                        print(f"❌ 1-{len(supported_models)} 사이의 번호를 입력해주세요.")
                except ValueError:
                    print("❌ 올바른 숫자를 입력해주세요.")
            
            print(f"✅ 선택된 모델: {', '.join(target_models)}")
        
        # 모델별 최적화된 데이터 준비
        prepared_data = deepface_prep.prepare_face_data_for_models(
            face_detections, source_path, movie_id, target_models
        )
        
        # 모델별 입력 리스트 파일 생성
        for model_name, model_data in prepared_data.items():
            if model_data['prepared_faces']:
                input_list_file = json_output_dir / f"{source_path.stem}_{model_name.lower()}_input.json"
                
                # 모델별 입력 리스트 생성
                input_list = {
                    "version": "1.1.0",
                    "model_name": model_name,
                    "model_config": model_data['model_config'],
                    "total_faces": len(model_data['prepared_faces']),
                    "analysis_types": model_data['analysis_types'],
                    "output_dir": model_data['output_dir'],
                    "faces": []
                }
                
                for face_info in model_data['prepared_faces']:
                    face_entry = {
                        "detection_id": face_info["detection_id"],
                        "file_path": face_info["file_path"],
                        "frame_number": face_info["frame_number"],
                        "timestamp": face_info["timestamp"],
                        "confidence": face_info["confidence"],
                        "image_size": face_info["image_size"],
                        "model_name": face_info.get("model_name", model_name)
                    }
                    input_list["faces"].append(face_entry)
                
                # JSON 파일로 저장
                with open(input_list_file, 'w', encoding='utf-8') as f:
                    json.dump(input_list, f, indent=2, ensure_ascii=False)
                
                print(f"✅ {model_name} 모델용 입력 리스트 생성: {input_list_file}")
        
        return prepared_data
    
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
  python cli_object_detection.py --skip-annotation  # 주석 생성 건너뛰기
  python cli_object_detection.py --help            # 도움말
        """
    )
    
    parser.add_argument(
        '--skip-annotation',
        action='store_true',
        help='주석이 추가된 이미지나 동영상 생성을 건너뜁니다 (처리 속도 향상)'
    )
    
    args = parser.parse_args()
    
    try:
        cli = ObjectDetectionCLI(skip_annotation=args.skip_annotation)
        cli.run()
    except KeyboardInterrupt:
        print("\n\n👋 사용자에 의해 중단되었습니다.")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 