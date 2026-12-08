import requests, csv, re, time
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor

BASE = "https://ultimatedz.com"
OUT = Path.home() / "UltimateDZ-Catalog"
IMAGES = OUT / "images"
IMAGES.mkdir(parents=True, exist_ok=True)

session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0"})

products = {}
print("بدء تحميل كتالوج Ultimate DZ الرسمي...")

def clean(s):
    return re.sub(r"\s+", " ", s).strip()

def download_image(url, filename):
    try:
        r = session.get(url, timeout=35)
        r.raise_for_status()
        if not r.headers.get("Content-Type", "").startswith("image/"):
            return ""
        ext = ".jpg"
        ct = r.headers.get("Content-Type", "")
        if "png" in ct: ext = ".png"
        elif "webp" in ct: ext = ".webp"
        elif "jpeg" in ct: ext = ".jpg"
        path = IMAGES / (filename + ext)
        path.write_bytes(r.content)
        return str(path.relative_to(OUT))
    except Exception:
        return ""

# قراءة صفحات المنتجات
for page in range(1, 31):
    url = BASE + "/products" + (f"?page={page}" if page > 1 else "")
    try:
        response = session.get(url, timeout=35)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
    except Exception as e:
        print("تعذر فتح الصفحة", page, e)
        break

    found = 0
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if not src:
            continue

        parent = img
        card = None
        for _ in range(7):
            if parent.parent is None:
                break
            parent = parent.parent
            txt = clean(parent.get_text(" ", strip=True))
            if re.search(r"SKU|Sales-", txt, re.I):
                card = parent
                break

        if card is None:
            continue

        txt = clean(card.get_text(" ", strip=True))
        sku_match = re.search(r"(SKU[\s-]*[A-Za-z0-9-]+|Sales-\d+)", txt, re.I)
        sku = sku_match.group(1).replace(" ", "") if sku_match else ""
        name = txt
        if sku:
            name = clean(txt.split(sku_match.group(0))[0])
        name = re.sub(r"^(Nouveau\s*)+", "", name, flags=re.I)
        if not name:
            name = img.get("alt", "Produit Ultimate")

        detail = ""
        for a in card.find_all("a", href=True):
            href = urljoin(BASE, a["href"])
            if "/products/" in href and not re.search(r"\.(png|jpg|jpeg|webp)", href, re.I):
                detail = href
                break

        image_url = urljoin(url, src)
        anchor = img.find_parent("a", href=True)
        if anchor and re.search(r"\.(png|jpg|jpeg|webp)(\?|$)", anchor["href"], re.I):
            image_url = urljoin(url, anchor["href"])

        key = detail or sku or image_url
        if key in products:
            continue

        safe = re.sub(r"[^A-Za-z0-9_-]+", "_", sku or name)[:65]
        products[key] = {
            "name": name,
            "sku": sku,
            "price": "",
            "image": "",
            "product_url": detail,
            "source": url
        }
        products[key]["_image_url"] = image_url
        products[key]["_filename"] = safe
        found += 1

    print(f"الصفحة {page}: {found} منتج جديد")
    if found == 0 and page > 2:
        break
    time.sleep(0.4)

print("عدد المنتجات المكتشفة:", len(products))

# تنزيل الصور والأسعار من صفحات التفاصيل
def get_price(item):
    url = item.get("product_url")
    if not url:
        return
    try:
        r = session.get(url, timeout=25)
        soup = BeautifulSoup(r.text, "html.parser")
        for meta in soup.find_all("meta"):
            if meta.get("property") in ("product:price:amount", "og:price:amount"):
                item["price"] = clean(meta.get("content", "")) + " DA"
                break
        if not item["price"]:
            text = clean(soup.get_text(" ", strip=True))
            matches = re.findall(r"(\d[\d\s.,]*)\s*(?:DA|DZD)", text, re.I)
            if matches:
                item["price"] = matches[-1].strip() + " DA"
    except Exception:
        pass

with ThreadPoolExecutor(max_workers=5) as pool:
    jobs = []
    for item in products.values():
        jobs.append(pool.submit(
            download_image,
            item["_image_url"],
            item["_filename"]
        ))
    for item, job in zip(products.values(), jobs):
        item["image"] = job.result()

with ThreadPoolExecutor(max_workers=5) as pool:
    list(pool.map(get_price, products.values()))

# حفظ القائمة
csv_path = OUT / "ultimate_products.csv"
fields = ["name", "sku", "price", "image", "product_url", "source"]

with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    for item in products.values():
        writer.writerow({k: item.get(k, "") for k in fields})

print("\nاكتمل التنزيل.")
print("عدد المنتجات:", len(products))
print("الصور المحملة:", sum(bool(x["image"]) for x in products.values()))
print("الأسعار المتاحة:", sum(bool(x["price"]) for x in products.values()))
print("مجلد الصور والقائمة:", OUT)
