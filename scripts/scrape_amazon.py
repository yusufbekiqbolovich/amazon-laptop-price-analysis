"""
Scrape laptop listing details from Amazon search results.

Notes:
- Amazon may block automation (CAPTCHA / bot protection). This script is provided
  for educational purposes and may not work reliably in all environments.
- Output schema matches the project's existing `data/raw/laptop_data.csv`.
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import (
    ElementNotInteractableException,
    NoSuchElementException,
    TimeoutException,
)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Scrape Amazon laptop listings to CSV.")
    p.add_argument(
        "--query",
        default="laptops",
        help="Search query to run on Amazon (default: laptops).",
    )
    p.add_argument(
        "--base-url",
        default="https://www.amazon.in/",
        help="Amazon base URL (default: https://www.amazon.in/).",
    )
    p.add_argument(
        "--max-pages",
        type=int,
        default=1,
        help="Max result pages to traverse (default: 1).",
    )
    p.add_argument(
        "--output",
        default="data/raw/laptop_data.csv",
        help="CSV output path (default: data/raw/laptop_data.csv).",
    )
    p.add_argument(
        "--headless",
        action="store_true",
        help="Run Chrome headless (default: false).",
    )
    p.add_argument(
        "--page-wait-seconds",
        type=float,
        default=2.5,
        help="Extra sleep between page navigations (default: 2.5).",
    )
    return p.parse_args()


def create_driver(headless: bool) -> webdriver.Chrome:
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1400,900")
    return webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options,
    )


def extract_text(driver: webdriver.Chrome, xpath: str, default: str = "Null") -> str:
    try:
        return driver.find_element(By.XPATH, xpath).text
    except NoSuchElementException:
        return default


def scrape_current_results_page(
    driver: webdriver.Chrome, laptop_data: dict[str, list[str]], wait_seconds: float
) -> None:
    laptop_links = WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located(
            (
                By.XPATH,
                "//a[@class='a-link-normal s-underline-text s-underline-link-text s-link-style a-text-normal']",
            )
        )
    )
    laptop_urls = [link.get_attribute("href") for link in laptop_links]
    print(f"Total laptops on this page: {len(laptop_urls)}")

    search_results_url = driver.current_url

    for link in laptop_urls:
        driver.get(link)

        try:
            # Scroll to the table section (if present) to ensure visibility
            try:
                table = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//table[@class='a-normal a-spacing-micro']")
                    )
                )
                driver.execute_script("arguments[0].scrollIntoView(true);", table)
            except (TimeoutException, NoSuchElementException):
                pass

            # Expand sections if necessary (best-effort)
            try:
                expand_button = WebDriverWait(driver, 2).until(
                    EC.element_to_be_clickable(
                        (
                            By.XPATH,
                            "//a[@class='a-declarative']//i[@class='a-icon a-icon-extender-expand']",
                        )
                    )
                )
                driver.execute_script("arguments[0].scrollIntoView(true);", expand_button)
                expand_button.click()
            except (TimeoutException, NoSuchElementException, ElementNotInteractableException):
                pass

            laptop_data["brand_name"].append(
                extract_text(
                    driver,
                    "//tr[@class='a-spacing-small po-brand']//span[@class='a-size-base po-break-word']",
                )
            )
            laptop_data["model_name"].append(
                extract_text(
                    driver,
                    "//tr[@class='a-spacing-small po-model_name']//span[@class='a-size-base po-break-word']",
                )
            )
            laptop_data["screen_size"].append(
                extract_text(
                    driver,
                    "//tr[@class='a-spacing-small po-display.size']//span[@class='a-size-base po-break-word']",
                )
            )
            laptop_data["ram"].append(
                extract_text(
                    driver,
                    "//tr[@class='a-spacing-small po-ram_memory.installed_size']//span[@class='a-size-base po-break-word']",
                )
            )
            laptop_data["storage"].append(
                extract_text(
                    driver,
                    "//tr[@class='a-spacing-small po-hard_disk.size']//span[@class='a-size-base po-break-word']",
                )
            )
            laptop_data["cpu"].append(
                extract_text(
                    driver,
                    "//tr[@class='a-spacing-small po-cpu_model.family']//span[@class='a-size-base po-break-word']",
                )
            )
            laptop_data["operating_system"].append(
                extract_text(
                    driver,
                    "//tr[@class='a-spacing-small po-operating_system']//span[@class='a-size-base po-break-word']",
                )
            )
            laptop_data["price"].append(
                extract_text(
                    driver,
                    "//div[@class='a-section a-spacing-none aok-align-center aok-relative']//span[@class='a-price-whole']",
                )
            )
            laptop_data["rating"].append(
                extract_text(
                    driver,
                    "//span[@id='acrPopover']//span[@class='a-size-base a-color-base']",
                )
            )
            laptop_data["reviews"].append(
                extract_text(driver, "//span[@id='acrCustomerReviewText']")
            )
            laptop_data["graphics"].append(
                extract_text(
                    driver,
                    "//tr[@class='a-spacing-small po-graphics_coprocessor']//span[@class='a-size-base po-break-word']",
                    default="Not available",
                )
            )
            laptop_data["card_description"].append(
                extract_text(
                    driver,
                    "//tr[@class='a-spacing-small po-graphics_description']//span[@class='a-size-base po-break-word']",
                )
            )
        except TimeoutException:
            print(f"Specifications not found for laptop: {link}")
        finally:
            time.sleep(wait_seconds)

    driver.get(search_results_url)


def main() -> int:
    args = parse_args()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    laptop_data: dict[str, list[str]] = {
        "brand_name": [],
        "model_name": [],
        "screen_size": [],
        "ram": [],
        "storage": [],
        "cpu": [],
        "operating_system": [],
        "price": [],
        "rating": [],
        "reviews": [],
        "graphics": [],
        "card_description": [],
    }

    driver = create_driver(headless=args.headless)
    try:
        driver.get(args.base_url)

        # Search for laptops (or custom query)
        search_box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "twotabsearchtextbox"))
        )
        search_box.clear()
        search_box.send_keys(args.query)
        driver.find_element(By.ID, "nav-search-submit-button").click()

        for page in range(max(args.max_pages, 1)):
            scrape_current_results_page(driver, laptop_data, args.page_wait_seconds)

            try:
                next_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable(
                        (
                            By.XPATH,
                            "//a[@class='s-pagination-item s-pagination-next s-pagination-button s-pagination-separator']",
                        )
                    )
                )
                next_button.click()
                print(f"Clicked 'Next' button, page {page + 1}")
                time.sleep(args.page_wait_seconds)
            except (NoSuchElementException, TimeoutException):
                print("No more pages available or 'Next' button not found.")
                break
    finally:
        driver.quit()

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(laptop_data.keys())
        writer.writerows(zip(*laptop_data.values()))

    print(f"Data saved to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
