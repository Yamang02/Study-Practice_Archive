#!/usr/bin/env python3
"""
객체 탐지 모듈 사용 예시 스크립트
"""

import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.object_detection import (
    DetectionConfig, 
    MediaProcessor, 
    DetectionResultManager, 
    DeepfacePreparator
)
from src.source_collector.movie_manager import MovieManager


def main():
    """메인 실행 함수"""
    print("=== CineFeel 객체 탐지 모듈 실행 ===")
    
    # 1. 설정 초기화
    print("\n1. 설정 초기화...")
    config = DetectionConfig()
    
    # 2. MovieManager에서 비디오 파일 가져오기
    print("\n2. 비디오 파일 확인...")
    movie_manager = MovieManager()
    video_dir = movie_manager.video_dir
    
    video_files = list(video_dir.glob("*.mp4"))
    if not video_files:
        print("비디오 파일이 없습니다. source_collector를 먼저 실행하세요.")
        return
    
    video_path = video_files[0]  # 첫 번째 비디오 파일 사용
    print(f"처리할 비디오: {video_path.name}")
    
    # 3. 미디어 프로세서 초기화
    print("\n3. 미디어 프로세서 초기화...")
    processor = MediaProcessor(config)
    
    # 4. 비디오 처리 (얼굴 탐지만)
    print("\n4. 비디오 처리 시작...")
    try:
        detections = processor.process_video(
            video_path=video_path,
            movie_id=1,
            detect_faces=True,
            detect_objects=False
        )
        print(f"처리 완료: 얼굴 {len(detections['face_detections'])}개 탐지")
    except Exception as e:
        print(f"비디오 처리 중 오류 발생: {e}")
        return
    
    # 5. 결과 관리자 초기화
    print("\n5. 결과 저장...")
    result_manager = DetectionResultManager(config)
    
    # 탐지 결과 JSON 저장
    detection_file = config.detections_dir / f"{video_path.stem}_detections.json"
    result_manager.save_detection_results(detections, detection_file)
    
    # 분석 리포트 생성
    report_file = config.detections_dir / f"{video_path.stem}_report.json"
    result_manager.create_analysis_report(detections, report_file)
    
    # 6. Deepface 준비
    print("\n6. Deepface 분석 준비...")
    deepface_prep = DeepfacePreparator(config)
    
    # Deepface 요구사항 검증
    validation = deepface_prep.validate_deepface_requirements(detections['face_detections'])
    print(f"Deepface 준비 상태:")
    print(f"  - 총 얼굴: {validation['total_faces']}")
    print(f"  - 감정 분석 준비: {validation['analysis_readiness']['emotion_analysis']}")
    print(f"  - 나이/성별 분석 준비: {validation['analysis_readiness']['age_gender_analysis']}")
    print(f"  - 인종 분석 준비: {validation['analysis_readiness']['race_analysis']}")
    print(f"  - 얼굴 인식 준비: {validation['analysis_readiness']['face_recognition']}")
    
    if validation['recommendations']:
        print("\n권장사항:")
        for rec in validation['recommendations']:
            print(f"  - {rec}")
    
    # Deepface 준비된 얼굴 데이터 생성
    prepared_data = None
    input_list_file = None
    
    if detections['face_detections']:
        prepared_data = deepface_prep.prepare_face_data(
            detections['face_detections'],
            video_path,
            config.deepface_ready_dir
        )
        
        print(f"\nDeepface 준비 완료:")
        print(f"  - 준비된 얼굴: {prepared_data['summary']['total_prepared']}")
        print(f"  - 감정 분석용: {prepared_data['summary']['emotion_ready']}")
        print(f"  - 나이/성별 분석용: {prepared_data['summary']['age_gender_ready']}")
        print(f"  - 인종 분석용: {prepared_data['summary']['race_ready']}")
        print(f"  - 얼굴 인식용: {prepared_data['summary']['recognition_ready']}")
        
        # Deepface 입력 리스트 생성
        input_list_file = config.deepface_ready_dir / f"{video_path.stem}_deepface_input.json"
        deepface_prep.create_deepface_input_list(prepared_data, input_list_file)
    else:
        print("\nDeepface 준비: 얼굴이 탐지되지 않아 Deepface 분석을 건너뜁니다.")
    
    # 7. 결과 요약
    print("\n7. 처리 완료!")
    summary = result_manager.get_result_summary(detections)
    print(f"최종 결과:")
    print(f"  - 총 얼굴: {summary['summary']['total_faces']}")
    print(f"  - Deepface 준비 얼굴: {summary['summary']['deepface_ready_faces']}")
    print(f"  - 고신뢰도 얼굴: {summary['summary']['high_confidence_faces']}")
    print(f"  - 분석 준비 상태: {'예' if summary['analysis_ready'] else '아니오'}")
    
    print(f"\n결과 파일 위치:")
    print(f"  - 탐지 결과: {detection_file}")
    print(f"  - 분석 리포트: {report_file}")
    if input_list_file:
        print(f"  - Deepface 입력: {input_list_file}")
        print(f"  - 얼굴 크롭: {config.face_crops_dir}")
        print(f"  - Deepface 준비: {config.deepface_ready_dir}")


if __name__ == "__main__":
    main() 