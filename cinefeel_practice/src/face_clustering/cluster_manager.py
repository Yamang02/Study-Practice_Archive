#!/usr/bin/env python3
"""
얼굴 클러스터 관리 및 라벨링 시스템
"""

import json
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class PersonInfo:
    """인물 정보 데이터 클래스"""
    person_id: str
    name: str = "Unknown"
    cluster_id: int = -1
    image_count: int = 0
    representative_image: str = ""
    confidence_score: float = 0.0
    tags: List[str] = None
    created_at: str = ""
    updated_at: str = ""
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = self.created_at


class ClusterManager:
    """얼굴 클러스터 관리 클래스"""
    
    def __init__(self, base_dir: Path):
        """
        ClusterManager 초기화
        
        Args:
            base_dir: 클러스터 데이터가 저장될 기본 디렉토리
        """
        self.base_dir = Path(base_dir)
        self.clusters_dir = self.base_dir / "clusters"
        self.metadata_dir = self.base_dir / "metadata"
        
        # 디렉토리 생성
        self.clusters_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        
        # 메타데이터는 영화별로 관리 (초기화시에는 로드하지 않음)
        self.persons: Dict[str, PersonInfo] = {}
        self.cluster_mapping: Dict[int, str] = {}  # cluster_id -> person_id
        self.current_movie_id: str = None
        self.current_model_threshold: str = None  # 현재 사용 중인 모델_임계값
    
    def _get_model_threshold_suffix(self, model_name: str, similarity_threshold: float) -> str:
        """모델명과 임계값을 파일명에 사용할 수 있는 형태로 변환"""
        # 임계값을 문자열로 변환하고 소수점을 언더스코어로 변경
        threshold_str = str(similarity_threshold).replace('.', '_')
        return f"{model_name}_{threshold_str}"
    
    def get_metadata_file(self, movie_id: str, model_name: str = None, similarity_threshold: float = None) -> Path:
        """영화별 메타데이터 파일 경로 반환"""
        if model_name and similarity_threshold:
            suffix = self._get_model_threshold_suffix(model_name, similarity_threshold)
            return self.metadata_dir / f"{movie_id}_cluster_metadata_{suffix}.json"
        elif self.current_model_threshold:
            return self.metadata_dir / f"{movie_id}_cluster_metadata_{self.current_model_threshold}.json"
        else:
            return self.metadata_dir / f"{movie_id}_cluster_metadata.json"
    
    def load_metadata(self, movie_id: str, model_name: str = None, similarity_threshold: float = None):
        """특정 영화의 메타데이터 파일에서 인물 정보 로드"""
        self.current_movie_id = movie_id
        
        if model_name and similarity_threshold:
            self.current_model_threshold = self._get_model_threshold_suffix(model_name, similarity_threshold)
        
        metadata_file = self.get_metadata_file(movie_id, model_name, similarity_threshold)
        
        if metadata_file.exists():
            try:
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # PersonInfo 객체로 변환
                for person_id, info in data.get("persons", {}).items():
                    self.persons[person_id] = PersonInfo(**info)
                
                self.cluster_mapping = data.get("cluster_mapping", {})
                # 문자열 키를 정수로 변환
                self.cluster_mapping = {int(k): v for k, v in self.cluster_mapping.items()}
                
                model_info = f" ({self.current_model_threshold})" if self.current_model_threshold else ""
                print(f"✅ 영화 {movie_id}{model_info} 메타데이터 로드 완료: {len(self.persons)}명의 인물 정보")
                
            except Exception as e:
                print(f"❌ 영화 {movie_id} 메타데이터 로드 실패: {e}")
                self.persons = {}
                self.cluster_mapping = {}
        else:
            model_info = f" ({self.current_model_threshold})" if self.current_model_threshold else ""
            print(f"📄 영화 {movie_id}{model_info}의 새로운 메타데이터 파일 생성")
            self.persons = {}
            self.cluster_mapping = {}
    
    def save_metadata(self, movie_id: str = None, model_name: str = None, similarity_threshold: float = None):
        """특정 영화의 메타데이터를 파일에 저장"""
        if movie_id is None:
            movie_id = self.current_movie_id
        
        if movie_id is None:
            print("❌ movie_id가 설정되지 않았습니다.")
            return
        
        if model_name and similarity_threshold:
            self.current_model_threshold = self._get_model_threshold_suffix(model_name, similarity_threshold)
        
        metadata_file = self.get_metadata_file(movie_id, model_name, similarity_threshold)
        
        # 저장할 데이터 구성
        data = {
            "movie_id": movie_id,
            "model_threshold": self.current_model_threshold,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "persons": {},
            "cluster_mapping": self.cluster_mapping
        }
        
        # PersonInfo 객체를 딕셔너리로 변환
        for person_id, person_info in self.persons.items():
            data["persons"][person_id] = {
                "person_id": person_info.person_id,
                "name": person_info.name,
                "cluster_id": person_info.cluster_id,
                "image_count": person_info.image_count,
                "representative_image": person_info.representative_image,
                "confidence_score": person_info.confidence_score,
                "tags": person_info.tags,
                "created_at": person_info.created_at,
                "updated_at": person_info.updated_at
            }
        
        try:
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            model_info = f" ({self.current_model_threshold})" if self.current_model_threshold else ""
            print(f"💾 영화 {movie_id}{model_info} 메타데이터 저장 완료")
            
        except Exception as e:
            print(f"❌ 영화 {movie_id} 메타데이터 저장 실패: {e}")
    
    def import_classification_results(self, classification_results: Dict[str, Any], 
                                    source_dir: Path, model_name: str = None, similarity_threshold: float = None) -> Dict[str, str]:
        """
        FaceClassifier 결과를 ClusterManager로 가져오기
        
        Args:
            classification_results: FaceClassifier.classify_faces_from_directory() 결과
            source_dir: 분류된 이미지들이 있는 디렉토리
            model_name: 사용된 모델명 (선택사항)
            similarity_threshold: 사용된 임계값 (선택사항)
            
        Returns:
            {cluster_id: person_id} 매핑 딕셔너리
        """
        print("📥 분류 결과 가져오기 시작...")
        
        if not self.current_movie_id:
            print("❌ movie_id가 설정되지 않았습니다.")
            return {}
        
        # 모델과 임계값 정보 설정
        if model_name and similarity_threshold:
            self.current_model_threshold = self._get_model_threshold_suffix(model_name, similarity_threshold)
        elif "classification_info" in classification_results:
            info = classification_results["classification_info"]
            self.current_model_threshold = self._get_model_threshold_suffix(
                info.get("model_name", "Unknown"), 
                info.get("similarity_threshold", 0.6)
            )
        
        imported_persons = {}
        
        for cluster_key, cluster_info in classification_results["clusters"].items():
            cluster_id = cluster_info["cluster_id"]
            
            if cluster_id == -1:  # 미분류 클러스터는 건너뛰기
                continue
            
            # FaceClassifier가 생성한 디렉토리명을 그대로 사용
            person_id = cluster_key  # "person_000", "person_001" 등
            
            # PersonInfo 생성
            person_info = PersonInfo(
                person_id=person_id,
                name=f"Person {cluster_id}",
                cluster_id=cluster_id,
                image_count=cluster_info["image_count"],
                representative_image=cluster_info["representative_image"] or "",
                confidence_score=self._calculate_cluster_confidence(
                    cluster_info["images"], 
                    classification_results["image_metadata"]
                )
            )
            
            # FaceClassifier가 이미 생성한 디렉토리를 그대로 사용
            # 추가 디렉토리 생성이나 파일 복사 작업 없음
            
            # 메타데이터 업데이트
            self.persons[person_id] = person_info
            self.cluster_mapping[cluster_id] = person_id
            imported_persons[cluster_key] = person_id
            
            print(f"📂 {person_info.name}: {person_info.image_count}개 이미지")
        
        # 메타데이터 저장
        self.save_metadata()
        
        model_info = f" ({self.current_model_threshold})" if self.current_model_threshold else ""
        print(f"✅ 가져오기 완료: {len(imported_persons)}명의 인물{model_info}")
        
        # 중복 디렉토리 정리 (4자리 패딩 디렉토리 제거)
        self._cleanup_duplicate_directories()
        
        return imported_persons
    
    def _calculate_cluster_confidence(self, image_names: List[str], 
                                    image_metadata: Dict[str, Any]) -> float:
        """클러스터의 신뢰도 계산"""
        if not image_names:
            return 0.0
        
        # 클러스터 내 이미지들 간의 평균 유사도 계산
        total_similarity = 0.0
        comparison_count = 0
        
        for image_name in image_names:
            if image_name in image_metadata:
                similarities = image_metadata[image_name].get("similarity_scores", {})
                
                # 같은 클러스터 내 다른 이미지들과의 유사도만 고려
                for other_image, similarity in similarities.items():
                    if other_image in image_names:
                        total_similarity += similarity
                        comparison_count += 1
        
        if comparison_count == 0:
            return 0.5  # 기본값
        
        return total_similarity / comparison_count
    
    def _cleanup_duplicate_directories(self):
        """중복 디렉토리 정리 (이전 3자리 패딩 디렉토리를 4자리로 변환)"""
        if not self.current_movie_id:
            return
        
        # 모델_임계값 폴더를 고려한 경로 설정
        if self.current_model_threshold:
            movie_cluster_dir = self.clusters_dir / self.current_movie_id / self.current_model_threshold
        else:
            movie_cluster_dir = self.clusters_dir / self.current_movie_id
        
        if not movie_cluster_dir.exists():
            return
        
        converted_count = 0
        for person_dir in movie_cluster_dir.iterdir():
            if person_dir.is_dir() and person_dir.name.startswith("person_"):
                # 3자리 패딩 디렉토리 확인 (person_000, person_001 등) - 이전 버전 호환성
                if len(person_dir.name) == 8 and person_dir.name[7:].isdigit():
                    try:
                        # 3자리 패딩을 4자리 패딩으로 변환
                        old_id = int(person_dir.name[7:])
                        new_dir_name = f"person_{old_id:04d}"
                        new_dir = movie_cluster_dir / new_dir_name
                        
                        if not new_dir.exists():
                            # 디렉토리 이름 변경
                            person_dir.rename(new_dir)
                            converted_count += 1
                            print(f"🔄 디렉토리 변환: {person_dir.name} -> {new_dir_name}")
                        else:
                            # 이미 4자리 디렉토리가 있으면 파일들을 이동
                            for img_file in person_dir.glob("*.jpg"):
                                dst_file = new_dir / img_file.name
                                if not dst_file.exists():  # 중복 방지
                                    shutil.move(str(img_file), str(dst_file))
                            
                            # 빈 디렉토리 제거
                            if not any(person_dir.iterdir()):
                                person_dir.rmdir()
                                converted_count += 1
                                print(f"🗑️  중복 디렉토리 제거: {person_dir.name}")
                        
                    except Exception as e:
                        print(f"⚠️  디렉토리 변환 중 오류: {person_dir.name} - {e}")
        
        if converted_count > 0:
            print(f"✅ 디렉토리 변환 완료: {converted_count}개 처리")
    
    def get_person_info(self, person_id: str) -> Optional[PersonInfo]:
        """인물 정보 조회"""
        return self.persons.get(person_id)
    
    def update_person_name(self, person_id: str, name: str) -> bool:
        """인물 이름 업데이트"""
        if person_id in self.persons:
            self.persons[person_id].name = name
            self.persons[person_id].updated_at = datetime.now().isoformat()
            self.save_metadata()
            print(f"✅ 이름 업데이트: {person_id} -> {name}")
            return True
        return False
    
    def add_person_tag(self, person_id: str, tag: str) -> bool:
        """인물에 태그 추가"""
        if person_id in self.persons:
            if tag not in self.persons[person_id].tags:
                self.persons[person_id].tags.append(tag)
                self.persons[person_id].updated_at = datetime.now().isoformat()
                self.save_metadata()
                print(f"🏷️  태그 추가: {person_id} -> {tag}")
                return True
        return False
    
    def remove_person_tag(self, person_id: str, tag: str) -> bool:
        """인물에서 태그 제거"""
        if person_id in self.persons:
            if tag in self.persons[person_id].tags:
                self.persons[person_id].tags.remove(tag)
                self.persons[person_id].updated_at = datetime.now().isoformat()
                self.save_metadata()
                print(f"🗑️  태그 제거: {person_id} -> {tag}")
                return True
        return False
    
    def merge_persons(self, source_person_ids: List[str], target_person_id: str) -> bool:
        """여러 인물을 하나의 타겟 인물로 병합 (같은 사람으로 판단된 경우)"""
        if isinstance(source_person_ids, str):
            source_person_ids = [source_person_ids]  # 단일 인물도 리스트로 변환
        
        print(f"🔄 다중 병합 시작: {len(source_person_ids)}개 인물 -> {target_person_id}")
        
        # 1. 입력 검증
        for source_id in source_person_ids:
            if source_id not in self.persons:
                print(f"❌ 소스 인물을 찾을 수 없습니다: {source_id}")
                print(f"   사용 가능한 인물: {list(self.persons.keys())}")
                return False
        
        if target_person_id not in self.persons:
            print(f"❌ 타겟 인물을 찾을 수 없습니다: {target_person_id}")
            print(f"   사용 가능한 인물: {list(self.persons.keys())}")
            return False
        
        # 타겟이 소스 목록에 포함되어 있는지 확인
        if target_person_id in source_person_ids:
            print("❌ 타겟 인물이 소스 목록에 포함되어 있습니다.")
            return False
        
        if not self.current_movie_id:
            print("❌ movie_id가 설정되지 않았습니다.")
            return False
        
        try:
            target_info = self.persons[target_person_id]
            total_source_images = 0
            
            print(f"📊 병합 정보:")
            for source_id in source_person_ids:
                source_info = self.persons[source_id]
                total_source_images += source_info.image_count
                print(f"   소스: {source_info.name} ({source_info.image_count}개 이미지)")
            print(f"   타겟: {target_info.name} ({target_info.image_count}개 이미지)")
            print(f"   예상 결과: {target_info.name} ({target_info.image_count + total_source_images}개 이미지)")
            
            # 2. 각 소스 인물에 대해 병합 수행
            # 모델_임계값 폴더를 고려한 경로 설정
            if self.current_model_threshold:
                movie_cluster_dir = self.clusters_dir / self.current_movie_id / self.current_model_threshold
            else:
                movie_cluster_dir = self.clusters_dir / self.current_movie_id
            
            target_dir = movie_cluster_dir / target_person_id
            
            total_moved = 0
            total_skipped = 0
            total_removed = 0
            
            for source_person_id in source_person_ids:
                source_info = self.persons[source_person_id]
                source_dir = movie_cluster_dir / source_person_id
                
                print(f"\n🔄 {source_person_id} 병합 중...")
                
                if not source_dir.exists():
                    print(f"  ⚠️  소스 디렉토리가 존재하지 않습니다: {source_dir}")
                    print("     메타데이터만 병합을 진행합니다.")
                else:
                    # 3. 파일 이동
                    moved_count = 0
                    skipped_count = 0
                    
                    # 타겟 디렉토리 생성 (없는 경우)
                    target_dir.mkdir(parents=True, exist_ok=True)
                    
                    for img_file in source_dir.glob("*.jpg"):
                        dst_file = target_dir / img_file.name
                        
                        if dst_file.exists():
                            print(f"    ⚠️  파일 중복, 건너뜀: {img_file.name}")
                            skipped_count += 1
                            # 중복 파일 삭제 (소스에서)
                            img_file.unlink()
                        else:
                            try:
                                shutil.move(str(img_file), str(dst_file))
                                moved_count += 1
                            except Exception as e:
                                print(f"    ❌ 파일 이동 실패: {img_file.name} - {e}")
                                return False
                    
                    print(f"    📁 파일 이동 완료: {moved_count}개 이동, {skipped_count}개 건너뜀")
                    total_moved += moved_count
                    total_skipped += skipped_count
                    
                    # 소스 디렉토리 제거 (비어있는 경우)
                    if source_dir.exists() and not any(source_dir.iterdir()):
                        source_dir.rmdir()
                        print(f"    🗑️  빈 소스 디렉토리 제거: {source_person_id}")
                        total_removed += 1
                
                # 4. 메타데이터 업데이트
                target_info.image_count += source_info.image_count
                target_info.tags.extend(tag for tag in source_info.tags if tag not in target_info.tags)
                
                # 소스 인물 정보 제거
                del self.persons[source_person_id]
                
                # 클러스터 매핑 업데이트
                for cluster_id, person_id in list(self.cluster_mapping.items()):
                    if person_id == source_person_id:
                        self.cluster_mapping[cluster_id] = target_person_id
            
            target_info.updated_at = datetime.now().isoformat()
            
            # 5. 메타데이터 저장
            self.save_metadata()
            
            print(f"\n✅ 다중 인물 병합 완료!")
            print(f"   총 처리: {len(source_person_ids)}개 인물")
            print(f"   파일 이동: {total_moved}개")
            print(f"   파일 건너뜀: {total_skipped}개")
            print(f"   디렉토리 제거: {total_removed}개")
            
            return True
            
        except Exception as e:
            print(f"❌ 병합 중 오류 발생: {e}")
            return False
    
    def list_persons(self) -> List[PersonInfo]:
        """모든 인물 정보 반환"""
        return list(self.persons.values())
    
    def search_persons(self, query: str) -> List[PersonInfo]:
        """이름 또는 태그로 인물 검색"""
        results = []
        query_lower = query.lower()
        
        for person_info in self.persons.values():
            # 이름 검색
            if query_lower in person_info.name.lower():
                results.append(person_info)
                continue
            
            # 태그 검색
            for tag in person_info.tags:
                if query_lower in tag.lower():
                    results.append(person_info)
                    break
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """클러스터 통계 정보 반환"""
        if not self.persons:
            return {
                "total_persons": 0,
                "total_images": 0,
                "average_images_per_person": 0,
                "largest_cluster_size": 0,
                "confidence_distribution": {}
            }
        
        total_images = sum(p.image_count for p in self.persons.values())
        image_counts = [p.image_count for p in self.persons.values()]
        confidences = [p.confidence_score for p in self.persons.values()]
        
        # 신뢰도 분포
        confidence_ranges = {
            "high (0.8-1.0)": len([c for c in confidences if c >= 0.8]),
            "medium (0.6-0.8)": len([c for c in confidences if 0.6 <= c < 0.8]),
            "low (0.0-0.6)": len([c for c in confidences if c < 0.6])
        }
        
        return {
            "total_persons": len(self.persons),
            "total_images": total_images,
            "average_images_per_person": total_images / len(self.persons),
            "largest_cluster_size": max(image_counts) if image_counts else 0,
            "smallest_cluster_size": min(image_counts) if image_counts else 0,
            "confidence_distribution": confidence_ranges,
            "average_confidence": sum(confidences) / len(confidences) if confidences else 0
        }
    
    def debug_merge_status(self, source_person_ids: List[str], target_person_id: str) -> Dict[str, Any]:
        """병합 전 상태를 디버깅하기 위한 정보 반환"""
        if isinstance(source_person_ids, str):
            source_person_ids = [source_person_ids]
        
        debug_info = {
            "source_exists": [source_id in self.persons for source_id in source_person_ids],
            "target_exists": target_person_id in self.persons,
            "current_movie_id": self.current_movie_id,
            "available_persons": list(self.persons.keys()),
            "source_infos": [],
            "target_info": None,
            "source_dir_exists": [],
            "target_dir_exists": False,
            "source_file_counts": [],
            "target_file_count": 0
        }
        
        # 소스 인물들 정보 수집
        for source_id in source_person_ids:
            if source_id in self.persons:
                debug_info["source_infos"].append({
                    "person_id": self.persons[source_id].person_id,
                    "name": self.persons[source_id].name,
                    "image_count": self.persons[source_id].image_count,
                    "cluster_id": self.persons[source_id].cluster_id
                })
            else:
                debug_info["source_infos"].append(None)
        
        if debug_info["target_exists"]:
            debug_info["target_info"] = {
                "person_id": self.persons[target_person_id].person_id,
                "name": self.persons[target_person_id].name,
                "image_count": self.persons[target_person_id].image_count,
                "cluster_id": self.persons[target_person_id].cluster_id
            }
        
        # 디렉토리 상태 확인
        if self.current_movie_id:
            movie_cluster_dir = self.clusters_dir / self.current_movie_id
            target_dir = movie_cluster_dir / target_person_id
            debug_info["target_dir_exists"] = target_dir.exists()
            
            if target_dir.exists():
                debug_info["target_file_count"] = len(list(target_dir.glob("*.jpg")))
            
            # 소스 디렉토리들 상태 확인
            for source_id in source_person_ids:
                source_dir = movie_cluster_dir / source_id
                debug_info["source_dir_exists"].append(source_dir.exists())
                
                if source_dir.exists():
                    debug_info["source_file_counts"].append(len(list(source_dir.glob("*.jpg"))))
                else:
                    debug_info["source_file_counts"].append(0)
        
        return debug_info