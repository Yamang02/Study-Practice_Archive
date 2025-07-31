# CineFeel Pipeline - 단계별 처리 분석 및 CLI 옵션 설계

## 현재 처리 단계 분석

### 전체 파이프라인 구조 (`cli_object_detection.py:process_source`)

```
1. 소스 파일 로드 및 전처리
   ├── 파일 타입 검증 (.mp4, .avi, .mov vs 이미지)
   ├── movie_id 추출 (파일명 기반)
   └── MediaProcessor 초기화

2. 얼굴/객체 탐지 (Core Detection)
   ├── 비디오: processor.process_video()
   ├── 이미지: processor.process_image()
   └── 탐지 결과 반환 (detections)

3. 기본 결과 저장 (Basic Results)
   ├── JSON 출력 디렉토리 생성
   ├── 탐지 결과 JSON 저장 (_detections.json)
   └── [DEBUG] 탐지 통계 출력

4. 미디어 주석 생성 (Annotation)
   ├── 설정 확인 (save_annotated_video/images)
   └── 주석 추가된 미디어 생성

5. 얼굴 크롭 저장 (Face Crops)
   ├── 모든 탐지된 얼굴 크롭 생성
   └── all_faces 디렉토리에 저장

6. Deepface 분석 준비 (Deepface Preparation)
   ├── DeepfacePreparator 초기화
   ├── 요구사항 검증 (validate_deepface_requirements)
   ├── 품질 필터링 및 얼굴 준비 (prepare_face_data)
   ├── deepface_ready 디렉토리에 고품질 얼굴 저장
   └── Deepface 입력 리스트 생성 (_deepface_input.json)

7. 최종 분석 리포트 (Final Report)
   ├── 통계 계산 (deepface_prepared_count)
   └── 분석 리포트 생성 (_report.json)
```

## 권장 CLI 단계별 옵션 설계

### Phase 1: 기본 단계 분리

#### Option 1: `--stages` 플래그
```bash
python cli_object_detection.py --stages detection,crops,deepface
python cli_object_detection.py --stages detection,annotation
python cli_object_detection.py --stages deepface,report
```

**가능한 단계:**
- `detection`: 얼굴/객체 탐지만 수행
- `crops`: 얼굴 크롭 저장
- `annotation`: 주석 미디어 생성
- `deepface`: Deepface 분석 준비
- `report`: 최종 분석 리포트 생성
- `all`: 전체 단계 수행 (기본값)

#### Option 2: `--skip` 플래그 (역방향)
```bash
python cli_object_detection.py --skip annotation,crops
python cli_object_detection.py --skip deepface
```

### Phase 2: 고급 단계 제어

#### Option 3: `--resume-from` 옵션
```bash
# 기존 detection 결과부터 시작
python cli_object_detection.py --resume-from detection --input-json path/to/detections.json

# Deepface 준비부터 재시작
python cli_object_detection.py --resume-from deepface --input-json path/to/detections.json
```

#### Option 4: `--output-only` 옵션
```bash
# 결과만 새로 생성 (탐지는 건너뛰고)
python cli_object_detection.py --output-only crops,annotation
```

## 추천 구현 방식

### 1단계: 단순 플래그 시스템
```python
class ProcessingStages:
    DETECTION = "detection"
    CROPS = "crops" 
    ANNOTATION = "annotation"
    DEEPFACE = "deepface"
    REPORT = "report"
    ALL = "all"

def process_source_staged(self, source_path: Path, stages: List[str]):
    """단계별 소스 처리"""
    if ProcessingStages.ALL in stages:
        stages = [ProcessingStages.DETECTION, ProcessingStages.CROPS, 
                 ProcessingStages.ANNOTATION, ProcessingStages.DEEPFACE, 
                 ProcessingStages.REPORT]
    
    # 1. Detection Stage
    if ProcessingStages.DETECTION in stages:
        detections = self._run_detection(source_path, movie_id)
        self._save_detection_results(detections, detection_file)
    else:
        detections = self._load_existing_detections(detection_file)
    
    # 2. Crops Stage
    if ProcessingStages.CROPS in stages and detections.get('face_detections'):
        self._save_face_crops(source_path, detections, movie_id)
    
    # 3. Annotation Stage  
    if ProcessingStages.ANNOTATION in stages:
        self._create_annotated_media(source_path, detections, movie_id)
    
    # 4. Deepface Stage
    if ProcessingStages.DEEPFACE in stages and detections.get('face_detections'):
        prepared_data = self._prepare_deepface_data(detections, source_path, movie_id)
        self._create_deepface_input_list(prepared_data, input_list_file)
    
    # 5. Report Stage
    if ProcessingStages.REPORT in stages:
        self._create_analysis_report(detections, report_file, prepared_data)
```

### 2단계: 의존성 관리
```python
STAGE_DEPENDENCIES = {
    ProcessingStages.CROPS: [ProcessingStages.DETECTION],
    ProcessingStages.ANNOTATION: [ProcessingStages.DETECTION],
    ProcessingStages.DEEPFACE: [ProcessingStages.DETECTION],
    ProcessingStages.REPORT: [ProcessingStages.DETECTION]
}

def validate_stage_dependencies(self, requested_stages: List[str]) -> List[str]:
    """단계 의존성 검증 및 자동 추가"""
    final_stages = set(requested_stages)
    
    for stage in requested_stages:
        if stage in STAGE_DEPENDENCIES:
            final_stages.update(STAGE_DEPENDENCIES[stage])
    
    return list(final_stages)
```

## 구체적 사용 시나리오

### 시나리오 1: 빠른 탐지 테스트
```bash
# 탐지만 수행하여 결과 확인
python cli_object_detection.py --stages detection
```

### 시나리오 2: 설정 조정 후 Deepface만 재실행
```bash
# 블러 임계값 조정 후 Deepface 준비 재실행
python cli_object_detection.py --stages deepface,report
```

### 시나리오 3: 주석 미디어만 생성
```bash
# 이미 탐지된 결과로 주석 비디오만 생성
python cli_object_detection.py --stages annotation
```

### 시나리오 4: 전체 파이프라인 (기본)
```bash
# 모든 단계 수행
python cli_object_detection.py --stages all
# 또는
python cli_object_detection.py  # 기본값
```

## 구현 우선순위

### High Priority
1. **`--stages` 플래그 구현**
   - detection, crops, annotation, deepface, report, all
   - 의존성 자동 해결

### Medium Priority  
2. **기존 결과 재사용 로직**
   - JSON 파일 존재 시 탐지 건너뛰기
   - 단계별 캐싱 메커니즘

### Low Priority
3. **`--resume-from` 고급 옵션**
4. **설정별 단계 활성화/비활성화**

---
*분석 완료일: 2025-01-31*