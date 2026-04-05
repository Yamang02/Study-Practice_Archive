#!/usr/bin/env python3
"""
감정 분석을 위한 라벨링 시스템
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum


class EmotionLabel(Enum):
    """감정 라벨 열거형"""
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    FEAR = "fear"
    SURPRISE = "surprise"
    DISGUST = "disgust"
    NEUTRAL = "neutral"
    UNKNOWN = "unknown"


class QualityLabel(Enum):
    """이미지 품질 라벨"""
    EXCELLENT = "excellent"  # 감정 분석에 최적
    GOOD = "good"           # 감정 분석 가능
    FAIR = "fair"           # 감정 분석 어려움
    POOR = "poor"           # 감정 분석 불가


@dataclass
class ImageLabel:
    """개별 이미지 라벨 정보"""
    image_path: str
    person_id: str
    emotion: EmotionLabel = EmotionLabel.UNKNOWN
    quality: QualityLabel = QualityLabel.FAIR
    confidence: float = 0.0
    manual_verified: bool = False
    notes: str = ""
    labeled_by: str = ""
    labeled_at: str = ""
    updated_at: str = ""
    
    def __post_init__(self):
        if not self.labeled_at:
            self.labeled_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = self.labeled_at


@dataclass
class PersonEmotionProfile:
    """인물별 감정 프로필"""
    person_id: str
    person_name: str
    total_images: int = 0
    labeled_images: int = 0
    emotion_distribution: Dict[str, int] = None
    quality_distribution: Dict[str, int] = None
    average_confidence: float = 0.0
    last_updated: str = ""
    
    def __post_init__(self):
        if self.emotion_distribution is None:
            self.emotion_distribution = {e.value: 0 for e in EmotionLabel}
        if self.quality_distribution is None:
            self.quality_distribution = {q.value: 0 for q in QualityLabel}
        if not self.last_updated:
            self.last_updated = datetime.now().isoformat()


class LabelingSystem:
    """감정 분석을 위한 이미지 라벨링 시스템"""
    
    def __init__(self, base_dir: Path):
        """
        LabelingSystem 초기화
        
        Args:
            base_dir: 라벨링 데이터가 저장될 기본 디렉토리
        """
        self.base_dir = Path(base_dir)
        
        # 디렉토리 생성
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        # 데이터는 영화별로 관리 (초기화시에는 로드하지 않음)
        self.image_labels: Dict[str, ImageLabel] = {}
        self.person_profiles: Dict[str, PersonEmotionProfile] = {}
        self.current_movie_id: str = None
    
    def get_labels_file(self, movie_id: str) -> Path:
        """영화별 라벨 파일 경로 반환"""
        return self.base_dir / f"{movie_id}_image_labels.json"
    
    def get_profiles_file(self, movie_id: str) -> Path:
        """영화별 감정 프로필 파일 경로 반환"""
        return self.base_dir / f"{movie_id}_emotion_profiles.json"
    
    def load_labels(self, movie_id: str):
        """특정 영화의 이미지 라벨 데이터 로드"""
        self.current_movie_id = movie_id
        labels_file = self.get_labels_file(movie_id)
        
        if labels_file.exists():
            try:
                with open(labels_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for image_path, label_data in data.items():
                    # Enum 변환
                    label_data['emotion'] = EmotionLabel(label_data.get('emotion', 'unknown'))
                    label_data['quality'] = QualityLabel(label_data.get('quality', 'fair'))
                    
                    self.image_labels[image_path] = ImageLabel(**label_data)
                
                print(f"✅ 영화 {movie_id} 라벨 로드 완료: {len(self.image_labels)}개")
                
            except Exception as e:
                print(f"❌ 영화 {movie_id} 라벨 로드 실패: {e}")
                self.image_labels = {}
        else:
            print(f"📄 영화 {movie_id}의 새로운 라벨 파일 생성")
            self.image_labels = {}
    
    def load_profiles(self, movie_id: str):
        """특정 영화의 인물 감정 프로필 로드"""
        profiles_file = self.get_profiles_file(movie_id)
        
        if profiles_file.exists():
            try:
                with open(profiles_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for person_id, profile_data in data.items():
                    self.person_profiles[person_id] = PersonEmotionProfile(**profile_data)
                
                print(f"✅ 영화 {movie_id} 감정 프로필 로드 완료: {len(self.person_profiles)}명")
                
            except Exception as e:
                print(f"❌ 영화 {movie_id} 감정 프로필 로드 실패: {e}")
                self.person_profiles = {}
        else:
            print(f"📄 영화 {movie_id}의 새로운 감정 프로필 파일 생성")
            self.person_profiles = {}
    
    def save_labels(self, movie_id: str = None):
        """특정 영화의 이미지 라벨 데이터 저장"""
        if movie_id is None:
            movie_id = self.current_movie_id
        
        if movie_id is None:
            print("❌ movie_id가 설정되지 않았습니다.")
            return
        
        labels_file = self.get_labels_file(movie_id)
        
        try:
            data = {}
            for image_path, label in self.image_labels.items():
                label_dict = asdict(label)
                # Enum을 문자열로 변환
                label_dict['emotion'] = label.emotion.value
                label_dict['quality'] = label.quality.value
                data[image_path] = label_dict
            
            with open(labels_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print(f"💾 영화 {movie_id} 라벨 저장 완료: {len(data)}개")
            
        except Exception as e:
            print(f"❌ 영화 {movie_id} 라벨 저장 실패: {e}")
    
    def save_profiles(self, movie_id: str = None):
        """특정 영화의 인물 감정 프로필 저장"""
        if movie_id is None:
            movie_id = self.current_movie_id
        
        if movie_id is None:
            print("❌ movie_id가 설정되지 않았습니다.")
            return
        
        profiles_file = self.get_profiles_file(movie_id)
        
        try:
            data = {
                "movie_id": movie_id,
                "profiles": {
                    person_id: asdict(profile) 
                    for person_id, profile in self.person_profiles.items()
                }
            }
            
            with open(profiles_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print(f"💾 영화 {movie_id} 감정 프로필 저장 완료: {len(data['profiles'])}명")
            
        except Exception as e:
            print(f"❌ 영화 {movie_id} 감정 프로필 저장 실패: {e}")
    
    def add_image_label(self, image_path: str, person_id: str, 
                       emotion: EmotionLabel = EmotionLabel.UNKNOWN,
                       quality: QualityLabel = QualityLabel.FAIR,
                       confidence: float = 0.0,
                       manual_verified: bool = False,
                       notes: str = "",
                       labeled_by: str = "system") -> bool:
        """이미지에 라벨 추가/업데이트"""
        try:
            # 기존 라벨이 있으면 업데이트
            if image_path in self.image_labels:
                existing_label = self.image_labels[image_path]
                existing_label.emotion = emotion
                existing_label.quality = quality
                existing_label.confidence = confidence
                existing_label.manual_verified = manual_verified
                existing_label.notes = notes
                existing_label.labeled_by = labeled_by
                existing_label.updated_at = datetime.now().isoformat()
            else:
                # 새 라벨 생성
                self.image_labels[image_path] = ImageLabel(
                    image_path=image_path,
                    person_id=person_id,
                    emotion=emotion,
                    quality=quality,
                    confidence=confidence,
                    manual_verified=manual_verified,
                    notes=notes,
                    labeled_by=labeled_by
                )
            
            # 인물 프로필 업데이트
            self._update_person_profile(person_id)
            
            return True
            
        except Exception as e:
            print(f"❌ 라벨 추가 실패: {e}")
            return False
    
    def _update_person_profile(self, person_id: str):
        """인물 프로필 업데이트"""
        # 해당 인물의 모든 라벨 수집
        person_labels = [
            label for label in self.image_labels.values() 
            if label.person_id == person_id
        ]
        
        if not person_labels:
            return
        
        # 프로필 생성 또는 업데이트
        if person_id not in self.person_profiles:
            self.person_profiles[person_id] = PersonEmotionProfile(
                person_id=person_id,
                person_name=f"Person {person_id}"
            )
        
        profile = self.person_profiles[person_id]
        
        # 통계 계산
        profile.total_images = len(person_labels)
        profile.labeled_images = len([l for l in person_labels if l.emotion != EmotionLabel.UNKNOWN])
        
        # 감정 분포
        emotion_counts = {e.value: 0 for e in EmotionLabel}
        quality_counts = {q.value: 0 for q in QualityLabel}
        total_confidence = 0.0
        
        for label in person_labels:
            emotion_counts[label.emotion.value] += 1
            quality_counts[label.quality.value] += 1
            total_confidence += label.confidence
        
        profile.emotion_distribution = emotion_counts
        profile.quality_distribution = quality_counts
        profile.average_confidence = total_confidence / len(person_labels) if person_labels else 0.0
        profile.last_updated = datetime.now().isoformat()
    
    def get_image_label(self, image_path: str) -> Optional[ImageLabel]:
        """이미지 라벨 조회"""
        return self.image_labels.get(image_path)
    
    def get_person_profile(self, person_id: str) -> Optional[PersonEmotionProfile]:
        """인물 감정 프로필 조회"""
        return self.person_profiles.get(person_id)
    
    def get_unlabeled_images(self, person_id: str = None) -> List[str]:
        """라벨링되지 않은 이미지 목록"""
        unlabeled = []
        
        for image_path, label in self.image_labels.items():
            if label.emotion == EmotionLabel.UNKNOWN:
                if person_id is None or label.person_id == person_id:
                    unlabeled.append(image_path)
        
        return unlabeled
    
    def get_images_by_emotion(self, emotion: EmotionLabel, 
                             person_id: str = None,
                             min_quality: QualityLabel = QualityLabel.FAIR) -> List[ImageLabel]:
        """특정 감정의 이미지들 조회"""
        results = []
        
        for label in self.image_labels.values():
            if label.emotion == emotion:
                if person_id is None or label.person_id == person_id:
                    # 품질 필터
                    quality_order = [QualityLabel.POOR, QualityLabel.FAIR, QualityLabel.GOOD, QualityLabel.EXCELLENT]
                    if quality_order.index(label.quality) >= quality_order.index(min_quality):
                        results.append(label)
        
        return results
    
    def get_training_dataset(self, min_quality: QualityLabel = QualityLabel.GOOD,
                           exclude_unknown: bool = True) -> Dict[str, List[ImageLabel]]:
        """감정 분석 모델 훈련용 데이터셋 생성"""
        dataset = {emotion.value: [] for emotion in EmotionLabel}
        
        for label in self.image_labels.values():
            # 품질 필터
            quality_order = [QualityLabel.POOR, QualityLabel.FAIR, QualityLabel.GOOD, QualityLabel.EXCELLENT]
            if quality_order.index(label.quality) < quality_order.index(min_quality):
                continue
            
            # Unknown 제외 옵션
            if exclude_unknown and label.emotion == EmotionLabel.UNKNOWN:
                continue
            
            dataset[label.emotion.value].append(label)
        
        # 비어있는 감정 카테고리 제거
        dataset = {emotion: images for emotion, images in dataset.items() if images}
        
        return dataset
    
    def export_labels_for_annotation_tool(self, output_file: Path, 
                                         image_base_path: Path = None) -> bool:
        """외부 어노테이션 도구용 라벨 데이터 내보내기"""
        try:
            export_data = []
            
            for image_path, label in self.image_labels.items():
                # 상대 경로 변환
                if image_base_path:
                    try:
                        rel_path = Path(image_path).relative_to(image_base_path)
                        image_path = str(rel_path)
                    except ValueError:
                        pass  # 상대 경로 변환 실패 시 원본 경로 사용
                
                export_data.append({
                    "image_path": image_path,
                    "person_id": label.person_id,
                    "emotion": label.emotion.value,
                    "quality": label.quality.value,
                    "confidence": label.confidence,
                    "manual_verified": label.manual_verified,
                    "notes": label.notes
                })
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            print(f"📤 라벨 데이터 내보내기 완료: {output_file}")
            return True
            
        except Exception as e:
            print(f"❌ 라벨 데이터 내보내기 실패: {e}")
            return False
    
    def get_labeling_statistics(self) -> Dict[str, Any]:
        """라벨링 통계 정보"""
        if not self.image_labels:
            return {
                "total_images": 0,
                "labeled_images": 0,
                "labeling_progress": 0.0,
                "emotion_distribution": {},
                "quality_distribution": {},
                "person_count": 0
            }
        
        total_images = len(self.image_labels)
        labeled_images = len([l for l in self.image_labels.values() if l.emotion != EmotionLabel.UNKNOWN])
        
        # 감정 분포
        emotion_counts = {e.value: 0 for e in EmotionLabel}
        quality_counts = {q.value: 0 for q in QualityLabel}
        
        for label in self.image_labels.values():
            emotion_counts[label.emotion.value] += 1
            quality_counts[label.quality.value] += 1
        
        return {
            "total_images": total_images,
            "labeled_images": labeled_images,
            "labeling_progress": (labeled_images / total_images) * 100 if total_images > 0 else 0,
            "emotion_distribution": emotion_counts,
            "quality_distribution": quality_counts,
            "person_count": len(self.person_profiles),
            "average_confidence": sum(l.confidence for l in self.image_labels.values()) / total_images if total_images > 0 else 0
        }