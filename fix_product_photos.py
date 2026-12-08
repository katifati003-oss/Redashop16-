import os, csv, glob, re, html
from urllib.parse import quote

csvfile = os.path.expanduser("~/UltimateDZ-Catalog/ultimate_products.csv")
imgdir = "assets/ultimate-dz"
pagefile = "index.html"

if not os.path.exists(csvfile):
    print("ملف المنتجات غير موجود")
    raise SystemExit

images = {}
for p in glob.glob(imgdir + "/*"):
    key = os.path.splitext(os.path.basename(p))[0].lower()
    images[key] = os.path.basename(p)

with open(csvfile, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

def field(row, terms):
    for k, v in row.items():
        if any(t in k.lower() for t in terms) and v and str(v).strip():
            return str(v).strip()
    return ""

cards = []
for r in rows:
    sku = field(r, ["sku", "reference", "code", "ref"])
    name = field(r, ["name", "title", "product", "nom", "designation"]) or sku or "منتج Ultimate"
    price = field(r, ["price", "prix"])
    filename = images.get(sku.lower()) if sku else None

    if not filename:
        image_value = field(r, ["image", "photo", "picture"])
        base = os.path.splitext(os.path.basename(image_value.split("?")[0]))[0].lower()
        filename = images.get(base)

    if not filename:
        continue

    image_path = "assets/ultimate-dz/" + filename
    message = quote("السلام عليكم، أريد طلب " + name)
    price_html = html.escape(price) + " دج" if price else "السعر عند الطلب"

    cards.append(f"""
    <article class="ultimate-real-card">
      <div class="ultimate-real-image">
        <img src="{image_path}" alt="{html.escape(name)}" loading="lazy">
      </div>
      <div class="ultimate-real-info">
        <small>{html.escape(sku)}</small>
        <h3>{html.escape(name)}</h3>
        <strong>{price_html}</strong>
        <a href="https://wa.me/213698337744?text={message}">اطلب عبر واتساب</a>
      </div>
    </article>
    """)

if not cards:
    print("لم أتمكن من مطابقة صور المنتجات مع أرقام SKU.")
    raise SystemExit

section = """
<section id="ultimate-catalog" dir="rtl">
<style>
#ultimate-catalog{padding:22px 12px;color:#f5dfa0}
#ultimate-catalog h2{text-align:center;margin:15px 0 24px}
#ultimate-catalog .ultimate-real-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
#ultimate-catalog .ultimate-real-card{background:#171717;border:1px solid #a58a42;border-radius:18px;overflow:hidden;text-align:center}
#ultimate-catalog .ultimate-real-image{height:190px;background:#fff;display:flex;align-items:center;justify-content:center}
#ultimate-catalog .ultimate-real-image img{width:100%;height:100%;object-fit:contain;padding:7px;box-sizing:border-box}
#ultimate-catalog .ultimate-real-info{padding:12px}
#ultimate-catalog small{color:#aaa}
#ultimate-catalog h3{font-size:15px;min-height:40px}
#ultimate-catalog strong{display:block;color:#f5d77b;font-size:18px;margin:12px 0}
#ultimate-catalog a{display:block;background:#d8b95c;color:#171717;padding:12px;border-radius:10px;text-decoration:none;font-weight:bold}
@media(min-width:700px){#ultimate-catalog .ultimate-real-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
</style>
<h2>منتجات Ultimate Health & Beauty</h2>
<div class="ultimate-real-grid">
""" + "\n".join(cards) + """
</div></section>
"""

with open(pagefile, encoding="utf-8") as f:
    page = f.read()

backup = "index-before-photo-fix.html"
if not os.path.exists(backup):
    with open(backup, "w", encoding="utf-8") as f:
        f.write(page)

page = re.sub(
    r'<section\b(?=[^>]*id=["\']ultimate-catalog["\'])[^>]*>.*?</section>',
    lambda m: section,
    page,
    count=1,
    flags=re.S
)

if 'id="ultimate-catalog"' not in page:
    page = page.replace("</body>", section + "\n</body>")

page = re.sub(
    r'<section\b(?=[^>]*id=["\']ultimate-photo-catalog["\'])[^>]*>.*?</section>',
    "",
    page,
    flags=re.S
)

with open(pagefile, "w", encoding="utf-8") as f:
    f.write(page)

print("تم تحديث قسم الكتالوج بالصور الحقيقية.")
print("عدد المنتجات التي رُبطت صورها:", len(cards))
print("النسخة الاحتياطية:", backup)
