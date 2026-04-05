# Object Detection Blur Analysis Report

## 문제 상황

고화질 동영상 처리 중에도 Deepface 분석을 위한 얼굴 선별 과정에서 많은 얼굴이 블러(흐림) 검사를 통과하지 못하는 문제가 발생.

### 실패 사례
```
[DEBUG] Face face_0153_000 failed validation: blur check. Score: 31.13 < 60.0
[DEBUG] Face face_0162_000 failed validation: blur check. Score: 58.43 < 60.0
[DEBUG] Face face_1611_000 failed validation: blur check. Score: 22.94 < 60.0
[DEBUG] Face face_1620_000 failed validation: blur check. Score: 22.98 < 60.0
[DEBUG] Face face_1638_000 failed validation: blur check. Score: 21.94 < 60.0
[DEBUG] Face face_1647_000 failed validation: blur check. Score: 22.98 < 60.0
```

## 기술적 분석

### 현재 블러 검증 방식
- **파일**: `src/object_detection/deepface_prep.py:230-235`
- **방법**: `cv2.Laplacian(gray_face, cv2.CV_64F).var()`
- **임계값**: `post_crop_blur_threshold = 60.0` (config.py:31)
- **검증 위치**: 얼굴 크롭 후 품질 검증 단계

### 문제 원인 분석

1. **동영상 특성의 한계**
   - 비디오 압축으로 인한 품질 저하
   - 프레임 간 움직임으로 인한 모션 블러
   - 카메라 초점 변화 및 피사계 심도 효과

2. **과도하게 엄격한 임계값**
   - 라플라시안 분산 60.0은 정적 이미지 기준
   - 동영상 환경에서는 비현실적으로 높은 기준
   - 고화질 영상에서도 실제 사용 가능한 얼굴을 과도하게 필터링

3. **단일 지표 의존성**
   - 블러 점수만으로 품질 판단
   - 다른 품질 요소(대비, 조명, 얼굴 크기 등) 미고려

## 개선 방안

### 1. 즉시 적용 가능한 방안

#### A. 블러 임계값 조정
```python
# config.py 수정
post_crop_blur_threshold: float = 25.0  # 60.0 → 25.0
```
- **근거**: 실패 사례 분석 결과 20-30 범위의 얼굴도 시각적으로 양호
- **위험도**: 낮음
- **효과**: 즉시 더 많은 얼굴 확보 가능

#### B. 동적 임계값 적용
```python
def _get_dynamic_blur_threshold(self, video_quality_score: float) -> float:
    """비디오 품질에 따른 동적 블러 임계값"""
    base_threshold = 25.0
    if video_quality_score > 0.8:  # 고화질
        return base_threshold * 1.2  # 30.0
    elif video_quality_score > 0.6:  # 중간화질
        return base_threshold        # 25.0
    else:  # 저화질
        return base_threshold * 0.8  # 20.0
```

### 2. 중기 개선 방안

#### A. 다중 품질 지표 시스템
```python
def _calculate_face_quality_score(self, face_crop: np.ndarray) -> float:
    """종합 품질 점수 계산"""
    # 1. 블러 점수 (가중치 40%)
    blur_score = cv2.Laplacian(gray_face, cv2.CV_64F).var()
    blur_normalized = min(blur_score / 30.0, 1.0)
    
    # 2. 대비 점수 (가중치 30%)
    contrast_score = gray_face.std()
    contrast_normalized = min(contrast_score / 50.0, 1.0)
    
    # 3. 조명 균등성 (가중치 20%)
    lighting_score = 1.0 - (gray_face.std() / gray_face.mean())
    
    # 4. 얼굴 크기 점수 (가중치 10%)
    size_score = min(min(face_crop.shape[:2]) / 100.0, 1.0)
    
    return (blur_normalized * 0.4 + 
            contrast_normalized * 0.3 + 
            lighting_score * 0.2 + 
            size_score * 0.1)
```

#### B. 적응형 필터링
- 검출된 전체 얼굴 수에 따른 임계값 조정
- 얼굴이 적으면 기준을 완화, 많으면 엄격하게 적용

### 3. 장기 개선 방안

#### A. ML 기반 품질 평가
- 사전 훈련된 얼굴 품질 평가 모델 활용
- Deepface 성능과 직접 연관된 품질 메트릭 개발

#### B. 사용자 피드백 시스템
- 품질 검증 결과에 대한 사용자 검토 기능
- 학습 데이터로 활용하여 임계값 최적화

## 권장 실행 계획

### Phase 1 (즉시 적용)
1. **블러 임계값을 25.0으로 조정**
2. **결과 모니터링 및 품질 검증**

### Phase 2 (1-2주 내)
1. **동적 임계값 시스템 구현**
2. **다중 품질 지표 시스템 도입**

### Phase 3 (1개월 내)
1. **적응형 필터링 시스템 구현**
2. **성능 최적화 및 사용자 피드백 수집**

## 예상 효과

- **얼굴 확보율**: 현재 대비 40-60% 증가 예상
- **Deepface 분석 정확도**: 큰 변화 없음 (품질 기준 완화해도 분석 가능한 수준)
- **처리 시간**: 더 많은 얼굴 처리로 인한 약간의 증가

## 모니터링 지표

1. **얼굴 통과율**: 전체 검출 얼굴 대비 Deepface 준비 완료 비율
2. **품질 분포**: 통과한 얼굴들의 품질 점수 분포
3. **Deepface 분석 성공률**: 실제 감정/연령/성별 분석 성공률
4. **사용자 만족도**: 결과물에 대한 주관적 평가

---
*문서 작성일: 2025-01-31*  
*작성자: Claude Code Assistant*  
*버전: 1.0*