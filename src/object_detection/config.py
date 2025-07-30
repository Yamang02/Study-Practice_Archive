#!/usr/bin/env python3
"""
객체 탐지 설정 모듈
"""

from dataclasses import dataclass
from typing import List, Dict, Any
from pathlib import Path
import json
from . import util


@dataclass
class DetectionConfig:
    """객체 탐지 설정 클래스"""
    
    # MediaPipe 설정
    face_detection_model: str = "mediapipe_face_detection"
    face_detection_confidence: float = 0.5
    face_detection_model_selection: int = 0  # 0: 근거리, 1: 원거리
    
    # 객체 탐지 설정
    object_detection_confidence: float = 0.5
    object_detection_max_results: int = 5
    
    # 얼굴 품질 설정
    min_face_size: int = 80
    max_face_size: int = 500
    min_face_confidence: float = 0.7
    face_quality_threshold: float = 0.6
    post_crop_blur_threshold: float = 60.0  # 크롭 후 블러 임계값
    post_crop_brightness_min: float = 0.2  # 크롭 후 최소 밝기
    post_crop_brightness_max: float = 0.95  # 크롭 후 최대 밝기
    
    # Deepface 분석 준비 설정
    deepface_ready_confidence: float = 0.8
    deepface_ready_min_size: int = 100
    face_alignment_enabled: bool = True
    
    # 처리 설정
    frame_interval: float = 0.4  # 프레임 간격 (초)
    batch_size: int = 10
    enable_gpu: bool = False
    
    # 출력 설정
    save_annotated_video: bool = True
    save_face_crops: bool = True
    save_detection_json: bool = True
    
    # 파일 경로 설정
    result_dir: Path = Path(__file__).parent / "result"
    img_dir: Path = result_dir / "img"
    json_dir: Path = result_dir / "json"
    video_dir: Path = result_dir / "video"
    annotated_videos_dir: Path = video_dir
    annotated_images_dir: Path = img_dir / "annotated_images"
    
    def __post_init__(self):
        """초기화 후 디렉토리 생성"""
        for dir_path in [self.result_dir, self.img_dir, self.json_dir, self.video_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def to_dict(self) -> Dict[str, Any]:
        """설정을 딕셔너리로 변환"""
        return {
            "face_detection_model": self.face_detection_model,
            "face_detection_confidence": self.face_detection_confidence,
            "face_detection_model_selection": self.face_detection_model_selection,
            "object_detection_confidence": self.object_detection_confidence,
            "object_detection_max_results": self.object_detection_max_results,
            "min_face_size": self.min_face_size,
            "max_face_size": self.max_face_size,
            "min_face_confidence": self.min_face_confidence,
            "face_quality_threshold": self.face_quality_threshold,
            "deepface_ready_confidence": self.deepface_ready_confidence,
            "deepface_ready_min_size": self.deepface_ready_min_size,
            "face_alignment_enabled": self.face_alignment_enabled,
            "frame_interval": self.frame_interval,
            "batch_size": self.batch_size,
            "enable_gpu": self.enable_gpu,
            "save_annotated_video": self.save_annotated_video,
            "save_face_crops": self.save_face_crops,
            "save_detection_json": self.save_detection_json
        }
    
    def save_config(self, file_path: Path) -> None:
        """설정을 파일로 저장"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(util.dumps(self.to_dict()))
    
    @classmethod
    def load_config(cls, file_path: Path) -> 'DetectionConfig':
        """파일에서 설정 로드"""
        with open(file_path, 'r', encoding='utf-8') as f:
            config_dict = util.loads(f.read())
        
        # Path 객체는 별도로 처리
        config_dict.pop('result_dir', None)
        config_dict.pop('detections_dir', None)
        config_dict.pop('face_crops_dir', None)
        config_dict.pop('annotated_dir', None)
        config_dict.pop('deepface_ready_dir', None)
        
        return cls(**config_dict)
    
    def get_deepface_requirements(self) -> Dict[str, Any]:
        """Deepface 분석 요구사항 반환"""
        return {
            "min_confidence": self.deepface_ready_confidence,
            "min_face_size": self.deepface_ready_min_size,
            "face_alignment": self.face_alignment_enabled,
            "quality_threshold": self.face_quality_threshold
        } 