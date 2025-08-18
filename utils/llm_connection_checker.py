"""
LLM 연결 상태 확인 유틸리티
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# 환경 변수 로드
load_dotenv()

def check_llm_connection(model="gpt-4o-mini", test_message="안녕하세요! 연결 테스트입니다."):
    """
    LLM 연결 상태를 확인합니다.
    
    Args:
        model: 사용할 OpenAI 모델명 (기본값: gpt-4o-mini)
        test_message: 테스트용 메시지 (기본값: 한국어 인사)
    
    Returns:
        bool: 연결 성공 여부
    """
    
    print("🔍 LLM 연결 상태 확인")
    print("-" * 40)
    
    # API 키 확인
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ OPENAI_API_KEY 환경 변수가 설정되지 않았습니다.")
        return False
    
    print(f"✅ API 키 확인됨: sk-...{api_key[-10:]}")
    
    try:
        # LLM 초기화
        llm = ChatOpenAI(
            temperature=0.3, 
            model=model,
            api_key=api_key
        )
        
        print(f"🤖 모델 테스트: {model}")
        print(f"📝 테스트 메시지: {test_message}")
        
        # 테스트 호출
        response = llm.invoke(test_message)
        
        print(f"✅ 응답 성공:")
        print(f"   {response.content[:100]}{'...' if len(response.content) > 100 else ''}")
        print("-" * 40)
        
        return True
        
    except Exception as e:
        print(f"❌ LLM 연결 실패: {e}")
        print("-" * 40)
        return False

def check_langsmith_connection():
    """LangSmith 연결 상태 확인 (선택적)"""
    
    langchain_api_key = os.getenv('LANGCHAIN_API_KEY')
    langchain_tracing = os.getenv('LANGCHAIN_TRACING_V2')
    langchain_project = os.getenv('LANGCHAIN_PROJECT')
    
    print("🔍 LangSmith 설정 확인")
    print("-" * 40)
    
    if langchain_api_key:
        print(f"✅ LANGCHAIN_API_KEY: ...{langchain_api_key[-10:]}")
    else:
        print("⚠️  LANGCHAIN_API_KEY 미설정")
    
    if langchain_tracing:
        print(f"✅ LANGCHAIN_TRACING_V2: {langchain_tracing}")
    else:
        print("⚠️  LANGCHAIN_TRACING_V2 미설정")
    
    if langchain_project:
        print(f"✅ LANGCHAIN_PROJECT: {langchain_project}")
    else:
        print("⚠️  LANGCHAIN_PROJECT 미설정")
    
    print("-" * 40)

if __name__ == "__main__":
    print("🧪 LLM 연결 상태 검사기")
    print("=" * 50)
    
    # OpenAI 연결 테스트
    openai_success = check_llm_connection()
    
    print()
    
    # LangSmith 설정 확인
    check_langsmith_connection()
    
    print("\n" + "=" * 50)
    if openai_success:
        print("✅ LLM 연결 준비 완료!")
    else:
        print("❌ LLM 연결 문제 발생 - 설정을 확인해주세요.")
