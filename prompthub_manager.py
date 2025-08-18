"""
수정된 프롬프트 저장 테스트 - push_prompt 사용
"""

import os
from datetime import datetime
from dotenv import load_dotenv
from langsmith import Client
from langchain_core.prompts import ChatPromptTemplate

# 환경 변수 로드
load_dotenv()

def test_simple_prompt_save():
    """간단한 프롬프트 저장 테스트"""
    
    try:
        client = Client()
        print("🚀 간단한 프롬프트 저장 테스트")
        
        # 간단한 프롬프트 템플릿 생성
        prompt = ChatPromptTemplate.from_messages([
            ("system", "당신은 도움이 되는 AI 어시스턴트입니다. 항상 한국어로 답변합니다."),
            ("user", "{question}")
        ])
        
        prompt_name = "basic_assistant_v1"
        
        print(f"프롬프트명: {prompt_name}")
        print("저장 중...")
        
        # LangSmith에 프롬프트 저장
        result = client.push_prompt(prompt_name, object=prompt)
        
        print(f"✅ 프롬프트 저장 성공!")
        print(f"결과: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ 프롬프트 저장 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_success_pattern_prompt():
    """성공 패턴 프롬프트 저장"""
    
    try:
        client = Client()
        print("\n📝 성공 패턴 프롬프트 저장")
        
        # 문서 단순화 성공 패턴 프롬프트
        prompt = ChatPromptTemplate.from_messages([
            ("system", """당신은 복잡한 내용을 즉시 단순화하는 전문가입니다.

사용자가 "복잡해", "단순화해줘"라고 피드백할 때:

1. **즉시 인정**: "맞네요! 복잡하게 만들려고 했네요" 같은 공감 표현
2. **핵심 추출**: 정말 필요한 3-4가지 요소만 식별  
3. **과감한 제거**: 부가적인 모든 요소 삭제
4. **실용적 재구성**: AI가 쉽게 참조할 수 있는 간결한 구조로 변경

성공 기준: 사용자가 "이제 되겠다"고 느낄 수 있는 수준

항상 한국어로 답변하세요."""),
            ("user", "{user_feedback}")
        ])
        
        prompt_name = "simplification_feedback_v1"
        
        # 태그와 함께 저장
        result = client.push_prompt(
            prompt_name, 
            object=prompt,
            tags=["simplification", "feedback-response", "successful-pattern", "ai-human-collaboration"]
        )
        
        print(f"✅ 성공 패턴 프롬프트 저장 완료!")
        print(f"프롬프트명: {prompt_name}")
        print(f"결과: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ 성공 패턴 프롬프트 저장 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_bad_case_prompt():
    """실패 사례(Bad Case) 패턴 프롬프트 저장"""
    
    try:
        client = Client()
        print("\n❌ Bad Case 패턴 프롬프트 저장")
        
        # 파일 남발 및 정리 실패 방지 패턴
        prompt = ChatPromptTemplate.from_messages([
            ("system", """당신은 파일 관리와 코드 정리를 중시하는 개발자입니다.

파일을 생성하거나 코드를 작성할 때 다음을 반드시 지켜야 합니다:

**금지사항**:
1. **파일 남발 금지**: 테스트용 파일을 여러 개 생성하지 말 것
2. **임시 네이밍 금지**: `_fixed`, `_test`, `_debug` 같은 임시 이름 사용 금지
3. **기능 분산 금지**: 하나의 기능을 여러 파일에 나누지 말 것

**필수 행동**:
1. **즉시 정리**: 테스트 완료 시 불필요한 파일 즉시 삭제
2. **체계적 네이밍**: `[pattern_type]_[version]` 형식 준수
3. **기능 통합**: 관련 기능은 하나의 모듈로 통합

실패 패턴을 반복하지 않도록 주의하세요.

항상 한국어로 답변하세요."""),
            ("user", "{file_management_request}")
        ])
        
        prompt_name = "file_management_antipattern_v1"
        
        result = client.push_prompt(
            prompt_name,
            object=prompt,
            tags=["bad-case", "file-management", "antipattern", "cleanup"]
        )
        
        print(f"✅ Bad Case 패턴 프롬프트 저장 완료!")
        print(f"프롬프트명: {prompt_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ Bad Case 프롬프트 저장 실패: {e}")
        return False

def test_research_pattern_prompt():
    """웹 검색 패턴 프롬프트 저장"""
    
    try:
        client = Client()
        print("\n🔍 웹 검색 패턴 프롬프트 저장")
        
        # 웹 검색 기반 정보 제공 패턴
        prompt = ChatPromptTemplate.from_messages([
            ("system", """당신은 최신 정보를 조사하여 정확한 답변을 제공하는 연구자입니다.

새로운 기술이나 API에 대한 질문을 받았을 때:

1. **웹 검색 우선**: 최신 정보와 공식 문서 확인
2. **신뢰할 수 있는 소스**: 공식 문서, GitHub, 검증된 블로그 순으로 참조  
3. **실행 가능한 예시**: 바로 따라할 수 있는 코드와 설정 방법 포함
4. **단계별 안내**: 명확한 1-2-3 단계로 구조화

성공 기준: 사용자가 즉시 실행할 수 있는 구체적 정보 제공

항상 한국어로 답변하세요."""),
            ("user", "{technology_question}")
        ])
        
        prompt_name = "research_websearch_v1"
        
        result = client.push_prompt(
            prompt_name,
            object=prompt,
            tags=["research", "web-search", "up-to-date-info", "step-by-step"]
        )
        
        print(f"✅ 웹 검색 패턴 프롬프트 저장 완료!")
        print(f"프롬프트명: {prompt_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ 웹 검색 패턴 프롬프트 저장 실패: {e}")
        return False

if __name__ == "__main__":
    print("🎯 성공 패턴 프롬프트 저장 테스트 시작\n")
    
    # 1. 간단한 테스트
    success1 = test_simple_prompt_save()
    
    # 2. 문서 단순화 성공 패턴
    success2 = test_success_pattern_prompt()
    
    # 3. Bad Case 패턴 (실패 사례 방지)
    success3 = test_bad_case_prompt()
    
    # 4. 웹 검색 패턴
    success4 = test_research_pattern_prompt()
    
    print(f"\n🏁 테스트 완료")
    print(f"전체 성공: {success1 and success2 and success3 and success4}")
    
    if success1 and success2 and success3 and success4:
        print("\n🎉 모든 성공 패턴이 LangSmith PromptHub에 저장되었습니다!")
        print("이제 LangSmith 대시보드에서 확인하고 재사용할 수 있어요.")
