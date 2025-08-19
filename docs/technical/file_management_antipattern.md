# File Management Antipattern - 파일 관리 안티패턴

## 🚫 Bad Cases

### 1. 불필요한 별도 requirements.txt 생성
**문제**: SemanticSimilarityExampleSelector 실습을 위해 `practice/requirements_semantic_selector.txt`를 별도로 생성

**잘못된 이유**:
- 프로젝트 루트에 이미 `requirements.txt`가 존재함
- 중복된 의존성 관리로 혼란 야기
- 패키지 버전 관리의 일관성 저하
- 프로젝트 구조의 복잡성 증가

**올바른 방법**:
- 루트 `requirements.txt`에 필요한 패키지 추가
- 프로젝트 전체의 의존성을 한 곳에서 관리
- 버전 충돌 방지 및 일관성 유지

**수정 결과**:
```diff
# requirements.txt에 추가
+ langchain-community>=0.2.0
+ chromadb>=0.4.0
+ openai>=1.0.0
```

### 2. 기존 안티패턴들
- `_test`, `_debug`, `_fixed`, `_v2` 등의 임시 파일명 사용
- 관련 기능을 여러 파일로 분산
- 테스트/디버그 파일의 즉시 정리 부족

## ✅ Best Practices

### 1. 단일 의존성 관리
- 프로젝트 루트에 하나의 `requirements.txt` 유지
- 모든 필요한 패키지를 통합 관리
- 버전 호환성 및 일관성 보장

### 2. 명확한 파일 구조
- 기능별로 논리적 그룹화
- 불필요한 중복 파일 제거
- 프로젝트 가독성 향상

### 3. 즉시 정리 원칙
- 임시 파일 사용 후 즉시 삭제
- 테스트/디버그 파일의 체계적 관리
- 깔끔한 프로젝트 구조 유지
