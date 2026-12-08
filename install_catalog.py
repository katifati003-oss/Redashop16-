from pathlib import Path
import csv, shutil, html, re, sys

catalog = Path.home() / "UltimateDZ-Catalog"
csv_file = catalog / "ultimate_products.csv"
image_dir = Path("assets/ultimate-dz")
image_dir.mkdir(parents=True, exist_ok=True)

if not csv_file.exists():
    print("خطأ: ملف الكتالوج غير موجود:")
    print(csv_file)
    sys.exit(1)

products = []
with csv_file.open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        source = catalog / row.get("image", "")
        if not source.is_file():
            continue

        filename = source.name
        destination = image_dir / filename
        shutil.copy2(source, destination)

        row["local_image"] = "assets/ultimate-dz/" + filename
        products.append(row)

if not products:
    print("لم يتم العثور على صور منتجات صالحة.")
    sys.exit(1)

cards = ""
for p in products:
    name = html.escape(p.get("name", "منتج Ultimate"))
    sku = html.escape(p.get("sku", ""))
    price = html.escape(p.get("price", ""))
    img = html.escape(p["local_image"])
    url = html.escape(p.get("product_url", ""))

    cards += f"""
    <article class="uhb-product">
      <img src="../{img}" alt="{name}" loading="lazy">
      <div class="uhb-info">
        <h3>{name}</h3>
        <p class="uhb-sku">{sku}</p>
        <p class="uhb-price">{price if price else "السعر عند الطلب"}</p>
        <a class="uhb-order" href="{url if url else 'https://wa.me/213698337744'}"
           target="_blank" rel="noopener">عرض المنتج / اطلب الآن</a>
      </div>
    </article>
    """

# المسار الصحيح للصور من index.html
cards = cards.replace('src="../assets/', 'src="assets/')

section = f"""
<section id="ultimate-catalog" dir="rtl">
<style>
#ultimate-catalog {{
  padding:30px 14px;
  background:#f7faf7;
  font-family:Arial,sans-serif;
}}
#ultimate-catalog .uhb-heading {{
  text-align:center;color:#176b45;margin-bottom:25px;
}}
#ultimate-catalog .uhb-heading h2 {{font-size:25px;}}
#ultimate-catalog .uhb-grid {{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(155px,1fr));
  gap:15px;max-width:1200px;margin:auto;
}}
#ultimate-catalog .uhb-product {{
  background:white;border-radius:14px;overflow:hidden;
  box-shadow:0 3px 14px #00000012;
}}
#ultimate-catalog .uhb-product img {{
  width:100%;height:190px;object-fit:contain;
  background:white;padding:8px;box-sizing:border-box;
}}
#ultimate-catalog .uhb-info {{padding:12px;text-align:center;}}
#ultimate-catalog h3 {{font-size:15px;color:#245b40;min-height:36px;}}
#ultimate-catalog .uhb-sku {{font-size:12px;color:#888;}}
#ultimate-catalog .uhb-price {{font-weight:bold;color:#176b45;}}
#ultimate-catalog .uhb-order {{
  display:block;background:#176b45;color:white;
  text-decoration:none;padding:10px 5px;border-radius:8px;
  font-size:13px;
}}
</style>
<div class="uhb-heading">
  <h2>منتجات Ultimate Health & Beauty</h2>
  <p>اكتشف منتجات الصحة والجمال</p>
  <p>عدد المنتجات ذات الصور: {len(products)}</p>
</div>
<div class="uhb-grid">
{cards}
</div>
</section>
"""

page = Path("index.html")
original = page.read_text(encoding="utf-8")

if not page.with_name("index-before-catalog.html").exists():
    shutil.copy2(page, page.with_name("index-before-catalog.html"))

original = re.sub(
    r'<section id="ultimate-catalog".*?</section>',
    '',
    original,
    flags=re.S
)

if re.search(r"</body>", original, re.I):
    original = re.sub(
        r"</body>",
        lambda m: section + "\n" + m.group(0),
        original,
        count=1,
        flags=re.I
    )
else:
    print("لم يتم العثور على نهاية body. لم يتم تعديل الصفحة.")
    sys.exit(1)

page.write_text(original, encoding="utf-8")

print("تم إدراج الكتالوج في المتجر بنجاح.")
print("عدد المنتجات المعروضة:", len(products))
print("الصور في:", image_dir)
print("النسخة الاحتياطية: index-before-catalog.html")
