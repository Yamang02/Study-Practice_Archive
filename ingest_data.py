import chromadb
import os
import glob
from sentence_transformers import SentenceTransformer

# ChromaDB 클라이언트 초기화
# 영속적인 저장을 위해 persist_directory를 지정할 수 있습니다.
# client = chromadb.PersistentClient(path="./chroma_db")
client = chromadb.PersistentClient(path="./chroma_db")

# 임베딩 모델 로드
# 'all-MiniLM-L6-v2'는 작고 효율적인 모델입니다.
# 더 좋은 성능을 원하면 'all-mpnet-base-v2' 등을 고려할 수 있습니다.
model = SentenceTransformer('all-MiniLM-L6-v2')

# 청킹 파라미터
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

def recursive_text_splitter(text, chunk_size, chunk_overlap):
    # 분할 기준 우선순위
    separators = ["\n\n", "\n", " ", ""] # \n\n -> 문단, \n -> 줄, " " -> 단어, "" -> 문자

    chunks = []
    current_text = text

    for separator in separators:
        if not current_text:
            break
        
        temp_chunks = []
        parts = current_text.split(separator)
        
        for part in parts:
            if not part:
                continue
            
            while len(part) > chunk_size:
                # 청크 크기만큼 자르고 오버랩 추가
                chunk = part[:chunk_size]
                temp_chunks.append(chunk)
                part = part[chunk_size - chunk_overlap:] # 다음 청크 시작점 조정
            temp_chunks.append(part) # 남은 부분 추가
        
        # 다음 분할 기준으로 넘어갈 때, 현재까지의 청크들을 다시 합쳐서 처리
        # 이 부분은 실제 RecursiveCharacterTextSplitter와 다르게 동작할 수 있으나,
        # 간단한 구현을 위해 이렇게 처리합니다.
        # 더 정교한 구현은 LangChain의 RecursiveCharacterTextSplitter를 참고하세요.
        current_text = "".join(temp_chunks) # 임시로 합쳐서 다음 분리자로 재처리
        if separator == "": # 마지막 문자 단위 분리까지 왔으면 종료
            chunks = temp_chunks
            break
        
        # 현재 분리자로 나눈 청크들이 모두 chunk_size보다 작으면 최종 청크로 사용
        if all(len(c) <= chunk_size for c in temp_chunks):
            chunks = temp_chunks
            break
    
    # 최종적으로 청크 크기를 다시 확인하고 조정
    final_chunks = []
    for chunk in chunks:
        if len(chunk) > chunk_size: # 아직 큰 청크가 있다면 다시 자르기 (주로 마지막 "" 분리자에서 발생)
            for i in range(0, len(chunk), chunk_size - chunk_overlap):
                final_chunks.append(chunk[i:i + chunk_size])
        else:
            final_chunks.append(chunk)

    return final_chunks


# 컬렉션 생성 또는 가져오기
# 명시적으로 임베딩 함수를 지정하지 않으면 ChromaDB가 기본 임베딩 함수를 사용합니다.
# 여기서는 SentenceTransformer 모델을 직접 사용하여 임베딩을 생성합니다.
collection = client.get_or_create_collection(name="my_documents_from_source")

source_dir = "C:/GIT/VectorDB_practice/source/project"
all_documents = []
all_metadatas = []
all_ids = []

print(f"Reading files from: {source_dir}")

# source/project 디렉토리 및 하위 디렉토리 내의 모든 .md 파일 읽기
for filepath in glob.glob(os.path.join(source_dir, "**/*.md"), recursive=True):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    file_name = os.path.basename(filepath)
    base_doc_id = os.path.splitext(file_name)[0] # 파일 이름을 기본 ID로 사용

    # 프로젝트 디렉토리 이름 추출
    # 예: C:/GIT/VectorDB_practice/source/project/AI_portfolio/AIportfolio_biz.md -> AI_portfolio
    project_dir = os.path.basename(os.path.dirname(filepath))

    print(f"  - Processing {file_name} from project {project_dir}...")
    
    # 문서 내용을 청크로 분할
    chunks = recursive_text_splitter(content, CHUNK_SIZE, CHUNK_OVERLAP)
    
    if not chunks:
        print(f"    No chunks generated for {file_name}. Skipping.")
        continue

    for i, chunk in enumerate(chunks):
        chunk_id = f"{base_doc_id}-chunk-{i}"
        all_documents.append(chunk)
        all_metadatas.append({"source_file": file_name, "path": filepath, "chunk_index": i, "total_chunks": len(chunks), "project_name": project_dir})
        all_ids.append(chunk_id)
        # print(f"      Chunk {i}: {chunk[:50]}...") # 디버깅용

if not all_documents:
    print("No .md files found or no chunks generated in the source directory. Please add some files.")
else:
    print(f"Generating embeddings for {len(all_documents)} chunks...")
    # 모든 청크를 한 번에 임베딩
    embeddings = model.encode(all_documents).tolist()

    print("Adding documents to ChromaDB...")
    collection.add(
        documents=all_documents,
        embeddings=embeddings, # 명시적으로 생성한 임베딩 전달
        metadatas=all_metadatas,
        ids=all_ids
    )
    print("Documents successfully added to ChromaDB.")

    # 추가된 문서 확인 (선택 사항)
    print("\nVerifying documents in collection:")
    # 모든 ID를 가져와서 확인
    retrieved_docs = collection.get(ids=all_ids)
    for i, doc_id in enumerate(retrieved_docs['ids']):
        print(f"  ID: {doc_id}, Source: {retrieved_docs['metadatas'][i]['source_file']}, Chunk: {retrieved_docs['metadatas'][i]['chunk_index']}")

    # 간단한 쿼리 예시
    print("\nPerforming a sample query:")
    query_results = collection.query(
        query_texts=["What is AI?"],
        n_results=1
    )
    print("Query Results:")
    print(query_results)

# 참고: 대용량 파일의 경우, 파일을 작은 청크로 나누어 임베딩하는 것이 좋습니다.
# 예: LangChain의 RecursiveCharacterTextSplitter 등을 활용할 수 있습니다.
