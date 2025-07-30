#!/usr/bin/env python3
"""
탐지 결과 관리 모듈
"""

import json
import csv
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime
import shutil

from .config import DetectionConfig
from .face_detector import FaceDetectionResult
from . import util


class DetectionResultManager:
    """탐지 결과 관리 클래스"""
    
    def __init__(self, config: DetectionConfig):
        """
        DetectionResultManager 초기화
        
        Args:
            config: 설정 객체
        """
        self.config = config
    
    def save_detection_results(self, detections: Dict[str, Any], output_path: Path) -> None:
        """
        탐지 결과를 JSON 파일로 저장
        
        Args:
            detections: 탐지 결과 딕셔너리
            output_path: 출력 파일 경로
        """
        # 결과를 JSON 직렬화 가능한 형태로 변환
        serializable_detections = self._convert_to_serializable(detections)
        
        # 메타데이터 추가
        serializable_detections["metadata"] = {
            "created_at": datetime.now().isoformat(),
            "config": self.config.to_dict(),
            "version": "1.0.0"
        }
        
        # JSON 파일로 저장
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(util.dumps(serializable_detections))
        
        print(f"탐지 결과 저장 완료: {output_path}")
    
    def _convert_to_serializable(self, detections: Dict[str, Any]) -> Dict[str, Any]:
        """탐지 결과를 JSON 직렬화 가능한 형태로 변환"""
        result = {}
        
        for key, value in detections.items():
            if key == "face_detections":
                result[key] = [self._face_detection_to_dict(face) for face in value]
            else:
                # 일반적인 값들도 JSON 직렬화 가능한 형태로 변환
                result[key] = self._make_json_serializable(value)
        
        return result
    
    def _make_json_serializable(self, obj: Any) -> Any:
        """객체를 JSON 직렬화 가능한 형태로 변환"""
        if isinstance(obj, dict):
            return {key: self._make_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._make_json_serializable(item) for item in obj]
        elif isinstance(obj, bool):
            return str(obj)  # boolean을 문자열로 변환
        elif isinstance(obj, (int, float, str, type(None))):
            return obj
        else:
            return str(obj)  # 기타 타입은 문자열로 변환
    
    def _face_detection_to_dict(self, face: FaceDetectionResult) -> Dict[str, Any]:
        """얼굴 탐지 결과를 딕셔너리로 변환"""
        # deepface_ready의 boolean 값을 문자열로 변환
        deepface_ready_str = {}
        if hasattr(face, 'deepface_ready') and face.deepface_ready:
            for key, value in face.deepface_ready.items():
                deepface_ready_str[key] = str(value) if isinstance(value, bool) else value
        
        return {
            "detection_id": face.detection_id,
            "frame_number": face.frame_number,
            "timestamp": face.timestamp,
            "confidence": face.confidence,
            "bbox": face.bbox,
            "landmarks": face.landmarks,
            "face_orientation": face.face_orientation,
            "face_quality": face.face_quality,
            "deepface_ready": deepface_ready_str
        }
    

    
    def load_detection_results(self, file_path: Path) -> Dict[str, Any]:
        """
        JSON 파일에서 탐지 결과 로드
        
        Args:
            file_path: 파일 경로
            
        Returns:
            탐지 결과 딕셔너리
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = util.loads(f.read())
        
        # 메타데이터 제거
        data.pop("metadata", None)
        
        return data
    
    def save_face_crops_info(self, face_detections: List[FaceDetectionResult], 
                           crop_paths: List[str], output_path: Path) -> None:
        """
        얼굴 크롭 정보를 CSV 파일로 저장
        
        Args:
            face_detections: 얼굴 탐지 결과 리스트
            crop_paths: 크롭 이미지 파일 경로 리스트
            output_path: 출력 CSV 파일 경로
        """
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # 헤더 작성
            writer.writerow([
                "detection_id", "frame_number", "timestamp", "confidence",
                "bbox_x", "bbox_y", "bbox_width", "bbox_height",
                "face_size", "blur_score", "brightness", "occlusion_score",
                "pitch", "yaw", "roll",
                "emotion_ready", "age_gender_ready", "race_ready", "recognition_ready",
                "crop_path"
            ])
            
            # 데이터 작성
            for i, face in enumerate(face_detections):
                crop_path = crop_paths[i] if i < len(crop_paths) else ""
                
                        # deepface_ready 값들을 안전하게 처리
                emotion_ready = face.deepface_ready.get("emotion_analysis", False) if hasattr(face, 'deepface_ready') and face.deepface_ready else False
                age_gender_ready = face.deepface_ready.get("age_gender_analysis", False) if hasattr(face, 'deepface_ready') and face.deepface_ready else False
                race_ready = face.deepface_ready.get("race_analysis", False) if hasattr(face, 'deepface_ready') and face.deepface_ready else False
                recognition_ready = face.deepface_ready.get("face_recognition", False) if hasattr(face, 'deepface_ready') and face.deepface_ready else False
                
                writer.writerow([
                    face.detection_id,
                    face.frame_number,
                    face.timestamp,
                    face.confidence,
                    face.bbox["x"],
                    face.bbox["y"],
                    face.bbox["width"],
                    face.bbox["height"],
                    face.face_quality["face_size"],
                    face.face_quality["blur_score"],
                    face.face_quality["brightness"],
                    face.face_quality["occlusion_score"],
                    face.face_orientation["pitch"],
                    face.face_orientation["yaw"],
                    face.face_orientation["roll"],
                    str(emotion_ready),
                    str(age_gender_ready),
                    str(race_ready),
                    str(recognition_ready),
                    crop_path
                ])
        
        print(f"얼굴 크롭 정보 저장 완료: {output_path}")
    

    
    def create_analysis_report(self, detections: Dict[str, Any], output_path: Path, deepface_prepared_count: int = 0) -> None:
        """
        분석 리포트 생성
        
        Args:
            detections: 탐지 결과
            output_path: 출력 파일 경로
        """
        # deepface_ready 값들을 안전하게 처리
        face_detections = detections.get("face_detections", [])
        
        def safe_deepface_count(key):
            return sum(1 for f in face_detections 
                      if hasattr(f, 'deepface_ready') and f.deepface_ready and 
                      f.deepface_ready.get(key, False))
        
        report = {
            "analysis_summary": {
                "movie_id": detections.get("movie_id"),
                "media_file": detections.get("video_file") or detections.get("image_file"),
                "analysis_date": datetime.now().isoformat(),
                "processing_time": "N/A"  # 실제로는 처리 시간을 기록해야 함
            },
            "face_analysis": {
                "total_faces": len(face_detections),
                "deepface_ready_faces": deepface_prepared_count,
                "high_confidence_faces": sum(1 for f in face_detections 
                                           if f.confidence >= 0.8),
                "face_quality_distribution": self._analyze_face_quality(face_detections),
                "face_orientation_distribution": self._analyze_face_orientation(face_detections)
            },

            "deepface_readiness": {
                "emotion_analysis_ready": safe_deepface_count("emotion_analysis"),
                "age_gender_ready": safe_deepface_count("age_gender_analysis"),
                "race_analysis_ready": safe_deepface_count("race_analysis"),
                "face_recognition_ready": safe_deepface_count("face_recognition")
            },
            "recommendations": self._generate_recommendations(detections)
        }
        
        # JSON 파일로 저장
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(util.dumps(report))
        
        print(f"분석 리포트 생성 완료: {output_path}")
    
    def _analyze_face_quality(self, face_detections: List[FaceDetectionResult]) -> Dict[str, Any]:
        """얼굴 품질 분포 분석"""
        if not face_detections:
            return {}
        
        blur_scores = [f.face_quality["blur_score"] for f in face_detections]
        brightness_scores = [f.face_quality["brightness"] for f in face_detections]
        
        return {
            "blur_score_stats": {
                "min": min(blur_scores),
                "max": max(blur_scores),
                "avg": sum(blur_scores) / len(blur_scores)
            },
            "brightness_stats": {
                "min": min(brightness_scores),
                "max": max(brightness_scores),
                "avg": sum(brightness_scores) / len(brightness_scores)
            }
        }
    
    def _analyze_face_orientation(self, face_detections: List[FaceDetectionResult]) -> Dict[str, Any]:
        """얼굴 방향 분포 분석"""
        if not face_detections:
            return {}
        
        yaw_angles = [f.face_orientation["yaw"] for f in face_detections]
        roll_angles = [f.face_orientation["roll"] for f in face_detections]
        
        return {
            "yaw_distribution": {
                "frontal": sum(1 for y in yaw_angles if abs(y) < 15),
                "slight_angle": sum(1 for y in yaw_angles if 15 <= abs(y) < 30),
                "side_angle": sum(1 for y in yaw_angles if abs(y) >= 30)
            },
            "roll_distribution": {
                "upright": sum(1 for r in roll_angles if abs(r) < 10),
                "slight_tilt": sum(1 for r in roll_angles if 10 <= abs(r) < 20),
                "tilted": sum(1 for r in roll_angles if abs(r) >= 20)
            }
        }
    

    
    def _generate_recommendations(self, detections: Dict[str, Any]) -> List[str]:
        """분석 결과 기반 권장사항 생성"""
        recommendations = []
        
        face_detections = detections.get("face_detections", [])
        
        # 얼굴 관련 권장사항
        if face_detections:
            # deepface_ready 값들을 안전하게 처리
            def safe_deepface_ready_count(faces):
                return sum(1 for f in faces 
                          if hasattr(f, 'deepface_ready') and f.deepface_ready and 
                          any(f.deepface_ready.values()))
            
            deepface_ready_count = safe_deepface_ready_count(face_detections)
            total_faces = len(face_detections)
            
            if deepface_ready_count / total_faces < 0.5:
                recommendations.append("Deepface 분석을 위한 고품질 얼굴이 부족합니다. 더 높은 해상도나 더 나은 조명 조건을 고려하세요.")
            
            high_confidence_faces = sum(1 for f in face_detections if f.confidence >= 0.8)
            if high_confidence_faces / total_faces < 0.7:
                recommendations.append("얼굴 탐지 신뢰도가 낮습니다. 얼굴이 더 명확하게 보이는 프레임을 선택하세요.")
        
        if not recommendations:
            recommendations.append("분석 결과가 양호합니다. Deepface 분석을 진행할 수 있습니다.")
        
        return recommendations
    
    def cleanup_old_results(self, max_age_days: int = 30) -> None:
        """
        오래된 결과 파일 정리
        
        Args:
            max_age_days: 최대 보관 일수
        """
        current_time = datetime.now()
        
        for result_dir in [self.config.detections_dir, self.config.face_crops_dir, 
                          self.config.annotated_dir, self.config.deepface_ready_dir]:
            if result_dir.exists():
                for file_path in result_dir.iterdir():
                    if file_path.is_file():
                        file_age = current_time - datetime.fromtimestamp(file_path.stat().st_mtime)
                        if file_age.days > max_age_days:
                            file_path.unlink()
                            print(f"오래된 파일 삭제: {file_path}")
    
    def get_result_summary(self, detections: Dict[str, Any], deepface_prepared_count: int) -> Dict[str, Any]:
        """
        결과 요약 정보 생성
        
        Args:
            detections: 탐지 결과
            deepface_prepared_count: Deepface 분석을 위해 최종적으로 준비된 얼굴 수
            
        Returns:
            요약 정보
        """
        face_detections = detections.get("face_detections", [])
        
        def safe_analysis_ready(faces):
            return len(faces) > 0 and any(
                hasattr(f, 'deepface_ready') and f.deepface_ready and 
                any(f.deepface_ready.values()) for f in faces
            )
        
        return {
            "summary": {
                "total_faces": len(face_detections),
                "deepface_ready_faces": deepface_prepared_count,
                "high_confidence_faces": sum(1 for f in face_detections if f.confidence >= 0.8)
            },
            "processing_info": detections.get("video_info", detections.get("image_info", {})),
            "analysis_ready": safe_analysis_ready(face_detections)
        } 