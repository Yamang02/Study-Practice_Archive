---
title: "PromptHub 자동화 시스템"
type: "technical"
tags: ["langsmith", "prompthub", "automation"]
date: "2025-08-18"
---

# PromptHub 자동화 시스템

## 목적
성공적인 AI-Human 협업 패턴을 LangSmith PromptHub에 자동으로 저장하여 재현 가능하게 만들기

## 핵심 아이디어
사용자 피드백과 AI agent rules 기반으로 성공/실패 패턴을 수동으로 식별하고 재현 가능한 프롬프트로 저장

## 실제 구현 방식

### 1. 패턴 감지 (Manual Detection)
- **AI agent rules**: 행동 원칙 및 금지사항 정의
- **사용자 피드백**: "정확해", "좋아", "너무 복잡해" 등의 만족도 지표
- **수동 분석**: 성공/실패 사례를 개발자가 직접 분석

### 2. 프롬프트 템플릿 생성
- **성공 패턴**: `[pattern_type]_v[version]` 네이밍 컨벤션
- **실패 방지 패턴**: `[problem]_antipattern_v[version]` 형식
- **구조화된 템플릿**: ChatPromptTemplate 사용

### 3. LangSmith PromptHub 저장
```python
client.push_prompt(
    prompt_name="simplification_feedback_v1", 
    object=prompt,
    tags=["success-pattern", "feedback-response"]
)
```

## 완료된 성과
- ✅ LangSmith 연동 및 API 테스트
- ✅ 성공 패턴 프롬프트 저장: `simplification_feedback_v1`
- ✅ 웹 검색 패턴 저장: `research_websearch_v1`  
- ✅ Bad Case 방지 패턴: `file_management_antipattern_v1`
- ✅ 체계적 네이밍 컨벤션 확립
