#!/usr/bin/env python3
"""
객체 탐지 모듈

MediaPipe를 사용한 객체 탐지 및 Deepface 분석을 위한 데이터 준비 모듈
"""

from .face_detector import FaceDetector
from .processor import MediaProcessor
from .result_manager import DetectionResultManager
from .deepface_prep import DeepfacePreparator
from .config import DetectionConfig

__version__ = "1.0.0"
__all__ = [
    "FaceDetector", 
    "MediaProcessor",
    "DetectionResultManager",
    "DeepfacePreparator",
    "DetectionConfig"
] 