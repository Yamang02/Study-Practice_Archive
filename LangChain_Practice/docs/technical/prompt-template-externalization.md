---
title: "프롬프트 템플릿 외부화 가이드"
type: "technical"
tags: ["langchain", "prompt-template", "yaml", "externalization"]
date: "2025-08-18"
---

# 프롬프트 템플릿 외부화 가이드

## 개요
LangChain 프로젝트에서 하드코딩된 프롬프트 템플릿을 YAML 외부 파일로 분리하는 기술적 솔루션

## 문제 상황

### 기존 방식의 한계
```python
# 하드코딩된 프롬프트 템플릿
prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 도움이 되는 AI 어시스턴트입니다. 항상 한국어로 답변합니다."),
    ("user", "{question}")
])
```

**문제점**:
- 프롬프트 수정 시마다 Python 코드 변경 필요
- 버전 관리 및 재사용 어려움
- 비개발자의 프롬프트 수정 불가
- LangChain `load_prompt`가 ChatPromptTemplate 미지원

## 해결 방안

### 1. YAML 파일 구조 설계
```yaml
# prompts/basic_assistant.yaml
_type: chat_prompt
input_variables:
  - question
messages:
  - type: system
    content: 당신은 도움이 되는 AI 어시스턴트입니다. 항상 한국어로 답변합니다.
  - type: human
    content: "{question}"
```

### 2. 커스텀 YAML 로더 구현
```python
# prompt_loader.py
import yaml
from langchain_core.prompts import ChatPromptTemplate
from typing import Dict, Any, List

def load_chat_prompt_from_yaml(yaml_path: str, encoding: str = "utf-8") -> ChatPromptTemplate:
    """
    YAML 파일에서 ChatPromptTemplate을 로드합니다.
    
    Args:
        yaml_path: YAML 파일 경로
        encoding: 파일 인코딩 (기본값: utf-8)
    
    Returns:
        ChatPromptTemplate 객체
    """
    
    try:
        # YAML 파일 읽기
        with open(yaml_path, 'r', encoding=encoding) as file:
            config = yaml.safe_load(file)
        
        # 필수 필드 확인
        if config.get('_type') != 'chat_prompt':
            raise ValueError(f"YAML 파일의 _type이 'chat_prompt'가 아닙니다: {config.get('_type')}")
        
        if 'messages' not in config:
            raise ValueError("YAML 파일에 'messages' 필드가 없습니다.")
        
        # 메시지 목록을 튜플 형태로 변환
        messages = []
        for message in config['messages']:
            role = message.get('type', '')
            content = message.get('content', '')
            
            # role 매핑 (type -> role)
            role_mapping = {
                'system': 'system',
                'human': 'human', 
                'user': 'human',  # user는 human으로 매핑
                'ai': 'ai',
                'assistant': 'ai'  # assistant는 ai로 매핑
            }
            
            mapped_role = role_mapping.get(role, role)
            messages.append((mapped_role, content))
        
        # ChatPromptTemplate 생성
        prompt = ChatPromptTemplate.from_messages(messages)
        
        return prompt
        
    except FileNotFoundError:
        raise FileNotFoundError(f"YAML 파일을 찾을 수 없습니다: {yaml_path}")
    except yaml.YAMLError as e:
        raise ValueError(f"YAML 파싱 오류: {e}")
    except Exception as e:
        raise RuntimeError(f"ChatPromptTemplate 로드 실패: {e}")
```

### 3. 사용법
```python
from prompt_loader import load_chat_prompt_from_yaml

# YAML 파일에서 프롬프트 로드
prompt = load_chat_prompt_from_yaml("prompts/basic_assistant.yaml")

# 기존과 동일한 방식으로 사용
formatted = prompt.format(question="안녕하세요!")
```

## 구현 세부사항

### YAML 스키마 정의
```yaml
_type: chat_prompt                    # 필수: 'chat_prompt' 고정값
input_variables:                      # 선택: 입력 변수 목록
  - variable_name
messages:                            # 필수: 메시지 목록
  - type: system|human|user|ai|assistant  # 메시지 역할
    content: "메시지 내용"             # 메시지 내용 (변수 {variable} 사용 가능)
```

### 역할 매핑 규칙
- `system` → `system`: 시스템 메시지
- `human`, `user` → `human`: 사용자 메시지
- `ai`, `assistant` → `ai`: AI 응답 메시지

### 에러 처리
- **파일 없음**: `FileNotFoundError` 발생
- **YAML 파싱 오류**: `ValueError` 발생  
- **스키마 오류**: `ValueError` 발생
- **기타 오류**: `RuntimeError` 발생

## 리팩토링 적용 사례

### Before
```python
def test_simple_prompt_save():
    prompt = ChatPromptTemplate.from_messages([
        ("system", "당신은 도움이 되는 AI 어시스턴트입니다. 항상 한국어로 답변합니다."),
        ("user", "{question}")
    ])
```

### After
```python
def test_simple_prompt_save():
    prompt = load_chat_prompt_from_yaml("prompts/basic_assistant.yaml", encoding="utf-8")
```

## 장점 및 효과

### 유지보수성 향상
- 프롬프트 수정 시 Python 코드 변경 불필요
- 설정과 로직의 분리로 코드 복잡도 감소

### 재사용성 증대
- YAML 파일을 다른 프로젝트에서 재활용 가능
- 표준화된 프롬프트 템플릿 관리

### 협업 효율성
- 비개발자도 YAML 파일 수정으로 프롬프트 변경 가능
- Git을 통한 프롬프트 변경사항 추적

### 확장성
- 새로운 프롬프트 추가 시 YAML 파일만 생성
- 동적 프롬프트 로딩 및 Hot-reload 가능

## 모범 사례

### 파일 구조
```
prompts/
├── basic_assistant.yaml
├── simplification_feedback.yaml
├── file_management_antipattern.yaml
└── research_websearch.yaml
```

### 네이밍 컨벤션
- 파일명: `[purpose]_[context].yaml` (예: `basic_assistant.yaml`)
- 변수명: snake_case 사용
- 내용: 명확하고 구체적인 지시사항

### 버전 관리
```yaml
# 프롬프트 템플릿에 메타데이터 추가 권장
_type: chat_prompt
_version: "1.0"
_description: "기본 AI 어시스턴트 프롬프트"
_created: "2025-08-18"
```

## 확장 계획
- **스키마 검증**: YAML 파일 구조 자동 검증
- **템플릿 상속**: 공통 베이스 템플릿 상속 기능
- **다국어 지원**: 언어별 프롬프트 파일 관리
- **Hot-reload**: 파일 변경 시 자동 재로딩
