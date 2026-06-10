# 스마트스토어 BEST 상품 자동 수집기

경쟁사(playgroundtokyo) 스마트스토어의 BEST 상품을 매일 자동으로 수집해 CSV로 저장합니다.

---

## 파일 구조

```
├── smartstore_best.py          # 메인 스크래퍼
├── requirements.txt            # 패키지 목록
├── best_products.csv           # 수집 결과 (자동 생성)
└── .github/
    └── workflows/
        └── scrape.yml          # GitHub Actions 자동 실행 설정
```

---

## GitHub Actions 셋업 (서버 불필요, 무료)

### 1단계 - GitHub 저장소 생성

1. https://github.com → **New repository**
2. 저장소명 입력 (예: `smartstore-tracker`)
3. **Private** 선택 (경쟁사 데이터이므로 비공개 권장)
4. Create repository

### 2단계 - 파일 업로드

아래 파일들을 저장소에 업로드:
- `smartstore_best.py`
- `requirements.txt`
- `.github/workflows/scrape.yml`

### 3단계 - Actions 권한 설정

저장소 → **Settings** → **Actions** → **General**
→ "Workflow permissions" → **Read and write permissions** 선택 → Save

### 4단계 - 수동 테스트 실행

저장소 → **Actions** 탭 → "스마트스토어 BEST 상품 수집"
→ **Run workflow** 버튼 클릭

### 5단계 - 자동 실행 확인

매일 오전 9시(KST)에 자동 실행되며,
결과는 저장소의 `best_products.csv` 파일에 누적 저장됩니다.

---

## CSV 결과 형식

| 날짜 | 상품명 | 가격 | 링크 | 이미지 |
|------|--------|------|------|--------|
| 2026-06-10 | 상품명 A | 29000 | https://... | https://... |
| 2026-06-10 | 상품명 B | 15000 | https://... | https://... |

---

## 주의사항

- 네이버 스마트스토어 UI가 업데이트되면 CSS 선택자 수정이 필요할 수 있음
- `smartstore_best.py` 상단의 `MAX_PAGES` 값으로 탐색 페이지 수 조절 가능
- GitHub Actions 무료 플랜: 월 2,000분 제공 (1회 실행 약 3~5분 소요)

---

## 선택자 수정 방법

네이버 스마트스토어가 UI 업데이트로 동작 안 할 경우:

1. 크롬에서 스마트스토어 접속
2. F12 → 상품 카드에서 우클릭 → 검사
3. BEST 뱃지, 상품명, 가격의 CSS 클래스명 확인
4. `smartstore_best.py`의 `parse_products()` 함수 내 선택자 수정
