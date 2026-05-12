# 파일 확장자별 분류 규칙
CATEGORY_RULES = {
    "문서": [".pdf", ".docx", ".xlsx", ".pptx", ".txt", ".md", ".doc", ".hwp"],
    "이미지": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
    "동영상": [".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".wmv"],
    "음악": [".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".wma"],
    "압축": [".zip", ".rar", ".7z", ".tar", ".gz", ".iso"],
    "코드": [".py", ".js", ".java", ".cpp", ".c", ".html", ".css", ".jsx", ".tsx", ".ts", ".go", ".rs"],
    "설정": [".json", ".yaml", ".yml", ".xml", ".ini", ".conf", ".env"],
    "기타": []  # 분류되지 않은 파일들
}

# 실제 폴더 경로 (자신의 환경에 맞게 수정)
# 예: "./Downloads", "/Users/username/Downloads", "C:\\Users\\username\\Downloads"
TARGET_FOLDER = "./test_folder"

# 파일 실제 이동 활성화 (False일 때는 미리보기만)
ORGANIZE_ENABLED = True  # ✅ 이제 실제로 파일이 이동됩니다!
