import os
import json
from anthropic import Anthropic
from tools import (
    list_files, 
    analyze_file_categories, 
    organize_files, 
    get_folder_structure,
    get_recommendations
)
from config import TARGET_FOLDER

client = Anthropic()

# Claude가 사용할 tool 정의
tools = [
    {
        "name": "list_files",
        "description": "폴더의 모든 파일 목록을 조회합니다",
        "input_schema": {
            "type": "object",
            "properties": {
                "folder_path": {
                    "type": "string",
                    "description": "확인할 폴더 경로 (기본값: TARGET_FOLDER)"
                }
            },
            "required": []
        }
    },
    {
        "name": "analyze_file_categories",
        "description": "파일들을 카테고리(문서, 이미지, 동영상 등)별로 분석합니다",
        "input_schema": {
            "type": "object",
            "properties": {
                "folder_path": {
                    "type": "string",
                    "description": "분석할 폴더 경로"
                }
            },
            "required": []
        }
    },
    {
        "name": "organize_files",
        "description": "파일들을 카테고리별 폴더로 자동 정렬합니다. config.py에서 ORGANIZE_ENABLED = True로 활성화해야 합니다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "folder_path": {
                    "type": "string",
                    "description": "정렬할 폴더 경로"
                }
            },
            "required": []
        }
    },
    {
        "name": "get_folder_structure",
        "description": "현재 폴더 구조(생성된 카테고리 폴더들)를 확인합니다",
        "input_schema": {
            "type": "object",
            "properties": {
                "folder_path": {
                    "type": "string",
                    "description": "확인할 폴더 경로"
                }
            },
            "required": []
        }
    },
    {
        "name": "get_recommendations",
        "description": "폴더 상태를 분석하여 정리 추천사항을 제공합니다",
        "input_schema": {
            "type": "object",
            "properties": {
                "folder_path": {
                    "type": "string",
                    "description": "분석할 폴더 경로"
                }
            },
            "required": []
        }
    }
]

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """도구 실행"""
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
    """에이전트 실행 (반복 루프)"""
    print(f"\n👤 사용자: {user_message}\n")
    
    messages = [{"role": "user", "content": user_message}]
    
    iteration = 0
    max_iterations = 10  # 무한 루프 방지
    
    while iteration < max_iterations:
        iteration += 1
        
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4096,
            tools=tools,
            messages=messages,
            system="""당신은 파일 정리 전문가 에이전트입니다.
사용자의 요청에 따라 폴더의 파일들을 분석하고 정렬합니다.

지침:
1. 먼저 현재 상황을 파악하기 위해 list_files와 analyze_file_categories를 사용하세요
2. 사용자에게 분석 결과를 명확하게 설명하세요
3. 파일 정렬이 필요하면 organize_files를 사용하되, 사용자의 동의를 얻으세요
4. 정렬 후에는 get_folder_structure로 결과를 확인하세요
5. 항상 친절하고 명확한 한국어로 설명하세요
6. 파일 작업은 신중하게 진행하세요"""
        )
        
        # stop_reason 확인
        if response.stop_reason == "end_turn":
            # 최종 답변
            final_text = next(
                (b.text for b in response.content if hasattr(b, "text")),
                "작업 완료!"
            )
            print(f"🤖 에이전트: {final_text}\n")
            break
        
        elif response.stop_reason == "tool_use":
            # Tool 사용
            tool_use_block = next(
                (b for b in response.content if b.type == "tool_use"),
                None
            )
            
            if tool_use_block:
                tool_name = tool_use_block.name
                tool_input = tool_use_block.input
                
                print(f"🔧 도구 실행: {tool_name}")
                if tool_input:
                    print(f"   입력: {json.dumps(tool_input, ensure_ascii=False)}")
                
                # Tool 실행
                tool_result = execute_tool(tool_name, tool_input)
                
                # 결과 미리보기
                try:
                    result_json = json.loads(tool_result)
                    if isinstance(result_json, dict) and "status" in result_json:
                        print(f"   상태: {result_json['status']}")
                        if "message" in result_json:
                            print(f"   메시지: {result_json['message'][:100]}")
                except:
                    print(f"   결과: {tool_result[:100]}")
                
                print()
                
                # 메시지에 추가
                messages.append({"role": "assistant", "content": response.content})
                messages.append({
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": tool_use_block.id,
                            "content": tool_result
                        }
                    ]
                })
        else:
            # 기타 stop_reason
            print(f"⚠️  예상치 못한 중단: {response.stop_reason}")
            break
    
    if iteration >= max_iterations:
        print("⚠️  최대 반복 횟수 초과")

def main():
    """메인 함수"""
    print("=" * 70)
    print("📁 파일 정리 에이전트")
    print("=" * 70)
    print(f"대상 폴더: {TARGET_FOLDER}")
    print()
    
    # 테스트 명령어들
    test_queries = [
        "현재 폴더에 어떤 파일들이 있는지 보여줘",
        "파일들을 카테고리별로 분석해줘",
        "정리 추천사항을 알려줘",
        "파일들을 정렬해줄 수 있어?"
    ]
    
    print("💡 예시 명령어:")
    for i, query in enumerate(test_queries, 1):
        print(f"   {i}. {query}")
    print()
    print("-" * 70)
    print()
    
    while True:
        try:
            user_input = input("📝 명령어 입력 (quit: 종료, help: 도움말): ").strip()
            
            if user_input.lower() == 'quit':
                print("👋 종료합니다!")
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
            print("\n\n👋 프로그램을 종료합니다.")
            break
        except Exception as e:
            print(f"❌ 오류 발생: {str(e)}")
            print("다시 시도해주세요.\n")

if __name__ == "__main__":
    main()
