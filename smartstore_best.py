"""
네이버 스마트스토어 BEST 상품 자동 수집기
대상: playgroundtokyo
저장: CSV (daily append)
"""

import csv
import os
import time
import random
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc

# ─────────────────────────────────────────
# 설정
# ─────────────────────────────────────────
STORE_URL = "https://smartstore.naver.com/playgroundtokyo/category/014c73b4c35442a4a8f67125e82a3e77"
CSV_FILE  = "best_products.csv"
MAX_PAGES = 5          # 최대 몇 페이지까지 탐색할지
WAIT_SEC  = 8          # 페이지 로딩 대기 (초)


def get_driver():
    """헤드리스 undetected Chrome 드라이버 반환"""
    options = uc.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1440,900")
    options.add_argument("--lang=ko-KR")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
    driver = uc.Chrome(options=options)
    return driver


def parse_products(driver):
    """현재 페이지에서 BEST 뱃지가 붙은 상품 파싱"""
    best_items = []
    today = datetime.now().strftime("%Y-%m-%d")

    try:
        # 상품 카드 전체 로드 대기
        WebDriverWait(driver, WAIT_SEC).until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "li.UzQNXa, li[class*='product'], div[class*='productItem']")
            )
        )
    except Exception:
        print("  ⚠ 상품 카드를 찾지 못했습니다 (선택자 확인 필요)")
        return best_items

    # 상품 카드 선택자 (스마트스토어 UI 변경 시 여기 수정)
    cards = driver.find_elements(
        By.CSS_SELECTOR,
        "li.UzQNXa, li[class*='product'], div[class*='productItem']"
    )

    for card in cards:
        try:
            # BEST 뱃지 존재 여부 확인
            badges = card.find_elements(
                By.CSS_SELECTOR,
                "span[class*='best'], em[class*='best'], span[class*='BEST'], "
                "div[class*='badge'] span, span[class*='Badge']"
            )
            is_best = any("best" in b.text.lower() or "BEST" in b.text for b in badges)
            if not is_best:
                # 텍스트로도 한 번 더 확인
                card_text = card.text
                if "BEST" not in card_text:
                    continue

            # 상품명
            try:
                name_el = card.find_element(
                    By.CSS_SELECTOR,
                    "span[class*='name'], strong[class*='name'], p[class*='name'], "
                    "div[class*='title'] span, span[class*='Title']"
                )
                name = name_el.text.strip()
            except Exception:
                name = "이름 파싱 실패"

            # 가격
            try:
                price_el = card.find_element(
                    By.CSS_SELECTOR,
                    "span[class*='price'] strong, strong[class*='price'], "
                    "em[class*='price'], span[class*='Price']"
                )
                price = price_el.text.strip().replace(",", "").replace("원", "")
            except Exception:
                price = ""

            # 링크
            try:
                link_el = card.find_element(By.CSS_SELECTOR, "a")
                link = link_el.get_attribute("href") or ""
            except Exception:
                link = ""

            # 이미지
            try:
                img_el = card.find_element(By.CSS_SELECTOR, "img")
                img = img_el.get_attribute("src") or ""
            except Exception:
                img = ""

            if name and name != "이름 파싱 실패":
                best_items.append({
                    "날짜": today,
                    "상품명": name,
                    "가격": price,
                    "링크": link,
                    "이미지": img,
                })

        except Exception as e:
            continue

    return best_items


def save_to_csv(items, filepath=CSV_FILE):
    """CSV에 결과 저장 (없으면 생성, 있으면 append)"""
    fieldnames = ["날짜", "상품명", "가격", "링크", "이미지"]
    file_exists = os.path.isfile(filepath)

    with open(filepath, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerows(items)

    print(f"  ✅ {len(items)}개 저장 완료 → {filepath}")


def run():
    print(f"\n{'='*50}")
    print(f"🛒 BEST 상품 수집 시작: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}")

    driver = get_driver()
    all_items = []

    try:
        for page in range(1, MAX_PAGES + 1):
            url = f"{STORE_URL}?cp={page}"
            print(f"\n📄 페이지 {page} 접속 중... {url}")
            driver.get(url)

            # 랜덤 대기 (봇 감지 방지)
            time.sleep(random.uniform(3, 6))

            items = parse_products(driver)
            print(f"  → BEST 상품 {len(items)}개 발견")

            if not items and page > 1:
                print("  → 더 이상 상품 없음. 종료.")
                break

            all_items.extend(items)

            # 페이지 간 대기
            time.sleep(random.uniform(2, 4))

    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")

    finally:
        driver.quit()

    if all_items:
        # 중복 제거 (같은 날짜 + 상품명)
        seen = set()
        unique_items = []
        for item in all_items:
            key = (item["날짜"], item["상품명"])
            if key not in seen:
                seen.add(key)
                unique_items.append(item)

        print(f"\n📊 총 BEST 상품: {len(unique_items)}개 (중복 제거 후)")
        save_to_csv(unique_items)
    else:
        print("\n⚠ 수집된 BEST 상품이 없습니다. 선택자를 확인하세요.")

    print(f"\n완료: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")


if __name__ == "__main__":
    run()
