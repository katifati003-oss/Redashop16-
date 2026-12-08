from pathlib import Path

p = Path("index.html")
html = p.read_text(encoding="utf-8")

marker = "REDASHOP16_FREE_REDA_AI"

if marker in html:
    print("المساعد موجود مسبقاً.")
else:
    code = r'''
<!-- REDASHOP16_FREE_REDA_AI -->
<style>
#reda-ai-button{position:fixed;bottom:20px;left:18px;z-index:99999;background:#c9a34a;color:#111;border:0;border-radius:30px;padding:14px 19px;font-size:16px;font-weight:bold;cursor:pointer;box-shadow:0 3px 15px #0008}
#reda-ai-box{display:none;position:fixed;bottom:80px;left:15px;width:310px;max-width:calc(100vw - 30px);height:390px;max-height:65vh;background:#fff;color:#222;z-index:99999;border-radius:16px;box-shadow:0 5px 25px #0007;overflow:hidden;font-family:Arial,sans-serif;direction:rtl}
#reda-ai-head{background:#171717;color:#d6b45b;padding:14px;font-weight:bold;display:flex;justify-content:space-between}
#reda-ai-close{background:none;border:0;color:white;font-size:22px}
#reda-ai-messages{height:270px;overflow:auto;padding:12px;font-size:14px}
.reda-msg{background:#f0f0f0;padding:10px;border-radius:12px;margin:8px 0;line-height:1.6}
#reda-ai-form{display:flex;padding:8px;gap:5px;border-top:1px solid #ddd}
#reda-ai-input{min-width:0;flex:1;padding:10px;border:1px solid #ccc;border-radius:9px}
#reda-ai-send{background:#c9a34a;border:0;border-radius:9px;padding:9px 13px;font-weight:bold}
</style>
<button id="reda-ai-button" type="button">💬 اسأل Reda AI</button>
<div id="reda-ai-box">
 <div id="reda-ai-head"><span>مساعد Redashop16</span><button id="reda-ai-close" type="button">×</button></div>
 <div id="reda-ai-messages"><div class="reda-msg">مرحباً بك في Redashop16 🌟 كيف يمكنني مساعدتك؟</div></div>
 <form id="reda-ai-form">
  <input id="reda-ai-input" placeholder="اكتب سؤالك هنا..." autocomplete="off">
  <button id="reda-ai-send" type="submit">إرسال</button>
 </form>
</div>
<script>
(function(){
 const btn=document.getElementById('reda-ai-button');
 const box=document.getElementById('reda-ai-box');
 const close=document.getElementById('reda-ai-close');
 const form=document.getElementById('reda-ai-form');
 const input=document.getElementById('reda-ai-input');
 const messages=document.getElementById('reda-ai-messages');
 btn.onclick=()=>box.style.display='block';
 close.onclick=()=>box.style.display='none';
 function reply(q){
  q=q.toLowerCase();
  if(/سلام|مرحبا|اهلا|السلام/.test(q)) return 'أهلاً وسهلاً بك في Redashop16 🌟';
  if(/توصيل|الشحن|الولاية/.test(q)) return 'نوفر استقبال طلبات التوصيل. أرسل لنا ولايتك عبر واتساب لمعرفة التفاصيل.';
  if(/دفع|السعر|الثمن|الدفع/.test(q)) return 'لمعرفة السعر وطريقة الدفع، تواصل معنا مباشرة عبر واتساب.';
  if(/طلب|شراء|نشتري|كيف/.test(q)) return 'يمكنك طلب المنتجات بالضغط على زر واتساب الموجود مع المنتج.';
  if(/منتج|منتجات|عطر|بشرة|تجميل/.test(q)) return 'تصفح المنتجات المعروضة في المتجر، وإذا أردت المساعدة راسلنا عبر واتساب.';
  return 'شكراً لرسالتك! للحصول على إجابة دقيقة، تواصل مع فريق Redashop16 عبر واتساب: 213698337744';
 }
 form.onsubmit=function(e){
  e.preventDefault();
  const q=input.value.trim();
  if(!q)return;
  const user=document.createElement('div');
  user.className='reda-msg';user.textContent='أنت: '+q;
  messages.appendChild(user);
  const answer=document.createElement('div');
  answer.className='reda-msg';answer.textContent='Reda AI: '+reply(q);
  messages.appendChild(answer);
  input.value='';messages.scrollTop=messages.scrollHeight;
 };
})();
</script>
'''
    if "</body>" in html:
        html = html.replace("</body>", code + "\n</body>", 1)
    else:
        html += code
    p.write_text(html, encoding="utf-8")
    print("تمت إضافة زر المساعد بنجاح.")
