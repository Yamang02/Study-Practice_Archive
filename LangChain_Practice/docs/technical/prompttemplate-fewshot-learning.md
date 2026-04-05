---
title: "PromptTemplate & FewShotPromptTemplate 학습 가이드"
type: "technical"
tags: ["langchain", "prompttemplate", "fewshot", "examples", "exampleselector"]
date: "2025-08-18"
---

# PromptTemplate & FewShotPromptTemplate 학습 가이드

## 목적
LangChain의 PromptTemplate과 FewShotPromptTemplate을 체계적으로 학습하고, 실제 프로젝트에 적용 가능한 구조를 설계

## 핵심 내용

### 주요 기능/개념
- **PromptTemplate**: 변수 치환을 통한 동적 프롬프트 생성
- **ChatPromptTemplate**: 대화형 AI를 위한 구조화된 프롬프트
- **FewShotPromptTemplate**: 예시 기반 학습 가이드 제공
- **ExampleSelector**: 적절한 예시 자동 선택

### 구현
```python
# 커스텀 YAML 로더 구현
def load_chat_prompt_from_yaml(yaml_path: str, encoding: str = "utf-8") -> ChatPromptTemplate:
    """ChatPromptTemplate용 YAML 로더"""
    with open(yaml_path, 'r', encoding=encoding) as file:
        config = yaml.safe_load(file)
    
    if config.get('_type') != 'chat_prompt':
        raise ValueError(f"Expected _type 'chat_prompt' but got {config.get('_type')}")
    
    messages = []
    for message_config in config['messages']:
        msg_type = message_config.get('type')
        content = message_config.get('content')
        
        if msg_type == 'system':
            messages.append(SystemMessagePromptTemplate(
                prompt=PromptTemplate(input_variables=[], template=content)
            ))
        elif msg_type == 'human':
            input_vars = [var.strip('{}') for var in content.split('{') if '}' in content]
            messages.append(HumanMessagePromptTemplate(
                prompt=PromptTemplate(input_variables=input_vars, template=content)
            ))
    
    input_variables = config.get('input_variables', [])
    return ChatPromptTemplate(input_variables=input_variables, messages=messages)
```

### 설정
```yaml
# FewShot 예시 구조
examples:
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

## 결과 & 교훈

### 얻은 것
- 4차원 분류 체계를 통한 체계적인 예시 관리
- 커스텀 YAML 로더로 LangChain 한계 극복
- PromptHub에 성공적인 설계 패턴 저장

### 주의할 점
- **기술 문서 작성 시 반드시 템플릿 형식 준수**
- **구조화된 정보 제공으로 가독성 향상**
- **실제 구현 가능한 코드 예시 포함**

## 관련 문서
- [2025-08-18.md](../daily/2025-08-18.md)
- [prompt-template-externalization.md](prompt-template-externalization.md)
- [프로젝트 구현 코드](../../prompts/, ../../practice/)
