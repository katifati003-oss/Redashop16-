import csv, os, re, html, glob

csv_path = os.path.expanduser("~/UltimateDZ-Catalog/ultimate_products.csv")
img_dir = "assets/ultimate-dz"

if not os.path.exists(csv_path):
    print("لم يتم العثور على ملف الكتالوج.")
    raise SystemExit

images = {}
for f in glob.glob(img_dir + "/*"):
    stem = os.path.splitext(os.path.basename(f))[0].lower()
    images[stem] = f.replace("\\", "/")

with open(csv_path, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

def get(row, words):
    for k, v in row.items():
        if any(w in k.lower() for w in words) and v and str(v).strip():
            return str(v).strip()
    return ""

cards = []
for r in rows:
    sku = get(r, ["sku", "reference", "code", "ref"])
    name = get(r, ["name", "title", "product", "nom", "designation"]) or sku
    price = get(r, ["price", "prix"])
    img = images.get(sku.lower()) if sku else None

    if not img:
        for k, v in r.items():
            if v and any(x in k.lower() for x in ["image", "photo", "picture"]):
                candidate = os.path.basename(str(v).split("?")[0])
                for path in glob.glob(img_dir + "/*"):
                    if os.path.basename(path).lower() == candidate.lower():
                        img = path.replace("\\", "/")
                        break

    if not img:
        continue

    cards.append(f"""
    <article class="rd-photo-card">
      <img src="../{html.escape(img)}" alt="{html.escape(name)}" loading="lazy">
      <div class="rd-photo-info">
        <small>{html.escape(sku)}</small>
        <h3>{html.escape(name)}</h3>
        <strong>{html.escape(price) + ' دج' if price else 'السعر عند الطلب'}</strong>
        <a href="https://wa.me/213698337744?text={__import__('urllib.parse').parse.quote('السلام عليكم، أريد طلب: ' + name)}">اطلب عبر واتساب</a>
      </div>
    </article>
    """)

if not cards:
    print("لم أجد صوراً مرتبطة ببيانات المنتجات.")
    raise SystemExit

section = """
<section id="ultimate-photo-catalog" dir="rtl">
<style>
#ultimate-photo-catalog{padding:25px 12px;color:#f5e4a5}
#ultimate-photo-catalog h2{text-align:center;margin:15px 0 25px}
#ultimate-photo-catalog .rd-photo-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
#ultimate-photo-catalog .rd-photo-card{background:#171717;border:1px solid #9b813d;border-radius:18px;overflow:hidden;text-align:center}
#ultimate-photo-catalog img{width:100%;height:190px;object-fit:contain;background:#fff;padding:8px;box-sizing:border-box}
#ultimate-photo-catalog .rd-photo-info{padding:12px}
#ultimate-photo-catalog small{color:#aaa}
#ultimate-photo-catalog h3{font-size:15px;min-height:42px}
#ultimate-photo-catalog strong{display:block;font-size:18px;margin:12px 0;color:#f5d77b}
#ultimate-photo-catalog a{display:block;background:#d6b653;color:#171717;padding:12px;border-radius:10px;text-decoration:none;font-weight:bold}
@media(min-width:700px){#ultimate-photo-catalog .rd-photo-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
</style>
<h2>منتجات Ultimate Health & Beauty</h2>
<div class="rd-photo-grid">
""" + "\n".join(cards) + """
</div></section>
"""

for file in ["index.html", "admin/index.html"]:
    if not os.path.exists(file):
        continue
    with open(file, encoding="utf-8") as f:
        page = f.read()
    if 'id="ultimate-photo-catalog"' in page:
        page = re.sub(r'<section id="ultimate-photo-catalog".*?</section>', section, page, flags=re.S)
    else:
        backup = file.replace(".html", "-before-real-photos.html")
        with open(backup, "w", encoding="utf-8") as b:
            b.write(page)
        page = page.replace("</body>", section + "\n</body>")
    with open(file, "w", encoding="utf-8") as f:
        f.write(page)

print("تمت إضافة صور المنتجات إلى صفحات المتجر والإدارة.")
print("عدد المنتجات التي ظهرت بصورها:", len(cards))
