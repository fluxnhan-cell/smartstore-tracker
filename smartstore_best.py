import csv, os, time, random, requests
from datetime import datetime

STORE_ID  = "playgroundtokyo"
CATEGORY  = "014c73b4c35442a4a8f67125e82a3e77"
CSV_FILE  = "best_products.csv"

# 여러 User-Agent 로테이션 (봇 감지 회피)
USER_AGENTS = [
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 14; SM-S921B) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]

def make_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Referer": f"https://m.smartstore.naver.com/{STORE_ID}",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "ko-KR,ko;q=0.9",
        "Connection": "keep-alive",
    }

def fetch_products(session, page=1, max_retries=5):
    """429 발생 시 지수 백오프로 재시도"""
    url = (
        f"https://smartstore.naver.com/i/v1/categories/{CATEGORY}/products"
        f"?storeId={STORE_ID}&page={page}&pageSize=40&sortType=POPULAR"
    )

    for attempt in range(1, max_retries + 1):
        try:
            r = session.get(url, headers=make_headers(), timeout=20)
            print(f"  시도 {attempt}/{max_retries} → HTTP {r.status_code}")

            if r.status_code == 200:
                return r.json()

            if r.status_code == 429:
                # 지수 백오프: 10초 → 20초 → 40초 → 80초 → 160초
                wait = 10 * (2 ** (attempt - 1)) + random.uniform(0, 5)
                print(f"  ⏳ 429 차단됨. {wait:.0f}초 대기 후 재시도...")
                time.sleep(wait)
                continue

            # 기타 상태코드도 잠깐 대기 후 재시도
            time.sleep(random.uniform(5, 10))

        except Exception as e:
            print(f"  오류: {e}")
            time.sleep(random.uniform(5, 10))

    print(f"  ❌ {max_retries}회 모두 실패")
    return None

def run():
    print(f"\n{'='*50}")
    print(f"수집 시작: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    today = datetime.now().strftime("%Y-%m-%d")
    all_items = []

    session = requests.Session()

    # 먼저 메인 페이지 한 번 방문 (쿠키 획득 → 봇 의심 완화)
    try:
        print("\n메인 페이지 워밍업...")
        session.get(
            f"https://m.smartstore.naver.com/{STORE_ID}",
            headers=make_headers(), timeout=20
        )
        time.sleep(random.uniform(3, 6))
    except Exception as e:
        print(f"  워밍업 실패(무시): {e}")

    for page in range(1, 6):
        print(f"\n페이지 {page} 요청 중...")
        data = fetch_products(session, page)

        if not data:
            print("  응답 없음, 종료")
            break

        products = data.get("simpleProducts") or data.get("products") or []
        print(f"  상품 {len(products)}개 수신")

        if not products:
            break

        for p in products:
            labels = str(p.get("productLabel", "")) + str(p.get("best", "")) + str(p)
            is_best = "BEST" in labels.upper()

            name  = p.get("name", "")
            price = str(p.get("salePrice") or p.get("price") or "")
            pid   = p.get("id") or p.get("productNo", "")
            link  = f"https://smartstore.naver.com/{STORE_ID}/products/{pid}" if pid else ""

            print(f"  {'★BEST' if is_best else '     '} {name[:30]} / {price}원")

            if is_best and name:
                all_items.append({
                    "날짜": today, "상품명": name, "가격": price, "링크": link,
                })

        # 페이지 간 대기 (봇 감지 회피)
        time.sleep(random.uniform(8, 15))

    print(f"\nBEST 상품 총 {len(all_items)}개")

    if all_items:
        exists = os.path.isfile(CSV_FILE)
        with open(CSV_FILE, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["날짜","상품명","가격","링크"])
            if not exists:
                w.writeheader()
            w.writerows(all_items)
        print(f"✅ CSV 저장 완료: {CSV_FILE}")
    else:
        if not os.path.isfile(CSV_FILE):
            with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=["날짜","상품명","가격","링크"])
                w.writeheader()
        print("⚠ BEST 상품 없음 (429 지속 또는 API 구조 변경)")

if __name__ == "__main__":
    run()
