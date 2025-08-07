#!/usr/bin/env python3
"""
Deepface 기반 인물 분류 및 라벨링 CLI
"""

import argparse
import sys
from pathlib import Path
from typing import List, Dict, Any

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.face_clustering import FaceClassifier, ClusterManager, LabelingSystem
from src.face_clustering.labeling_system import EmotionLabel, QualityLabel
from src.source_collector.movie_manager import MovieManager


class FaceClusteringCLI:
    """인물 분류 및 라벨링 CLI 클래스"""
    
    def __init__(self):
        self.movie_manager = MovieManager()
        # face_clustering 모듈 내부의 result 디렉토리 사용
        self.base_dir = Path(__file__).parent / "src" / "face_clustering" / "result"
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        # 컴포넌트 초기화
        self.face_classifier = None
        self.cluster_manager = ClusterManager(self.base_dir)
        self.labeling_system = LabelingSystem(self.base_dir / "labels")
    
    def show_banner(self):
        """CLI 배너 출력"""
        print("=" * 70)
        print("🎭 CineFeel Face Clustering & Labeling System")
        print("=" * 70)
        print()
    
    def list_available_deepface_data(self) -> List[Dict[str, Any]]:
        """사용 가능한 deepface 데이터 목록 (모델별 최적화 지원)"""
        print("📂 사용 가능한 Deepface 데이터:")
        print("-" * 50)
        
        # object_detection 결과에서 데이터 찾기
        detection_base = Path(__file__).parent / "src" / "object_detection" / "result" / "img"
        
        available_data = []
        
        if detection_base.exists():
            for movie_dir in detection_base.iterdir():
                if movie_dir.is_dir():
                    movie_id = movie_dir.name
                    
                    # 1. 모델별 최적화된 데이터 검색 (ready/Facenet512, ready/ArcFace 등)
                    ready_dir = movie_dir / "ready"
                    if ready_dir.exists():
                        for model_dir in ready_dir.iterdir():
                            if model_dir.is_dir():
                                image_count = len(list(model_dir.glob("*.jpg")))
                                if image_count > 0:
                                    available_data.append({
                                        "path": model_dir,
                                        "movie_id": movie_id,
                                        "model_name": model_dir.name,
                                        "type": "model_optimized",
                                        "image_count": image_count
                                    })
                                    print(f"📁 {movie_id}/ready/{model_dir.name}: {image_count}개 얼굴 이미지 (최적화됨)")
                    
                    # 2. 기존 deepface_ready 데이터 검색
                    deepface_dir = movie_dir / "deepface_ready"
                    if deepface_dir.exists():
                        image_count = len(list(deepface_dir.glob("*.jpg")))
                        if image_count > 0:
                            available_data.append({
                                "path": deepface_dir,
                                "movie_id": movie_id,
                                "model_name": "deepface",
                                "type": "legacy",
                                "image_count": image_count
                            })
                            print(f"📁 {movie_id}/deepface_ready: {image_count}개 얼굴 이미지 (기본)")
        
        # 데이터 정렬: 모델별 최적화된 데이터를 먼저, 그 다음 영화 ID 순으로
        available_data.sort(key=lambda x: (x["type"] == "legacy", x["movie_id"], x["model_name"]))
        
        if not available_data:
            print("❌ 사용 가능한 Deepface 데이터가 없습니다.")
            print("   먼저 object_detection CLI를 실행하여 얼굴을 추출하세요.")
        else:
            print(f"\n💡 총 {len(available_data)}개의 데이터셋을 찾았습니다.")
            print("   모델별 최적화된 데이터를 사용하면 더 나은 결과를 얻을 수 있습니다.")
        
        return available_data
    
    def select_deepface_data(self) -> Dict[str, Any]:
        """Deepface 데이터 선택"""
        available_data = self.list_available_deepface_data()
        if not available_data:
            return None
        
        while True:
            try:
                choice = input(f"\n선택할 데이터 번호를 입력하세요 (1-{len(available_data)}): ").strip()
                if not choice:
                    print("❌ 번호를 입력해주세요.")
                    continue
                
                index = int(choice) - 1
                if 0 <= index < len(available_data):
                    selected_data = available_data[index]
                    print(f"✅ 선택된 데이터: {selected_data['movie_id']} ({selected_data['model_name']})")
                    return selected_data
                else:
                    print(f"❌ 1-{len(available_data)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
    
    def configure_face_classifier(self, auto_model: str = None):
        """FaceClassifier 설정"""
        print("\n⚙️  Deepface 모델 설정:")
        print("-" * 30)
        
        # object_detection 설정에서 지원하는 모델 가져오기
        try:
            from src.object_detection.config import DetectionConfig
            detection_config = DetectionConfig()
            supported_models = detection_config.get_supported_models()
        except ImportError:
            # fallback: 기본 모델 목록
            supported_models = ["Facenet512", "ArcFace", "OpenFace", "DeepFace", "Facenet", "Dlib", "SFace"]
        
        metrics = ["cosine", "euclidean", "euclidean_l2"]
        
        # 자동 모델 매칭
        if auto_model and auto_model in supported_models:
            print(f"🎯 자동 모델 매칭: {auto_model}")
            selected_model = auto_model
        else:
            # 모델 선택
            print("\n사용할 얼굴 인식 모델을 선택하세요:")
            for i, model in enumerate(supported_models, 1):
                try:
                    description = detection_config.get_model_description(model)
                    print(f"{i}. {model} - {description}")
                except:
                    print(f"{i}. {model}")
            
            while True:
                try:
                    choice = input(f"선택 (1-{len(supported_models)}, 기본값: 1): ").strip()
                    if not choice:
                        choice = "1"
                    
                    model_idx = int(choice) - 1
                    if 0 <= model_idx < len(supported_models):
                        selected_model = supported_models[model_idx]
                        break
                    else:
                        print(f"❌ 1-{len(supported_models)} 사이의 번호를 입력해주세요.")
                except ValueError:
                    print("❌ 올바른 숫자를 입력해주세요.")
        
        # 거리 메트릭 선택
        print("\n거리 측정 방식을 선택하세요:")
        for i, metric in enumerate(metrics, 1):
            print(f"{i}. {metric}")
        
        while True:
            try:
                choice = input(f"선택 (1-{len(metrics)}, 기본값: 1): ").strip()
                if not choice:
                    choice = "1"
                
                metric_idx = int(choice) - 1
                if 0 <= metric_idx < len(metrics):
                    selected_metric = metrics[metric_idx]
                    break
                else:
                    print(f"❌ 1-{len(metrics)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
        
        # 유사도 임계값 (모델별 기본값 사용)
        try:
            model_config = detection_config.get_model_config(selected_model)
            default_threshold = model_config.get("similarity_threshold", 0.6)
        except:
            default_threshold = 0.6
        
        while True:
            try:
                threshold_input = input(f"유사도 임계값 (0.0-1.0, 기본값: {default_threshold}): ").strip()
                if not threshold_input:
                    threshold = default_threshold
                    break
                
                threshold = float(threshold_input)
                if 0.0 <= threshold <= 1.0:
                    break
                else:
                    print("❌ 0.0-1.0 사이의 값을 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
        
        # FaceClassifier 초기화
        self.face_classifier = FaceClassifier(
            model_name=selected_model,
            distance_metric=selected_metric,
            similarity_threshold=threshold
        )
        
        print(f"✅ 설정 완료:")
        print(f"  - 모델: {selected_model}")
        print(f"  - 거리 메트릭: {selected_metric}")
        print(f"  - 유사도 임계값: {threshold}")
        
        # 모델별 권장사항 표시
        try:
            model_config = detection_config.get_model_config(selected_model)
            print(f"  - 권장 이미지 크기: {model_config.get('recommended_size', 'N/A')}")
            print(f"  - 모델 설명: {model_config.get('description', 'N/A')}")
        except:
            pass
    
    def run_face_classification(self):
        """얼굴 분류 실행"""
        print("\n🔍 인물 분류 시작")
        print("=" * 50)
        
        # 1. 데이터 선택
        deepface_data = self.select_deepface_data()
        if not deepface_data:
            return
        
        # 2. 모델 설정 (자동 매칭 또는 수동 선택)
        selected_model = deepface_data["model_name"]
        
        if self.face_classifier is None:
            # 자동 모델 매칭 시도
            if selected_model != "deepface":
                print(f"🎯 자동 모델 매칭: {selected_model} 모델용 데이터가 선택되었습니다.")
                self.configure_face_classifier(auto_model=selected_model)
            else:
                # 기존 deepface_ready 데이터인 경우 수동 선택
                self.configure_face_classifier()
        
        # 3. 모델 일치성 확인
        classifier_model = self.face_classifier.model_name
        
        if selected_model != "deepface" and selected_model != classifier_model:
            print(f"\n⚠️  경고: 선택된 데이터는 {selected_model} 모델용이지만, 분류기는 {classifier_model} 모델을 사용합니다.")
            print("   최적의 결과를 위해 동일한 모델을 사용하는 것을 권장합니다.")
            
            choice = input("계속 진행하시겠습니까? (y/N): ").strip().lower()
            if choice not in ['y', 'yes']:
                print("❌ 분류를 취소했습니다.")
                return
        
        # 4. 분류 실행
        try:
            print(f"\n🚀 분류 실행 중: {deepface_data['movie_id']} ({selected_model})")
            
            # 출력 디렉토리 설정 - face_clustering 모듈의 result/clusters 디렉토리 사용
            movie_id = deepface_data["movie_id"]
            output_dir = Path(__file__).parent / "src" / "face_clustering" / "result" / "clusters" / f"{movie_id}"
            
            # 분류 실행
            results = self.face_classifier.classify_faces_from_directory(
                face_dir=deepface_data["path"],
                output_dir=output_dir
            )
            
            # movie_id별 메타데이터 로드 (모델 정보 포함)
            print(f"\n📥 영화 {movie_id} 메타데이터 로드...")
            self.cluster_manager.load_metadata(movie_id)
            self.labeling_system.load_labels(movie_id)
            self.labeling_system.load_profiles(movie_id)
            
            # 결과를 ClusterManager로 가져오기 (모델 정보 전달)
            print("\n📥 클러스터 매니저로 결과 가져오기...")
            imported = self.cluster_manager.import_classification_results(
                results, 
                output_dir,
                model_name=self.face_classifier.model_name,
                similarity_threshold=self.face_classifier.similarity_threshold
            )
            
            # movie_id별 메타데이터 저장
            print(f"\n💾 영화 {movie_id} 메타데이터 저장...")
            self.cluster_manager.save_metadata(movie_id)
            
            print(f"\n✅ 분류 완료!")
            print(f"  - 총 인물: {len(imported)}명")
            print(f"  - 결과 위치: {output_dir}")
            print(f"  - 메타데이터: {self.cluster_manager.get_metadata_file(movie_id)}")
            
            # 통계 출력
            stats = self.cluster_manager.get_statistics()
            print(f"\n📊 통계:")
            print(f"  - 총 이미지: {stats['total_images']}개")
            print(f"  - 평균 이미지/인물: {stats['average_images_per_person']:.1f}개")
            print(f"  - 가장 큰 클러스터: {stats['largest_cluster_size']}개")
            
        except Exception as e:
            print(f"❌ 분류 실행 중 오류 발생: {e}")
    
    def select_movie_for_management(self) -> str:
        """클러스터 관리를 위한 영화 선택"""
        print("\n🎬 클러스터 관리할 영화 선택")
        print("-" * 40)
        
        # 사용 가능한 영화 목록 찾기
        clusters_base = self.base_dir / "clusters"
        available_movies = []
        
        if clusters_base.exists():
            for movie_dir in clusters_base.iterdir():
                if movie_dir.is_dir():
                    # 모델_임계값 폴더들 확인
                    model_threshold_dirs = []
                    for subdir in movie_dir.iterdir():
                        if subdir.is_dir() and '_' in subdir.name:
                            # 모델_임계값 형태인지 확인 (예: Facenet512_0_6)
                            parts = subdir.name.split('_')
                            if len(parts) >= 2:
                                try:
                                    # 마지막 부분이 숫자인지 확인
                                    float(parts[-1].replace('_', '.'))
                                    person_count = len([d for d in subdir.iterdir() if d.is_dir() and d.name.startswith("person_")])
                                    if person_count > 0:
                                        model_threshold_dirs.append((subdir.name, person_count))
                                except ValueError:
                                    continue
                    
                    if model_threshold_dirs:
                        available_movies.append((movie_dir.name, model_threshold_dirs))
        
        if not available_movies:
            print("❌ 관리할 수 있는 클러스터가 없습니다.")
            print("   먼저 인물 분류를 실행하세요.")
            return None
        
        print("📂 사용 가능한 영화:")
        for i, (movie_id, model_dirs) in enumerate(available_movies, 1):
            print(f"{i}. {movie_id}:")
            for model_name, person_count in model_dirs:
                print(f"   - {model_name}: {person_count}명의 인물")
        
        while True:
            try:
                choice = input(f"\n선택할 영화 번호 (1-{len(available_movies)}): ").strip()
                if not choice:
                    return None
                
                index = int(choice) - 1
                if 0 <= index < len(available_movies):
                    selected_movie = available_movies[index][0]
                    print(f"✅ 선택된 영화: {selected_movie}")
                    return selected_movie
                else:
                    print(f"❌ 1-{len(available_movies)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")

    def manage_clusters(self):
        """클러스터 관리"""
        # 1. 영화 선택
        movie_id = self.select_movie_for_management()
        if not movie_id:
            return
        
        # 2. 모델_임계값 선택
        model_threshold = self.select_model_threshold_for_management(movie_id)
        if not model_threshold:
            return
        
        # 3. 메타데이터 로드
        print(f"\n📥 영화 {movie_id} ({model_threshold}) 메타데이터 로드...")
        self.cluster_manager.load_metadata(movie_id)
        self.labeling_system.load_labels(movie_id)
        self.labeling_system.load_profiles(movie_id)
        
        # 4. 관리 메뉴 실행
        self._show_management_menu()
    
    def select_model_threshold_for_management(self, movie_id: str) -> str:
        """특정 영화의 모델_임계값 선택"""
        print(f"\n🔧 {movie_id}의 모델_임계값 선택")
        print("-" * 40)
        
        movie_dir = self.base_dir / "clusters" / movie_id
        available_models = []
        
        if movie_dir.exists():
            for subdir in movie_dir.iterdir():
                if subdir.is_dir() and '_' in subdir.name:
                    parts = subdir.name.split('_')
                    if len(parts) >= 2:
                        try:
                            float(parts[-1].replace('_', '.'))
                            person_count = len([d for d in subdir.iterdir() if d.is_dir() and d.name.startswith("person_")])
                            if person_count > 0:
                                available_models.append((subdir.name, person_count))
                        except ValueError:
                            continue
        
        if not available_models:
            print("❌ 사용 가능한 모델_임계값이 없습니다.")
            return None
        
        print("📂 사용 가능한 모델_임계값:")
        for i, (model_name, person_count) in enumerate(available_models, 1):
            print(f"{i}. {model_name}: {person_count}명의 인물")
        
        while True:
            try:
                choice = input(f"\n선택할 모델_임계값 번호 (1-{len(available_models)}): ").strip()
                if not choice:
                    return None
                
                index = int(choice) - 1
                if 0 <= index < len(available_models):
                    selected_model = available_models[index][0]
                    print(f"✅ 선택된 모델_임계값: {selected_model}")
                    return selected_model
                else:
                    print(f"❌ 1-{len(available_models)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")

    def _show_management_menu(self):
        """클러스터 관리 메뉴 표시"""
        while True:
            print(f"\n👥 인물 클러스터 관리 - {self.cluster_manager.current_movie_id}")
            if self.cluster_manager.current_model_threshold:
                print(f"모델: {self.cluster_manager.current_model_threshold}")
            print("-" * 50)
            print("1. 인물 목록 보기")
            print("2. 인물 이름 변경")
            print("3. 인물 태그 관리")
            print("4. 인물 병합")
            print("5. 통계 보기")
            print("6. 병합 디버깅")
            print("7. 다른 영화 선택")
            print("0. 뒤로 가기")
            
            choice = input("\n선택 (0-7): ").strip()
            
            if choice == "0":
                break
            elif choice == "1":
                self._show_person_list()
            elif choice == "2":
                self._change_person_name()
            elif choice == "3":
                self._manage_person_tags()
            elif choice == "4":
                self._merge_persons()
            elif choice == "5":
                self._show_cluster_statistics()
            elif choice == "6":
                self._debug_merge()
            elif choice == "7":
                # 다른 영화 선택
                new_movie_id = self.select_movie_for_management()
                if new_movie_id:
                    movie_id = new_movie_id
                    model_threshold = self.select_model_threshold_for_management(movie_id)
                    if model_threshold:
                        print(f"\n📥 영화 {movie_id} ({model_threshold}) 데이터 로드 중...")
                        self.cluster_manager.load_metadata(movie_id)
                        self.labeling_system.load_labels(movie_id)
                        self.labeling_system.load_profiles(movie_id)
            else:
                print("❌ 올바른 번호를 입력해주세요.")

    def _show_person_list(self):
        """인물 목록 표시"""
        persons = self.cluster_manager.list_persons()
        if not persons:
            print("❌ 등록된 인물이 없습니다.")
            return
        
        print(f"\n👥 등록된 인물 ({len(persons)}명):")
        print("-" * 60)
        
        for person in sorted(persons, key=lambda p: p.person_id):
            tags_str = f"[{', '.join(person.tags)}]" if person.tags else ""
            print(f"ID: {person.person_id}")
            print(f"이름: {person.name}")
            print(f"이미지: {person.image_count}개")
            print(f"신뢰도: {person.confidence_score:.3f}")
            if tags_str:
                print(f"태그: {tags_str}")
            print("-" * 30)
    
    def _change_person_name(self):
        """인물 이름 변경"""
        person_id = input("이름을 변경할 인물 ID: ").strip()
        if not person_id:
            return
        
        person_info = self.cluster_manager.get_person_info(person_id)
        if not person_info:
            print(f"❌ 인물을 찾을 수 없습니다: {person_id}")
            return
        
        print(f"현재 이름: {person_info.name}")
        new_name = input("새 이름: ").strip()
        if not new_name:
            return
        
        if self.cluster_manager.update_person_name(person_id, new_name):
            print(f"✅ 이름이 변경되었습니다: {new_name}")
        else:
            print("❌ 이름 변경에 실패했습니다.")
    
    def _manage_person_tags(self):
        """인물 태그 관리"""
        person_id = input("태그를 관리할 인물 ID: ").strip()
        if not person_id:
            return
        
        person_info = self.cluster_manager.get_person_info(person_id)
        if not person_info:
            print(f"❌ 인물을 찾을 수 없습니다: {person_id}")
            return
        
        print(f"\n인물: {person_info.name}")
        print(f"현재 태그: {person_info.tags}")
        
        print("\n1. 태그 추가")
        print("2. 태그 제거")
        choice = input("선택 (1-2): ").strip()
        
        if choice == "1":
            tag = input("추가할 태그: ").strip()
            if tag:
                self.cluster_manager.add_person_tag(person_id, tag)
        elif choice == "2":
            if not person_info.tags:
                print("❌ 제거할 태그가 없습니다.")
                return
            
            print("제거할 태그를 선택하세요:")
            for i, tag in enumerate(person_info.tags, 1):
                print(f"{i}. {tag}")
            
            try:
                tag_idx = int(input("선택: ").strip()) - 1
                if 0 <= tag_idx < len(person_info.tags):
                    tag_to_remove = person_info.tags[tag_idx]
                    self.cluster_manager.remove_person_tag(person_id, tag_to_remove)
            except ValueError:
                print("❌ 올바른 번호를 입력해주세요.")
    
    def _merge_persons(self):
        """인물 병합 (다중 선택 지원)"""
        print("\n🔄 인물 병합")
        print("-" * 30)
        
        # 1. 현재 인물 목록 표시
        persons = self.cluster_manager.list_persons()
        if not persons:
            print("❌ 등록된 인물이 없습니다.")
            return
        
        print("📋 현재 인물 목록:")
        sorted_persons = sorted(persons, key=lambda p: p.person_id)
        for i, person in enumerate(sorted_persons, 1):
            print(f"{i:2d}. {person.person_id} - {person.name} ({person.image_count}개 이미지)")
        
        print("\n병합 방식을 선택하세요:")
        print("1. 단일 병합 (1:1)")
        print("2. 다중 병합 (N:1)")
        
        while True:
            try:
                merge_type = input("선택 (1-2): ").strip()
                if merge_type in ['1', '2']:
                    break
                else:
                    print("❌ 1 또는 2를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
        
        if merge_type == '1':
            self._single_merge(sorted_persons)
        else:
            self._multi_merge(sorted_persons)
    
    def _single_merge(self, sorted_persons):
        """단일 병합 (1:1)"""
        print("\n🔄 단일 병합 모드")
        print("-" * 20)
        
        # 소스 인물 선택
        while True:
            try:
                source_choice = input("소스 인물 번호 (삭제될 인물): ").strip()
                if not source_choice:
                    return
                
                source_idx = int(source_choice) - 1
                if 0 <= source_idx < len(sorted_persons):
                    source_person = sorted_persons[source_idx]
                    break
                else:
                    print(f"❌ 1-{len(sorted_persons)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
        
        # 타겟 인물 선택
        while True:
            try:
                target_choice = input("타겟 인물 번호 (병합될 인물): ").strip()
                if not target_choice:
                    return
                
                target_idx = int(target_choice) - 1
                if 0 <= target_idx < len(sorted_persons):
                    target_person = sorted_persons[target_idx]
                    if target_person.person_id == source_person.person_id:
                        print("❌ 같은 인물을 선택할 수 없습니다.")
                        continue
                    break
                else:
                    print(f"❌ 1-{len(sorted_persons)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
        
        source_id = source_person.person_id
        target_id = target_person.person_id
        
        # 최종 확인
        print(f"\n📊 병합 확인:")
        print(f"소스: {source_person.name} ({source_person.person_id}) - {source_person.image_count}개 이미지")
        print(f"타겟: {target_person.name} ({target_person.person_id}) - {target_person.image_count}개 이미지")
        print(f"결과: {target_person.name} - {source_person.image_count + target_person.image_count}개 이미지")
        
        confirm = input("\n정말로 병합하시겠습니까? (y/N): ").strip().lower()
        if confirm == 'y':
            print("\n🔄 병합 진행 중...")
            if self.cluster_manager.merge_persons([source_id], target_id):
                print("✅ 인물 병합이 완료되었습니다.")
                
                # 병합 후 상태 확인
                updated_target = self.cluster_manager.get_person_info(target_id)
                if updated_target:
                    print(f"📊 최종 상태: {updated_target.name} - {updated_target.image_count}개 이미지")
            else:
                print("❌ 인물 병합에 실패했습니다.")
        else:
            print("❌ 병합이 취소되었습니다.")
    
    def _multi_merge(self, sorted_persons):
        """다중 병합 (N:1)"""
        print("\n🔄 다중 병합 모드")
        print("-" * 20)
        print("병합할 소스 인물들을 선택하세요 (여러 개 선택 가능)")
        print("입력 예시: 1,3,5 또는 1 3 5")
        
        # 소스 인물들 선택
        source_persons = []
        while True:
            try:
                source_input = input("소스 인물 번호들: ").strip()
                if not source_input:
                    return
                
                # 쉼표나 공백으로 구분된 번호들 파싱
                source_numbers = []
                for part in source_input.replace(',', ' ').split():
                    source_numbers.append(int(part))
                
                # 유효성 검사
                valid_selection = True
                for num in source_numbers:
                    if num < 1 or num > len(sorted_persons):
                        print(f"❌ {num}번은 유효하지 않은 번호입니다. (1-{len(sorted_persons)})")
                        valid_selection = False
                        break
                
                if not valid_selection:
                    continue
                
                # 중복 제거
                source_numbers = list(set(source_numbers))
                source_persons = [sorted_persons[num-1] for num in source_numbers]
                
                if len(source_persons) == 0:
                    print("❌ 최소 1개 이상의 인물을 선택해주세요.")
                    continue
                
                break
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
        
        # 타겟 인물 선택
        while True:
            try:
                target_choice = input("타겟 인물 번호 (병합될 인물): ").strip()
                if not target_choice:
                    return
                
                target_idx = int(target_choice) - 1
                if 0 <= target_idx < len(sorted_persons):
                    target_person = sorted_persons[target_idx]
                    
                    # 타겟이 소스 목록에 포함되어 있는지 확인
                    if target_person in source_persons:
                        print("❌ 타겟 인물이 소스 목록에 포함되어 있습니다.")
                        continue
                    break
                else:
                    print(f"❌ 1-{len(sorted_persons)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
        
        source_ids = [p.person_id for p in source_persons]
        target_id = target_person.person_id
        
        # 최종 확인
        print(f"\n📊 다중 병합 확인:")
        total_source_images = sum(p.image_count for p in source_persons)
        print(f"소스 인물들 ({len(source_persons)}개):")
        for person in source_persons:
            print(f"  - {person.name} ({person.person_id}) - {person.image_count}개 이미지")
        print(f"타겟: {target_person.name} ({target_person.person_id}) - {target_person.image_count}개 이미지")
        print(f"예상 결과: {target_person.name} - {target_person.image_count + total_source_images}개 이미지")
        
        confirm = input("\n정말로 병합하시겠습니까? (y/N): ").strip().lower()
        if confirm == 'y':
            print("\n🔄 다중 병합 진행 중...")
            if self.cluster_manager.merge_persons(source_ids, target_id):
                print("✅ 다중 인물 병합이 완료되었습니다.")
                
                # 병합 후 상태 확인
                updated_target = self.cluster_manager.get_person_info(target_id)
                if updated_target:
                    print(f"📊 최종 상태: {updated_target.name} - {updated_target.image_count}개 이미지")
            else:
                print("❌ 다중 인물 병합에 실패했습니다.")
        else:
            print("❌ 병합이 취소되었습니다.")
    
    def _debug_merge(self):
        """병합 디버깅 (다중 병합 지원)"""
        print("\n🔍 병합 디버깅")
        print("-" * 30)
        
        print("디버깅할 병합 방식을 선택하세요:")
        print("1. 단일 병합 디버깅")
        print("2. 다중 병합 디버깅")
        
        while True:
            try:
                debug_type = input("선택 (1-2): ").strip()
                if debug_type in ['1', '2']:
                    break
                else:
                    print("❌ 1 또는 2를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
        
        if debug_type == '1':
            self._debug_single_merge()
        else:
            self._debug_multi_merge()
    
    def _debug_single_merge(self):
        """단일 병합 디버깅"""
        print("\n🔍 단일 병합 디버깅")
        print("-" * 25)
        
        source_id = input("소스 인물 ID: ").strip()
        target_id = input("타겟 인물 ID: ").strip()
        
        if not source_id or not target_id:
            return
        
        # 디버그 정보 수집
        debug_info = self.cluster_manager.debug_merge_status([source_id], target_id)
        
        print(f"\n📊 디버그 정보:")
        print(f"현재 영화 ID: {debug_info['current_movie_id']}")
        print(f"사용 가능한 인물: {debug_info['available_persons']}")
        print()
        
        print(f"소스 인물 ({source_id}):")
        print(f"  - 메타데이터 존재: {'✅' if debug_info['source_exists'][0] else '❌'}")
        print(f"  - 디렉토리 존재: {'✅' if debug_info['source_dir_exists'][0] else '❌'}")
        if debug_info['source_infos'][0]:
            print(f"  - 이름: {debug_info['source_infos'][0]['name']}")
            print(f"  - 이미지 수: {debug_info['source_infos'][0]['image_count']}개")
            print(f"  - 실제 파일 수: {debug_info['source_file_counts'][0]}개")
        print()
        
        print(f"타겟 인물 ({target_id}):")
        print(f"  - 메타데이터 존재: {'✅' if debug_info['target_exists'] else '❌'}")
        print(f"  - 디렉토리 존재: {'✅' if debug_info['target_dir_exists'] else '❌'}")
        if debug_info['target_info']:
            print(f"  - 이름: {debug_info['target_info']['name']}")
            print(f"  - 이미지 수: {debug_info['target_info']['image_count']}개")
            print(f"  - 실제 파일 수: {debug_info['target_file_count']}개")
        print()
        
        # 문제점 진단
        issues = []
        if not debug_info['source_exists'][0]:
            issues.append(f"❌ 소스 인물 '{source_id}'이 메타데이터에 존재하지 않습니다.")
        if not debug_info['target_exists']:
            issues.append(f"❌ 타겟 인물 '{target_id}'이 메타데이터에 존재하지 않습니다.")
        if debug_info['source_exists'][0] and debug_info['source_infos'][0]['image_count'] != debug_info['source_file_counts'][0]:
            issues.append(f"⚠️  소스 인물의 메타데이터 이미지 수({debug_info['source_infos'][0]['image_count']})와 실제 파일 수({debug_info['source_file_counts'][0]})가 다릅니다.")
        if debug_info['target_exists'] and debug_info['target_info']['image_count'] != debug_info['target_file_count']:
            issues.append(f"⚠️  타겟 인물의 메타데이터 이미지 수({debug_info['target_info']['image_count']})와 실제 파일 수({debug_info['target_file_count']})가 다릅니다.")
        
        if issues:
            print("🚨 발견된 문제점:")
            for issue in issues:
                print(f"  {issue}")
        else:
            print("✅ 병합 가능한 상태입니다.")
        
        input("\n엔터를 눌러 계속...")
    
    def _debug_multi_merge(self):
        """다중 병합 디버깅"""
        print("\n🔍 다중 병합 디버깅")
        print("-" * 25)
        
        print("병합할 소스 인물들의 ID를 입력하세요 (쉼표로 구분):")
        source_input = input("소스 인물 ID들: ").strip()
        target_id = input("타겟 인물 ID: ").strip()
        
        if not source_input or not target_id:
            return
        
        # 소스 ID들 파싱
        source_ids = [id.strip() for id in source_input.split(',')]
        
        # 디버그 정보 수집
        debug_info = self.cluster_manager.debug_merge_status(source_ids, target_id)
        
        print(f"\n📊 디버그 정보:")
        print(f"현재 영화 ID: {debug_info['current_movie_id']}")
        print(f"사용 가능한 인물: {debug_info['available_persons']}")
        print()
        
        print(f"소스 인물들 ({len(source_ids)}개):")
        for i, source_id in enumerate(source_ids):
            print(f"  {i+1}. {source_id}:")
            print(f"    - 메타데이터 존재: {'✅' if debug_info['source_exists'][i] else '❌'}")
            print(f"    - 디렉토리 존재: {'✅' if debug_info['source_dir_exists'][i] else '❌'}")
            if debug_info['source_infos'][i]:
                print(f"    - 이름: {debug_info['source_infos'][i]['name']}")
                print(f"    - 이미지 수: {debug_info['source_infos'][i]['image_count']}개")
                print(f"    - 실제 파일 수: {debug_info['source_file_counts'][i]}개")
            print()
        
        print(f"타겟 인물 ({target_id}):")
        print(f"  - 메타데이터 존재: {'✅' if debug_info['target_exists'] else '❌'}")
        print(f"  - 디렉토리 존재: {'✅' if debug_info['target_dir_exists'] else '❌'}")
        if debug_info['target_info']:
            print(f"  - 이름: {debug_info['target_info']['name']}")
            print(f"  - 이미지 수: {debug_info['target_info']['image_count']}개")
            print(f"  - 실제 파일 수: {debug_info['target_file_count']}개")
        print()
        
        # 문제점 진단
        issues = []
        for i, source_id in enumerate(source_ids):
            if not debug_info['source_exists'][i]:
                issues.append(f"❌ 소스 인물 '{source_id}'이 메타데이터에 존재하지 않습니다.")
            elif debug_info['source_infos'][i]['image_count'] != debug_info['source_file_counts'][i]:
                issues.append(f"⚠️  소스 인물 '{source_id}'의 메타데이터 이미지 수({debug_info['source_infos'][i]['image_count']})와 실제 파일 수({debug_info['source_file_counts'][i]})가 다릅니다.")
        
        if not debug_info['target_exists']:
            issues.append(f"❌ 타겟 인물 '{target_id}'이 메타데이터에 존재하지 않습니다.")
        elif debug_info['target_info']['image_count'] != debug_info['target_file_count']:
            issues.append(f"⚠️  타겟 인물의 메타데이터 이미지 수({debug_info['target_info']['image_count']})와 실제 파일 수({debug_info['target_file_count']})가 다릅니다.")
        
        if issues:
            print("🚨 발견된 문제점:")
            for issue in issues:
                print(f"  {issue}")
        else:
            print("✅ 병합 가능한 상태입니다.")
        
        input("\n엔터를 눌러 계속...")
    
    def _show_cluster_statistics(self):
        """클러스터 통계 표시"""
        stats = self.cluster_manager.get_statistics()
        
        # 실제 디렉토리 기반 통계도 계산
        movie_cluster_dir = self.base_dir / "clusters" / self.cluster_manager.current_movie_id
        actual_person_dirs = []
        if movie_cluster_dir.exists():
            actual_person_dirs = [d for d in movie_cluster_dir.iterdir() 
                                if d.is_dir() and d.name.startswith("person_")]
        
        print(f"\n📊 클러스터 통계:")
        print("-" * 30)
        print(f"메타데이터 기반:")
        print(f"  - 총 인물 수: {stats['total_persons']}명")
        print(f"  - 총 이미지 수: {stats['total_images']}개")
        print(f"  - 평균 이미지/인물: {stats['average_images_per_person']:.1f}개")
        print(f"  - 가장 큰 클러스터: {stats['largest_cluster_size']}개")
        print(f"  - 가장 작은 클러스터: {stats['smallest_cluster_size']}개")
        print(f"  - 평균 신뢰도: {stats['average_confidence']:.3f}")
        
        print(f"\n실제 디렉토리 기반:")
        print(f"  - 총 인물 디렉토리: {len(actual_person_dirs)}개")
        
        if len(actual_person_dirs) != stats['total_persons']:
            print(f"⚠️  경고: 메타데이터({stats['total_persons']})와 실제 디렉토리({len(actual_person_dirs)}) 수가 다릅니다!")
        
        print(f"\n신뢰도 분포:")
        for range_name, count in stats['confidence_distribution'].items():
            print(f"  {range_name}: {count}명")
    
    def emotion_labeling(self):
        """감정 라벨링"""
        print("\n🎭 감정 라벨링 시스템")
        print("=" * 40)
        
        # 1. 영화 선택
        movie_id = self.select_movie_for_management()
        if not movie_id:
            return
        
        # 2. 선택된 영화의 데이터 로드
        print(f"\n📥 영화 {movie_id} 라벨링 데이터 로드 중...")
        self.cluster_manager.load_metadata(movie_id)
        self.labeling_system.load_labels(movie_id)
        self.labeling_system.load_profiles(movie_id)
        
        print("감정 분석을 위한 데이터 준비 단계입니다.")
        print("현재는 기본 구조만 제공되며, 향후 확장 예정입니다.")
        
        # 3. 선택된 영화의 라벨링 통계 출력
        stats = self.labeling_system.get_labeling_statistics()
        print(f"\n📊 영화 {movie_id} 라벨링 현황:")
        print(f"  - 총 이미지: {stats['total_images']}개")
        print(f"  - 라벨링 완료: {stats['labeled_images']}개")
        print(f"  - 진행률: {stats['labeling_progress']:.1f}%")
        print(f"  - 등록된 인물: {stats['person_count']}명")
        
        if stats['emotion_distribution']:
            print(f"\n📈 감정 분포:")
            for emotion, count in stats['emotion_distribution'].items():
                if count > 0:
                    print(f"  - {emotion}: {count}개")
        
        input("\n엔터를 눌러 계속...")
    
    def run(self):
        """CLI 메인 실행"""
        self.show_banner()
        
        while True:
            print("\n메인 메뉴:")
            print("1. 인물 분류 실행")
            print("2. 클러스터 관리")
            print("3. 감정 라벨링")
            print("4. 설정 변경")
            print("0. 종료")
            
            choice = input("\n선택 (0-4): ").strip()
            
            if choice == "0":
                print("👋 Face Clustering CLI를 종료합니다.")
                break
            elif choice == "1":
                self.run_face_classification()
            elif choice == "2":
                self.manage_clusters()
            elif choice == "3":
                self.emotion_labeling()
            elif choice == "4":
                self.configure_face_classifier()
            else:
                print("❌ 올바른 번호를 입력해주세요.")


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description="CineFeel Face Clustering & Labeling CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  python cli_face_clustering.py                    # 인터랙티브 모드
  python cli_face_clustering.py --help            # 도움말
        """
    )
    
    args = parser.parse_args()
    
    try:
        cli = FaceClusteringCLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\n👋 사용자에 의해 중단되었습니다.")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()