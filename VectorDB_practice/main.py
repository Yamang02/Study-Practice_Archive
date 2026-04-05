import chromadb

# ChromaDB 클라이언트 초기화
# ingest_data.py에서 사용한 것과 동일한 클라이언트 설정을 사용해야 합니다.
# 영속적인 저장을 위해 persist_directory를 지정했다면 여기에 동일하게 지정해야 합니다.
# client = chromadb.PersistentClient(path="./chroma_db")
client = chromadb.PersistentClient(path="./chroma_db")

# ingest_data.py에서 생성한 컬렉션 이름과 동일하게 지정
collection = client.get_or_create_collection(name="my_documents_from_source")

print("ChromaDB collection 'my_documents_from_source' loaded.")

# 컬렉션에 문서가 있는지 확인
count = collection.count()
print(f"Total documents (chunks) in collection: {count}")

if count == 0:
    print("No documents found in the collection. Please run ingest_data.py first to add documents.")
else:
    print("\n--- 쿼리 예시 ---")

    # 1. 모든 문서에서 'AI' 관련 내용 쿼리
    print("\n[쿼리 1] 모든 프로젝트에서 'AI' 관련 내용 검색 (상위 2개):")
    results_all = collection.query(
        query_texts=["What is AI?"],
        n_results=2
    )
    for i, doc_id in enumerate(results_all['ids'][0]):
        print(f"  ID: {doc_id}")
        print(f"  Document: {results_all['documents'][0][i][:100]}...") # 문서 내용의 일부
        print(f"  Source File: {results_all['metadatas'][0][i]['source_file']}")
        print(f"  Project: {results_all['metadatas'][0][i]['project_name']}")
        print("--------------------")

    # 2. 특정 프로젝트(예: 'AI_portfolio')에서 'AI' 관련 내용 쿼리
    print("\n[쿼리 2] 'AI_portfolio' 프로젝트에서 'AI' 관련 내용 검색 (상위 2개):")
    results_ai_portfolio = collection.query(
        query_texts=["What is AI?"],
        n_results=2,
        where={"project_name": "AI_portfolio"} # 메타데이터 필터링
    )
    if results_ai_portfolio['ids'] and results_ai_portfolio['ids'][0]:
        for i, doc_id in enumerate(results_ai_portfolio['ids'][0]):
            print(f"  ID: {doc_id}")
            print(f"  Document: {results_ai_portfolio['documents'][0][i][:100]}...")
            print(f"  Source File: {results_ai_portfolio['metadatas'][0][i]['source_file']}")
            print(f"  Project: {results_ai_portfolio['metadatas'][0][i]['project_name']}")
            print("--------------------")
    else:
        print("  'AI_portfolio' 프로젝트에서 'AI' 관련 문서를 찾을 수 없습니다.")

    # 3. 특정 프로젝트(예: 'FileTagger')에서 '기술' 관련 내용 쿼리
    print("\n[쿼리 3] 'FileTagger' 프로젝트에서 '기술' 관련 내용 검색 (상위 2개):")
    results_filetagger_tech = collection.query(
        query_texts=["기술적인 구현에 대해 알려줘"],
        n_results=2,
        where={"project_name": "FileTagger"} # 메타데이터 필터링
    )
    if results_filetagger_tech['ids'] and results_filetagger_tech['ids'][0]:
        for i, doc_id in enumerate(results_filetagger_tech['ids'][0]):
            print(f"  ID: {doc_id}")
            print(f"  Document: {results_filetagger_tech['documents'][0][i][:100]}...")
            print(f"  Source File: {results_filetagger_tech['metadatas'][0][i]['source_file']}")
            print(f"  Project: {results_filetagger_tech['metadatas'][0][i]['project_name']}")
            print("--------------------")
    else:
        print("  'FileTagger' 프로젝트에서 '기술' 관련 문서를 찾을 수 없습니다.")

# 모든 컬렉션 삭제 (선택 사항, 테스트용)
# client.delete_collection(name="my_documents_from_source")
# print("\nCollection 'my_documents_from_source' deleted.")