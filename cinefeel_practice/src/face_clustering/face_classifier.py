#!/usr/bin/env python3
"""
Deepface를 활용한 얼굴 분류 및 인물 식별 모듈
"""

import os
import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import networkx as nx
from sklearn.metrics.pairwise import cosine_similarity
import cv2

try:
    from deepface import DeepFace
except ImportError:
    print("DeepFace 라이브러리가 설치되지 않았습니다. pip install deepface 로 설치하세요.")
    DeepFace = None


class FaceClassifier:
    """Deepface를 사용한 얼굴 분류 및 인물 식별 클래스"""
    
    def __init__(self, 
                 model_name: str = "Facenet512",
                 distance_metric: str = "cosine",
                 similarity_threshold: float = 0.6):
        """
        FaceClassifier 초기화
        
        Args:
            model_name: DeepFace 모델명 (Facenet, Facenet512, OpenFace, DeepFace, ArcFace, Dlib, SFace)
            distance_metric: 거리 측정 방식 (cosine, euclidean, euclidean_l2)
            similarity_threshold: 동일인물 판단 임계값 (0.0-1.0)
        """
        if DeepFace is None:
            raise ImportError("DeepFace 라이브러리가 필요합니다.")
        
        self.model_name = model_name
        self.distance_metric = distance_metric
        self.similarity_threshold = similarity_threshold
        
        # 지원하는 모델과 메트릭 검증
        self.supported_models = ["Facenet", "Facenet512", "OpenFace", "DeepFace", "ArcFace", "Dlib", "SFace"]
        self.supported_metrics = ["cosine", "euclidean", "euclidean_l2"]
        
        if model_name not in self.supported_models:
            raise ValueError(f"지원하지 않는 모델입니다. 지원 모델: {self.supported_models}")
        if distance_metric not in self.supported_metrics:
            raise ValueError(f"지원하지 않는 거리 메트릭입니다. 지원 메트릭: {self.supported_metrics}")
    
    def _get_model_threshold_suffix(self) -> str:
        """모델명과 임계값을 파일명에 사용할 수 있는 형태로 변환"""
        # 임계값을 문자열로 변환하고 소수점을 언더스코어로 변경
        threshold_str = str(self.similarity_threshold).replace('.', '_')
        return f"{self.model_name}_{threshold_str}"
    
    def _get_output_dir_with_model_threshold(self, base_output_dir: Path) -> Path:
        """모델과 임계값을 포함한 출력 디렉토리 경로 생성"""
        suffix = self._get_model_threshold_suffix()
        return base_output_dir / suffix
    
    def extract_face_embeddings(self, image_paths: List[Path]) -> Dict[str, np.ndarray]:
        """
        얼굴 이미지들로부터 임베딩 벡터 추출
        
        Args:
            image_paths: 얼굴 이미지 경로 리스트
            
        Returns:
            {image_name: embedding_vector} 딕셔너리
        """
        embeddings = {}
        failed_images = []
        
        print(f"🔍 {len(image_paths)}개 이미지에서 임베딩 추출 중...")
        
        for i, img_path in enumerate(image_paths):
            try:
                if not img_path.exists():
                    print(f"❌ 파일 없음: {img_path}")
                    failed_images.append(str(img_path))
                    continue
                
                # DeepFace로 임베딩 추출
                embedding = DeepFace.represent(
                    img_path=str(img_path),
                    model_name=self.model_name,
                    enforce_detection=False  # 얼굴 탐지 실패해도 진행
                )
                
                # DeepFace 결과는 리스트로 반환됨
                if isinstance(embedding, list) and len(embedding) > 0:
                    embeddings[img_path.stem] = np.array(embedding[0]["embedding"])
                else:
                    failed_images.append(str(img_path))
                
                if (i + 1) % 10 == 0:
                    print(f"진행률: {i + 1}/{len(image_paths)} ({(i + 1)/len(image_paths)*100:.1f}%)")
                    
            except Exception as e:
                print(f"❌ 임베딩 추출 실패: {img_path.name} - {e}")
                failed_images.append(str(img_path))
        
        print(f"✅ 임베딩 추출 완료: {len(embeddings)}개 성공, {len(failed_images)}개 실패")
        
        if failed_images:
            print(f"실패한 이미지들: {failed_images[:5]}{'...' if len(failed_images) > 5 else ''}")
        
        return embeddings
    
    def calculate_similarity_matrix(self, embeddings: Dict[str, np.ndarray]) -> Tuple[np.ndarray, List[str]]:
        """
        임베딩들 간의 유사도 행렬 계산
        
        Args:
            embeddings: {image_name: embedding} 딕셔너리
            
        Returns:
            (similarity_matrix, image_names) 튜플
        """
        image_names = list(embeddings.keys())
        embedding_matrix = np.array([embeddings[name] for name in image_names])
        
        print(f"🔢 {len(image_names)}개 이미지 간 유사도 행렬 계산 중...")
        
        if self.distance_metric == "cosine":
            similarity_matrix = cosine_similarity(embedding_matrix)
        elif self.distance_metric == "euclidean":
            # 유클리드 거리를 유사도로 변환 (거리가 가까울수록 유사도 높음)
            from sklearn.metrics.pairwise import euclidean_distances
            distance_matrix = euclidean_distances(embedding_matrix)
            # 거리를 0-1 유사도로 정규화
            max_distance = np.max(distance_matrix)
            similarity_matrix = 1 - (distance_matrix / max_distance)
        elif self.distance_metric == "euclidean_l2":
            from sklearn.metrics.pairwise import euclidean_distances
            distance_matrix = euclidean_distances(embedding_matrix)
            # L2 정규화된 유클리드 거리
            similarity_matrix = 1 - (distance_matrix / np.sqrt(2))
        
        print(f"✅ 유사도 행렬 계산 완료: {similarity_matrix.shape}")
        return similarity_matrix, image_names
    
    def cluster_faces(self, similarity_matrix: np.ndarray, image_names: List[str],
                     eps: float = None, min_samples: int = 2) -> Dict[int, List[str]]:
        """
        Connected Components 기반 얼굴 클러스터링
        
        Args:
            similarity_matrix: 유사도 행렬
            image_names: 이미지 이름 리스트
            eps: 사용하지 않음 (호환성 유지)
            min_samples: 사용하지 않음 (호환성 유지)
            
        Returns:
            {cluster_id: [image_names]} 딕셔너리
        """
        print(f"🎯 Connected Components 클러스터링 시작 (임계값: {self.similarity_threshold})")
        
        n = len(image_names)
        
        # 그래프 생성
        G = nx.Graph()
        G.add_nodes_from(range(n))
        
        # 임계값 이상의 유사도를 가진 노드들만 연결
        edges_added = 0
        for i in range(n):
            for j in range(i+1, n):
                if similarity_matrix[i][j] >= self.similarity_threshold:
                    G.add_edge(i, j, weight=similarity_matrix[i][j])
                    edges_added += 1
        
        print(f"📊 {edges_added}개 연결 생성 (임계값 {self.similarity_threshold} 이상)")
        
        # 연결된 컴포넌트 찾기
        components = list(nx.connected_components(G))
        
        # 클러스터 결과 정리
        clusters = {}
        for cluster_id, component in enumerate(components):
            clusters[cluster_id] = [image_names[i] for i in component]
        
        # 결과 통계
        print(f"✅ Connected Components 클러스터링 완료:")
        print(f"  - 총 클러스터 수: {len(clusters)}")
        
        for cluster_id, images in clusters.items():
            print(f"  - 클러스터 {cluster_id}: {len(images)}개 이미지")
        
        return clusters
    
    def classify_faces_from_directory(self, face_dir: Path, 
                                    output_dir: Path = None) -> Dict[str, Any]:
        """
        디렉토리의 얼굴 이미지들을 분류
        
        Args:
            face_dir: 얼굴 이미지가 있는 디렉토리
            output_dir: 결과 저장할 디렉토리 (None이면 face_dir 기준으로 자동 설정)
            
        Returns:
            분류 결과 딕셔너리
        """
        if output_dir is None:
            # face_dir 기준으로 자동 설정 (기존 방식 유지)
            base_output_dir = face_dir.parent / f"{face_dir.name}_classified"
        else:
            base_output_dir = output_dir
        
        # 모델과 임계값을 포함한 출력 디렉토리 생성
        output_dir = self._get_output_dir_with_model_threshold(base_output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"📁 출력 디렉토리: {output_dir}")
        
        # 이미지 파일 찾기
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
        image_paths = []
        
        for ext in image_extensions:
            image_paths.extend(face_dir.glob(f"*{ext}"))
            image_paths.extend(face_dir.glob(f"*{ext.upper()}"))
        
        if not image_paths:
            raise ValueError(f"이미지 파일을 찾을 수 없습니다: {face_dir}")
        
        print(f"📂 {len(image_paths)}개 이미지 발견: {face_dir}")
        
        # 단계별 처리
        print("\n=== 1단계: 임베딩 추출 ===")
        embeddings = self.extract_face_embeddings(image_paths)
        
        if not embeddings:
            raise ValueError("임베딩을 추출할 수 있는 이미지가 없습니다.")
        
        print("\n=== 2단계: 유사도 계산 ===")
        similarity_matrix, image_names = self.calculate_similarity_matrix(embeddings)
        
        print("\n=== 3단계: 클러스터링 ===")
        clusters = self.cluster_faces(similarity_matrix, image_names)
        
        print("\n=== 4단계: 결과 저장 ===")
        result = self._save_classification_results(
            clusters, embeddings, similarity_matrix, 
            image_names, face_dir, output_dir
        )
        
        return result
    
    def _save_classification_results(self, clusters: Dict[int, List[str]], 
                                   embeddings: Dict[str, np.ndarray],
                                   similarity_matrix: np.ndarray,
                                   image_names: List[str],
                                   input_dir: Path,
                                   output_dir: Path) -> Dict[str, Any]:
        """분류 결과 저장"""
        
        # 1. 클러스터별 이미지 복사
        for cluster_id, image_list in clusters.items():
            if cluster_id == -1:
                cluster_dir = output_dir / "unclustered"
                cluster_name = "미분류"
            else:
                cluster_dir = output_dir / f"person_{cluster_id:04d}"
                cluster_name = f"인물 {cluster_id}"
            
            cluster_dir.mkdir(parents=True, exist_ok=True)
            
            print(f"📁 {cluster_name}: {len(image_list)}개 이미지")
            
            for image_name in image_list:
                src_file = input_dir / f"{image_name}.jpg"
                if not src_file.exists():
                    # 다른 확장자 시도
                    for ext in ['.jpeg', '.png', '.bmp']:
                        alt_src = input_dir / f"{image_name}{ext}"
                        if alt_src.exists():
                            src_file = alt_src
                            break
                
                if src_file.exists():
                    dst_file = cluster_dir / src_file.name
                    import shutil
                    shutil.copy2(src_file, dst_file)
        
        # 2. JSON 결과 저장
        result = {
            "classification_info": {
                "model_name": self.model_name,
                "distance_metric": self.distance_metric,
                "similarity_threshold": self.similarity_threshold,
                "total_images": len(image_names),
                "total_clusters": len([c for c in clusters.keys() if c != -1]),
                "unclustered_images": len(clusters.get(-1, []))
            },
            "clusters": {},
            "image_metadata": {}
        }
        
        # 클러스터 정보
        for cluster_id, image_list in clusters.items():
            if cluster_id == -1:
                cluster_key = "unclustered"
            else:
                cluster_key = f"person_{cluster_id:04d}"
            
            result["clusters"][cluster_key] = {
                "cluster_id": int(cluster_id),
                "image_count": len(image_list),
                "images": image_list,
                "representative_image": image_list[0] if image_list else None
            }
        
        # 이미지 메타데이터
        for i, image_name in enumerate(image_names):
            # 해당 이미지가 속한 클러스터 찾기
            cluster_id = -1
            for cid, images in clusters.items():
                if image_name in images:
                    cluster_id = cid
                    break
            
            result["image_metadata"][image_name] = {
                "cluster_id": int(cluster_id),
                "embedding_available": image_name in embeddings,
                "similarity_scores": {}
            }
            
            # 다른 이미지와의 유사도 정보 (상위 5개)
            similarities = []
            for j, other_name in enumerate(image_names):
                if i != j:
                    similarities.append((other_name, similarity_matrix[i][j]))
            
            similarities.sort(key=lambda x: x[1], reverse=True)
            result["image_metadata"][image_name]["similarity_scores"] = {
                name: float(score) for name, score in similarities[:5]
            }
        
        # JSON 파일 저장 (모델과 임계값 접미사 포함)
        suffix = self._get_model_threshold_suffix()
        result_file = output_dir / f"classification_results_{suffix}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"💾 분류 결과 저장 완료: {result_file}")
        
        return result