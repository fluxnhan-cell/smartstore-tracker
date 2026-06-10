import csv, os, time, random, requests
from datetime import datetime

STORE_ID  = "playgroundtokyo"
CATEGORY  = "014c73b4c35442a4a8f67125e82a3e77"
CSV_FILE  = "best_products.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 11; SM-G991B) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Referer": f"https://m.smartstore.naver.com/{STORE_ID}",
    "Accept": "application/json, text/plain, */*",
}

def fetch_products(page=1):
    url = (
        f"https://smartstore.naver.com/i/v1/categories/{CATEGORY}/products"
        f"?storeId={STORE_ID}&page={page}&pageSize=40&sortType=POPULAR"
    )
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        print(f"  HTTP {r.status_code}")
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        print(f"  오류: {e}")
    return None

def run():
    print(f"\n{'='*50}")
    print(f"수집 시작: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    today = datetime.now().strftime("%Y-%m-%d")
    all_items = []

    for page in range(1, 6):
        print(f"\n페이지 {page} 요청 중...")
        data = fetch_products(page)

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
                    "날짜": today,
                    "상품명": name,
                    "가격": price,
                    "링크": link,
                })

        time.sleep(random.uniform(1.5, 3))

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
        # BEST 없어도 빈 CSV 생성 (git 오류 방지)
        if not os.path.isfile(CSV_FILE):
            with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=["날짜","상품명","가격","링크"])
                w.writeheader()
        print("⚠ BEST 상품 없음 (선택자 또는 API 구조 확인 필요)")

if __name__ == "__main__":
    run()
