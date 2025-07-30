#!/usr/bin/env python3
"""
Deepface 최적화 얼굴 탐지 모듈
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import math

from .config import DetectionConfig


@dataclass
class FaceDetectionResult:
    """얼굴 탐지 결과 데이터 클래스"""
    detection_id: str
    frame_number: int
    timestamp: float
    confidence: float
    bbox: Dict[str, int]  # x, y, width, height
    landmarks: List[Tuple[float, float]]
    face_orientation: Dict[str, float]  # pitch, yaw, roll
    face_quality: Dict[str, float]  # blur_score, brightness, occlusion_score
    deepface_ready: Dict[str, bool]  # 각 분석 타입별 준비 상태


class FaceDetector:
    """MediaPipe 얼굴 탐지 클래스 (Deepface 최적화)"""
    
    def __init__(self, config: DetectionConfig):
        """
        FaceDetector 초기화
        
        Args:
            config: 탐지 설정
        """
        self.config = config
        self.mp_face_detection = mp.solutions.face_detection
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        
        # 얼굴 탐지 모델 초기화
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=config.face_detection_model_selection,
            min_detection_confidence=config.face_detection_confidence
        )
        
        # 얼굴 메시 모델 초기화 (랜드마크 추출용)
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=10,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
    
    def detect_faces(self, image: np.ndarray, frame_number: int, timestamp: float) -> List[FaceDetectionResult]:
        """
        이미지에서 얼굴 탐지
        
        Args:
            image: 입력 이미지 (BGR 형식)
            frame_number: 프레임 번호
            timestamp: 타임스탬프 (초)
            
        Returns:
            얼굴 탐지 결과 리스트
        """
        # BGR을 RGB로 변환
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # 얼굴 탐지 수행
        detection_results = self.face_detection.process(rgb_image)
        
        # 얼굴 메시 수행 (랜드마크 추출)
        mesh_results = self.face_mesh.process(rgb_image)
        
        faces = []
        if detection_results.detections:
            for i, detection in enumerate(detection_results.detections):
                # 바운딩 박스 정보 추출
                bbox = detection.location_data.relative_bounding_box
                h, w, _ = image.shape
                
                x = int(bbox.xmin * w)
                y = int(bbox.ymin * h)
                width = int(bbox.width * w)
                height = int(bbox.height * h)
                
                # 신뢰도 추출
                confidence = detection.score[0]
                
                # 탐지 ID 생성
                detection_id = f"face_{frame_number:04d}_{i:03d}"
                
                # 랜드마크 추출
                landmarks = self._extract_landmarks(mesh_results, i, w, h)
                
                # 얼굴 방향 계산
                face_orientation = self._calculate_face_orientation(landmarks)
                
                # 얼굴 품질 평가
                face_quality = self._assess_face_quality(image, x, y, width, height, landmarks)
                
                # Deepface 분석 준비 상태 확인
                deepface_ready = self._check_deepface_readiness(
                    confidence, width, height, face_quality, face_orientation
                )
                
                face_result = FaceDetectionResult(
                    detection_id=detection_id,
                    frame_number=frame_number,
                    timestamp=timestamp,
                    confidence=confidence,
                    bbox={"x": x, "y": y, "width": width, "height": height},
                    landmarks=landmarks,
                    face_orientation=face_orientation,
                    face_quality=face_quality,
                    deepface_ready=deepface_ready
                )
                
                faces.append(face_result)
        
        return faces
    
    def _extract_landmarks(self, mesh_results, face_index: int, image_width: int, image_height: int) -> List[Tuple[float, float]]:
        """얼굴 랜드마크 추출"""
        landmarks = []
        
        if mesh_results.multi_face_landmarks and len(mesh_results.multi_face_landmarks) > face_index:
            face_landmarks = mesh_results.multi_face_landmarks[face_index]
            
            # 주요 랜드마크 인덱스 (MediaPipe Face Mesh 기준)
            key_landmarks = {
                'left_eye': 33,
                'right_eye': 263,
                'nose': 1,
                'mouth_left': 61,
                'mouth_right': 291,
                'left_ear': 234,
                'right_ear': 454
            }
            
            for landmark_name, landmark_idx in key_landmarks.items():
                if landmark_idx < len(face_landmarks.landmark):
                    landmark = face_landmarks.landmark[landmark_idx]
                    x = landmark.x * image_width
                    y = landmark.y * image_height
                    landmarks.append((x, y))
                else:
                    landmarks.append((0, 0))  # 기본값
        
        return landmarks
    
    def _calculate_face_orientation(self, landmarks: List[Tuple[float, float]]) -> Dict[str, float]:
        """얼굴 방향 계산"""
        if len(landmarks) < 5:
            return {"pitch": 0.0, "yaw": 0.0, "roll": 0.0}
        
        # 눈 중심점 계산
        left_eye = landmarks[0] if len(landmarks) > 0 else (0, 0)
        right_eye = landmarks[1] if len(landmarks) > 1 else (0, 0)
        
        # Yaw (좌우 회전) - 눈 간 거리 기반
        eye_distance = math.sqrt((right_eye[0] - left_eye[0])**2 + (right_eye[1] - left_eye[1])**2)
        yaw = 0.0  # 기본값, 실제로는 더 복잡한 계산 필요
        
        # Pitch (상하 회전) - 눈과 코의 상대적 위치 기반
        nose = landmarks[2] if len(landmarks) > 2 else (0, 0)
        eye_center_y = (left_eye[1] + right_eye[1]) / 2
        pitch = 0.0  # 기본값
        
        # Roll (기울기) - 눈의 기울기 기반
        roll = math.atan2(right_eye[1] - left_eye[1], right_eye[0] - left_eye[0]) * 180 / math.pi
        
        return {
            "pitch": pitch,
            "yaw": yaw,
            "roll": roll
        }
    
    def _assess_face_quality(self, image: np.ndarray, x: int, y: int, width: int, height: int, 
                           landmarks: List[Tuple[float, float]]) -> Dict[str, float]:
        """얼굴 품질 평가"""
        # 얼굴 영역 추출
        face_roi = image[y:y+height, x:x+width]
        
        if face_roi.size == 0:
            return {
                "blur_score": 1.0,
                "brightness": 0.0,
                "occlusion_score": 1.0,
                "face_size": 0
            }
        
        # 블러 점수 계산 (Laplacian variance)
        gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        blur_score = cv2.Laplacian(gray_face, cv2.CV_64F).var()
        blur_score = max(0.0, min(1.0, 1.0 - blur_score / 1000.0))  # 정규화
        
        # 밝기 계산
        brightness = np.mean(gray_face) / 255.0
        
        # 가림 점수 (기본값, 실제로는 더 복잡한 계산 필요)
        occlusion_score = 0.0
        
        return {
            "blur_score": blur_score,
            "brightness": brightness,
            "occlusion_score": occlusion_score,
            "face_size": width * height
        }
    
    def _check_deepface_readiness(self, confidence: float, width: int, height: int, 
                                 face_quality: Dict[str, float], 
                                 face_orientation: Dict[str, float]) -> Dict[str, bool]:
        """Deepface 분석 준비 상태 확인"""
        # 기본 조건 확인
        min_confidence = self.config.deepface_ready_confidence
        min_size = self.config.deepface_ready_min_size
        quality_threshold = self.config.face_quality_threshold
        
        # 얼굴 크기 확인
        face_size_ok = width >= min_size and height >= min_size
        
        # 신뢰도 확인
        confidence_ok = confidence >= min_confidence
        
        # 품질 확인
        quality_ok = (face_quality["blur_score"] >= quality_threshold and 
                     face_quality["brightness"] >= 0.3 and 
                     face_quality["brightness"] <= 0.9)
        
        # 얼굴 방향 확인 (정면 얼굴 선호)
        orientation_ok = abs(face_orientation["yaw"]) < 30 and abs(face_orientation["roll"]) < 15
        
        return {
            "emotion_analysis": confidence_ok and face_size_ok and quality_ok,
            "age_gender_analysis": confidence_ok and face_size_ok and quality_ok and orientation_ok,
            "race_analysis": confidence_ok and face_size_ok and quality_ok and orientation_ok,
            "face_recognition": confidence_ok and face_size_ok and quality_ok and orientation_ok
        }
    
    def crop_face(self, image: np.ndarray, face_result: FaceDetectionResult, 
                  padding: int = 20) -> np.ndarray:
        """얼굴 영역 크롭"""
        bbox = face_result.bbox
        x, y, w, h = bbox["x"], bbox["y"], bbox["width"], bbox["height"]
        
        # 패딩 추가
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(image.shape[1], x + w + padding)
        y2 = min(image.shape[0], y + h + padding)
        
        return image[y1:y2, x1:x2]
    
    def align_face(self, image: np.ndarray, face_result: FaceDetectionResult) -> np.ndarray:
        """얼굴 정렬 (랜드마크 기반)"""
        if len(face_result.landmarks) < 2:
            return image
        
        # 눈 중심점 계산
        left_eye = face_result.landmarks[0]
        right_eye = face_result.landmarks[1]
        
        # 눈 간 거리 계산
        eye_distance = math.sqrt((right_eye[0] - left_eye[0])**2 + (right_eye[1] - left_eye[1])**2)
        
        # 눈의 기울기 계산
        angle = math.atan2(right_eye[1] - left_eye[1], right_eye[0] - left_eye[0]) * 180 / math.pi
        
        # 회전 중심점
        eye_center = ((left_eye[0] + right_eye[0]) / 2, (left_eye[1] + right_eye[1]) / 2)
        
        # 회전 행렬 생성
        rotation_matrix = cv2.getRotationMatrix2D(eye_center, angle, 1.0)
        
        # 이미지 회전
        aligned_face = cv2.warpAffine(image, rotation_matrix, (image.shape[1], image.shape[0]))
        
        return aligned_face
    
    def draw_faces(self, image: np.ndarray, faces: List[FaceDetectionResult]) -> np.ndarray:
        """얼굴 탐지 결과를 이미지에 그리기"""
        annotated_image = image.copy()
        
        for face in faces:
            bbox = face.bbox
            x, y, w, h = bbox["x"], bbox["y"], bbox["width"], bbox["height"]
            
            # 바운딩 박스 색상 결정 (Deepface 준비 상태에 따라)
            if any(face.deepface_ready.values()):
                color = (0, 255, 0)  # 녹색: Deepface 준비됨
            else:
                color = (0, 0, 255)  # 빨간색: Deepface 준비 안됨
            
            # 바운딩 박스 그리기
            cv2.rectangle(annotated_image, (x, y), (x + w, y + h), color, 2)
            
            # 라벨 텍스트
            label = f"Face: {face.confidence:.2f}"
            
            # 텍스트 배경
            (text_width, text_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(annotated_image, (x, y - text_height - 10), (x + text_width, y), color, -1)
            
            # 텍스트 그리기
            cv2.putText(annotated_image, label, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # 랜드마크 그리기
            for landmark in face.landmarks:
                cv2.circle(annotated_image, (int(landmark[0]), int(landmark[1])), 3, (255, 0, 0), -1)
        
        return annotated_image
    
    def get_face_summary(self, faces: List[FaceDetectionResult]) -> Dict[str, Any]:
        """얼굴 탐지 결과 요약 정보 생성"""
        if not faces:
            return {
                "total_faces": 0,
                "high_quality_faces": 0,
                "deepface_ready_faces": 0,
                "confidence_stats": {"min": 0, "max": 0, "avg": 0},
                "quality_stats": {"avg_blur": 0, "avg_brightness": 0}
            }
        
        # 통계 계산
        confidences = [face.confidence for face in faces]
        blur_scores = [face.face_quality["blur_score"] for face in faces]
        brightness_scores = [face.face_quality["brightness"] for face in faces]
        
        # Deepface 준비된 얼굴 수 계산
        deepface_ready_count = sum(1 for face in faces if any(face.deepface_ready.values()))
        high_quality_count = sum(1 for face in faces if face.confidence >= self.config.min_face_confidence)
        
        return {
            "total_faces": len(faces),
            "high_quality_faces": high_quality_count,
            "deepface_ready_faces": deepface_ready_count,
            "confidence_stats": {
                "min": min(confidences),
                "max": max(confidences),
                "avg": sum(confidences) / len(confidences)
            },
            "quality_stats": {
                "avg_blur": sum(blur_scores) / len(blur_scores),
                "avg_brightness": sum(brightness_scores) / len(brightness_scores)
            }
        }
    
    def __del__(self):
        """소멸자 - 리소스 정리"""
        if hasattr(self, 'face_detection'):
            self.face_detection.close()
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close() 