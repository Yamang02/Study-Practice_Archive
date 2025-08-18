---
title: "TODO 리스트 - 2025-08-18"
type: "todo"
tags: ["todo", "planning", "prompthub", "langchain"]
date: "2025-08-18"
---

# TODO 리스트 - 2025-08-18

## 🔥 긴급/중요
- [ ] 없음 (현재 진행 중인 작업들이 원활)

## 🎯 주요 작업
- [ ] **FewShotPromptTemplate 구현**
  - 최소 2개 이상의 예시로 구성
  - 같은 질문의 FewShot 적용 전·후 비교
- [ ] **SemanticSimilarityExampleSelector 실습**
  - 입력 질문과 가장 유사한 예시 선택 기능
  - 벡터 DB 연동 준비

## 🔧 개선/리팩토링
- [ ] **prompthub_manager.py 동적 구조 개선**
  - 하드코딩된 프롬프트 저장 로직을 동적으로 변경
  - YAML 파일 목록 자동 스캔 및 저장
  - 프롬프트 메타데이터 기반 자동 태그 생성
- [ ] **프롬프트 템플릿 버전 관리 시스템**
  - 버전별 변경사항 추적
  - 자동 백업 및 롤백 기능

## 📚 학습/연구
- [ ] **Vector DB 연동 방법 조사**
  - Chroma, FAISS, Pinecone 비교 분석
  - src/ 폴더 내용 임베딩 준비
- [ ] **RAG 시스템 설계**
  - 포트폴리오 데이터 RAG화 방안 검토

## 📝 문서화
- [ ] **FewShotPromptTemplate 학습 내용 정리**
- [ ] **벡터 DB 연동 기술 문서 작성**
- [ ] **프롬프트 엔지니어링 가이드 정리**

## ✅ 완료
- [x] **PromptTemplate 기본 개념 학습** ✅ 2025-08-18
- [x] **ChatPromptTemplate YAML 외부화** ✅ 2025-08-18  
- [x] **포트폴리오 소개 템플릿 구현** ✅ 2025-08-18
- [x] **LLM 연동 테스트 및 답변 품질 검증** ✅ 2025-08-18
- [x] **성공 프롬프트 패턴 LangSmith 저장** ✅ 2025-08-18
- [x] **프로젝트 구조 정리 (utils, practice 폴더)** ✅ 2025-08-18

## 📅 일정
| 작업 | 우선순위 | 예상시간 | 마감일 |
|------|----------|----------|--------|
| FewShotPromptTemplate 구현 | High | 3-4h | 2025-08-19 |
| prompthub_manager.py 개선 | Mid | 2-3h | 2025-08-20 |
| Vector DB 연동 조사 | Mid | 2h | 2025-08-21 |
| SemanticSimilarityExampleSelector | High | 4-5h | 2025-08-22 |

## 🚀 다음 주/월 계획
- [ ] **완전한 포트폴리오 RAG 시스템 구축**
  - src/ 폴더 전체 내용을 벡터 DB에 저장
  - 자연어 질문으로 포트폴리오 정보 검색
- [ ] **프롬프트 템플릿 라이브러리 구축**
  - 다양한 도메인별 템플릿 수집
  - 자동 성능 평가 시스템
- [ ] **AI 포트폴리오 챗봇 완성**
  - 실제 배포 가능한 수준으로 개발
