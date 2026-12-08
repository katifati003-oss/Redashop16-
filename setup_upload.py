from pathlib import Path
import re

admin = Path("admin/index.html")
store = Path("index.html")

if not store.exists():
    print("لم أجد صفحة المتجر index.html")
    raise SystemExit

admin.parent.mkdir(exist_ok=True)

admin_code = r'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>إدارة Redashop16</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#101010;color:#f5dfa0;font-family:Arial;padding:18px}
main{max-width:520px;margin:auto}
h2{text-align:center}
form{background:#1d1d1d;padding:18px;border:1px solid #b99a45;border-radius:16px}
label{display:block;margin:13px 0 6px}
input,select{width:100%;padding:13px;border-radius:9px;border:1px solid #777;background:#fff;color:#111;font-size:16px}
button{border:0;border-radius:9px;padding:13px;background:#d8b95c;color:#111;font-weight:bold;font-size:16px;width:100%;margin-top:14px}
#preview{display:none;width:150px;height:150px;object-fit:contain;background:white;margin:12px auto;border-radius:10px}
.item{background:#222;padding:12px;margin:10px 0;border-radius:12px;display:flex;gap:12px;align-items:center}
.item img{width:65px;height:65px;object-fit:contain;background:white;border-radius:8px}
.item button{width:auto;margin:0;background:#a33;color:white}
.note{color:#ccc;font-size:13px;line-height:1.7}
</style>
</head>
<body>
<main>
<h2>إدارة منتجات Redashop16</h2>
<form id="productForm">
<label>صورة المنتج من الهاتف</label>
<input id="photo" type="file" accept="image/*" required>
<img id="preview" alt="معاينة الصورة">
<label>اسم المنتج</label>
<input id="name" required placeholder="مثال: Parfum Ultimate">
<label>السعر بالدينار الجزائري</label>
<input id="price" type="number" min="0" placeholder="مثال: 2500">
<label>التصنيف</label>
<select id="category">
<option>العطور</option>
<option>مستحضرات التجميل</option>
<option>العناية بالبشرة</option>
<option>الصحة والجمال</option>
<option>أخرى</option>
</select>
<button type="submit">حفظ المنتج في المتجر</button>
<p class="note">اختر صورة من معرض الهاتف. سيتم تصغير الصورة تلقائياً لتناسب التخزين.</p>
</form>
<h3>المنتجات التي أضفتها</h3>
<div id="items"></div>
<button onclick="location.href='../index.html'">العودة إلى المتجر</button>
</main>
<script>
const KEY='redashop16_user_products';
const photo=document.getElementById('photo');
const preview=document.getElementById('preview');
let selectedImage='';
photo.addEventListener('change',()=>{
 const file=photo.files[0];
 if(!file)return;
 const reader=new FileReader();
 reader.onload=()=>{
  const img=new Image();
  img.onload=()=>{
   const canvas=document.createElement('canvas');
   const scale=Math.min(1,1000/Math.max(img.width,img.height));
   canvas.width=Math.round(img.width*scale);
   canvas.height=Math.round(img.height*scale);
   canvas.getContext('2d').drawImage(img,0,0,canvas.width,canvas.height);
   selectedImage=canvas.toDataURL('image/jpeg',0.78);
   preview.src=selectedImage;preview.style.display='block';
  };
  img.src=reader.result;
 };
 reader.readAsDataURL(file);
});
function getItems(){try{return JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){return []}}
function render(){
 const box=document.getElementById('items');box.replaceChildren();
 getItems().forEach(p=>{
  const row=document.createElement('div');row.className='item';
  const img=document.createElement('img');img.src=p.image;
  const info=document.createElement('div');
  const name=document.createElement('b');name.textContent=p.name;
  const price=document.createElement('p');price.textContent=p.price?p.price+' دج':'السعر عند الطلب';
  const del=document.createElement('button');del.textContent='حذف';
  del.onclick=()=>{localStorage.setItem(KEY,JSON.stringify(getItems().filter(x=>x.id!==p.id)));render()};
  info.append(name,price);row.append(img,info,del);box.append(row);
 });
}
document.getElementById('productForm').addEventListener('submit',e=>{
 e.preventDefault();
 if(!selectedImage){alert('اختر صورة المنتج أولاً');return}
 const products=getItems();
 products.unshift({
  id:Date.now(),
  name:document.getElementById('name').value.trim(),
  price:document.getElementById('price').value,
  category:document.getElementById('category').value,
  image:selectedImage
 });
 try{
  localStorage.setItem(KEY,JSON.stringify(products));
  e.target.reset();selectedImage='';preview.src='';preview.style.display='none';
  render();alert('تم حفظ المنتج في المتجر');
 }catch(err){alert('مساحة التخزين ممتلئة. استخدم صورة أصغر.')}
});
render();
</script>
</body>
</html>'''

admin.write_text(admin_code, encoding="utf-8")

with store.open(encoding="utf-8") as f:
    page = f.read()

backup = Path("index-before-upload-panel.html")
if not backup.exists():
    backup.write_text(page, encoding="utf-8")

if "redashop16_user_products" not in page:
    storefront_script = r'''
<section id="my-added-products" dir="rtl" style="padding:20px 12px;color:#f5dfa0">
<h2 style="text-align:center">منتجاتنا الجديدة</h2>
<div id="my-added-products-grid" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px"></div>
</section>
<script>
(()=>{
 const KEY='redashop16_user_products';
 function show(){
  const grid=document.getElementById('my-added-products-grid');
  if(!grid)return;
  grid.replaceChildren();
  let products=[];
  try{products=JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){}
  products.forEach(p=>{
   const card=document.createElement('article');
   card.style.cssText='background:#171717;border:1px solid #a58a42;border-radius:15px;overflow:hidden;text-align:center;padding-bottom:12px';
   const img=document.createElement('img');
   img.src=p.image;img.alt=p.name;
   img.style.cssText='width:100%;height:180px;object-fit:contain;background:white';
   const name=document.createElement('h3');name.textContent=p.name;
   const category=document.createElement('small');category.textContent=p.category;
   const price=document.createElement('strong');
   price.textContent=p.price?p.price+' دج':'السعر عند الطلب';
   price.style.cssText='display:block;color:#f5d77b;margin:10px';
   const link=document.createElement('a');
   link.textContent='اطلب عبر واتساب';
   link.href='https://wa.me/213698337744?text='+encodeURIComponent('السلام عليكم، أريد طلب '+p.name);
   link.style.cssText='display:block;margin:10px;background:#d8b95c;color:#111;padding:10px;border-radius:9px;text-decoration:none';
   card.append(img,name,category,price,link);grid.append(card);
  });
  document.getElementById('my-added-products').style.display=products.length?'block':'none';
 }
 show();
})();
</script>
'''
    page = page.replace("</body>", storefront_script + "\n</body>")
    store.write_text(page, encoding="utf-8")

print("تم تجهيز لوحة إضافة الصور والمنتجات.")
print("النسخة الاحتياطية: index-before-upload-panel.html")
