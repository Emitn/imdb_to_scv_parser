from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium_stealth import stealth
import time
import pandas as pd


def parse_imdb_fixed():
    options = Options()
    #options.add_argument("--headless")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    # Маскировка: делаем Selenium невидимым для защиты IMDb
    stealth(driver,
            languages=["en-US", "en"],
            vendor="Google Inc.",
            platform="Win32",
            webgl_vendor="Intel Inc.",
            renderer="Intel Iris OpenGL Engine",
            fix_hairline=True,
            )

    try:
        url = "https://www.imdb.com/chart/top/"
        driver.get(url)
        time.sleep(5)  # Ждем прогрузки

        # Скроллим плавно, чтобы прогрузились все 250 фильмов
        for _ in range(10):
            driver.execute_script("window.scrollBy(0, 1000);")
            time.sleep(0.5)

        movies_data = []
        # Находим контейнеры фильмов
        items = driver.find_elements(By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item")

        for item in items:
            try:
                # Извлекаем текст из заголовка (там и ранг, и название)
                title_text = item.find_element(By.CSS_SELECTOR, "h3.ipc-title__text").text
                # Извлекаем рейтинг
                rating = item.find_element(By.CSS_SELECTOR, "span.ipc-rating-star--rating").text

                # Метаданные (год, длительность)
                meta = item.find_elements(By.CSS_SELECTOR, "span.cli-title-metadata-item")
                year = meta[0].text if len(meta) > 0 else ""

                movies_data.append({
                    "Full Title": title_text,
                    "Year": year,
                    "Rating": rating
                })
            except Exception:
                continue

        return pd.DataFrame(movies_data)

    finally:
        driver.quit()


df = parse_imdb_fixed()
if not df.empty:
    print(f"Parsed: {len(df)}")
    print(df.head())
    with open("file.csv", "w", encoding="utf-8") as file:
        file.write(df.to_csv())