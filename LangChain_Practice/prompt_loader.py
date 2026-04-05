"""
ChatPromptTemplate용 YAML 로더 - load_prompt 기능 확장
"""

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


def test_yaml_loader():
    """YAML 로더 테스트"""
    
    print("🧪 ChatPromptTemplate YAML 로더 테스트")
    
    # 기본 어시스턴트 프롬프트 테스트
    try:
        prompt = load_chat_prompt_from_yaml("prompts/basic_assistant.yaml")
        print("✅ basic_assistant.yaml 로드 성공")
        
        # 프롬프트 확인
        formatted = prompt.format(question="안녕하세요!")
        print(f"테스트 포맷: {formatted}")
        
    except Exception as e:
        print(f"❌ basic_assistant.yaml 로드 실패: {e}")
    
    # 단순화 피드백 프롬프트 테스트  
    try:
        prompt = load_chat_prompt_from_yaml("prompts/simplification_feedback.yaml")
        print("✅ simplification_feedback.yaml 로드 성공")
        
    except Exception as e:
        print(f"❌ simplification_feedback.yaml 로드 실패: {e}")


if __name__ == "__main__":
    test_yaml_loader()
