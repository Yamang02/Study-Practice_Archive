# Face Clustering & Labeling System 사용 가이드

## 개요

CineFeel Face Clustering System은 Deepface 라이브러리를 활용하여 영상에서 추출된 얼굴들을 동일인물별로 분류하고, 향후 감정 분석을 위한 라벨링을 수행하는 시스템입니다.

## 시스템 구조

### 핵심 컴포넌트

1. **FaceClassifier**: Deepface를 사용한 얼굴 분류
2. **ClusterManager**: 인물 클러스터 관리
3. **LabelingSystem**: 감정 분석용 라벨링

### 처리 흐름

```
Object Detection → Face Clustering → Emotion Labeling → Emotion Analysis
     (기존)            (신규)           (신규)          (향후 계획)
```

## 설치 및 설정

### 1. 의존성 설치

```bash
pip install -r requirements_clustering.txt
```

### 2. Deepface 모델 다운로드

처음 실행 시 Deepface가 자동으로 모델을 다운로드합니다:
- Facenet512 (권장): ~90MB
- VGG-Face, OpenFace 등 다양한 모델 선택 가능

## 사용 방법

### CLI 실행

```bash
python cli_face_clustering.py
```

### 주요 기능

#### 1. 인물 분류 실행

1. **데이터 선택**: 기존 object_detection 결과의 deepface_ready 디렉토리 선택
2. **모델 설정**: 
   - 모델: Facenet512 (권장), Facenet, OpenFace 등
   - 거리 메트릭: cosine (권장), euclidean, euclidean_l2
   - 유사도 임계값: 0.6 (기본값)
3. **분류 실행**: 자동으로 동일인물별 클러스터링 수행

#### 2. 클러스터 관리

- **인물 목록 보기**: 분류된 모든 인물 정보 확인
- **이름 변경**: 인물에게 의미있는 이름 부여
- **태그 관리**: 인물별 태그 추가/제거
- **인물 병합**: 같은 사람으로 판단되는 클러스터 병합
  - **단일 병합 (1:1)**: 두 인물을 하나로 병합
  - **다중 병합 (N:1)**: 여러 인물을 하나의 타겟으로 병합
- **통계 보기**: 클러스터링 결과 통계
- **병합 디버깅**: 병합 전 상태 진단 및 문제점 확인

#### 3. 감정 라벨링

- 향후 감정 분석을 위한 기초 구조 제공
- 이미지별 감정 라벨 및 품질 평가
- 인물별 감정 프로필 관리

## 결과 구조

### 디렉토리 구조

```
face_clustering_results/
├── classification_0001/          # 분류 결과
│   ├── person_000/              # 인물별 디렉토리
│   ├── person_001/
│   ├── unclustered/             # 미분류 이미지
│   └── classification_results.json
├── clusters/                     # 관리되는 클러스터
│   ├── person_0001/
│   └── person_0002/
├── cluster_metadata.json        # 인물 메타데이터
└── labels/                      # 라벨링 데이터
    ├── image_labels.json
    └── emotion_profiles.json
```

### JSON 파일 구조

#### classification_results.json
```json
{
  "classification_info": {
    "model_name": "Facenet512",
    "total_clusters": 5,
    "total_images": 45
  },
  "clusters": {
    "person_000": {
      "cluster_id": 0,
      "image_count": 12,
      "images": ["face_0153_000", ...],
      "representative_image": "face_0153_000"
    }
  },
  "image_metadata": {
    "face_0153_000": {
      "cluster_id": 0,
      "similarity_scores": {
        "face_0162_000": 0.85
      }
    }
  }
}
```

#### cluster_metadata.json
```json
{
  "persons": {
    "person_0001": {
      "person_id": "person_0001",
      "name": "주인공",
      "cluster_id": 0,
      "image_count": 12,
      "confidence_score": 0.78,
      "tags": ["main_character", "protagonist"]
    }
  }
}
```

## 모델 선택 가이드

### 추천 설정

**일반적인 용도**:
- 모델: Facenet512
- 메트릭: cosine
- 임계값: 0.6

**고정밀도 필요시**:
- 모델: ArcFace
- 메트릭: cosine  
- 임계값: 0.7

**빠른 처리 필요시**:
- 모델: OpenFace
- 메트릭: euclidean
- 임계값: 0.5

### 성능 비교

| 모델 | 정확도 | 속도 | 메모리 | 파일크기 |
|------|--------|------|--------|----------|
| Facenet512 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ~90MB |
| ArcFace | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ | ~250MB |
| OpenFace | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ~30MB |
| VGG-Face | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ | ~550MB |

## 인물 병합 가이드

### 병합 방식

#### 1. 단일 병합 (1:1)
- 두 인물을 하나로 병합
- 소스 인물의 이미지들이 타겟 인물로 이동
- 소스 인물 정보는 삭제됨

#### 2. 다중 병합 (N:1)
- 여러 인물을 하나의 타겟으로 병합
- 모든 소스 인물의 이미지들이 타겟 인물로 이동
- 소스 인물들의 정보는 모두 삭제됨

### 병합 절차

1. **CLI에서 클러스터 관리 선택**
2. **인물 병합 메뉴 선택**
3. **병합 방식 선택**:
   - `1`: 단일 병합
   - `2`: 다중 병합
4. **인물 선택**:
   - 단일 병합: 소스 1개, 타겟 1개
   - 다중 병합: 소스 여러 개 (예: `1,3,5`), 타겟 1개
5. **확인 후 병합 실행**

### 병합 예시

```
📋 현재 인물 목록:
 1. person_0000 - Person 0 (63개 이미지)
 2. person_0001 - Person 1 (35개 이미지)
 3. person_0002 - Person 2 (1개 이미지)
 4. person_0003 - Person 3 (3개 이미지)

병합 방식을 선택하세요:
1. 단일 병합 (1:1)
2. 다중 병합 (N:1)

선택 (1-2): 2

🔄 다중 병합 모드
--------------------
병합할 소스 인물들을 선택하세요 (여러 개 선택 가능)
입력 예시: 1,3,5 또는 1 3 5

소스 인물 번호들: 2,3
타겟 인물 번호 (병합될 인물): 1

📊 다중 병합 확인:
소스 인물들 (2개):
  - Person 2 (person_0002) - 1개 이미지
  - Person 3 (person_0003) - 3개 이미지
타겟: Person 1 (person_0001) - 35개 이미지
예상 결과: Person 1 - 39개 이미지

정말로 병합하시겠습니까? (y/N): y
```

### 병합 디버깅

병합 전에 상태를 확인하려면:
1. **병합 디버깅 메뉴 선택**
2. **디버깅 방식 선택** (단일/다중)
3. **인물 ID 입력**
4. **상태 확인 및 문제점 진단**

## 문제 해결

### 일반적인 문제

1. **메모리 부족**
   - 더 작은 모델 선택 (OpenFace)
   - 배치 크기 줄이기
   - 이미지 해상도 줄이기

2. **분류 정확도 낮음**
   - 유사도 임계값 조정
   - 다른 모델 시도
   - 입력 이미지 품질 확인

3. **속도 느림**
   - GPU 사용 (CUDA 설치 필요)
   - 더 빠른 모델 선택
   - 이미지 수 줄이기

4. **병합 실패**
   - 병합 디버깅 도구 사용
   - 메타데이터와 실제 파일 수 확인
   - 디렉토리 권한 확인

### 로그 확인

실행 중 자세한 로그가 출력되므로 문제 발생 시 로그를 확인하세요:

```
🔍 45개 이미지에서 임베딩 추출 중...
진행률: 10/45 (22.2%)
✅ 임베딩 추출 완료: 42개 성공, 3개 실패
🔢 42개 이미지 간 유사도 행렬 계산 중...
🎯 얼굴 클러스터링 시작...
```

## 향후 확장 계획

1. **감정 분석 모듈 통합**
2. **웹 인터페이스 제공**
3. **배치 처리 최적화**
4. **실시간 분류 지원**

---
*작성일: 2025-07-31*