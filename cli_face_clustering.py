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
    
    def list_available_deepface_data(self) -> List[Path]:
        """사용 가능한 deepface_ready 데이터 목록"""
        print("📂 사용 가능한 Deepface 데이터:")
        print("-" * 50)
        
        # object_detection 결과에서 deepface_ready 디렉토리 찾기
        detection_base = Path(__file__).parent / "src" / "object_detection" / "result" / "img"
        
        available_data = []
        
        if detection_base.exists():
            for movie_dir in detection_base.iterdir():
                if movie_dir.is_dir():
                    deepface_dir = movie_dir / "deepface_ready"
                    if deepface_dir.exists():
                        image_count = len(list(deepface_dir.glob("*.jpg")))
                        if image_count > 0:
                            available_data.append(deepface_dir)
                            print(f"📁 {movie_dir.name}: {image_count}개 얼굴 이미지")
        
        if not available_data:
            print("❌ 사용 가능한 Deepface 데이터가 없습니다.")
            print("   먼저 object_detection CLI를 실행하여 얼굴을 추출하세요.")
        
        return available_data
    
    def select_deepface_data(self) -> Path:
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
                    print(f"✅ 선택된 데이터: {selected_data.parent.name}")
                    return selected_data
                else:
                    print(f"❌ 1-{len(available_data)} 사이의 번호를 입력해주세요.")
            except ValueError:
                print("❌ 올바른 숫자를 입력해주세요.")
    
    def configure_face_classifier(self):
        """FaceClassifier 설정"""
        print("\n⚙️  Deepface 모델 설정:")
        print("-" * 30)
        
        models = ["Facenet512", "Facenet", "OpenFace", "DeepFace", "ArcFace", "Dlib", "SFace"]
        metrics = ["cosine", "euclidean", "euclidean_l2"]
        
        # 모델 선택
        print("\n사용할 얼굴 인식 모델을 선택하세요:")
        for i, model in enumerate(models, 1):
            print(f"{i}. {model}")
        
        while True:
            try:
                choice = input(f"선택 (1-{len(models)}, 기본값: 1): ").strip()
                if not choice:
                    choice = "1"
                
                model_idx = int(choice) - 1
                if 0 <= model_idx < len(models):
                    selected_model = models[model_idx]
                    break
                else:
                    print(f"❌ 1-{len(models)} 사이의 번호를 입력해주세요.")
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
        
        # 유사도 임계값
        while True:
            try:
                threshold = input("유사도 임계값 (0.0-1.0, 기본값: 0.6): ").strip()
                if not threshold:
                    threshold = 0.6
                else:
                    threshold = float(threshold)
                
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
    
    def run_face_classification(self):
        """얼굴 분류 실행"""
        print("\n🔍 인물 분류 시작")
        print("=" * 50)
        
        # 1. 데이터 선택
        deepface_dir = self.select_deepface_data()
        if not deepface_dir:
            return
        
        # 2. 모델 설정
        if self.face_classifier is None:
            self.configure_face_classifier()
        
        # 3. 분류 실행
        try:
            print(f"\n🚀 분류 실행 중: {deepface_dir}")
            
            # 출력 디렉토리 설정 - face_clustering 모듈의 result/clusters 디렉토리 사용
            movie_id = deepface_dir.parent.name
            output_dir = Path(__file__).parent / "src" / "face_clustering" / "result" / "clusters" / f"{movie_id}"
            
            # 분류 실행
            results = self.face_classifier.classify_faces_from_directory(
                face_dir=deepface_dir,
                output_dir=output_dir
            )
            
            # movie_id별 메타데이터 로드
            print(f"\n📥 영화 {movie_id} 메타데이터 로드...")
            self.cluster_manager.load_metadata(movie_id)
            self.labeling_system.load_labels(movie_id)
            self.labeling_system.load_profiles(movie_id)
            
            # 결과를 ClusterManager로 가져오기
            print("\n📥 클러스터 매니저로 결과 가져오기...")
            imported = self.cluster_manager.import_classification_results(results, output_dir)
            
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
                    person_count = len([d for d in movie_dir.iterdir() if d.is_dir() and d.name.startswith("person_")])
                    if person_count > 0:
                        available_movies.append((movie_dir.name, person_count))
        
        if not available_movies:
            print("❌ 관리할 수 있는 클러스터가 없습니다.")
            print("   먼저 인물 분류를 실행하세요.")
            return None
        
        print("📂 사용 가능한 영화:")
        for i, (movie_id, person_count) in enumerate(available_movies, 1):
            print(f"{i}. {movie_id}: {person_count}명의 인물")
        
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
        
        # 2. 선택된 영화의 메타데이터 로드
        print(f"\n📥 영화 {movie_id} 데이터 로드 중...")
        self.cluster_manager.load_metadata(movie_id)
        self.labeling_system.load_labels(movie_id)
        self.labeling_system.load_profiles(movie_id)
        
        # 3. 클러스터 관리 메뉴
        while True:
            print(f"\n👥 인물 클러스터 관리 - {movie_id}")
            print("-" * 50)
            print("1. 인물 목록 보기")
            print("2. 인물 이름 변경")
            print("3. 인물 태그 관리")
            print("4. 인물 병합")
            print("5. 통계 보기")
            print("6. 다른 영화 선택")
            print("0. 뒤로 가기")
            
            choice = input("\n선택 (0-6): ").strip()
            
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
                # 다른 영화 선택
                new_movie_id = self.select_movie_for_management()
                if new_movie_id:
                    movie_id = new_movie_id
                    print(f"\n📥 영화 {movie_id} 데이터 로드 중...")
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
        """인물 병합"""
        print("병합할 두 인물의 ID를 입력하세요.")
        source_id = input("소스 인물 ID (삭제될 인물): ").strip()
        target_id = input("타겟 인물 ID (병합될 인물): ").strip()
        
        if not source_id or not target_id:
            return
        
        if source_id == target_id:
            print("❌ 같은 인물입니다.")
            return
        
        # 확인
        source_info = self.cluster_manager.get_person_info(source_id)
        target_info = self.cluster_manager.get_person_info(target_id)
        
        if not source_info or not target_info:
            print("❌ 인물을 찾을 수 없습니다.")
            return
        
        print(f"\n병합 확인:")
        print(f"소스: {source_info.name} ({source_info.image_count}개 이미지)")
        print(f"타겟: {target_info.name} ({target_info.image_count}개 이미지)")
        
        confirm = input("정말로 병합하시겠습니까? (y/N): ").strip().lower()
        if confirm == 'y':
            if self.cluster_manager.merge_persons(source_id, target_id):
                print("✅ 인물 병합이 완료되었습니다.")
            else:
                print("❌ 인물 병합에 실패했습니다.")
    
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