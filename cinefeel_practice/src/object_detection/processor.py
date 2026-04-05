#!/usr/bin/env python3
"""
비디오/이미지 처리 파이프라인 모듈
"""

import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Generator, Tuple
from pathlib import Path
import time
from tqdm import tqdm

from .config import DetectionConfig
from .face_detector import FaceDetector, FaceDetectionResult


class MediaProcessor:
    """미디어 처리 파이프라인 클래스"""
    
    def __init__(self, config: DetectionConfig):
        """
        MediaProcessor 초기화
        
        Args:
            config: 처리 설정
        """
        self.config = config
        self.face_detector = FaceDetector(config)
    
    def process_video(self, video_path: Path, movie_id: int) -> Dict[str, Any]:
        """
        비디오 파일 처리
        
        Args:
            video_path: 비디오 파일 경로
            movie_id: 영화 ID
            
        Returns:
            처리 결과 딕셔너리
        """
        if not video_path.exists():
            raise FileNotFoundError(f"비디오 파일을 찾을 수 없습니다: {video_path}")
        
        # 비디오 캡처 초기화
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            raise ValueError(f"비디오 파일을 열 수 없습니다: {video_path}")
        
        # 비디오 정보 추출
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        # 프레임 간격 계산 (초 단위)
        frame_interval_seconds = self.config.frame_interval
        frame_interval_frames = int(fps * frame_interval_seconds)
        
        # 결과 저장용 리스트
        all_face_detections = []
        processed_frames = []
        
        # 진행률 표시
        total_processing_frames = total_frames // frame_interval_frames if frame_interval_frames > 0 else total_frames
        
        print(f"비디오 처리 시작: {video_path.name}")
        print(f"총 프레임: {total_frames}, FPS: {fps:.2f}, 길이: {duration:.2f}초")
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
        
        # 결과 요약
        face_summary = self.face_detector.get_face_summary(all_face_detections)
        
        result = {
            "movie_id": movie_id,
            "video_file": video_path.name,
            "video_info": {
                "fps": fps,
                "total_frames": total_frames,
                "duration": duration,
                "processed_frames": processed_count
            },
            "processing_config": {
                "frame_interval": frame_interval_seconds
            },
            "face_detections": all_face_detections,
            "processed_frames": processed_frames,
            "face_summary": face_summary
        }
        
        print(f"처리 완료: 얼굴 {len(all_face_detections)}개 탐지")
        
        return result
    
    def process_image(self, image_path: Path, movie_id: int) -> Dict[str, Any]:
        """
        이미지 파일 처리
        
        Args:
            image_path: 이미지 파일 경로
            movie_id: 영화 ID
            
        Returns:
            처리 결과 딕셔너리
        """
        if not image_path.exists():
            raise FileNotFoundError(f"이미지 파일을 찾을 수 없습니다: {image_path}")
        
        # 이미지 로드
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"이미지를 로드할 수 없습니다: {image_path}")
        
        # 탐지 수행
        face_detections = self.face_detector.detect_faces(image, 0, 0.0)
        
        # 결과 요약
        face_summary = self.face_detector.get_face_summary(face_detections)
        
        result = {
            "movie_id": movie_id,
            "image_file": image_path.name,
            "image_info": {
                "width": image.shape[1],
                "height": image.shape[0],
                "channels": image.shape[2]
            },
            "face_detections": face_detections,
            "face_summary": face_summary
        }
        
        return result
    
    def create_annotated_media(self, media_path: Path, detections: Dict[str, Any], 
                              movie_id: int) -> None:
        """
        주석이 추가된 미디어 생성 (비디오 또는 이미지)
        
        Args:
            media_path: 원본 미디어 경로 (비디오 또는 이미지)
            detections: 탐지 결과
            movie_id: 영화 ID
        """
        if media_path.suffix.lower() in ['.mp4', '.avi', '.mov']:
            # 비디오 처리
            output_dir = self.config.annotated_videos_dir / f"{movie_id:04d}"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{media_path.stem}_annotated.mp4"

            cap = cv2.VideoCapture(str(media_path))
            if not cap.isOpened():
                raise ValueError(f"비디오 파일을 열 수 없습니다: {media_path}")
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
            
            frame_detections = {}
            for detection in detections.get("face_detections", []):
                frame_num = detection.frame_number
                if frame_num not in frame_detections:
                    frame_detections[frame_num] = []
                frame_detections[frame_num].append(detection)
            
            frame_count = 0
            
            with tqdm(desc="주석 비디오 생성") as pbar:
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    current_faces = frame_detections.get(frame_count, [])
                    
                    if current_faces:
                        frame = self.face_detector.draw_faces(frame, current_faces)
                    
                    cv2.putText(frame, f"Frame: {frame_count}", (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                    
                    out.write(frame)
                    frame_count += 1
                    pbar.update(1)
            
            cap.release()
            out.release()
            print(f"주석 비디오 생성 완료: {output_path}")

        else: # 이미지 처리
            output_dir = self.config.annotated_images_dir / f"{movie_id:04d}"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{media_path.stem}_annotated.jpg"

            image = cv2.imread(str(media_path))
            if image is None:
                raise ValueError(f"이미지를 로드할 수 없습니다: {media_path}")

            # 얼굴 탐지 결과 그리기
            if detections.get("face_detections"):
                image = self.face_detector.draw_faces(image, detections["face_detections"])

            cv2.imwrite(str(output_path), image)
            print(f"주석 이미지 생성 완료: {output_path}")
    
    def save_face_crops(self, media_path: Path, face_detections: List[FaceDetectionResult], 
                       movie_id: int) -> List[str]:
        """
        얼굴 크롭 이미지 저장
        
        Args:
            media_path: 미디어 파일 경로 (비디오 또는 이미지)
            face_detections: 얼굴 탐지 결과
            movie_id: 영화 ID
            
        Returns:
            저장된 파일 경로 리스트
        """
        # 영화 ID별 디렉토리 생성
        output_dir = self.config.img_dir / f"{movie_id:04d}" / "all_faces"
        output_dir.mkdir(parents=True, exist_ok=True)

        saved_paths = []
        
        # 비디오 파일인 경우
        if media_path.suffix.lower() in ['.mp4', '.avi', '.mov']:
            cap = cv2.VideoCapture(str(media_path))
            
            if not cap.isOpened():
                raise ValueError(f"비디오 파일을 열 수 없습니다: {media_path}")
            
            # 프레임별 얼굴 탐지 결과 그룹화
            frame_faces = {}
            for face in face_detections:
                frame_num = face.frame_number
                if frame_num not in frame_faces:
                    frame_faces[frame_num] = []
                frame_faces[frame_num].append(face)
            
            with tqdm(total=len(face_detections), desc="전체 얼굴 크롭 저장") as pbar:
                for frame_num, faces in frame_faces.items():
                    # 해당 프레임으로 이동
                    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                    ret, frame = cap.read()
                    
                    if not ret:
                        continue
                    
                    for face in faces:
                        # 얼굴 크롭
                        face_crop = self.face_detector.crop_face(frame, face)
                        
                        if face_crop.size > 0:
                            # 파일명 생성 (영화 ID 포함)
                            filename = f"{movie_id:04d}_{face.detection_id}.jpg"
                            file_path = output_dir / filename
                            
                            # 저장
                            cv2.imwrite(str(file_path), face_crop)
                            saved_paths.append(str(file_path))
                        
                        pbar.update(1)
            
            cap.release()
        
        # 이미지 파일인 경우
        else:
            image = cv2.imread(str(media_path))
            if image is None:
                raise ValueError(f"이미지를 로드할 수 없습니다: {media_path}")
            
            with tqdm(total=len(face_detections), desc="전체 얼굴 크롭 저장") as pbar:
                for face in face_detections:
                    # 얼굴 크롭
                    face_crop = self.face_detector.crop_face(image, face)
                    
                    if face_crop.size > 0:
                        # 파일명 생성 (영화 ID 포함)
                        filename = f"{movie_id:04d}_{face.detection_id}.jpg"
                        file_path = output_dir / filename
                        
                        # 저장
                        cv2.imwrite(str(file_path), face_crop)
                        saved_paths.append(str(file_path))
                    
                    pbar.update(1)
        
        print(f"전체 얼굴 크롭 {len(saved_paths)}개 저장 완료: {output_dir}")
        return saved_paths
    
    def get_processing_stats(self, detections: Dict[str, Any]) -> Dict[str, Any]:
        """
        처리 통계 정보 생성
        
        Args:
            detections: 탐지 결과
            
        Returns:
            통계 정보
        """
        face_detections = detections.get("face_detections", [])
        
        # deepface_ready 값들을 안전하게 처리
        def safe_deepface_ready_count(faces):
            return sum(1 for f in faces 
                      if hasattr(f, 'deepface_ready') and f.deepface_ready and 
                      any(f.deepface_ready.values()))
        
        # 얼굴 통계
        face_stats = {
            "total_faces": len(face_detections),
            "deepface_ready_faces": safe_deepface_ready_count(face_detections),
            "high_confidence_faces": sum(1 for f in face_detections if f.confidence >= 0.8),
            "avg_confidence": np.mean([f.confidence for f in face_detections]) if face_detections else 0,
            "avg_face_size": np.mean([f.bbox["width"] * f.bbox["height"] for f in face_detections]) if face_detections else 0
        }
        
        return {
            "face_statistics": face_stats,
            "processing_info": detections.get("video_info", {}),
            "processing_config": detections.get("processing_config", {})
        } 