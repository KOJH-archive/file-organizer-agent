# Google Gemini API로 실행하기

## 1️⃣ Google API 키 발급

1. https://ai.google.dev 방문
2. "Get API key" 클릭
3. "Create API Key in new Google Cloud project" 선택
4. API 키 복사

## 2️⃣ .env 파일 생성

프로젝트 폴더에 `.env` 파일을 만들고:

```
GOOGLE_API_KEY=your_api_key_here
```

## 3️⃣ 패키지 설치

```bash
pip install -r requirements_gemini.txt
```

## 4️⃣ 실행

```bash
python main_gemini.py
```

---

## 💰 비용 정보

Google Gemini API는 **무료 등급**이 있습니다:

### 무료 (Free tier)
- 요청: 초당 10개
- 월 15,000 요청 무제한
- 비용: 완전 무료

### 유료 (Pay-as-you-go)
- 초과 시 요청당 $0.075 (매우 저렴)

**이 파일 정리 프로젝트는:**
- 무료 범위 내에서 충분히 사용 가능
- 월 100회 이상 무료로 사용 가능
- 추가 비용 걱정 없음! ✅

---

## 📝 주의사항

1. API 키를 `.env` 파일에 저장하세요 (git에 커밋하면 안 됨)
2. `.gitignore`에 `.env` 추가하기
3. API 키는 절대 다른 사람에게 공유하지 마세요

---

## 🆚 Claude vs Gemini

| 항목 | Claude API | Gemini API |
|------|-----------|-----------|
| 무료 크레딧 | $5 | 무제한 |
| 가격 | 비쌈 | 매우 저렴 |
| 성능 | 매우 좋음 | 좋음 |
| 추천 | - | ✅ (이 프로젝트에 최적) |

---

좀 더 자세한 내용은 Gemini API 문서를 참고하세요:
https://ai.google.dev/docs
