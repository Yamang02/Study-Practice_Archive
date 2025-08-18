"""
FewShotPromptTemplate 실습 - 2025-08-18
포트폴리오 질문 답변 패턴 학습 및 적용
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import yaml
from langchain.prompts import FewShotPromptTemplate, PromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

def load_fewshot_from_yaml(yaml_path: str) -> FewShotPromptTemplate:
    """
    YAML 파일에서 FewShotPromptTemplate 로드
    """
    
    with open(yaml_path, 'r', encoding='utf-8') as file:
        config = yaml.safe_load(file)
    
    # 예시 템플릿 생성
    example_prompt = PromptTemplate(
        input_variables=["question", "project_name", "tech_stack", "answer"],
        template=config["example_template"]
    )
    
    # FewShotPromptTemplate 생성
    few_shot_prompt = FewShotPromptTemplate(
        examples=config["examples"],
        example_prompt=example_prompt,
        prefix=config["prefix"],
        suffix=config["suffix"],
        input_variables=config["input_variables"]
    )
    
    return few_shot_prompt

def test_fewshot_vs_normal():
    """FewShot 적용 전후 비교 테스트"""
    
    print("🔄 FewShot 적용 전·후 비교 테스트")
    print("="*70)
    
    # 테스트용 프로젝트 데이터
    project_data = {
        "project_name": "AI Portfolio Chatbot",
        "project_overview": "개발자 포트폴리오에 AI 챗봇을 통합한 웹 애플리케이션",
        "tech_stack": "React, TypeScript, Spring Boot, LangChain4j, Google Gemini API",
        "key_features": "AI 자연어 처리, GitHub API 연동, 헥사고날 아키텍처",
        "achievements": "도메인 격리 구현, API 최적화로 90% 비용 절감",
        "question": "이 프로젝트에서 가장 자랑스러운 기술적 성과는 무엇인가요?"
    }
    
    # LLM 초기화
    llm = ChatOpenAI(temperature=0.3, model="gpt-4o-mini")
    
    print(f"📝 테스트 질문: {project_data['question']}")
    print(f"🎯 프로젝트: {project_data['project_name']}")
    print()
    
    # 1. 일반 프롬프트 (FewShot 없음)
    print("1️⃣  일반 프롬프트 (Few-Shot 없음)")
    print("-" * 50)
    
    normal_prompt = f"""당신은 개발자의 포트폴리오를 소개하는 AI 어시스턴트입니다.

프로젝트: {project_data['project_name']}
기술스택: {project_data['tech_stack']}
주요기능: {project_data['key_features']}
성과: {project_data['achievements']}

질문: {project_data['question']}
답변:"""
    
    try:
        normal_response = llm.invoke(normal_prompt)
        print(normal_response.content)
    except Exception as e:
        print(f"❌ 일반 프롬프트 실행 실패: {e}")
    
    print("\n" + "="*70 + "\n")
    
    # 2. FewShot 프롬프트
    print("2️⃣  FewShot 프롬프트 (예시 학습 적용)")
    print("-" * 50)
    
    try:
        few_shot_prompt = load_fewshot_from_yaml("prompts/portfolio_fewshot_qa.yaml")
        
        # FewShot 프롬프트 포맷팅
        formatted_few_shot = few_shot_prompt.format(**project_data)
        
        # LLM 실행
        fewshot_response = llm.invoke(formatted_few_shot)
        print(fewshot_response.content)
        
    except Exception as e:
        print(f"❌ FewShot 프롬프트 실행 실패: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*70)
    print("✅ FewShot 전·후 비교 테스트 완료!")

def test_different_questions():
    """다양한 질문으로 FewShot 성능 테스트"""
    
    print("\n🎯 다양한 질문 패턴으로 FewShot 테스트")
    print("="*70)
    
    # 다양한 질문들
    questions = [
        "이 프로젝트의 핵심 기술은 무엇인가요?",
        "개발 과정에서 어떤 어려움이 있었나요?",
        "이 프로젝트가 다른 프로젝트와 차별화되는 점은?",
        "향후 개선하고 싶은 부분이 있다면?"
    ]
    
    # 기본 프로젝트 데이터
    base_data = {
        "project_name": "SKKU 성미회 갤러리",
        "project_overview": "성균관대학교 미술 동아리 작품 전시 플랫폼",
        "tech_stack": "Node.js, Express.js, MySQL, Redis, Docker, Cloudinary",
        "key_features": "작품 관리, 이미지 최적화, 사용자 인증, 로깅 시스템",
        "achievements": "실제 서비스 운영, 자동 에러 분류, 성능 모니터링"
    }
    
    try:
        few_shot_prompt = load_fewshot_from_yaml("prompts/portfolio_fewshot_qa.yaml")
        llm = ChatOpenAI(temperature=0.3, model="gpt-4o-mini")
        
        for i, question in enumerate(questions, 1):
            print(f"\n{i}. 질문: {question}")
            print("-" * 50)
            
            # 프로젝트 데이터에 질문 추가
            test_data = base_data.copy()
            test_data["question"] = question
            
            # FewShot 프롬프트 실행
            formatted_prompt = few_shot_prompt.format(**test_data)
            response = llm.invoke(formatted_prompt)
            
            # 답변 요약 (너무 길면 첫 200자만)
            answer_preview = response.content[:200] + "..." if len(response.content) > 200 else response.content
            print(answer_preview)
            
    except Exception as e:
        print(f"❌ 다양한 질문 테스트 실패: {e}")

def analyze_fewshot_structure():
    """FewShot 프롬프트 구조 분석"""
    
    print("\n🔍 FewShot 프롬프트 구조 분석")
    print("="*70)
    
    try:
        few_shot_prompt = load_fewshot_from_yaml("prompts/portfolio_fewshot_qa.yaml")
        
        print(f"📊 구조 정보:")
        print(f"  - 예시 개수: {len(few_shot_prompt.examples)}")
        print(f"  - 입력 변수: {few_shot_prompt.input_variables}")
        print(f"  - 예시 템플릿 변수: {few_shot_prompt.example_prompt.input_variables}")
        
        print(f"\n📝 프리픽스 길이: {len(few_shot_prompt.prefix)} 문자")
        print(f"📝 서픽스 길이: {len(few_shot_prompt.suffix)} 문자")
        
        # 예시 미리보기
        print(f"\n📚 예시 미리보기:")
        for i, example in enumerate(few_shot_prompt.examples, 1):
            print(f"  {i}. {example['question'][:50]}...")
            
        # 전체 프롬프트 길이 계산
        sample_data = {
            "project_name": "Sample Project",
            "project_overview": "Sample overview",
            "tech_stack": "Sample tech",
            "key_features": "Sample features", 
            "achievements": "Sample achievements",
            "question": "Sample question?"
        }
        
        formatted = few_shot_prompt.format(**sample_data)
        print(f"\n📏 전체 프롬프트 길이: {len(formatted)} 문자")
        
    except Exception as e:
        print(f"❌ 구조 분석 실패: {e}")

if __name__ == "__main__":
    print("🧪 FewShotPromptTemplate 실습")
    print("목적: 포트폴리오 질문 답변 패턴 학습 및 성능 비교")
    print("날짜: 2025-08-18")
    print("="*70)
    
    # 1. FewShot 구조 분석
    analyze_fewshot_structure()
    
    # 2. FewShot vs 일반 프롬프트 비교
    test_fewshot_vs_normal()
    
    # 3. 다양한 질문 테스트  
    test_different_questions()
    
    print(f"\n{'='*70}")
    print("✅ FewShotPromptTemplate 실습 완료!")
    print("\n학습 성과:")
    print("- FewShot 예시 기반 답변 패턴 학습")
    print("- 일반 프롬프트 vs FewShot 성능 비교") 
    print("- 다양한 질문 유형에 대한 일관된 답변 스타일")
    print("- 포트폴리오 소개의 전문성과 깊이 향상")
