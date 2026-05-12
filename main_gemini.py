import os
import json
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Windows 터미널 한글 깨짐 방지
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.detach(), encoding='utf-8')

# .env 파일 로드
load_dotenv()

from tools import (
    list_files, 
    analyze_file_categories, 
    organize_files, 
    get_folder_structure,
    get_recommendations
)
from config import TARGET_FOLDER

# Google Gemini API 설정
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("❌ GOOGLE_API_KEY 환경변수를 설정해주세요")

# 최신 google-genai 클라이언트 초기화
client = genai.Client(api_key=api_key)
MODEL_ID = "gemini-flash-latest"

def execute_tool(tool_name: str, tool_input: dict = None) -> str:
    """도구 실행"""
    if tool_input is None:
        tool_input = {}
    
    folder_path = tool_input.get("folder_path", TARGET_FOLDER)
    
    if tool_name == "list_files":
        result = list_files(folder_path)
    elif tool_name == "analyze_file_categories":
        result = analyze_file_categories(folder_path)
    elif tool_name == "organize_files":
        result = organize_files(folder_path)
    elif tool_name == "get_folder_structure":
        result = get_folder_structure(folder_path)
    elif tool_name == "get_recommendations":
        result = get_recommendations(folder_path)
    else:
        result = {"status": "error", "message": f"알 수 없는 도구: {tool_name}"}
    
    return json.dumps(result, ensure_ascii=False, indent=2)

def run_agent(user_message: str):
    """에이전트 실행 - 최신 google-genai 버전"""
    print(f"\n[USER] 사용자: {user_message}\n")
    
    system_prompt = """당신은 파일 정리 전문가 에이전트입니다.
사용자의 요청에 따라 폴더의 파일들을 분석하고 정렬합니다.

사용 가능한 도구들:
1. list_files() - 폴더의 모든 파일 목록 조회
2. analyze_file_categories() - 파일들을 카테고리별로 분석
3. organize_files() - 파일들을 카테고리별 폴더로 자동 정렬
4. get_folder_structure() - 현재 폴더 구조 확인
5. get_recommendations() - 정리 추천사항 제공

지침:
1. 먼저 현재 상황을 파악하기 위해 list_files()와 analyze_file_categories()를 사용하세요.
2. 사용자에게 분석 결과를 명확하게 설명하고 정리를 제안하세요.
3. 사용자가 '실행해줘', '해줘', '응', '정리해줘' 등 긍정적인 응답을 하면 즉시 [TOOL: organize_files]를 호출하세요.
4. 정렬 후에는 get_folder_structure()로 결과를 확인하여 사용자에게 최종 보고하세요.
5. 항상 친절하고 명확한 한국어로 설명하세요.

응답할 때:
- 도구를 사용해야 하면 다음 형식으로 나타내세요: [TOOL: tool_name]
- 예: "[TOOL: list_files]" 또는 "[TOOL: analyze_file_categories]"
- 도구 호출 후 결과를 받으면 분석하고 사용자에게 설명하세요"""
    
    messages = [
        types.Content(role="user", parts=[types.Part(text=f"{system_prompt}\n\n사용자 요청: {user_message}")])
    ]
    
    iteration = 0
    max_iterations = 10
    
    while iteration < max_iterations:
        iteration += 1
        
        try:
            response = client.models.generate_content(
                model=MODEL_ID,
                contents=messages,
                config=types.GenerateContentConfig(
                    max_output_tokens=4096,
                    temperature=0.7,
                )
            )
            
            assistant_text = response.text
            print(f"[AGENT] 에이전트 응답:\n{assistant_text}\n")
            
            # [TOOL: xxx] 패턴 찾기
            if "[TOOL:" in assistant_text:
                import re
                tool_matches = re.findall(r'\[TOOL:\s*(\w+)\]', assistant_text)
                
                if tool_matches:
                    for tool_name in tool_matches:
                        print(f"[TOOL] 도구 실행: {tool_name}")
                        
                        tool_result = execute_tool(tool_name)
                        
                        try:
                            result_json = json.loads(tool_result)
                            if isinstance(result_json, dict) and "status" in result_json:
                                print(f"   상태: {result_json['status']}")
                                if "message" in result_json:
                                    print(f"   메시지: {result_json['message'][:100]}")
                        except:
                            print(f"   결과: {tool_result[:200]}")
                        
                        print()
                        
                        messages.append(types.Content(role="model", parts=[types.Part(text=assistant_text)]))
                        messages.append(types.Content(role="user", parts=[types.Part(text=f"도구 '{tool_name}'의 실행 결과:\n\n{tool_result}\n\n이 결과를 바탕으로 사용자에게 설명해주세요.")]))
                        break
                    continue
            
            break
            
        except Exception as e:
            print(f"[ERROR] 오류 발생: {str(e)}")
            break

def main():
    """메인 함수"""
    print("=" * 70)
    print("파일 정리 에이전트 (Gemini API 최신 버전)")
    print("=" * 70)
    print(f"대상 폴더: {TARGET_FOLDER}")
    print()
    
    test_queries = [
        "현재 폴더에 어떤 파일들이 있는지 보여줘",
        "파일들을 카테고리별로 분석해줘",
        "정리 추천사항을 알려줘",
        "파일들을 정렬해줄 수 있어?"
    ]
    
    print("[INFO] 예시 명령어:")
    for i, query in enumerate(test_queries, 1):
        print(f"   {i}. {query}")
    print()
    print("-" * 70)
    print()
    
    while True:
        try:
            user_input = input("명령어 입력 (quit: 종료, help: 도움말): ").strip()
            
            if user_input.lower() == 'quit':
                print("종료합니다!")
                break
            
            if user_input.lower() == 'help':
                print("\n📖 도움말:")
                print("  - 파일 목록 조회: '현재 폴더의 파일 목록을 보여줘'")
                print("  - 파일 분석: '파일들을 카테고리별로 분류해줘'")
                print("  - 정리 추천: '정리 추천사항을 알려줘'")
                print("  - 파일 정렬: '파일들을 정렬해줘' (사용 전 config.py에서 ORGANIZE_ENABLED = True로 설정)")
                print()
                continue
            
            if not user_input:
                continue
            
            run_agent(user_input)
        except KeyboardInterrupt:
            print("\n\n프로그램을 종료합니다.")
            break
        except Exception as e:
            print(f"[ERROR] 오류 발생: {str(e)}")
            print("다시 시도해주세요.\n")

if __name__ == "__main__":
    main()
