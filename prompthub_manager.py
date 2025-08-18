"""
수정된 프롬프트 저장 테스트 - push_prompt 사용
"""

import os
from datetime import datetime
from dotenv import load_dotenv
from langsmith import Client
from langchain_core.prompts import ChatPromptTemplate
from prompt_loader import load_chat_prompt_from_yaml

# 환경 변수 로드
load_dotenv()

def test_simple_prompt_save():
    """간단한 프롬프트 저장 테스트"""
    
    try:
        client = Client()
        print("🚀 간단한 프롬프트 저장 테스트")
        
        # YAML 파일에서 프롬프트 템플릿 로드
        prompt = load_chat_prompt_from_yaml("prompts/basic_assistant.yaml", encoding="utf-8")
        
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
        
        # YAML 파일에서 단순화 피드백 프롬프트 로드
        prompt = load_chat_prompt_from_yaml("prompts/simplification_feedback.yaml", encoding="utf-8")
        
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
        
        # YAML 파일에서 파일 관리 안티패턴 프롬프트 로드
        prompt = load_chat_prompt_from_yaml("prompts/file_management_antipattern.yaml", encoding="utf-8")
        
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
        
        # YAML 파일에서 웹 검색 패턴 프롬프트 로드
        prompt = load_chat_prompt_from_yaml("prompts/research_websearch.yaml", encoding="utf-8")
        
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

def test_portfolio_success_pattern():
    """포트폴리오 성공 패턴 프롬프트 저장"""
    
    try:
        client = Client()
        print("\n🎯 포트폴리오 성공 패턴 프롬프트 저장")
        
        # YAML 파일에서 포트폴리오 성공 패턴 프롬프트 로드
        prompt = load_chat_prompt_from_yaml("prompts/portfolio_success_pattern.yaml", encoding="utf-8")
        
        prompt_name = "portfolio_success_pattern_v1"
        
        result = client.push_prompt(
            prompt_name,
            object=prompt,
            tags=["portfolio", "success-pattern", "prompt-engineering", "template-design", "chatprompttemplate"]
        )
        
        print(f"✅ 포트폴리오 성공 패턴 프롬프트 저장 완료!")
        print(f"프롬프트명: {prompt_name}")
        print(f"결과: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ 포트폴리오 성공 패턴 프롬프트 저장 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_unauthorized_planning_antipattern():
    """무단 계획 수립 안티패턴 프롬프트 저장"""
    
    try:
        client = Client()
        print("\n⚠️  무단 계획 수립 안티패턴 프롬프트 저장")
        
        # YAML 파일에서 무단 계획 수립 안티패턴 프롬프트 로드
        prompt = load_chat_prompt_from_yaml("prompts/unauthorized_planning_antipattern.yaml", encoding="utf-8")
        
        prompt_name = "unauthorized_planning_antipattern_v1"
        
        result = client.push_prompt(
            prompt_name,
            object=prompt,
            tags=["bad-case", "planning", "antipattern", "user-consent", "decision-making"]
        )
        
        print(f"✅ 무단 계획 수립 안티패턴 프롬프트 저장 완료!")
        print(f"프롬프트명: {prompt_name}")
        print(f"결과: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ 무단 계획 수립 안티패턴 프롬프트 저장 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_fewshot_examples_structure_design():
    """FewShotTemplate Examples 구조 설계 프롬프트 저장"""
    try:
        client = Client()
        print("\n🎯 FewShotTemplate Examples 구조 설계 프롬프트 저장")
        prompt = load_chat_prompt_from_yaml("prompts/fewshot_examples_structure_design.yaml", encoding="utf-8")
        prompt_name = "fewshot_examples_structure_design_v1"
        result = client.push_prompt(
            prompt_name,
            object=prompt,
            tags=["fewshot", "examples", "structure-design", "prompt-engineering", "template-design", "chatprompttemplate", "good-case"]
        )
        print(f"✅ FewShotTemplate Examples 구조 설계 프롬프트 저장 완료!")
        print(f"프롬프트명: {prompt_name}")
        print(f"결과: {result}")
        return True
    except Exception as e:
        print(f"❌ FewShotTemplate Examples 구조 설계 프롬프트 저장 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 PromptHub 자동화 테스트 시작")
    
    # 기본 프롬프트 테스트
    test_simple_prompt_save()
    test_success_pattern_prompt()
    test_bad_case_prompt()
    test_research_pattern_prompt()
    
    # 포트폴리오 성공 패턴 프롬프트 테스트
    test_portfolio_success_pattern()
    
    # 무단 계획 수립 안티패턴 프롬프트 테스트
    test_unauthorized_planning_antipattern()
    
    # FewShotTemplate Examples 구조 설계 프롬프트 테스트
    test_fewshot_examples_structure_design()
    
    print("\n🎉 모든 테스트 완료!")
