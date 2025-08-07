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
    post_crop_blur_threshold: float = 25.0  # 크롭 후 블러 임계값
    post_crop_brightness_min: float = 0.2  # 크롭 후 최소 밝기
    post_crop_brightness_max: float = 0.95  # 크롭 후 최대 밝기
    
    # Deepface 분석 준비 설정
    deepface_ready_confidence: float = 0.8
    deepface_ready_min_size: int = 100
    face_alignment_enabled: bool = True
    
    # Deepface 조건 완화 설정
    deepface_strictness_level: str = "normal"  # "strict", "normal", "relaxed", "max_relaxed"
    
    # Deepface 엄격도별 설정값
    deepface_strictness_configs: Dict[str, Dict[str, Any]] = None
    
    # 모델별 최적화 설정
    model_specific_configs: Dict[str, Dict[str, Any]] = None
    
    # 처리 설정
    frame_interval: float = 1.0  # 프레임 간격 (초)
    batch_size: int = 10
    enable_gpu: bool = False
    
    # 출력 설정
    save_annotated_video: bool = True
    save_annotated_images: bool = True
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
        """초기화 후 디렉토리 생성 및 설정 초기화"""
        for dir_path in [self.result_dir, self.img_dir, self.json_dir, self.video_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # Deepface 엄격도별 설정 초기화
        self._init_deepface_strictness_configs()
        
        # 모델별 설정 초기화
        self._init_model_specific_configs()
    
    def _init_deepface_strictness_configs(self):
        """Deepface 엄격도별 설정값 초기화"""
        self.deepface_strictness_configs = {
            "strict": {
                "min_confidence": 0.9,
                "min_face_size": 120,
                "face_alignment": True,
                "quality_threshold": 0.8,
                "brightness_min": 0.4,
                "brightness_max": 0.8,
                "max_yaw": 15.0,
                "max_roll": 10.0,
                "blur_threshold": 50.0,
                "description": "엄격한 조건 - 고품질 얼굴만"
            },
            "normal": {
                "min_confidence": self.deepface_ready_confidence,
                "min_face_size": self.deepface_ready_min_size,
                "face_alignment": self.face_alignment_enabled,
                "quality_threshold": self.face_quality_threshold,
                "brightness_min": 0.3,
                "brightness_max": 0.9,
                "max_yaw": 30.0,
                "max_roll": 15.0,
                "blur_threshold": self.post_crop_blur_threshold,
                "description": "일반 조건 - 기본 설정"
            },
            "relaxed": {
                "min_confidence": 0.5,
                "min_face_size": 50,
                "face_alignment": self.face_alignment_enabled,
                "quality_threshold": 0.3,
                "brightness_min": 0.1,
                "brightness_max": 0.98,
                "max_yaw": 45.0,
                "max_roll": 30.0,
                "blur_threshold": 15.0,
                "description": "완화된 조건 - 더 많은 얼굴 포함"
            },
            "max_relaxed": {
                "min_confidence": 0.3,
                "min_face_size": 30,
                "face_alignment": False,
                "quality_threshold": 0.1,
                "brightness_min": 0.05,
                "brightness_max": 0.99,
                "max_yaw": 60.0,
                "max_roll": 45.0,
                "blur_threshold": 5.0,
                "description": "최대 완화 조건 - 최대한 많은 얼굴 포함"
            }
        }
    
    def _init_model_specific_configs(self):
        """모델별 최적화 설정 초기화"""
        self.model_specific_configs = {
            "Facenet512": {
                "recommended_size": (160, 160),
                "brightness_min": 0.2,
                "brightness_max": 0.9,
                "blur_threshold": 25.0,
                "min_face_size": 80,
                "face_confidence": 0.7,
                "similarity_threshold": 0.6,
                "description": "빠른 처리, 다양한 조명 조건에 강함"
            },
            "ArcFace": {
                "recommended_size": (112, 112),
                "brightness_min": 0.3,
                "brightness_max": 0.85,
                "blur_threshold": 30.0,
                "min_face_size": 100,
                "face_confidence": 0.8,
                "similarity_threshold": 0.7,
                "description": "높은 정확도, 고품질 이미지 필요"
            },
            "OpenFace": {
                "recommended_size": (96, 96),
                "brightness_min": 0.15,
                "brightness_max": 0.95,
                "blur_threshold": 20.0,
                "min_face_size": 60,
                "face_confidence": 0.6,
                "similarity_threshold": 0.5,
                "description": "가벼운 모델, 빠른 처리"
            },
            "DeepFace": {
                "recommended_size": (152, 152),
                "brightness_min": 0.25,
                "brightness_max": 0.88,
                "blur_threshold": 28.0,
                "min_face_size": 90,
                "face_confidence": 0.75,
                "similarity_threshold": 0.65,
                "description": "균형잡힌 성능"
            }
        }
    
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
            "save_annotated_images": self.save_annotated_images,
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
    
    def get_relaxed_deepface_requirements(self) -> Dict[str, Any]:
        """완화된 Deepface 분석 요구사항 반환"""
        if self.deepface_strictness_level in self.deepface_strictness_configs:
            return self.deepface_strictness_configs[self.deepface_strictness_level].copy()
        else:
            # 기본값으로 normal 설정 반환
            return self.deepface_strictness_configs["normal"].copy()
    
    def get_strictness_levels(self) -> List[str]:
        """사용 가능한 엄격도 레벨 목록 반환"""
        return list(self.deepface_strictness_configs.keys())
    
    def get_strictness_description(self, level: str = None) -> str:
        """엄격도 레벨에 대한 설명 반환"""
        if level is None:
            level = self.deepface_strictness_level
        
        if level in self.deepface_strictness_configs:
            return self.deepface_strictness_configs[level]["description"]
        else:
            return "알 수 없는 엄격도 레벨"
    
    def set_strictness_level(self, level: str) -> bool:
        """엄격도 레벨 설정"""
        if level in self.deepface_strictness_configs:
            self.deepface_strictness_level = level
            return True
        else:
            return False
    
    def get_model_config(self, model_name: str) -> Dict[str, Any]:
        """특정 모델의 설정 반환"""
        if self.model_specific_configs and model_name in self.model_specific_configs:
            return self.model_specific_configs[model_name].copy()
        else:
            # 기본 설정 반환
            return {
                "recommended_size": (160, 160),
                "brightness_min": 0.2,
                "brightness_max": 0.9,
                "blur_threshold": 25.0,
                "min_face_size": 80,
                "face_confidence": 0.7,
                "similarity_threshold": 0.6,
                "description": "기본 설정"
            }
    
    def get_supported_models(self) -> List[str]:
        """지원하는 모델 목록 반환"""
        if self.model_specific_configs:
            return list(self.model_specific_configs.keys())
        else:
            return ["Facenet512", "ArcFace", "OpenFace", "DeepFace"]
    
    def get_model_description(self, model_name: str) -> str:
        """모델 설명 반환"""
        model_config = self.get_model_config(model_name)
        return model_config.get("description", "설명 없음") 