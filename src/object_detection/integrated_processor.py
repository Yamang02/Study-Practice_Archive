#!/usr/bin/env python3
"""
통합 얼굴 처리 모듈

모델별 최적화와 Annotation 생성을 통합하여 효율적으로 처리
"""

import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import time
from tqdm import tqdm

from .config import DetectionConfig
from .face_detector import FaceDetector, FaceDetectionResult
from .deepface_prep import DeepfacePreparator
from . import util


class IntegratedFaceProcessor:
    """통합된 얼굴 처리 클래스"""
    
    def __init__(self, config: DetectionConfig):
        """
        IntegratedFaceProcessor 초기화
        
        Args:
            config: 처리 설정
        """
        self.config = config
        self.face_detector = FaceDetector(config)
        self.deepface_prep = DeepfacePreparator(config)
    
    def process_faces_integrated(self, media_path: Path, movie_id: int, 
                               target_models: List[str] = None) -> Dict[str, Any]:
        """
        통합된 얼굴 처리
        
        Args:
            media_path: 미디어 파일 경로 (비디오 또는 이미지)
            movie_id: 영화 ID
            target_models: 대상 모델 리스트 (None이면 모든 지원 모델)
            
        Returns:
            통합 처리 결과
        """
        print(f"🚀 통합 얼굴 처리 시작: {media_path.name}")
        
        # 1. 얼굴 탐지
        print("🔍 얼굴 탐지 중...")
        detections = self._detect_faces(media_path, movie_id)
        
        if not detections.get("face_detections"):
            print("❌ 탐지된 얼굴이 없습니다.")
            return {
                "detections": detections,
                "optimized_results": {},
                "annotated_media": {},
                "metadata": {"total_faces": 0}
            }
        
        # 2. 모델별 최적화 및 저장
        print("⚙️ 모델별 최적화 및 저장 중...")
        optimized_results = self._optimize_and_save_faces(
            detections, media_path, movie_id, target_models
        )
        
        # 3. Annotation 생성 (품질 정보 포함)
        print("🎨 품질 정보 포함 Annotation 생성 중...")
        annotated_media = self._create_annotated_media_with_quality(
            media_path, detections, optimized_results, movie_id
        )
        
        # 4. 메타데이터 생성
        print("📊 메타데이터 생성 중...")
        metadata = self._generate_metadata(detections, optimized_results)
        
        return {
            "detections": detections,
            "optimized_results": optimized_results,
            "annotated_media": annotated_media,
            "metadata": metadata
        }
    
    def _detect_faces(self, media_path: Path, movie_id: int) -> Dict[str, Any]:
        """얼굴 탐지"""
        if media_path.suffix.lower() in ['.mp4', '.avi', '.mov']:
            return self._detect_faces_from_video(media_path, movie_id)
        else:
            return self._detect_faces_from_image(media_path, movie_id)
    
    def _detect_faces_from_video(self, video_path: Path, movie_id: int) -> Dict[str, Any]:
        """비디오에서 얼굴 탐지"""
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"비디오 파일을 열 수 없습니다: {video_path}")
        
        # 비디오 정보 추출
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        # 프레임 간격 계산
        frame_interval_seconds = self.config.frame_interval
        frame_interval_frames = int(fps * frame_interval_seconds)
        
        # 결과 저장용 리스트
        all_face_detections = []
        processed_frames = []
        
        # 진행률 표시
        total_processing_frames = total_frames // frame_interval_frames if frame_interval_frames > 0 else total_frames
        
        print(f"비디오 정보: {total_frames}프레임, {fps:.2f}FPS, {duration:.2f}초")
        print(f"처리할 프레임: {total_processing_frames} (간격: {frame_interval_seconds}초)")
        
        frame_count = 0
        processed_count = 0
        
        with tqdm(total=total_processing_frames, desc="프레임 처리") as pbar:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # 프레임 간격에 따라 처리
                if frame_count % frame_interval_frames == 0:
                    timestamp = frame_count / fps
                    
                    # 얼굴 탐지
                    face_detections = self.face_detector.detect_faces(frame, frame_count, timestamp)
                    all_face_detections.extend(face_detections)
                    
                    processed_frames.append({
                        "frame_number": frame_count,
                        "timestamp": timestamp,
                        "face_count": len(face_detections)
                    })
                    
                    processed_count += 1
                    pbar.update(1)
                
                frame_count += 1
        
        cap.release()
        
        return {
            "face_detections": all_face_detections,
            "processed_frames": processed_frames,
            "video_info": {
                "total_frames": total_frames,
                "fps": fps,
                "duration": duration,
                "processed_frames": processed_count
            }
        }
    
    def _detect_faces_from_image(self, image_path: Path, movie_id: int) -> Dict[str, Any]:
        """이미지에서 얼굴 탐지"""
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"이미지를 로드할 수 없습니다: {image_path}")
        
        # 얼굴 탐지
        face_detections = self.face_detector.detect_faces(image, 0, 0.0)
        
        return {
            "face_detections": face_detections,
            "image_info": {
                "width": image.shape[1],
                "height": image.shape[0],
                "channels": image.shape[2]
            }
        }
    
    def _optimize_and_save_faces(self, detections: Dict[str, Any], 
                               media_path: Path, movie_id: int,
                               target_models: List[str] = None) -> Dict[str, Any]:
        """얼굴 최적화 및 저장"""
        
        if target_models is None:
            target_models = self.config.get_supported_models()
        
        print(f"🎯 대상 모델: {', '.join(target_models)}")
        
        results = {}
        
        for model_name in target_models:
            print(f"\n📸 {model_name} 모델 최적화 중...")
            
            # 모델별 설정 가져오기
            model_config = self.config.get_model_config(model_name)
            
            # 모델별 최적화된 얼굴 생성
            optimized_faces = self._create_model_optimized_faces(
                detections["face_detections"], media_path, model_config
            )
            
            if not optimized_faces:
                print(f"⚠️ {model_name} 모델용 얼굴이 없습니다.")
                continue
            
            # 모델별 디렉토리에 저장
            output_dir = self.config.img_dir / f"{movie_id:04d}" / "ready" / model_name
            output_dir.mkdir(parents=True, exist_ok=True)
            
            saved_paths = []
            for face_info in optimized_faces:
                file_path = output_dir / f"{movie_id:04d}_{model_name.lower()}_{face_info['detection_id']}.jpg"
                cv2.imwrite(str(file_path), face_info["optimized_crop"])
                saved_paths.append(str(file_path))
            
            results[model_name] = {
                "faces": optimized_faces,
                "saved_paths": saved_paths,
                "model_config": model_config,
                "face_count": len(optimized_faces)
            }
            
            print(f"✅ {model_name}: {len(optimized_faces)}개 얼굴 저장 완료")
        
        return results
    
    def _create_model_optimized_faces(self, face_detections: List[FaceDetectionResult],
                                    media_path: Path, model_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """모델별 최적화된 얼굴 생성"""
        
        optimized_faces = []
        
        # 비디오 파일인 경우
        if media_path.suffix.lower() in ['.mp4', '.avi', '.mov']:
            cap = cv2.VideoCapture(str(media_path))
            
            if not cap.isOpened():
                print(f"⚠️ 비디오 파일을 열 수 없습니다: {media_path}")
                return optimized_faces
            
            # 프레임별 얼굴 그룹화
            frame_faces = {}
            for face in face_detections:
                frame_num = face.frame_number
                if frame_num not in frame_faces:
                    frame_faces[frame_num] = []
                frame_faces[frame_num].append(face)
            
            for frame_num, faces in frame_faces.items():
                # 해당 프레임으로 이동
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                ret, frame = cap.read()
                
                if not ret:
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
                    
                    optimized_faces.append({
                        "detection_id": face.detection_id,
                        "frame_number": face.frame_number,
                        "timestamp": face.timestamp,
                        "confidence": face.confidence,
                        "bbox": face.bbox,
                        "face_quality": face.face_quality,
                        "face_orientation": face.face_orientation,
                        "optimized_crop": optimized_crop,
                        "model_name": model_config.get("model_name", "unknown")
                    })
            
            cap.release()
        
        else:
            # 이미지 파일인 경우
            image = cv2.imread(str(media_path))
            if image is None:
                return optimized_faces
            
            for face in face_detections:
                # 얼굴 크롭
                face_crop = self._crop_face(image, face)
                
                # 모델별 최적화 적용
                optimized_crop = self._optimize_for_model(face_crop, model_config)
                
                # 얼굴 정렬 (설정에 따라)
                if model_config.get("face_alignment", True):
                    optimized_crop = self._align_face(optimized_crop, face)
                
                # 모델별 품질 검증
                if not self._validate_for_model(optimized_crop, face, model_config):
                    continue
                
                optimized_faces.append({
                    "detection_id": face.detection_id,
                    "frame_number": face.frame_number,
                    "timestamp": face.timestamp,
                    "confidence": face.confidence,
                    "bbox": face.bbox,
                    "face_quality": face.face_quality,
                    "face_orientation": face.face_orientation,
                    "optimized_crop": optimized_crop,
                    "model_name": model_config.get("model_name", "unknown")
                })
        
        return optimized_faces
    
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
    
    def _optimize_for_model(self, face_crop: np.ndarray, model_config: Dict[str, Any]) -> np.ndarray:
        """모델별 최적화된 얼굴 크롭"""
        # 모델별 권장 크기 가져오기
        recommended_size = model_config.get("recommended_size", (160, 160))
        
        # 이미지 크기 조정
        optimized_crop = cv2.resize(face_crop, recommended_size)
        
        return optimized_crop
    
    def _align_face(self, face_crop: np.ndarray, face: FaceDetectionResult) -> np.ndarray:
        """얼굴 정렬"""
        # 간단한 얼굴 정렬 (향후 개선 가능)
        # 현재는 원본 크롭을 그대로 반환
        return face_crop
    
    def _validate_for_model(self, face_crop: np.ndarray, face: FaceDetectionResult, model_config: Dict[str, Any]) -> bool:
        """모델별 품질 검증"""
        if face_crop.size == 0:
            return False
        
        # 최소 크기 확인
        min_size = model_config.get("min_face_size", 80)
        if face_crop.shape[0] < min_size or face_crop.shape[1] < min_size:
            return False
        
        # 블러 검증
        gray_face = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
        blur_score = cv2.Laplacian(gray_face, cv2.CV_64F).var()
        
        blur_threshold = model_config.get("blur_threshold", 25.0)
        if blur_score < blur_threshold:
            return False
        
        # 밝기 검증
        brightness = np.mean(gray_face) / 255.0
        brightness_min = model_config.get("brightness_min", 0.2)
        brightness_max = model_config.get("brightness_max", 0.9)
        
        if not (brightness_min <= brightness <= brightness_max):
            return False
        
        return True
    
    def _create_annotated_media_with_quality(self, media_path: Path, 
                                           detections: Dict[str, Any],
                                           optimized_results: Dict[str, Any],
                                           movie_id: int) -> Dict[str, str]:
        """품질 정보가 포함된 Annotation 생성"""
        
        annotated_paths = {}
        
        if media_path.suffix.lower() in ['.mp4', '.avi', '.mov']:
            # 비디오 처리
            output_dir = self.config.annotated_videos_dir / f"{movie_id:04d}"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{media_path.stem}_annotated.mp4"
            
            # 품질 정보를 포함한 annotation 생성
            self._create_annotated_video_with_quality(
                media_path, detections, optimized_results, output_path
            )
            
            annotated_paths["video"] = str(output_path)
        
        else:
            # 이미지 처리
            output_dir = self.config.annotated_images_dir / f"{movie_id:04d}"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{media_path.stem}_annotated.jpg"
            
            # 품질 정보를 포함한 annotation 생성
            self._create_annotated_image_with_quality(
                media_path, detections, optimized_results, output_path
            )
            
            annotated_paths["image"] = str(output_path)
        
        return annotated_paths
    
    def _create_annotated_video_with_quality(self, video_path: Path,
                                           detections: Dict[str, Any],
                                           optimized_results: Dict[str, Any],
                                           output_path: Path):
        """품질 정보가 포함된 주석 비디오 생성"""
        
        cap = cv2.VideoCapture(str(video_path))
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        
        # 프레임별 얼굴 정보 정리
        frame_faces = {}
        for detection in detections.get("face_detections", []):
            frame_num = detection.frame_number
            if frame_num not in frame_faces:
                frame_faces[frame_num] = []
            frame_faces[frame_num].append(detection)
        
        frame_count = 0
        with tqdm(desc="품질 정보 포함 주석 비디오 생성") as pbar:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                current_faces = frame_faces.get(frame_count, [])
                
                if current_faces:
                    # 품질 정보를 포함한 얼굴 그리기
                    frame = self._draw_faces_with_quality(frame, current_faces, optimized_results)
                
                # 프레임 정보 추가
                cv2.putText(frame, f"Frame: {frame_count}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                
                out.write(frame)
                frame_count += 1
                pbar.update(1)
        
        cap.release()
        out.release()
        print(f"✅ 품질 정보 포함 주석 비디오 생성 완료: {output_path}")
    
    def _create_annotated_image_with_quality(self, image_path: Path,
                                           detections: Dict[str, Any],
                                           optimized_results: Dict[str, Any],
                                           output_path: Path):
        """품질 정보가 포함된 주석 이미지 생성"""
        
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"이미지를 로드할 수 없습니다: {image_path}")
        
        # 품질 정보를 포함한 얼굴 그리기
        if detections.get("face_detections"):
            image = self._draw_faces_with_quality(image, detections["face_detections"], optimized_results)
        
        cv2.imwrite(str(output_path), image)
        print(f"✅ 품질 정보 포함 주석 이미지 생성 완료: {output_path}")
    
    def _draw_faces_with_quality(self, frame: np.ndarray, 
                               faces: List[FaceDetectionResult],
                               optimized_results: Dict[str, Any]) -> np.ndarray:
        """품질 정보를 포함한 얼굴 그리기"""
        
        for face in faces:
            # 바운딩 박스 그리기
            bbox = face.bbox
            x, y, w, h = bbox["x"], bbox["y"], bbox["width"], bbox["height"]
            
            # 품질에 따른 색상 결정
            quality_score = face.face_quality.get("overall_score", 0.5)
            if quality_score > 0.8:
                color = (0, 255, 0)  # 녹색 (고품질)
            elif quality_score > 0.6:
                color = (0, 255, 255)  # 노란색 (중간 품질)
            else:
                color = (0, 0, 255)  # 빨간색 (저품질)
            
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            
            # 품질 정보 텍스트
            quality_text = f"Q:{quality_score:.2f}"
            cv2.putText(frame, quality_text, (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            
            # 신뢰도 정보
            confidence_text = f"C:{face.confidence:.2f}"
            cv2.putText(frame, confidence_text, (x, y + h + 20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        return frame
    
    def _generate_metadata(self, detections: Dict[str, Any], optimized_results: Dict[str, Any]) -> Dict[str, Any]:
        """메타데이터 생성"""
        
        total_faces = len(detections.get("face_detections", []))
        
        metadata = {
            "total_faces": total_faces,
            "optimized_models": list(optimized_results.keys()),
            "model_statistics": {}
        }
        
        for model_name, result in optimized_results.items():
            # JSON 직렬화를 위해 NumPy 타입들을 변환
            model_config = self._convert_numpy_types(result["model_config"])
            
            metadata["model_statistics"][model_name] = {
                "face_count": int(result["face_count"]),
                "saved_paths_count": len(result["saved_paths"]),
                "model_config": model_config
            }
        
        return metadata
    
    def _convert_numpy_types(self, obj):
        """NumPy 타입들을 JSON 직렬화 가능한 타입으로 변환"""
        import numpy as np
        
        if isinstance(obj, dict):
            return {key: self._convert_numpy_types(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_numpy_types(item) for item in obj]
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        else:
            return obj 