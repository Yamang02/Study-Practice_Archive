# CineFeel 프로젝트 대화 로그

## 2025-07-31

### 얼굴 파일명 생성 조건 분석

#### 현재 파일명 생성 구조

**1. 기본 얼굴 크롭 파일명 (all_faces)**
```python
# processor.py에서 생성
filename = f"{movie_id:04d}_{face.detection_id}.jpg"
```

**2. Deepface 준비 파일명 (deepface_ready)**
```python
# deepface_prep.py에서 생성
filename = f"{movie_id:04d}_deepface_{face.detection_id}.jpg"
```

**3. detection_id 생성 조건**
```python
# face_detector.py에서 생성
detection_id = f"face_{frame_number:04d}_{i:03d}"
```

#### 실제 파일명 예시

**기본 얼굴 크롭:**
- `0001_face_0162_000.jpg` (영화ID_face_프레임번호_얼굴인덱스.jpg)
- `0001_face_0153_000.jpg`

**Deepface 준비:**
- `0001_deepface_face_0162_000.jpg` (영화ID_deepface_face_프레임번호_얼굴인덱스.jpg)
- `0001_deepface_face_0153_000.jpg`

#### 파일명 구성 요소

1. **영화 ID**: `0001` (4자리 0패딩)
2. **구분자**: 
   - 기본: `face_`
   - Deepface: `deepface_face_`
3. **프레임 번호**: `0162`, `0153` (4자리 0패딩)
4. **얼굴 인덱스**: `000`, `001` (3자리 0패딩, 같은 프레임에서 여러 얼굴)
5. **확장자**: `.jpg`

#### 현재 Deepface 조건 (엄격함)

- **신뢰도**: `deepface_ready_confidence` (기본값: 0.8)
- **최소 얼굴 크기**: `deepface_ready_min_size` (기본값: 100px)
- **품질 임계값**: `face_quality_threshold` (기본값: 0.6)
- **밝기 범위**: 0.3-0.9
- **얼굴 방향**: yaw < 30도, roll < 15도

### Deepface 조건 완화 요구사항

**목표**: 최대한 많은 얼굴 데이터가 Deepface 분석 모듈로 넘어가도록 조건 완화

**구현된 구조**:
1. **딕셔너리 기반 설정**: 엄격도별 설정값을 딕셔너리로 관리
2. **4단계 엄격도**: strict, normal, relaxed, max_relaxed
3. **동적 CLI**: 설정에 따라 자동으로 옵션 생성

#### 엄격도별 설정값

```python
deepface_strictness_configs = {
    "strict": {
        "min_confidence": 0.9,
        "min_face_size": 120,
        "quality_threshold": 0.8,
        "brightness_min": 0.4,
        "brightness_max": 0.8,
        "max_yaw": 15.0,
        "max_roll": 10.0,
        "blur_threshold": 50.0,
        "description": "엄격한 조건 - 고품질 얼굴만"
    },
    "normal": {
        "min_confidence": 0.8,
        "min_face_size": 100,
        "quality_threshold": 0.6,
        "brightness_min": 0.3,
        "brightness_max": 0.9,
        "max_yaw": 30.0,
        "max_roll": 15.0,
        "blur_threshold": 25.0,
        "description": "일반 조건 - 기본 설정"
    },
    "relaxed": {
        "min_confidence": 0.5,
        "min_face_size": 50,
        "quality_threshold": 0.3,
        "brightness_min": 0.1,
        "brightness_max": 0.98,
        "max_yaw": 45.0,
        "max_roll": 30.0,
        "blur_threshold": 15.0,
        "description": "완화된 조건 - 더 많은 얼굴 포함"
    },
    "max_relaxed": {
        "min_confidence": 0.3,
        "min_face_size": 30,
        "quality_threshold": 0.1,
        "brightness_min": 0.05,
        "brightness_max": 0.99,
        "max_yaw": 60.0,
        "max_roll": 45.0,
        "blur_threshold": 5.0,
        "description": "최대 완화 조건 - 최대한 많은 얼굴 포함"
    }
}
```

#### 장점
1. **확장성**: 새로운 엄격도 레벨 쉽게 추가 가능
2. **유지보수성**: 설정값 중앙 집중 관리
3. **가독성**: 각 레벨별 설명 포함
4. **유연성**: 런타임에 설정 변경 가능

### 영상 밝기 문제 및 해결 방안

#### 문제 상황
- 고화질 동영상에서도 밝기가 낮아 Deepface 품질 검사를 통과하지 못하는 얼굴이 많음
- 현재 normal 설정의 밝기 범위: 0.3-0.9 (30%-90%)가 너무 제한적

#### 해결 방안 검토

**Option 1: 영상 밝기 조절 (전처리)**
- 장점: 실제 품질 향상, Deepface 정확도 상승
- 단점: 처리 시간 50-100% 증가, 메모리 사용량 증가, 아티팩트 발생 가능

**Option 2: 조건 완화 (채택)**
- 장점: 즉시 적용 가능, 처리 속도 빠름, 이미 구현된 4단계 시스템 활용
- 단점: 저품질 데이터 포함 가능성

#### 최종 결정사항

**조건 완화 우선 적용** - 이미 구현된 엄격도 시스템 활용
```
CLI → 소스 선택 → Deepface 조건 엄격도 → "4. Max_Relaxed" 선택
```

**엄격도별 밝기 범위:**
- Normal: 30%-90%
- Relaxed: 10%-98%
- **Max_Relaxed: 5%-99%** (채택)

#### 실행 계획
1. **1단계**: 각 데이터별로 엄격도 조건을 단계적으로 완화하며 테스트
2. **2단계**: 결과 분석 후 필요시 선택적 밝기 조절 기능 추가 검토
3. **모니터링**: 얼굴 추출률과 Deepface 분석 정확도 균형점 찾기

### 설정값 적용 문제 발견 및 해결

#### 문제 상황
- 엄격도를 변경했음에도 여전히 기본값이 적용됨
- 밝기값 0.27~0.29가 relaxed (0.1-0.98) 범위에 있는데도 `[0.3, 0.9]` 기준으로 검사됨
- 블러 점수 22~23이 relaxed (15.0) 범위에 있는데도 `25.0` 기준으로 검사됨

#### 원인 분석
```python
# deepface_prep.py에 이런 패턴의 코드가 있었음
brightness_min = self.deepface_requirements.get("brightness_min")
brightness_max = self.deepface_requirements.get("brightness_max")

# 설정값이 없으면 기본값 사용
if brightness_min is None:
    brightness_min = 0.3  # 하드코딩된 기본값
if brightness_max is None:
    brightness_max = 0.9  # 하드코딩된 기본값
```

**문제점**: 조건분기로 기본값을 설정하는 방식이 복잡하고 누락 가능성 있음

#### 해결책
```python
# 수정된 코드 - get() 메서드의 기본값 파라미터 활용
brightness_min = self.deepface_requirements.get("brightness_min", self.config.post_crop_brightness_min)
brightness_max = self.deepface_requirements.get("brightness_max", self.config.post_crop_brightness_max)
blur_threshold = self.deepface_requirements.get("blur_threshold", self.config.post_crop_blur_threshold)
```

#### 수정된 부분
1. `_filter_deepface_ready_faces()`: 초기 필터링 단계의 밝기 검증
2. `_validate_face_quality()`: 크롭 후 품질 검증 단계의 밝기 및 블러 검증
3. 모든 하드코딩된 기본값을 config의 동적 값 또는 적절한 기본값으로 교체

#### 결과
- 이제 relaxed/max_relaxed 설정이 제대로 적용됨
- 밝기 0.05-0.99, 블러 5.0-15.0 범위의 완화된 조건 사용 가능

---
*기록일: 2025-01-31*
*업데이트: 설정값 적용 문제 해결*