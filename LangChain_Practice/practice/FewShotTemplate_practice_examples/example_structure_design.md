# FewShotTemplate Examples 구조 설계

## 📊 Example 분류 체계

### 1. 질문 유형별 분류 (Question Type)
- **technical**: 기술적 구현, 아키텍처, 도구 선택
- **achievement**: 성과, 결과, 임팩트, 지표
- **learning**: 학습, 성장, 깨달음, 개선점
- **process**: 개발 과정, 문제 해결, 의사결정
- **comparison**: 비교 분석, 차별화 포인트

### 2. 프로젝트 도메인별 분류 (Domain)
- **ai_ml**: AI/ML, LLM, 자연어 처리
- **web_service**: 웹 서비스, 사용자 관리, 실제 운영
- **research**: 연구, 실험, 데이터 분석
- **infrastructure**: 배포, 모니터링, 성능 최적화

### 3. 답변 스타일별 분류 (Style)
- **detailed**: 구체적, 기술적, 코드/수치 포함
- **conceptual**: 개념적, 원리 설명, 이론 기반
- **experiential**: 경험적, 회고적, 개인적 인사이트

### 4. 복잡도별 분류 (Complexity)
- **basic**: 간단한 설명, 핵심 포인트 중심
- **intermediate**: 중간 수준, 일부 세부사항 포함
- **advanced**: 심화 내용, 전문적 설명

## 📁 파일 구조

```
FewShotTemplate_practice_examples/
├── by_question_type/
│   ├── technical_examples.yaml
│   ├── achievement_examples.yaml
│   ├── learning_examples.yaml
│   ├── process_examples.yaml
│   └── comparison_examples.yaml
├── by_domain/
│   ├── ai_ml_examples.yaml
│   ├── web_service_examples.yaml
│   ├── research_examples.yaml
│   └── infrastructure_examples.yaml
├── by_style/
│   ├── detailed_examples.yaml
│   ├── conceptual_examples.yaml
│   └── experiential_examples.yaml
└── combined/
    └── all_examples_combined.yaml
```

## 🎯 Example 메타데이터 구조

각 Example은 다음 메타데이터를 포함:

```yaml
- question: "질문 내용"
  project_name: "프로젝트명"
  project_type: "ai_ml|web_service|research|infrastructure"
  question_type: "technical|achievement|learning|process|comparison"
  answer_style: "detailed|conceptual|experiential"
  complexity: "basic|intermediate|advanced"
  tech_stack: "관련 기술"
  keywords: ["키워드1", "키워드2", "키워드3"]
  answer: |
    답변 내용...
```

## 📈 ExampleSelector 활용 전략

### 1. SemanticSimilarityExampleSelector
- 질문의 의미적 유사성 기반 선택
- 임베딩 벡터 거리 계산
- 가장 관련성 높은 예시 자동 선택

### 2. Custom Example Selector
- 프로젝트 타입별 필터링
- 질문 유형별 우선순위
- 복잡도별 답변 스타일 매칭

### 3. Hybrid Selector
- 의미적 유사성 + 메타데이터 필터링
- 다양성 보장 (같은 타입만 선택 방지)
- 답변 품질과 다양성의 균형

## 🚀 단계적 구현 계획

1. **1단계**: 질문 유형별 기본 예시 생성 (5개 유형 × 3개씩 = 15개)
2. **2단계**: 프로젝트별 특화 예시 추가 (3개 프로젝트 × 5개씩 = 15개)
3. **3단계**: 답변 스타일 다양화 (기존 예시 변형 + 신규 10개)
4. **4단계**: ExampleSelector 구현 및 테스트
5. **5단계**: 성능 평가 및 최적화
