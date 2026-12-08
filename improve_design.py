from pathlib import Path

p = Path("index.html")
html = p.read_text(encoding="utf-8")

css = """
<style id="redashop-clean-design">
/* إخفاء الكتالوج الذي يحتوي صوراً ونصوصاً غير صحيحة */
#ultimate-catalog,
#redashop-orders {
  display: none !important;
}

/* تصميم المنتجات المضافة */
#my-added-products {
  max-width: 1100px;
  margin: 25px auto;
  padding: 18px 12px !important;
  color: #f5dfa0;
}
#my-added-products h2 {
  text-align: center;
  color: #d8b95c;
  margin-bottom: 22px;
}
#my-added-products-grid {
  grid-template-columns: repeat(2, minmax(0,1fr)) !important;
  gap: 13px !important;
}
#my-added-products-grid article {
  background: #fff !important;
  color: #222 !important;
  border: 1px solid #d8b95c !important;
  border-radius: 13px !important;
  overflow: hidden !important;
  padding: 0 0 13px !important;
  text-align: center !important;
  box-shadow: 0 3px 12px #0002;
}
#my-added-products-grid img {
  width: 100% !important;
  height: 155px !important;
  object-fit: contain !important;
  background: #fff !important;
  padding: 8px !important;
}
#my-added-products-grid h3 {
  color: #222 !important;
  font-size: 15px !important;
  margin: 10px 5px !important;
  min-height: 35px;
}
#my-added-products-grid small {
  color: #777 !important;
}
#my-added-products-grid strong {
  color: #9a7625 !important;
  font-size: 17px !important;
  margin: 10px !important;
}
#my-added-products-grid a {
  display: block !important;
  margin: 10px !important;
  padding: 11px 5px !important;
  background: #168b49 !important;
  color: white !important;
  border-radius: 8px !important;
  text-decoration: none !important;
  font-weight: bold !important;
  font-size: 14px !important;
}
@media(min-width:700px) {
  #my-added-products-grid {
    grid-template-columns: repeat(4,minmax(0,1fr)) !important;
  }
  #my-added-products-grid img {height:190px !important}
}
</style>
"""

if 'id="redashop-clean-design"' not in html:
    html = html.replace("</head>", css + "\n</head>", 1)

# إضافة السعر إلى رسالة واتساب
html = html.replace(
    "'السلام عليكم، أريد طلب '+p.name",
    "'السلام عليكم، أريد طلب '+p.name+(p.price?'، السعر: '+p.price+' دج':'')"
)

p.write_text(html, encoding="utf-8")
print("تم تحسين تصميم المتجر بنجاح.")
