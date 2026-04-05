"""
포트폴리오 프롬프트 템플릿 실습 - 2025-08-18
LangChain PromptTemplate 개념 학습 및 실제 프로젝트 적용
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prompt_loader import load_chat_prompt_from_yaml

def test_ai_portfolio_template():
    """AI Portfolio 프로젝트 소개 템플릿 테스트"""
    
    # YAML 프롬프트 템플릿 로드
    prompt = load_chat_prompt_from_yaml("prompts/portfolio_project_introduction.yaml")
    
    # AI Portfolio 프로젝트 정보 (src/README_AI.md, portfolio_AI.md 기반)
    project_data = {
        "project_name": "AI Portfolio Chatbot",
        "project_overview": """개발자 포트폴리오 사이트에 AI 챗봇을 통합하여, 방문자들이 자연어로 프로젝트에 대해 질문할 수 있도록 하는 웹 애플리케이션. React + TypeScript 프론트엔드와 Spring Boot + LangChain4j 백엔드가 완전 분리된 구조로 설계됨.""",
        
        "tech_stack": """
        • Frontend: React 19.1.0, TypeScript, Tailwind CSS, Vite
        • Backend: Spring Boot 3.x, LangChain4j, Java (헥사고날 아키텍처)
        • AI/API: Google Gemini API (Gemini 2.5 Flash), GitHub REST API
        • Infrastructure: Google Cloud Run, Docker, GitHub Actions CI/CD
        """,
        
        "key_features": """
        • AI Agent API를 활용한 자연어 처리 시스템
        • 프롬프트 엔지니어링을 통한 AI 응답 품질 최적화
        • GitHub API 연동으로 실시간 프로젝트 정보 동기화
        • 헥사고날 아키텍처 기반 확장 가능한 백엔드 설계
        • 서버리스 아키텍처로 비용 효율적 배포
        """,
        
        "achievements": """
        • 헥사고날 아키텍처 완전 적용: Domain-Application-Infrastructure 계층 분리
        • 도메인 격리 구현: Portfolio와 Chatbot 도메인 간 느슨한 결합
        • GitHub API 최적화: 24시간 캐싱 시스템으로 API 호출 비용 90% 절감
        • 포트 & 어댑터 패턴으로 외부 의존성 완전 분리
        • Google Cloud Run 배포로 자동 스케일링 및 HTTPS 자동 설정
        """,
        
        "user_question": "이 AI 챗봇 프로젝트에서 가장 기술적으로 도전적이었던 부분은 무엇인가요?"
    }
    
    # 프롬프트 포맷팅
    formatted_prompt = prompt.format(**project_data)
    print("=== AI Portfolio 프로젝트 소개 프롬프트 ===")
    print(formatted_prompt)
    print("\n" + "="*60)
    
    return prompt, project_data

def test_gallery_project_template():
    """SKKU 성미회 갤러리 프로젝트 소개 템플릿 테스트"""
    
    prompt = load_chat_prompt_from_yaml("prompts/portfolio_project_introduction.yaml")
    
    # SKKU 갤러리 프로젝트 정보 (src/README_SFA.md 기반)
    project_data = {
        "project_name": "SKKU 성미회 갤러리",
        "project_overview": """성균관대학교 순수 미술 동아리의 예술 작품을 전시하고 관리하는 웹 플랫폼. 전시회 관리, 작품 업로드, 사용자 인증 등의 기능을 제공하는 풀스택 웹 애플리케이션.""",
        
        "tech_stack": """
        • Frontend: EJS 템플릿 엔진, 바닐라 JavaScript, 자체 CSS
        • Backend: Node.js (22.13.0), Express.js, Sequelize ORM
        • Database: MySQL
        • Infrastructure: Railway, Docker & Docker Compose, Cloudinary (이미지 저장)
        • Cache: Redis (세션 스토어 및 캐싱)
        • Security: bcrypt, helmet, express-rate-limit
        """,
        
        "key_features": """
        • 전시회 및 작품 관리 시스템
        • Cloudinary 연동 이미지 업로드 및 최적화
        • 세션 기반 사용자 인증 시스템
        • Winston 기반 구조화된 로깅 시스템
        • Redis 캐싱으로 성능 최적화
        • Docker 컨테이너화 및 Railway 배포
        """,
        
        "achievements": """
        • 실제 대학 동아리 서비스로 운영 중 (https://www.skkuartclub.kr/)
        • 로그 로테이션 및 자동 에러 분류 시스템 구현
        • 성능 모니터링 및 임계값 체크 시스템 구축
        • 이메일 기반 로그 알림 시스템 (Railway 환경)
        • 보안 헤더 및 요청 제한으로 보안성 강화
        """,
        
        "user_question": "이 갤러리 프로젝트에서 어떤 기술적 challenges가 있었나요?"
    }
    
    formatted_prompt = prompt.format(**project_data)
    print("=== SKKU 갤러리 프로젝트 소개 프롬프트 ===")
    print(formatted_prompt)
    print("\n" + "="*60)
    
    return prompt, project_data

def test_different_question_patterns():
    """다양한 질문 패턴으로 프롬프트 테스트"""
    
    prompt = load_chat_prompt_from_yaml("prompts/portfolio_project_introduction.yaml")
    
    # 기본 프로젝트 정보 (간소화)
    base_project_data = {
        "project_name": "AI Portfolio Chatbot",
        "project_overview": "개발자 포트폴리오에 AI 챗봇을 통합한 웹 애플리케이션",
        "tech_stack": "React, TypeScript, Spring Boot, LangChain4j, Google Gemini API",
        "key_features": "AI 자연어 처리, GitHub API 연동, 헥사고날 아키텍처",
        "achievements": "도메인 격리 구현, API 최적화로 90% 비용 절감"
    }
    
    # 다양한 질문 패턴들
    question_patterns = [
        "이 프로젝트의 핵심 기술은 무엇인가요?",
        "프로젝트를 통해 어떤 문제를 해결했나요?", 
        "사용한 기술 스택의 선택 이유는 무엇인가요?",
        "이 프로젝트에서 배운 점은 무엇인가요?",
        "가장 자랑스러운 기술적 성과는 무엇인가요?",
        "이 프로젝트가 다른 프로젝트와 차별화되는 점은 무엇인가요?"
    ]
    
    print("=== 다양한 질문 패턴 테스트 ===")
    
    for i, question in enumerate(question_patterns, 1):
        project_data = base_project_data.copy()
        project_data["user_question"] = question
        
        formatted_prompt = prompt.format(**project_data)
        
        print(f"\n{i}. 질문: {question}")
        print("-" * 50)
        print("생성된 프롬프트 길이:", len(formatted_prompt), "문자")
        # 전체 프롬프트는 너무 길어서 질문 부분만 출력
        print("Human 메시지:", question)

def test_prompt_template_structure():
    """프롬프트 템플릿 구조 분석"""
    
    prompt = load_chat_prompt_from_yaml("prompts/portfolio_project_introduction.yaml")
    
    print("=== 프롬프트 템플릿 구조 분석 ===")
    print(f"템플릿 타입: {type(prompt)}")
    print(f"입력 변수들: {prompt.input_variables}")
    print(f"메시지 수: {len(prompt.messages)}")
    
    for i, message in enumerate(prompt.messages):
        print(f"\n메시지 {i+1}:")
        print(f"  역할: {message.__class__.__name__}")
        
        # PromptTemplate 객체의 경우 template 속성 확인
        if hasattr(message, 'prompt') and hasattr(message.prompt, 'template'):
            template_content = str(message.prompt.template)
            print(f"  내용 길이: {len(template_content)} 문자")
            preview = template_content[:100].replace('\n', ' ')
            print(f"  미리보기: {preview}...")
        else:
            print(f"  구조: {dir(message)[:5]}...")  # 처음 5개 속성만

if __name__ == "__main__":
    print("🧪 포트폴리오 프롬프트 템플릿 실습")
    print("=" * 70)
    print("목적: LangChain PromptTemplate 학습 및 실제 프로젝트 적용")
    print("날짜: 2025-08-18")
    print("=" * 70)
    
    # 1. 프롬프트 템플릿 구조 분석
    test_prompt_template_structure()
    
    print("\n" + "="*70)
    
    # 2. AI Portfolio 프로젝트 테스트
    test_ai_portfolio_template()
    
    print("\n" + "="*70)
    
    # 3. 갤러리 프로젝트 테스트
    test_gallery_project_template()
    
    print("\n" + "="*70)
    
    # 4. 다양한 질문 패턴 테스트
    test_different_question_patterns()
    
    print("\n" + "="*70)
    print("✅ 포트폴리오 프롬프트 템플릿 실습 완료!")
    print("\n학습 성과:")
    print("- ChatPromptTemplate YAML 외부화 구현")
    print("- 포트폴리오 프로젝트 정보 구조화")
    print("- 다양한 질문 패턴에 대응하는 범용 템플릿 설계")
    print("- LangChain 프롬프트 엔지니어링 실습")
