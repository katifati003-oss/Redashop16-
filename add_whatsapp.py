from pathlib import Path

p = Path("index.html")
html = p.read_text(encoding="utf-8")

if "REDASHOP16_WHATSAPP_ORDERS" in html:
    print("زر واتساب موجود مسبقاً.")
else:
    script = r'''
<!-- REDASHOP16_WHATSAPP_ORDERS -->
<style>
#redashop-orders{padding:20px;margin:20px auto;max-width:900px;color:inherit}
#redashop-orders h2{text-align:center;color:#c9a64e}
.reda-order-card{background:#202020;color:white;padding:14px;margin:12px 0;border-radius:12px;display:flex;align-items:center;gap:12px}
.reda-order-card img{width:75px;height:75px;object-fit:cover;border-radius:8px}
.reda-order-info{flex:1}
.reda-order-btn{display:inline-block;background:#168b49;color:white;padding:11px 15px;border-radius:8px;text-decoration:none;font-weight:bold}
</style>
<section id="redashop-orders">
<h2>اطلب منتجاتك عبر واتساب</h2>
<div id="redashop-order-list"></div>
</section>
<script>
(function(){
 const key='redashop16_user_products';
 const list=document.getElementById('redashop-order-list');
 function renderOrders(){
  let products=[];
  try{products=JSON.parse(localStorage.getItem(key)||'[]')}catch(e){}
  list.innerHTML='';
  if(!products.length){
   list.textContent='أضف منتجاتك من لوحة الإدارة لتظهر هنا.';
   return;
  }
  products.forEach(p=>{
   const name=p.name||'منتج';
   const price=p.price||'';
   const image=p.image||p.img||p.photo||p.imageUrl||'';
   const message='السلام عليكم، أريد طلب المنتج: '+name+
     (price?'، السعر: '+price+' دج':'');
   const card=document.createElement('div');
   card.className='reda-order-card';
   if(image){
    const img=document.createElement('img');
    img.src=image;img.alt=name;card.appendChild(img);
   }
   const info=document.createElement('div');
   info.className='reda-order-info';
   const title=document.createElement('strong');
   title.textContent=name;
   const cost=document.createElement('p');
   cost.textContent=price?price+' دج':'';
   const link=document.createElement('a');
   link.className='reda-order-btn';
   link.textContent='اطلب عبر واتساب';
   link.href='https://wa.me/213698337744?text='+encodeURIComponent(message);
   link.target='_blank';
   link.rel='noopener';
   info.append(title,cost,link);
   card.appendChild(info);
   list.appendChild(card);
  });
 }
 renderOrders();
 window.addEventListener('storage',renderOrders);
})();
</script>
'''
    html = html.replace("</body>", script + "\n</body>")
    p.write_text(html, encoding="utf-8")
    print("تمت إضافة طلبات واتساب بنجاح.")
