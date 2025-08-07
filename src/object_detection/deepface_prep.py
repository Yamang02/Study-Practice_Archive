#!/usr/bin/env python3
"""
Deepface 입력 준비 모듈
"""

import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import json
import shutil

from .config import DetectionConfig
from .face_detector import FaceDetectionResult
from . import util


class DeepfacePreparator:
    """Deepface 분석을 위한 입력 데이터 준비 클래스"""
    
    def __init__(self, config: DetectionConfig):
        """
        DeepfacePreparator 초기화
        
        Args:
            config: 설정 객체
        """
        self.config = config
        # 초기화 시점에는 기본 설정 사용, 실행 시 동적으로 업데이트됨
        self.deepface_requirements = config.get_relaxed_deepface_requirements()
    
    def prepare_face_data_for_models(self, face_detections: List[FaceDetectionResult], 
                                   video_path: Path, movie_id: int,
                                   target_models: List[str] = None) -> Dict[str, Any]:
        """
        여러 모델에 최적화된 얼굴 데이터 준비
        
        Args:
            face_detections: 얼굴 탐지 결과 리스트
            video_path: 원본 비디오 경로
            movie_id: 영화 ID
            target_models: 대상 모델 리스트 (None이면 모든 지원 모델)
            
        Returns:
            모델별 준비된 데이터 정보
        """
        if target_models is None:
            target_models = self.config.get_supported_models()
        
        print(f"🎯 모델별 최적화된 이미지 준비: {', '.join(target_models)}")
        
        results = {}
        
        for model_name in target_models:
            print(f"\n📸 {model_name} 모델용 이미지 준비 중...")
            model_result = self.prepare_face_data_for_model(
                face_detections, video_path, movie_id, model_name
            )
            results[model_name] = model_result
        
        return results
    
    def prepare_face_data_for_model(self, face_detections: List[FaceDetectionResult], 
                                  video_path: Path, movie_id: int,
                                  model_name: str) -> Dict[str, Any]:
        """
        특정 모델에 최적화된 얼굴 데이터 준비
        
        Args:
            face_detections: 얼굴 탐지 결과 리스트
            video_path: 원본 비디오 경로
            movie_id: 영화 ID
            model_name: 대상 모델명
            
        Returns:
            준비된 데이터 정보
        """
        # 모델별 설정 가져오기
        model_config = self.config.get_model_config(model_name)
        
        # 모델별 품질 기준으로 얼굴 필터링
        model_ready_faces = self._filter_faces_for_model(face_detections, model_config)
        
        if not model_ready_faces:
            print(f"❌ {model_name} 모델용 얼굴이 없습니다.")
            return {"prepared_faces": [], "analysis_types": {}, "model_config": model_config}
        
        # 모델별 출력 디렉토리 설정
        output_dir = self.config.img_dir / f"{movie_id:04d}" / "ready" / model_name
        output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"📁 {model_name} 모델용 이미지 저장 경로: {output_dir}")
        
        # 얼굴 크롭 및 모델별 최적화
        prepared_faces = []
        analysis_types = {
            "emotion_analysis": [],
            "age_gender_analysis": [],
            "race_analysis": [],
            "face_recognition": []
        }
        
        # 비디오 캡처 초기화
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"비디오 파일을 열 수 없습니다: {video_path}")
        
        # 프레임별 얼굴 그룹화
        frame_faces = {}
        for face in model_ready_faces:
            frame_num = face.frame_number
            if frame_num not in frame_faces:
                frame_faces[frame_num] = []
            frame_faces[frame_num].append(face)
        
        print(f"🔍 {model_name} 모델용 {len(model_ready_faces)}개 얼굴 처리 중...")
        
        for frame_num, faces in frame_faces.items():
            # 해당 프레임으로 이동
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            ret, frame = cap.read()
            
            if not ret:
                print(f"⚠️ 프레임 {frame_num} 읽기 실패")
                continue
            
            for face in faces:
                # 얼굴 크롭
                face_crop = self._crop_face(frame, face)
                
                # 모델별 최적화 적용
                optimized_crop = self._optimize_for_model(face_crop, model_config)
                
                # 얼굴 정렬 (설정에 따라)
                if model_config.get("face_alignment", True):
                    optimized_crop = self._align_face(optimized_crop, face)
                
                # 모델별 품질 검증
                if not self._validate_for_model(optimized_crop, face, model_config):
                    continue
                
                # 모델별 최적화된 이미지 저장
                face_info = self._save_prepared_face(
                    optimized_crop, face, movie_id, output_dir, model_name
                )
                
                if face_info:
                    prepared_faces.append(face_info)
                    
                    # 분석 타입별 분류
                    for analysis_type in analysis_types.keys():
                        analysis_types[analysis_type].append(face_info["detection_id"])
        
        cap.release()
        
        print(f"✅ {model_name} 모델용 {len(prepared_faces)}개 얼굴 준비 완료")
        
        return {
            "prepared_faces": prepared_faces,
            "analysis_types": analysis_types,
            "model_config": model_config,
            "output_dir": str(output_dir)
        }
    
    def prepare_face_data(self, face_detections: List[FaceDetectionResult], 
                         video_path: Path, movie_id: int) -> Dict[str, Any]:
        """
        Deepface 분석을 위한 얼굴 데이터 준비
        
        Args:
            face_detections: 얼굴 탐지 결과 리스트
            video_path: 원본 비디오 경로
            movie_id: 영화 ID
            
        Returns:
            준비된 데이터 정보
        """
        # 실행 시점에 현재 설정을 다시 로드
        self.deepface_requirements = self.config.get_relaxed_deepface_requirements()
        
        # 안전성 검증
        if self.deepface_requirements is None:
            print("[ERROR] deepface_requirements is None, using default config")
            self.deepface_requirements = {
                "min_confidence": 0.5,
                "min_face_size": 50,
                "quality_threshold": 0.3,
                "brightness_min": 0.1,
                "brightness_max": 0.98,
                "max_yaw": 45.0,
                "max_roll": 30.0,
                "blur_threshold": 15.0
            }
        # Deepface 준비된 얼굴만 필터링
        deepface_ready_faces = self._filter_deepface_ready_faces(face_detections)
        
        if not deepface_ready_faces:
            print("Deepface 분석을 위한 얼굴이 없습니다.")
            return {"prepared_faces": [], "analysis_types": {}}
        
        # 출력 디렉토리 설정 (기본 deepface_ready 폴더)
        output_dir = self.config.img_dir / f"{movie_id:04d}" / "deepface_ready"
        output_dir.mkdir(parents=True, exist_ok=True)

        # 얼굴 크롭 및 정렬
        prepared_faces = []
        analysis_types = {
            "emotion_analysis": [],
            "age_gender_analysis": [],
            "race_analysis": [],
            "face_recognition": []
        }
        
        # 비디오 캡처 초기화
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"비디오 파일을 열 수 없습니다: {video_path}")
        
        # 프레임별 얼굴 그룹화
        frame_faces = {}
        for face in deepface_ready_faces:
            frame_num = face.frame_number
            if frame_num not in frame_faces:
                frame_faces[frame_num] = []
            frame_faces[frame_num].append(face)
        
        print(f"Deepface 준비: {len(deepface_ready_faces)}개 얼굴 처리 중...")
        
        print(f"[DEBUG] Initial deepface_ready_faces count: {len(deepface_ready_faces)}")

        for frame_num, faces in frame_faces.items():
            # 해당 프레임으로 이동
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            ret, frame = cap.read()
            
            if not ret:
                print(f"[DEBUG] Failed to read frame {frame_num}")
                continue
            
            for face in faces:
                # 얼굴 크롭
                face_crop = self._crop_face(frame, face)
                
                if face_crop.size == 0:
                    print(f"[DEBUG] Face {face.detection_id} resulted in an empty crop.")
                    continue
                
                # 얼굴 정렬 (설정에 따라)
                if self.config.face_alignment_enabled:
                    face_crop = self._align_face(face_crop, face)
                
                # 품질 검증
                if not self._validate_face_quality(face_crop, face):
                    continue
                
                # 파일 저장
                prepared_face_info = self._save_prepared_face(face_crop, face, movie_id, output_dir)
                
                if prepared_face_info:
                    prepared_faces.append(prepared_face_info)
                    
                    # 분석 타입별 분류
                    for analysis_type, is_ready in face.deepface_ready.items():
                        if is_ready:
                            analysis_types[analysis_type].append(prepared_face_info["detection_id"])
        
        cap.release()
        
        # 결과 요약
        result = {
            "prepared_faces": prepared_faces,
            "analysis_types": analysis_types,
            "summary": {
                "total_prepared": len(prepared_faces),
                "emotion_ready": len(analysis_types["emotion_analysis"]),
                "age_gender_ready": len(analysis_types["age_gender_analysis"]),
                "race_ready": len(analysis_types["race_analysis"]),
                "recognition_ready": len(analysis_types["face_recognition"])
            }
        }
        
        print(f"Deepface 준비 완료: {len(prepared_faces)}개 얼굴 준비됨")
        return result
    
    def _filter_deepface_ready_faces(self, face_detections: List[FaceDetectionResult]) -> List[FaceDetectionResult]:
        """Deepface 분석 준비된 얼굴만 필터링 (완화된 조건 적용)"""
        filtered_faces = []
        print(f"[DEBUG] Starting _filter_deepface_ready_faces with {len(face_detections)} faces.")
        print(f"[DEBUG] Using strictness level: {self.config.deepface_strictness_level}")
        print(f"[DEBUG] Current requirements: {self.deepface_requirements}")
        
        for face in face_detections:
            # 최소 신뢰도 확인
            if face.confidence < self.deepface_requirements["min_confidence"]:
                print(f"[DEBUG] Face {face.detection_id} failed confidence check: {face.confidence} < {self.deepface_requirements['min_confidence']}")
                continue
            
            # 최소 얼굴 크기 확인
            face_size = face.bbox["width"] * face.bbox["height"]
            if face_size < self.deepface_requirements["min_face_size"] ** 2:
                print(f"[DEBUG] Face {face.detection_id} failed size check: {face_size} < {self.deepface_requirements['min_face_size']**2}")
                continue
            
            # 품질 임계값 확인 (완화된 조건)
            if face.face_quality["blur_score"] < self.deepface_requirements["quality_threshold"]:
                print(f"[DEBUG] Face {face.detection_id} failed blur score check: {face.face_quality['blur_score']} < {self.deepface_requirements['quality_threshold']}")
                continue
            
            # 밝기 확인 (완화된 조건)
            brightness = face.face_quality["brightness"]
            brightness_min = self.deepface_requirements.get("brightness_min", 0.3)
            brightness_max = self.deepface_requirements.get("brightness_max", 0.9)
            
            if not (brightness_min <= brightness <= brightness_max):
                print(f"[DEBUG] Face {face.detection_id} failed brightness check: {brightness} not in [{brightness_min}, {brightness_max}]")
                continue
            
            # 얼굴 방향 확인 (완화된 조건)
            max_yaw = self.deepface_requirements.get("max_yaw", 30.0)
            max_roll = self.deepface_requirements.get("max_roll", 15.0)
            
            if abs(face.face_orientation["yaw"]) > max_yaw:
                print(f"[DEBUG] Face {face.detection_id} failed yaw check: {abs(face.face_orientation['yaw'])} > {max_yaw}")
                continue
                
            if abs(face.face_orientation["roll"]) > max_roll:
                print(f"[DEBUG] Face {face.detection_id} failed roll check: {abs(face.face_orientation['roll'])} > {max_roll}")
                continue
            
            print(f"[DEBUG] Face {face.detection_id} PASSED all initial filters.")
            filtered_faces.append(face)
        
        print(f"[DEBUG] Finished _filter_deepface_ready_faces. {len(filtered_faces)} faces passed.")
        return filtered_faces
    
    def _filter_faces_for_model(self, face_detections: List[FaceDetectionResult], model_config: Dict[str, Any]) -> List[FaceDetectionResult]:
        """모델별 품질 기준으로 얼굴 필터링"""
        filtered_faces = []
        print(f"[DEBUG] Starting _filter_faces_for_model with {len(face_detections)} faces.")
        print(f"[DEBUG] Using strictness level: {self.config.deepface_strictness_level}")
        print(f"[DEBUG] Current requirements: {model_config}")
        
        for face in face_detections:
            # 최소 신뢰도 확인
            if face.confidence < model_config.get("min_confidence", self.deepface_requirements["min_confidence"]):
                print(f"[DEBUG] Face {face.detection_id} failed confidence check: {face.confidence} < {model_config.get('min_confidence', self.deepface_requirements['min_confidence'])}")
                continue
            
            # 최소 얼굴 크기 확인
            face_size = face.bbox["width"] * face.bbox["height"]
            if face_size < model_config.get("min_face_size", self.deepface_requirements["min_face_size"]) ** 2:
                print(f"[DEBUG] Face {face.detection_id} failed size check: {face_size} < {model_config.get('min_face_size', self.deepface_requirements['min_face_size'])**2}")
                continue
            
            # 품질 임계값 확인 (완화된 조건)
            if face.face_quality["blur_score"] < model_config.get("quality_threshold", self.deepface_requirements["quality_threshold"]):
                print(f"[DEBUG] Face {face.detection_id} failed blur score check: {face.face_quality['blur_score']} < {model_config.get('quality_threshold', self.deepface_requirements['quality_threshold'])}")
                continue
            
            # 밝기 확인 (완화된 조건)
            brightness = face.face_quality["brightness"]
            brightness_min = model_config.get("brightness_min", self.deepface_requirements.get("brightness_min", 0.3))
            brightness_max = model_config.get("brightness_max", self.deepface_requirements.get("brightness_max", 0.9))
            
            if not (brightness_min <= brightness <= brightness_max):
                print(f"[DEBUG] Face {face.detection_id} failed brightness check: {brightness} not in [{brightness_min}, {brightness_max}]")
                continue
            
            # 얼굴 방향 확인 (완화된 조건)
            max_yaw = model_config.get("max_yaw", self.deepface_requirements.get("max_yaw", 30.0))
            max_roll = model_config.get("max_roll", self.deepface_requirements.get("max_roll", 15.0))
            
            if abs(face.face_orientation["yaw"]) > max_yaw:
                print(f"[DEBUG] Face {face.detection_id} failed yaw check: {abs(face.face_orientation['yaw'])} > {max_yaw}")
                continue
                
            if abs(face.face_orientation["roll"]) > max_roll:
                print(f"[DEBUG] Face {face.detection_id} failed roll check: {abs(face.face_orientation['roll'])} > {max_roll}")
                continue
            
            print(f"[DEBUG] Face {face.detection_id} PASSED all initial filters.")
            filtered_faces.append(face)
        
        print(f"[DEBUG] Finished _filter_faces_for_model. {len(filtered_faces)} faces passed.")
        return filtered_faces
    
    def _optimize_for_model(self, face_crop: np.ndarray, model_config: Dict[str, Any]) -> np.ndarray:
        """모델별 최적화된 얼굴 크롭"""
        # 모델별 권장 크기 가져오기
        recommended_size = model_config.get("recommended_size", (160, 160))
        
        # 이미지 크기 조정
        optimized_crop = cv2.resize(face_crop, recommended_size)
        
        return optimized_crop
    
    def _validate_for_model(self, face_crop: np.ndarray, face: FaceDetectionResult, model_config: Dict[str, Any]) -> bool:
        """모델별 품질 검증"""
        if face_crop.size == 0:
            print(f"[DEBUG] Face {face.detection_id} failed validation: empty crop.")
            return False
        
        # 최소 크기 확인 (완화된 조건)
        min_size = model_config.get("min_face_size", self.deepface_requirements["min_face_size"])
        if face_crop.shape[0] < min_size or face_crop.shape[1] < min_size:
            print(f"[DEBUG] Face {face.detection_id} failed validation: size check. Crop size: {face_crop.shape[:2]}, Min size: {min_size}")
            return False
        
        # 블러 검증 (완화된 조건)
        gray_face = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
        blur_score = cv2.Laplacian(gray_face, cv2.CV_64F).var()
        
        # 완화된 블러 임계값 사용
        blur_threshold = model_config.get("blur_threshold", self.deepface_requirements.get("blur_threshold", self.config.post_crop_blur_threshold))
        
        if blur_score < blur_threshold:
            print(f"[DEBUG] Face {face.detection_id} failed validation: blur check. Score: {blur_score} < {blur_threshold}")
            return False
        
        # 밝기 검증 (완화된 조건)
        brightness = np.mean(gray_face) / 255.0
        brightness_min = model_config.get("brightness_min", self.deepface_requirements.get("brightness_min", self.config.post_crop_brightness_min))
        brightness_max = model_config.get("brightness_max", self.deepface_requirements.get("brightness_max", self.config.post_crop_brightness_max))
        
        if not (brightness_min <= brightness <= brightness_max):
            print(f"[DEBUG] Face {face.detection_id} failed validation: brightness check. Value: {brightness} not in [{brightness_min}, {brightness_max}]")
            return False
        
        print(f"[DEBUG] Face {face.detection_id} PASSED validation after crop.")
        return True
    
    
    
    def _crop_face(self, frame: np.ndarray, face: FaceDetectionResult, padding: int = 20) -> np.ndarray:
        """얼굴 영역 크롭"""
        bbox = face.bbox
        x, y, w, h = bbox["x"], bbox["y"], bbox["width"], bbox["height"]
        
        # 패딩 추가
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(frame.shape[1], x + w + padding)
        y2 = min(frame.shape[0], y + h + padding)
        
        return frame[y1:y2, x1:x2]
    
    def _align_face(self, face_crop: np.ndarray, face: FaceDetectionResult) -> np.ndarray:
        """얼굴 정렬 (랜드마크 기반)"""
        if len(face.landmarks) < 2:
            return face_crop
        
        # 눈 중심점 계산
        left_eye = face.landmarks[0]
        right_eye = face.landmarks[1]
        
        # 얼굴 크롭 내에서의 상대적 위치 계산
        bbox = face.bbox
        padding = 20
        
        # 랜드마크를 크롭 이미지 좌표로 변환
        left_eye_crop = (left_eye[0] - bbox["x"] + padding, left_eye[1] - bbox["y"] + padding)
        right_eye_crop = (right_eye[0] - bbox["x"] + padding, right_eye[1] - bbox["y"] + padding)
        
        # 눈의 기울기 계산
        angle = np.arctan2(right_eye_crop[1] - left_eye_crop[1], 
                          right_eye_crop[0] - left_eye_crop[0]) * 180 / np.pi
        
        # 회전 중심점
        eye_center = ((left_eye_crop[0] + right_eye_crop[0]) / 2, 
                     (left_eye_crop[1] + right_eye_crop[1]) / 2)
        
        # 회전 행렬 생성
        rotation_matrix = cv2.getRotationMatrix2D(eye_center, angle, 1.0)
        
        # 이미지 회전
        aligned_face = cv2.warpAffine(face_crop, rotation_matrix, 
                                     (face_crop.shape[1], face_crop.shape[0]))
        
        return aligned_face
    
    def _validate_face_quality(self, face_crop: np.ndarray, face: FaceDetectionResult) -> bool:
        """얼굴 품질 검증 (완화된 조건 적용)"""
        if face_crop.size == 0:
            print(f"[DEBUG] Face {face.detection_id} failed validation: empty crop.")
            return False
        
        # 최소 크기 확인 (완화된 조건)
        min_size = self.deepface_requirements["min_face_size"]
        if face_crop.shape[0] < min_size or face_crop.shape[1] < min_size:
            print(f"[DEBUG] Face {face.detection_id} failed validation: size check. Crop size: {face_crop.shape[:2]}, Min size: {min_size}")
            return False
        
        # 블러 검증 (완화된 조건)
        gray_face = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
        blur_score = cv2.Laplacian(gray_face, cv2.CV_64F).var()
        
        # 완화된 블러 임계값 사용
        blur_threshold = self.deepface_requirements.get("blur_threshold", self.config.post_crop_blur_threshold)
        
        if blur_score < blur_threshold:
            print(f"[DEBUG] Face {face.detection_id} failed validation: blur check. Score: {blur_score} < {blur_threshold}")
            return False
        
        # 밝기 검증 (완화된 조건)
        brightness = np.mean(gray_face) / 255.0
        brightness_min = self.deepface_requirements.get("brightness_min", self.config.post_crop_brightness_min)
        brightness_max = self.deepface_requirements.get("brightness_max", self.config.post_crop_brightness_max)
        
        if not (brightness_min <= brightness <= brightness_max):
            print(f"[DEBUG] Face {face.detection_id} failed validation: brightness check. Value: {brightness} not in [{brightness_min}, {brightness_max}]")
            return False
        
        print(f"[DEBUG] Face {face.detection_id} PASSED validation after crop.")
        return True
    
    def _save_prepared_face(self, face_crop: np.ndarray, face: FaceDetectionResult, 
                           movie_id: int, output_dir: Path, model_name: str = "deepface") -> Optional[Dict[str, Any]]:
        """준비된 얼굴 이미지 저장 (모델별 최적화 지원)"""
        try:
            # 파일명 생성 (영화 ID 포함)
            filename = f"{movie_id:04d}_{model_name.lower()}_{face.detection_id}.jpg"
            file_path = output_dir / filename
            
            # 이미지 저장
            success = cv2.imwrite(str(file_path), face_crop)
            
            if not success:
                return None
            
            # 메타데이터 생성
            # deepface_ready의 boolean 값을 문자열로 변환
            deepface_ready_str = {}
            if hasattr(face, 'deepface_ready') and face.deepface_ready:
                for key, value in face.deepface_ready.items():
                    deepface_ready_str[key] = str(value) if isinstance(value, bool) else value
            
            metadata = {
                "detection_id": face.detection_id,
                "frame_number": face.frame_number,
                "timestamp": face.timestamp,
                "confidence": face.confidence,
                "bbox": face.bbox,
                "face_quality": face.face_quality,
                "face_orientation": face.face_orientation,
                "deepface_ready": deepface_ready_str,
                "file_path": str(file_path),
                "image_size": {
                    "width": face_crop.shape[1],
                    "height": face_crop.shape[0]
                },
                "model_name": model_name
            }
            
            return metadata
            
        except Exception as e:
            print(f"얼굴 저장 실패: {face.detection_id}, 오류: {e}")
            return None
    
    def create_deepface_input_list(self, prepared_data: Dict[str, Any], 
                                  output_path: Path) -> None:
        """
        Deepface 입력 리스트 생성
        
        Args:
            prepared_data: 준비된 데이터
            output_path: 출력 파일 경로
        """
        input_list = {
            "version": "1.0.0",
            "created_at": "2024-01-01T00:00:00Z",  # 실제로는 현재 시간
            "total_faces": len(prepared_data["prepared_faces"]),
            "analysis_types": prepared_data["analysis_types"],
            "faces": []
        }
        
        for face_info in prepared_data["prepared_faces"]:
            # deepface_ready의 boolean 값을 문자열로 변환
            analysis_ready_str = {}
            if "deepface_ready" in face_info and face_info["deepface_ready"]:
                for key, value in face_info["deepface_ready"].items():
                    analysis_ready_str[key] = str(value) if isinstance(value, bool) else value
            
            face_entry = {
                "detection_id": face_info["detection_id"],
                "file_path": face_info["file_path"],
                "frame_number": face_info["frame_number"],
                "timestamp": face_info["timestamp"],
                "confidence": face_info["confidence"],
                "image_size": face_info["image_size"],
                "analysis_ready": analysis_ready_str
            }
            input_list["faces"].append(face_entry)
        
        # JSON 파일로 저장
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(util.dumps(input_list))
        
        print(f"Deepface 입력 리스트 생성 완료: {output_path}")
    
    def prepare_face_data_hybrid(self, face_detections: List[FaceDetectionResult], 
                                video_path: Path, movie_id: int,
                                include_bbox_info: bool = True) -> Dict[str, Any]:
        """
        하이브리드 방식으로 Deepface 분석을 위한 얼굴 데이터 준비
        - 크롭된 얼굴 이미지 + 바운딩 박스 메타데이터
        
        Args:
            face_detections: 얼굴 탐지 결과 리스트
            video_path: 원본 비디오 경로
            movie_id: 영화 ID
            include_bbox_info: 바운딩 박스 정보 포함 여부
            
        Returns:
            준비된 데이터 정보 (크롭 이미지 + 메타데이터)
        """
        # 기존 prepare_face_data 호출
        prepared_data = self.prepare_face_data(face_detections, video_path, movie_id)
        
        if not prepared_data["prepared_faces"]:
            return prepared_data
        
        # 바운딩 박스 정보 추가
        if include_bbox_info:
            for face_info in prepared_data["prepared_faces"]:
                # 원본 탐지 결과에서 바운딩 박스 정보 찾기
                original_face = next(
                    (f for f in face_detections if f.detection_id == face_info["detection_id"]), 
                    None
                )
                
                if original_face:
                    face_info["bbox_info"] = {
                        "original_bbox": original_face.bbox,
                        "landmarks": original_face.landmarks,
                        "face_orientation": original_face.face_orientation,
                        "face_quality": original_face.face_quality,
                        "frame_number": original_face.frame_number,
                        "timestamp": original_face.timestamp
                    }
        
        return prepared_data

    def create_deepface_input_with_context(self, prepared_data: Dict[str, Any], 
                                          output_path: Path) -> None:
        """
        컨텍스트 정보가 포함된 Deepface 입력 리스트 생성
        
        Args:
            prepared_data: 준비된 얼굴 데이터
            output_path: 출력 파일 경로
        """
        input_data = {
            "version": "1.1.0",
            "total_faces": len(prepared_data["prepared_faces"]),
            "analysis_types": prepared_data["analysis_types"],
            "faces": []
        }
        
        for face_info in prepared_data["prepared_faces"]:
            face_entry = {
                "detection_id": face_info["detection_id"],
                "file_path": face_info["file_path"],
                "image_size": face_info["image_size"],
                "analysis_ready": face_info.get("analysis_ready", {})
            }
            
            # 바운딩 박스 정보가 있으면 추가
            if "bbox_info" in face_info:
                face_entry["context"] = face_info["bbox_info"]
            
            input_data["faces"].append(face_entry)
        
        # JSON 파일로 저장
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(util.dumps(input_data))
        
        print(f"컨텍스트 정보가 포함된 Deepface 입력 리스트 저장: {output_path}")
    
    def create_analysis_batches(self, prepared_data: Dict[str, Any], 
                               batch_size: int = 10) -> Dict[str, List[List[str]]]:
        """
        분석 타입별 배치 생성
        
        Args:
            prepared_data: 준비된 데이터
            batch_size: 배치 크기
            
        Returns:
            분석 타입별 배치 리스트
        """
        batches = {}
        
        for analysis_type, face_ids in prepared_data["analysis_types"].items():
            batches[analysis_type] = []
            
            # 배치로 분할
            for i in range(0, len(face_ids), batch_size):
                batch = face_ids[i:i + batch_size]
                batches[analysis_type].append(batch)
        
        return batches
    
    def validate_deepface_requirements(self, face_detections: List[FaceDetectionResult]) -> Dict[str, Any]:
        """
        Deepface 요구사항 검증
        
        Args:
            face_detections: 얼굴 탐지 결과
            
        Returns:
            검증 결과
        """
        validation_results = {
            "total_faces": len(face_detections),
            "requirements_check": {
                "min_confidence": {"required": self.deepface_requirements["min_confidence"], "passed": 0},
                "min_face_size": {"required": self.deepface_requirements["min_face_size"], "passed": 0},
                "quality_threshold": {"required": self.deepface_requirements["quality_threshold"], "passed": 0},
                "brightness_range": {"required": "0.3-0.9", "passed": 0}
            },
            "analysis_readiness": {
                "emotion_analysis": 0,
                "age_gender_analysis": 0,
                "race_analysis": 0,
                "face_recognition": 0
            },
            "recommendations": []
        }
        
        for face in face_detections:
            # 신뢰도 검증
            if face.confidence >= self.deepface_requirements["min_confidence"]:
                validation_results["requirements_check"]["min_confidence"]["passed"] += 1
            
            # 얼굴 크기 검증
            face_size = min(face.bbox["width"], face.bbox["height"])
            if face_size >= self.deepface_requirements["min_face_size"]:
                validation_results["requirements_check"]["min_face_size"]["passed"] += 1
            
            # 품질 검증
            if face.face_quality["blur_score"] >= self.deepface_requirements["quality_threshold"]:
                validation_results["requirements_check"]["quality_threshold"]["passed"] += 1
            
            # 밝기 검증
            brightness = face.face_quality["brightness"]
            if 0.3 <= brightness <= 0.9:
                validation_results["requirements_check"]["brightness_range"]["passed"] += 1
            
            # 분석 준비 상태 카운트
            if hasattr(face, 'deepface_ready') and face.deepface_ready:
                for analysis_type, is_ready in face.deepface_ready.items():
                    if is_ready:
                        validation_results["analysis_readiness"][analysis_type] += 1
        
        # 권장사항 생성
        total_faces = len(face_detections)
        if total_faces > 0:
            confidence_rate = validation_results["requirements_check"]["min_confidence"]["passed"] / total_faces
            if confidence_rate < 0.7:
                validation_results["recommendations"].append("얼굴 탐지 신뢰도를 높이기 위해 더 명확한 얼굴 이미지를 사용하세요.")
            
            size_rate = validation_results["requirements_check"]["min_face_size"]["passed"] / total_faces
            if size_rate < 0.6:
                validation_results["recommendations"].append("더 큰 얼굴 크기가 필요합니다. 더 가까운 촬영 거리를 고려하세요.")
            
            quality_rate = validation_results["requirements_check"]["quality_threshold"]["passed"] / total_faces
            if quality_rate < 0.5:
                validation_results["recommendations"].append("이미지 품질이 낮습니다. 더 선명한 이미지를 사용하세요.")
        
        return validation_results
    
    def get_optimal_faces_for_analysis(self, face_detections: List[FaceDetectionResult], 
                                     max_faces: int = 50) -> List[FaceDetectionResult]:
        """
        분석을 위한 최적 얼굴 선택
        
        Args:
            face_detections: 얼굴 탐지 결과
            max_faces: 최대 선택할 얼굴 수
            
        Returns:
            선택된 얼굴 리스트
        """
        # Deepface 준비된 얼굴만 필터링
        ready_faces = [f for f in face_detections 
                      if hasattr(f, 'deepface_ready') and f.deepface_ready and 
                      any(f.deepface_ready.values())]
        
        if len(ready_faces) <= max_faces:
            return ready_faces
        
        # 품질 점수 계산 및 정렬
        scored_faces = []
        for face in ready_faces:
            # 종합 품질 점수 계산
            quality_score = (
                face.confidence * 0.4 +  # 신뢰도 40%
                face.face_quality["blur_score"] * 0.3 +  # 선명도 30%
                (1 - abs(face.face_orientation["yaw"]) / 90) * 0.2 +  # 정면도 20%
                (1 - abs(face.face_orientation["roll"]) / 90) * 0.1  # 기울기 10%
            )
            
            scored_faces.append((face, quality_score))
        
        # 품질 점수로 정렬
        scored_faces.sort(key=lambda x: x[1], reverse=True)
        
        # 상위 얼굴 선택
        selected_faces = [face for face, score in scored_faces[:max_faces]]
        
        return selected_faces 