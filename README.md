# Video Extractor

비디오에서 얼굴과 포즈를 추출하는 프로그램입니다.

## 설치

```bash
pip install opencv-python mediapipe
```

## 사용법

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