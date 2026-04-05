#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MMR ExampleSelector 실습 파일

이 파일은 LangChain의 MMR ExampleSelector를 사용하여
다양성과 관련성을 모두 고려한 예시 선택 방법을 실습합니다.

사용법:
    python mmr_example_selector_practice.py
"""

import os
import yaml
from typing import List, Dict, Any
from pathlib import Path
from dotenv import load_dotenv

# 환경변수 로드
load_dotenv()

# LangChain 관련 import
try:
    from langchain_core.prompts import FewShotPromptTemplate, PromptTemplate
    from langchain_core.example_selectors import MaxMarginalRelevanceExampleSelector
    from langchain_openai import OpenAIEmbeddings
    from langchain_community.vectorstores import Chroma
except ImportError as e:
    print(f"LangChain 라이브러리가 설치되지 않았습니다: {e}")
    print("설치 명령어: pip install langchain langchain-openai chromadb")
    exit(1)


class ExampleLoader:
    """YAML 파일에서 예시를 로드하는 클래스"""
    
    def __init__(self, examples_dir: str = "FewShotTemplate_practice_examples"):
        self.examples_dir = Path(examples_dir)
        self.all_examples = []
        
    def load_examples_from_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """YAML 파일에서 예시를 로드"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = yaml.safe_load(file)
                if data and 'examples' in data:
                    return data['examples']
                return []
        except Exception as e:
            raise
    
    def load_all_examples(self) -> List[Dict[str, Any]]:
        """모든 예시 파일에서 예시를 로드"""
        examples = []
        
        # by_question_type 디렉토리
        question_type_dir = self.examples_dir / "by_question_type"
        if question_type_dir.exists():
            for yaml_file in question_type_dir.glob("*.yaml"):
                examples.extend(self.load_examples_from_file(yaml_file))
        
        # by_domain 디렉토리
        domain_dir = self.examples_dir / "by_domain"
        if domain_dir.exists():
            for yaml_file in domain_dir.glob("*.yaml"):
                examples.extend(self.load_examples_from_file(yaml_file))
        
        # by_style 디렉토리
        style_dir = self.examples_dir / "by_style"
        if style_dir.exists():
            for yaml_file in style_dir.glob("*.yaml"):
                examples.extend(self.load_examples_from_file(yaml_file))
        
        # combined 디렉토리
        combined_dir = self.examples_dir / "combined"
        if combined_dir.exists():
            for yaml_file in combined_dir.glob("*.yaml"):
                examples.extend(self.load_examples_from_file(yaml_file))
        
        self.all_examples = examples
        print(f"총 {len(examples)}개의 예시를 로드했습니다.")
        return examples
    
    def get_example_text(self, example: Dict[str, Any]) -> str:
        """예시를 텍스트로 변환 (의미적 유사성 계산용)"""
        return f"{example.get('question', '')} {example.get('answer', '')} {example.get('keywords', [])}"
    
    def get_example_metadata(self, example: Dict[str, Any]) -> Dict[str, Any]:
        """예시의 메타데이터 추출"""
        return {
            'project_name': example.get('project_name', ''),
            'project_type': example.get('project_type', ''),
            'question_type': example.get('question_type', ''),
            'answer_style': example.get('answer_style', ''),
            'complexity': example.get('complexity', ''),
            'tech_stack': example.get('tech_stack', '')
        }


class MMRExampleSelector:
    """MMR 기반 예시 선택기 - 다양성과 관련성 균형"""
    
    def __init__(self, examples: List[Dict[str, Any]], k: int = 3, fetch_k: int = 20, lambda_mult: float = 0.5):
        self.examples = examples
        self.k = k  # 최종 선택할 예시 수
        self.fetch_k = fetch_k  # 초기 후보 예시 수
        self.lambda_mult = lambda_mult  # 다양성 vs 관련성 가중치 (0.0: 관련성만, 1.0: 다양성만)
        self.selector = None
        self.vectorstore = None
        
    def create_selector(self, embeddings_model: str = "text-embedding-ada-002"):
        """MMR 기반 선택기 생성"""
        try:
            # API 키 확인
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                print("❌ OPENAI_API_KEY 환경 변수가 설정되지 않았습니다.")
                print("💡 .env 파일 또는 환경변수에 API 키를 설정해주세요.")
                return
            
            print(f"✅ API 키 확인됨: sk-...{api_key[-10:]}")
            
            # OpenAI 임베딩 모델 사용
            embeddings = OpenAIEmbeddings(model=embeddings_model)
            
            # 예시 텍스트와 메타데이터 준비
            example_texts = []
            example_metadatas = []
            
            for example in self.examples:
                example_texts.append(example['question'])
                # 메타데이터를 Chroma가 지원하는 형태로 변환
                clean_metadata = self._clean_metadata_for_chroma(example)
                example_metadatas.append(clean_metadata)
            
            # Chroma 벡터 스토어 생성
            self.vectorstore = Chroma.from_texts(
                texts=example_texts,
                metadatas=example_metadatas,
                embedding=embeddings
            )
            
            # MaxMarginalRelevanceExampleSelector 생성 (lambda_mult는 지원하지 않음)
            self.selector = MaxMarginalRelevanceExampleSelector(
                vectorstore=self.vectorstore,
                k=self.k,
                fetch_k=self.fetch_k
            )
            
            print(f"✅ MMR 선택기가 생성되었습니다!")
            print(f"   - 최종 선택 예시 수: {self.k}")
            print(f"   - 초기 후보 예시 수: {self.fetch_k}")
            print(f"   - 다양성 가중치: {self.lambda_mult:.2f} (MMR 검색에서만 사용)")
            print(f"   - 관련성 가중치: {1 - self.lambda_mult:.2f} (MMR 검색에서만 사용)")
            
        except Exception as e:
            raise
    
    def _clean_metadata_for_chroma(self, example: Dict[str, Any]) -> Dict[str, Any]:
        """Chroma가 지원하는 형태로 메타데이터 정리"""
        clean_metadata = {}
        
        for key, value in example.items():
            if key == 'keywords':
                # keywords는 리스트를 쉼표로 구분된 문자열로 변환
                if isinstance(value, list):
                    clean_metadata[key] = ', '.join(value)
                else:
                    clean_metadata[key] = str(value)
            elif isinstance(value, (str, int, float, bool)) or value is None:
                # 기본 타입은 그대로 사용
                clean_metadata[key] = value
            else:
                # 기타 타입은 문자열로 변환
                clean_metadata[key] = str(value)
        
        return clean_metadata
    
    def select_examples(self, query: str) -> List[Dict[str, Any]]:
        """쿼리와 유사하면서도 다양한 예시 선택"""
        if not self.selector:
            print("선택기가 생성되지 않았습니다. create_selector()를 먼저 호출하세요.")
            return []
        
        try:
            selected_examples = self.selector.select_examples({"question": query})
            return selected_examples
        except Exception as e:
            raise
    
    def find_mmr_examples(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """MMR을 사용한 예시 검색 (다양성과 관련성 균형)"""
        if not self.vectorstore:
            print("벡터 스토어가 생성되지 않았습니다.")
            return []
        
        try:
            # MMR 검색으로 다양성과 관련성 균형
            docs = self.vectorstore.max_marginal_relevance_search(
                query, 
                k=top_k, 
                fetch_k=self.fetch_k,
                lambda_mult=self.lambda_mult
            )
            
            results = []
            for i, doc in enumerate(docs):
                results.append({
                    'example': doc.metadata,
                    'rank': i + 1,
                    'question': doc.page_content
                })
            
            return results
        except Exception as e:
            raise
    
    def find_similar_examples(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """기존 유사도 검색과 비교용"""
        if not self.vectorstore:
            print("벡터 스토어가 생성되지 않았습니다.")
            return []
        
        try:
            # 일반적인 유사도 검색
            docs = self.vectorstore.similarity_search_with_score(query, k=top_k)
            
            results = []
            for doc, score in docs:
                results.append({
                    'example': doc.metadata,
                    'similarity_score': score,
                    'question': doc.page_content
                })
            
            return results
        except Exception as e:
            raise
    
    def compare_selection_methods(self, query: str, top_k: int = 5):
        """MMR과 일반 유사도 검색 결과 비교"""
        print(f"\n🔍 쿼리: '{query}'")
        print("=" * 60)
        
        # MMR 검색 결과
        print(f"📊 MMR 검색 결과 (다양성 + 관련성 균형):")
        print("-" * 40)
        mmr_results = self.find_mmr_examples(query, top_k)
        for i, result in enumerate(mmr_results, 1):
            example = result['example']
            print(f"{i}. 순위: {result['rank']}")
            print(f"   질문: {example['question'][:50]}...")
            print(f"   프로젝트: {example['project_name']}")
            print(f"   유형: {example['question_type']} | 스타일: {example['answer_style']}")
            print(f"   복잡도: {example['complexity']}")
            print()
        
        # 일반 유사도 검색 결과
        print(f"🔗 일반 유사도 검색 결과 (관련성만 고려):")
        print("-" * 40)
        similar_results = self.find_similar_examples(query, top_k)
        for i, result in enumerate(similar_results, 1):
            example = result['example']
            score = result['similarity_score']
            print(f"{i}. 유사도 점수: {score:.4f}")
            print(f"   질문: {example['question'][:50]}...")
            print(f"   프로젝트: {example['project_name']}")
            print(f"   유형: {example['question_type']} | 스타일: {example['answer_style']}")
            print(f"   복잡도: {example['complexity']}")
            print()


def main():
    """메인 실행 함수"""
    print("🚀 MMR ExampleSelector 실습을 시작합니다!")
    print("=" * 60)
    
    # 0. API 키 확인
    print("\n0️⃣ OpenAI API 키를 확인합니다...")
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ OPENAI_API_KEY 환경 변수가 설정되지 않았습니다.")
        print("💡 .env 파일 또는 환경변수에 API 키를 설정해주세요.")
        print("🔧 설정 방법:")
        print("   1. .env 파일 생성: OPENAI_API_KEY=sk-your-api-key")
        print("   2. 환경변수 설정: export OPENAI_API_KEY='sk-your-api-key'")
        return
    
    print(f"✅ API 키 확인됨: sk-...{api_key[-10:]}")
    
    # 1. 예시 로드
    print("\n1️⃣ 예시 파일들을 로드합니다...")
    loader = ExampleLoader()
    examples = loader.load_all_examples()
    
    if not examples:
        print("❌ 예시를 로드할 수 없습니다. 디렉토리 경로를 확인하세요.")
        return
    
    # 2. MMR 선택기 생성
    print("\n2️⃣ MMR 선택기를 생성합니다...")
    selector = MMRExampleSelector(examples, k=3, fetch_k=20, lambda_mult=0.5)
    selector.create_selector()
    
    if not selector.selector:
        print("❌ 선택기 생성에 실패했습니다.")
        return
    
    # 3. 다양한 쿼리로 MMR 테스트
    print("\n3️⃣ 다양한 쿼리로 MMR 예시 선택을 테스트합니다...")
    
    test_queries = [
        "LangChain을 어떻게 사용했나요?",
        "프로젝트에서 어떤 성과를 달성했나요?",
        "아키텍처 설계는 어떻게 했나요?",
        "사용자 경험을 어떻게 개선했나요?",
        "배포 환경은 어떻게 구성했나요?",
        "팀 프로젝트에서 어려웠던 점은?",
        "AI 모델과의 연동 방법은?",
        "성능 최적화는 어떻게 했나요?"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 테스트 {i}: '{query}'")
        print("=" * 60)
        
        # MMR 예시 선택
        selected = selector.select_examples(query)
        print(f"MMR로 선택된 예시 수: {len(selected)}")
        
        for j, example in enumerate(selected, 1):
            metadata = loader.get_example_metadata(example)
            print(f"  {j}. {example['question'][:50]}...")
            print(f"     프로젝트: {metadata['project_name']}")
            print(f"     유형: {metadata['question_type']} | 스타일: {metadata['answer_style']}")
            print(f"     복잡도: {metadata['complexity']}")
        
        # MMR과 일반 유사도 검색 비교
        selector.compare_selection_methods(query, top_k=3)
    
    # 4. MMR 파라미터 조정 실험
    print("\n4️⃣ MMR 파라미터 조정 실험...")
    print("=" * 60)
    
    test_query = "LangChain을 어떻게 사용했나요?"
    lambda_values = [0.0, 0.3, 0.5, 0.7, 1.0]
    
    for lambda_val in lambda_values:
        print(f"\n🔧 lambda_mult = {lambda_val:.1f} (다양성 가중치)")
        print("-" * 40)
        
        # 새로운 MMR 선택기 생성
        test_selector = MMRExampleSelector(examples, k=3, fetch_k=20, lambda_mult=lambda_val)
        test_selector.create_selector()
        
        if test_selector.selector:
            selected = test_selector.select_examples(test_query)
            print(f"선택된 예시 수: {len(selected)}")
            
            for j, example in enumerate(selected, 1):
                metadata = loader.get_example_metadata(example)
                print(f"  {j}. {example['question'][:40]}...")
                print(f"     유형: {metadata['question_type']} | 스타일: {metadata['answer_style']}")
    
    print("\n✅ MMR 실습이 완료되었습니다!")
    print("\n📚 MMR의 특징:")
    print("1. 다양성과 관련성의 균형 유지")
    print("2. lambda_mult로 가중치 조정 가능")
    print("3. 중복되는 예시 선택 방지")
    print("4. 더 풍부한 학습 경험 제공")


if __name__ == "__main__":
    main()
