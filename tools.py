import os
import shutil
import json
from pathlib import Path
from config import CATEGORY_RULES, TARGET_FOLDER, ORGANIZE_ENABLED

def list_files(folder_path: str = TARGET_FOLDER) -> dict:
    """폴더의 모든 파일 나열"""
    try:
        # 폴더 존재 확인
        if not os.path.exists(folder_path):
            return {
                "status": "error",
                "message": f"폴더를 찾을 수 없습니다: {folder_path}"
            }
        
        files = []
        for item in os.listdir(folder_path):
            item_path = os.path.join(folder_path, item)
            # 파일만 처리 (폴더 제외)
            if os.path.isfile(item_path):
                try:
                    size = os.path.getsize(item_path)
                    files.append({
                        "name": item,
                        "extension": Path(item).suffix.lower(),
                        "size_mb": round(size / (1024 * 1024), 2),
                        "size_bytes": size
                    })
                except:
                    pass
        
        return {
            "status": "success",
            "total_files": len(files),
            "files": sorted(files, key=lambda x: x['name'])
        }
    except Exception as e:
        return {"status": "error", "message": f"파일 목록 조회 실패: {str(e)}"}

def analyze_file_categories(folder_path: str = TARGET_FOLDER) -> dict:
    """파일들을 카테고리별로 분석"""
    try:
        files_list = list_files(folder_path)
        if files_list["status"] != "success":
            return files_list
        
        categories = {}
        uncategorized = []
        
        for file in files_list["files"]:
            ext = file["extension"]
            found = False
            
            # 각 카테고리에 속하는지 확인
            for category, extensions in CATEGORY_RULES.items():
                if category != "기타" and ext in extensions:
                    if category not in categories:
                        categories[category] = []
                    categories[category].append({
                        "name": file["name"],
                        "size_mb": file["size_mb"]
                    })
                    found = True
                    break
            
            if not found:
                uncategorized.append({
                    "name": file["name"],
                    "size_mb": file["size_mb"],
                    "extension": ext
                })
        
        if uncategorized:
            categories["기타"] = uncategorized
        
        # 요약 생성
        summary = {cat: len(files) for cat, files in categories.items()}
        
        return {
            "status": "success",
            "summary": summary,
            "details": categories
        }
    except Exception as e:
        return {"status": "error", "message": f"분석 실패: {str(e)}"}

def organize_files(folder_path: str = TARGET_FOLDER) -> dict:
    """파일들을 카테고리별 폴더로 이동"""
    if not ORGANIZE_ENABLED:
        return {
            "status": "warning",
            "message": "🔒 조직화 기능이 비활성화되어 있습니다.\n   config.py에서 ORGANIZE_ENABLED = True로 변경한 후 실행하세요.",
            "hint": "안전을 위해 먼저 분석 결과를 확인한 후 활성화하세요."
        }
    
    try:
        analysis = analyze_file_categories(folder_path)
        if analysis["status"] != "success":
            return analysis
        
        moved_files = {}
        errors = []
        
        for category, files in analysis["details"].items():
            category_path = os.path.join(folder_path, category)
            
            # 폴더 생성
            try:
                os.makedirs(category_path, exist_ok=True)
            except Exception as e:
                errors.append(f"❌ '{category}' 폴더 생성 실패: {str(e)}")
                continue
            
            moved_files[category] = []
            
            for file_info in files:
                filename = file_info["name"]
                try:
                    src = os.path.join(folder_path, filename)
                    dst = os.path.join(category_path, filename)
                    
                    # 같은 이름의 파일이 이미 있으면 스킵
                    if os.path.exists(dst):
                        errors.append(f"⚠️  {filename} - 이미 존재함 (스킵)")
                        continue
                    
                    shutil.move(src, dst)
                    moved_files[category].append(filename)
                except Exception as e:
                    errors.append(f"❌ {filename} - 이동 실패: {str(e)}")
        
        return {
            "status": "success",
            "message": "✅ 파일 조직화 완료!",
            "moved_files": moved_files,
            "errors": errors if errors else None
        }
    except Exception as e:
        return {"status": "error", "message": f"조직화 실패: {str(e)}"}

def get_folder_structure(folder_path: str = TARGET_FOLDER) -> dict:
    """폴더 구조 시각화"""
    try:
        structure = {}
        total_size = 0
        
        for item in os.listdir(folder_path):
            item_path = os.path.join(folder_path, item)
            if os.path.isdir(item_path):
                try:
                    files = [f for f in os.listdir(item_path) if os.path.isfile(os.path.join(item_path, f))]
                    file_count = len(files)
                    folder_size = sum(
                        os.path.getsize(os.path.join(item_path, f))
                        for f in files
                    ) / (1024 * 1024)  # MB로 변환
                    
                    structure[item] = {
                        "file_count": file_count,
                        "size_mb": round(folder_size, 2)
                    }
                    total_size += folder_size
                except:
                    pass
        
        return {
            "status": "success",
            "folders": structure,
            "total_folders": len(structure),
            "total_size_mb": round(total_size, 2)
        }
    except Exception as e:
        return {"status": "error", "message": f"폴더 구조 조회 실패: {str(e)}"}

def get_recommendations(folder_path: str = TARGET_FOLDER) -> dict:
    """정리 추천사항 제공"""
    try:
        analysis = analyze_file_categories(folder_path)
        structure = get_folder_structure(folder_path)
        
        if analysis["status"] != "success":
            return analysis
        
        recommendations = []
        
        # 큰 카테고리 확인
        if analysis["summary"]:
            sorted_cats = sorted(analysis["summary"].items(), key=lambda x: x[1], reverse=True)
            if sorted_cats:
                recommendations.append(
                    f"📊 가장 많은 파일: {sorted_cats[0][0]} ({sorted_cats[0][1]}개)"
                )
        
        # 기타 파일 확인
        if "기타" in analysis["details"] and len(analysis["details"]["기타"]) > 5:
            recommendations.append(
                f"⚠️  분류되지 않은 파일이 많습니다 ({len(analysis['details']['기타'])}개). "
                f"새로운 카테고리 추가를 고려하세요."
            )
        
        # 폴더 구조 확인
        if structure["status"] == "success":
            if structure["total_size_mb"] > 1000:
                recommendations.append(
                    f"💾 총 용량이 {structure['total_size_mb']}MB입니다. "
                    f"오래된 파일 삭제를 고려하세요."
                )
        
        return {
            "status": "success",
            "recommendations": recommendations if recommendations else ["✅ 폴더 정리가 잘 되어 있습니다!"]
        }
    except Exception as e:
        return {"status": "error", "message": f"추천사항 생성 실패: {str(e)}"}
