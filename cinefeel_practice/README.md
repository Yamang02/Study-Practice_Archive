# CineFeel Pipeline

영화 데이터 수집 및 분석을 위한 파이프라인입니다.

## 설치

```bash
pip install -r requirements.txt
```

## 모듈 구성

### 1. Source Collector (소스 수집)
영화 정보 및 미디어 파일을 수집하는 모듈입니다.

#### YouTube 영상 다운로드 화질 선택
Source Collector는 YouTube 영상 다운로드 시 다양한 화질 옵션을 제공합니다:

**기본 화질 옵션:**
- `best`: 최고 화질 (기본값)
- `worst`: 최저 화질
- `best[height<=720]`: 720p 이하 최고 화질
- `best[height<=1080]`: 1080p 이하 최고 화질

**사용자 정의 화질:**
- 특정 해상도: `best[height=720]`
- 특정 포맷: `best[ext=mp4]`
- 복합 조건: `best[height<=1080][ext=mp4]`
- 비디오만: `bestvideo` (오디오 제외)
- 비디오 전용 특정 해상도: `bestvideo[height=720]`

**CLI에서 화질 선택:**
1. 예고편 다운로드 시 사용 가능한 화질 목록이 표시됩니다
2. 번호로 선택하거나 직접 화질 옵션을 입력할 수 있습니다
3. Enter 키를 누르면 기본 최고 화질이 선택됩니다

**예시:**
```bash
# CLI 실행
python run_collector.py

# 화질 선택 화면 예시:
📊 사용 가능한 화질 (통합 스트림):
  1. 360p (mp4) - 3.9MB

🎬 비디오 전용 스트림 (얼굴 분석용):
  2. 1080p (mp4) - 13.9MB [비디오만]
  3. 720p (mp4) - 7.7MB [비디오만]

화질을 선택하세요:
  - Enter: 최고 화질 (best)
  - 1: 통합 스트림 선택
  - 2-3: 비디오 전용 스트림 (얼굴 분석용)
  - 직접 입력: 'best', 'worst', 'best[height<=720]' 등
```

**💡 참고:** 
- **통합 스트림**: 비디오+오디오가 포함된 완전한 영상 (일반 시청용)
- **비디오 전용 스트림**: 비디오만 있고 오디오가 없는 스트림 (얼굴 분석용)
- 비디오 전용 스트림은 파일 크기가 작아서 얼굴 분석에 효율적입니다
- 0.0MB로 표시되는 것은 YouTube에서 파일 크기 정보를 제공하지 않기 때문입니다

### 2. Object Detection (객체 탐지) - NEW!
MediaPipe를 사용한 객체 탐지 및 Deepface 분석을 위한 데이터 준비 모듈입니다.

## Object Detection 모듈 사용법

### 1. 기본 사용법

```bash
# 객체 탐지 모듈 실행
python cli_object_detection.py

# 주석 생성 건너뛰기 (처리 속도 향상)
python cli_object_detection.py --skip-annotation
```

### 2. 모듈 구성

#### 핵심 클래스
- `DetectionConfig`: 탐지 설정 관리
- `FaceDetector`: Deepface 최적화 얼굴 탐지
- `MediaProcessor`: 비디오/이미지 처리 파이프라인
- `DetectionResultManager`: 탐지 결과 관리
- `DeepfacePreparator`: Deepface 입력 준비

#### 디렉토리 구조
```
src/object_detection/
├── __init__.py
├── config.py              # 설정 파일
├── face_detector.py       # 얼굴 탐지
├── processor.py           # 미디어 처리
├── result_manager.py      # 결과 관리
├── deepface_prep.py       # Deepface 준비
└── result/
    ├── detections/        # 탐지 결과 JSON
    ├── face_crops/        # 얼굴 크롭 이미지
    ├── annotated/         # 주석 비디오
    └── deepface_ready/    # Deepface 준비 데이터
```

### 3. 주요 기능

#### 얼굴 탐지 및 품질 평가
- MediaPipe Face Detection 사용
- 얼굴 랜드마크 추출
- 얼굴 방향 및 품질 평가
- Deepface 분석 준비 상태 확인

#### Deepface 최적화
- 얼굴 품질 필터링 (크기, 선명도, 밝기)
- 얼굴 정렬 (랜드마크 기반)
- 분석 타입별 준비 상태 분류
- 최적 얼굴 선택 알고리즘

#### 결과 관리
- JSON/CSV 형식 결과 저장
- 분석 리포트 생성
- 얼굴 크롭 이미지 저장
- Deepface 입력 리스트 생성

### 4. 설정 옵션

#### CLI 설정 메뉴
Object Detection CLI는 인터랙티브 설정 메뉴를 제공합니다:
- 얼굴 탐지 신뢰도
- 최소 얼굴 크기
- Deepface 준비 신뢰도
- 얼굴 품질 임계값
- **주석 미디어 저장 설정** (새로 추가!)
- 얼굴 크롭 저장 설정
- 탐지 JSON 저장 설정
- 프레임 간격
- 배치 크기
- GPU 사용 설정

#### 프로그래밍 방식 설정
```python
from src.object_detection import DetectionConfig

config = DetectionConfig(
    face_detection_confidence=0.5,      # 얼굴 탐지 신뢰도
    deepface_ready_confidence=0.8,      # Deepface 준비 신뢰도
    deepface_ready_min_size=100,        # 최소 얼굴 크기
    face_quality_threshold=0.6,         # 품질 임계값
    frame_interval=1,                   # 프레임 간격 (초)
    save_annotated_video=True,          # 주석 비디오 저장
    save_annotated_images=True,         # 주석 이미지 저장
    save_face_crops=True,               # 얼굴 크롭 저장
    save_detection_json=True            # JSON 결과 저장
)
```

### 5. Deepface 분석 준비

객체 탐지 결과는 다음 단계의 Deepface 분석을 위해 다음 정보를 포함합니다:

#### 필수 정보
- 얼굴 랜드마크 (눈, 코, 입 위치)
- 얼굴 방향 (pitch, yaw, roll)
- 얼굴 품질 (선명도, 밝기, 가림)
- Deepface 분석 준비 상태

#### 분석 타입별 준비
- 감정 분석 (Emotion Analysis)
- 나이/성별 분석 (Age/Gender Analysis)
- 인종 분석 (Race Analysis)
- 얼굴 인식 (Face Recognition)

### 6. 출력 파일

#### 탐지 결과 (JSON)
```json
{
  "movie_id": 1,
  "video_file": "trailer.mp4",
  "face_detections": [
    {
      "detection_id": "face_0001_001",
      "frame_number": 1,
      "timestamp": 0.0,
      "confidence": 0.95,
      "bbox": {"x": 100, "y": 150, "width": 80, "height": 80},
      "landmarks": [[110, 160], [150, 160], [130, 175], ...],
      "face_orientation": {"pitch": 0.0, "yaw": 15.0, "roll": 0.0},
      "face_quality": {"blur_score": 0.8, "brightness": 0.7, "occlusion_score": 0.0},
      "deepface_ready": {
        "emotion_analysis": true,
        "age_gender_analysis": true,
        "race_analysis": true,
        "face_recognition": true
      }
    }
  ],
  "face_summary": {
    "total_faces": 45,
    "deepface_ready_faces": 32,
    "high_confidence_faces": 28
  }
}
```

#### Deepface 입력 리스트
```json
{
  "version": "1.0.0",
  "total_faces": 32,
  "analysis_types": {
    "emotion_analysis": ["face_0001_001", "face_0001_002", ...],
    "age_gender_analysis": ["face_0001_001", "face_0001_002", ...],
    "race_analysis": ["face_0001_001", "face_0001_002", ...],
    "face_recognition": ["face_0001_001", "face_0001_002", ...]
  },
  "faces": [
    {
      "detection_id": "face_0001_001",
      "file_path": "deepface_ready/deepface_face_0001_001.jpg",
      "frame_number": 1,
      "timestamp": 0.0,
      "confidence": 0.95,
      "image_size": {"width": 120, "height": 120},
      "analysis_ready": {
        "emotion_analysis": true,
        "age_gender_analysis": true,
        "race_analysis": true,
        "face_recognition": true
      }
    }
  ]
}
```

## 기존 Video Extractor

비디오에서 얼굴과 포즈를 추출하는 프로그램입니다.

### 1. 기본 사용법

```bash
# 기본 설정으로 얼굴 추출
python video_extractor.py

# 포즈 추출
python video_extractor.py --type pose

# 다른 비디오 파일 사용
python video_extractor.py --video "path/to/video.mp4"
```

### 2. 명령줄 옵션

#### 기본 설정
- `--video, -v`: 비디오 파일 경로
- `--type, -t`: 추출 타입 (`face` 또는 `pose`)
- `--interval, -i`: 추출 간격 (초)

#### 출력 설정
- `--output-dir, -o`: 출력 디렉토리
- `--output-full-dir`: 전체 프레임 출력 디렉토리
- `--prefix`: 파일명 접두사
- `--no-full-frame`: 전체 프레임 저장 안함

#### 박스 설정
- `--box-color`: 박스 색상 (BGR 형식, 예: `0,255,0`)
- `--box-thickness`: 박스 두께
- `--no-confidence`: 신뢰도 표시 안함

#### 필터링 설정
- `--min-size`: 최소 크기 (픽셀)
- `--bbox-padding`: 포즈 박스 패딩

#### 얼굴 감지 설정
- `--face-model`: 얼굴 모델 (0: 근거리, 1: 원거리)
- `--face-confidence`: 얼굴 감지 신뢰도

#### 포즈 감지 설정
- `--pose-complexity`: 포즈 모델 복잡도 (0: 라이트, 1: 풀, 2: 헤비)
- `--pose-confidence`: 포즈 감지 신뢰도
- `--pose-tracking-confidence`: 포즈 추적 신뢰도

### 3. 설정 파일 사용

#### 설정 파일 생성
```bash
# 현재 설정을 파일로 저장
python video_extractor.py --save-config my_config.json
```

#### 설정 파일 사용
```bash
# 설정 파일로 실행
python video_extractor.py --config my_config.json
```

### 4. 사용 예시

```bash
# 포즈 추출, 5초 간격, 빨간색 박스
python video_extractor.py --type pose --interval 5 --box-color 0,0,255

# 얼굴 추출, 최소 크기 100픽셀, 신뢰도 0.8
python video_extractor.py --type face --min-size 100 --face-confidence 0.8

# 설정 파일 사용
python video_extractor.py --config config_example.json
```

## 설정 파일 형식

```json
{
  "video_path": "path/to/video.mp4",
  "extract_type": "face",
  "frame_interval": 3,
  "output_dir": "./extracted_images",
  "output_full_dir": "./extracted_images_full",
  "filename_prefix": "extracted",
  "save_full_frame": true,
  "box_color": [0, 255, 0],
  "box_thickness": 2,
  "show_confidence": true,
  "min_size": 80,
  "bbox_padding": 20,
  "face_model": 0,
  "face_confidence": 0.6,
  "pose_complexity": 1,
  "pose_smooth": true,
  "pose_confidence": 0.5,
  "pose_tracking_confidence": 0.5
}
```

## 출력 파일

- `extracted_images/`: 크롭된 이미지들
- `extracted_images_full/`: 전체 프레임에 박스가 그려진 이미지들

파일명 형식:
- 크롭: `{prefix}_{frame_number}_{index}.jpg`
- 전체: `{prefix}_full_{frame_number}_{index}.jpg` 