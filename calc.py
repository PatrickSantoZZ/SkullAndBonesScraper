import requests
from bs4 import BeautifulSoup
from collections import defaultdict
import re

# Upgrade URLs (Level 1–7)
UPGRADE_URLS = [
    f"https://skullandbonestools.de/en/codex/item/corvetteUpgrade{i}"
    for i in range(1, 8)
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

def extract_int(text: str) -> int:
    """Zieht eine Zahl aus einem String."""
    m = re.search(r"\d+", text.replace(".", ""))
    return int(m.group()) if m else 0

def scrape_materials(html: str):
    soup = BeautifulSoup(html, "html.parser")
    materials = []

    # Selektor: alle Material‑Einträge im primaryContainer
    rows = soup.select(
        "div.codexItemMaterialsContainer .materialsContainer.primaryContainer div > div > div"
    )

    for row in rows:
        name_tag = row.select_one("span.name")
        count_tag = row.select_one("span.count")
        if not name_tag or not count_tag:
            continue

        name = name_tag.text.strip()
        count = extract_int(count_tag.text.strip())

        materials.append((name, count))

    return materials

def main():
    total = defaultdict(int)
    per_level = {}

    for i, url in enumerate(UPGRADE_URLS, start=1):
        print(f"Fetching Level {i} from {url} …")
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()

        mats = scrape_materials(resp.text)
        per_level[i] = mats

        for name, count in mats:
            total[name] += count

    print("\n=== Materials per Level ===")
    for lvl, mats in per_level.items():
        print(f"\nLevel {lvl}:")
        for name, count in mats:
            print(f"  {name}: {count}")

    print("\n=== TOTAL MATERIAL REQUIREMENTS ===")
    for name, count in sorted(total.items(), key=lambda x: x[0]):
        print(f"{name}: {count}")

if __name__ == "__main__":
    main()
