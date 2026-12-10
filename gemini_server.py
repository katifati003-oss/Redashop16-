import os
import time
from flask import Flask, request, jsonify, make_response, send_from_directory
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json

BASE = Path(__file__).resolve().parent
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "change-this-secret")
def get_key():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key

    p = BASE / ".env"
    if not p.exists():
        return ""
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

WIDGET = r"""
<style>
#redaClaudeBtn{position:fixed;bottom:20px;left:18px;z-index:99999;background:#c9a34a;color:#111;border:0;border-radius:30px;padding:14px 18px;font-weight:bold;font-size:16px}
#redaClaudeBox{display:none;position:fixed;bottom:80px;left:12px;width:320px;max-width:calc(100vw - 24px);height:430px;max-height:70vh;background:white;color:#222;z-index:99999;border-radius:16px;box-shadow:0 5px 25px #0008;overflow:hidden;direction:rtl;font-family:Arial}
#redaClaudeHead{background:#171717;color:#d6b45b;padding:14px;font-weight:bold;display:flex;justify-content:space-between}
#redaClaudeClose{background:none;border:0;color:white;font-size:22px}
#redaClaudeMessages{height:315px;overflow:auto;padding:10px}
.redaClaudeMsg{background:#f0f0f0;padding:10px;border-radius:12px;margin:8px 0;line-height:1.6;white-space:pre-wrap}
#redaClaudeForm{display:flex;gap:5px;padding:8px;border-top:1px solid #ddd}
#redaClaudeInput{min-width:0;flex:1;padding:10px;border:1px solid #ccc;border-radius:9px}
#redaClaudeSend{background:#c9a34a;border:0;border-radius:9px;padding:9px 13px}
</style>
<button id="redaClaudeBtn">💬 تحدث مع Gemini</button>
<div id="redaClaudeBox">
 <div id="redaClaudeHead">مساعد Redashop16 الذكي <button id="redaClaudeClose">×</button></div>
 <div id="redaClaudeMessages"><div class="redaClaudeMsg">مرحباً بك! أنا مساعد Redashop16 الذكي. كيف أستطيع مساعدتك؟</div></div>
 <form id="redaClaudeForm">
  <input id="redaClaudeInput" placeholder="اكتب سؤالك..." autocomplete="off">
  <button id="redaClaudeSend" type="submit">إرسال</button>
 </form>
</div>
<script>
(()=>{
 const box=document.getElementById('redaClaudeBox');
 const btn=document.getElementById('redaClaudeBtn');
 const close=document.getElementById('redaClaudeClose');
 const form=document.getElementById('redaClaudeForm');
 const input=document.getElementById('redaClaudeInput');
 const area=document.getElementById('redaClaudeMessages');
 let history=[];
 btn.onclick=()=>box.style.display='block';
 close.onclick=()=>box.style.display='none';
 function bubble(text){
   const d=document.createElement('div');
   d.className='redaClaudeMsg';
   d.textContent=text;
   area.appendChild(d);
   area.scrollTop=area.scrollHeight;
 }
 form.onsubmit=async(e)=>{
   e.preventDefault();
   const q=input.value.trim();
   if(!q)return;
   input.value='';
   bubble('أنت: '+q);
   history.push({role:'user',content:q});
   const waiting=document.createElement('div');
   waiting.className='redaClaudeMsg';
   waiting.textContent='Gemini يكتب الآن...';
   area.appendChild(waiting);
   try{
     const r=await fetch('/api/chat',{
       method:'POST',
       headers:{'Content-Type':'application/json'},
       body:JSON.stringify({messages:history.slice(-10)})
     });
     const data=await r.json();
     waiting.remove();
     if(!r.ok)throw new Error(data.error||'حدث خطأ في الاتصال');
     bubble('Gemini: '+data.reply);
     history.push({role:'assistant',content:data.reply});
   }catch(err){
     waiting.remove();
     bubble('تعذر الاتصال: '+err.message);
     history.pop();
   }
 };
})();
</script>
"""

@app.route("/")
def home():
    page = (BASE / "index.html").read_text(encoding="utf-8")
    if "redaClaudeBtn" not in page:
        page = page.replace("</body>", WIDGET + "\n</body>", 1)
    else:
        # The normal storefront file is served with the Gemini widget below.
        page = page.replace("</body>", WIDGET + "\n</body>", 1)
    return make_response(page)

@app.route("/api/chat", methods=["POST"])
def chat():
    key = get_key()
    if not key:
        return jsonify(error="مفتاح Gemini غير موجود في ملف .env"), 500

    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])
    if not isinstance(messages, list) or not messages:
        return jsonify(error="أرسل رسالة أولاً"), 400

    contents = []
    for item in messages[-10:]:
        if isinstance(item, dict) and item.get("role") in ("user", "assistant"):
            text = str(item.get("content", ""))[:3000]
            if text:
                role = "user" if item["role"] == "user" else "model"
                contents.append({"role": role, "parts": [{"text": text}]})

    if not contents or contents[-1]["role"] != "user":
        return jsonify(error="الرسالة غير صحيحة"), 400

    payload = {
        "systemInstruction": {
            "parts": [{
                "text": "أنت مساعد خدمة العملاء لمتجر Redashop16 في الجزائر. أجب باللغة العربية أو الدارجة الجزائرية حسب لغة العميل. ساعده في فهم منتجات العناية والجمال وطلب المنتجات. لا تخترع الأسعار أو المخزون أو مواعيد التوصيل. إذا لم تتوفر معلومة، اطلب منه التواصل عبر واتساب على الرقم 213698337744. كن مهذباً ومختصراً."
            }]
        },
        "contents": contents,
        "generationConfig": {"maxOutputTokens": 700}
    }

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=" + key
    req = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    for attempt in range(3):
        try:
            with urlopen(req, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))

            parts = result.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            answer = "".join(p.get("text", "") for p in parts if "text" in p)
            return jsonify(reply=answer or "لم تصل إجابة نصية من Gemini.")

        except HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            try:
                detail = json.loads(detail).get("error", {}).get("message", detail)
            except Exception:
                pass
            return jsonify(error="خطأ من Google: " + str(detail)[:400]), e.code

        except (URLError, TimeoutError):
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            return jsonify(error="تعذر الاتصال بالإنترنت أو بخادم Google بعد عدة محاولات."), 502

        except Exception:
            return jsonify(error="حدث خطأ غير متوقع أثناء الاتصال."), 500


@app.route("/<path:filename>")
def files(filename):
    return send_from_directory(BASE, filename)

if __name__ == "__main__":
    print("Redashop16 + Gemini يعمل على http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)

# Redashop16 Supabase integration update
