import os, sys, base64, json
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
src, out, pw = sys.argv[1], sys.argv[2], sys.argv[3]
html = open(src, 'rb').read()
# ソルトは固定（salt.txt）。変えると鍵が変わり、端末に記憶したパスワードと同期先の部屋がリセットされる
salt_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salt.txt')
if not os.path.exists(salt_file):
    open(salt_file, 'w').write(base64.b64encode(os.urandom(16)).decode())
salt, iv, it = base64.b64decode(open(salt_file).read().strip()), os.urandom(12), 600000
key = PBKDF2HMAC(hashes.SHA256(), 32, salt, it).derive(pw.encode())
ct = AESGCM(key).encrypt(iv, html, None)
b = lambda x: base64.b64encode(x).decode()
payload = json.dumps({"s": b(salt), "i": b(iv), "n": it, "c": b(ct)})
page = '''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#F6F1F8">
<meta name="robots" content="noindex,nofollow">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="ふたりのワリカン">
<title>ふたりのワリカン</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap" rel="stylesheet">
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;color:#27222F;font:400 16px/1.6 "Zen Kaku Gothic New",-apple-system,"Hiragino Sans",sans-serif;padding:16px;box-sizing:border-box;-webkit-font-smoothing:antialiased;
  background:radial-gradient(38% 30% at 12% 6%,#FFD8C9 0%,rgba(255,216,201,0) 70%),radial-gradient(42% 34% at 92% 12%,#DCD3FF 0%,rgba(220,211,255,0) 70%),radial-gradient(48% 40% at 85% 78%,#CBEFE5 0%,rgba(203,239,229,0) 70%),radial-gradient(40% 36% at 8% 70%,#FFD3E5 0%,rgba(255,211,229,0) 70%),#F6F1F8}
form{background:rgba(255,255,255,.58);-webkit-backdrop-filter:blur(24px) saturate(170%);backdrop-filter:blur(24px) saturate(170%);border:1px solid rgba(255,255,255,.8);border-radius:32px;padding:30px 24px 24px;width:min(360px,100%);box-sizing:border-box;box-shadow:0 18px 40px rgba(120,90,170,.16),inset 0 1px 0 rgba(255,255,255,.9);text-align:center}
.duo{display:inline-flex;margin-bottom:12px}.av{display:inline-block;width:76px;height:76px;border-radius:50%;overflow:hidden;line-height:0;box-shadow:0 0 0 4px rgba(255,255,255,.9),0 10px 22px rgba(70,50,110,.15)}.av svg{width:100%;height:100%}.av+.av{margin-left:-18px}
small{display:block;font-family:"Outfit",sans-serif;font-size:10px;letter-spacing:.24em;color:#8E879B}
h1{font-size:21px;margin:2px 0 4px;font-weight:700;letter-spacing:.06em}p{font-size:12px;color:#8E879B;margin:0 0 18px}
input[type=password]{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:12px 16px;border:0;border-radius:18px;background:#fff;min-height:52px;outline:0;text-align:center;box-shadow:0 6px 16px rgba(70,50,110,.08)}
input[type=password]:focus{box-shadow:0 0 0 3px rgba(157,140,255,.4)}
label.rem{display:flex;gap:8px;align-items:center;justify-content:center;font-size:12px;color:#8E879B;margin:12px 0 0}
label.rem input{accent-color:#8A4FC4}
button{margin-top:16px;width:100%;min-height:54px;border:0;border-radius:20px;background:#27222F;color:#fff;font:inherit;font-size:16px;font-weight:700;letter-spacing:.08em;box-shadow:0 12px 24px rgba(39,34,47,.25)}
.err{color:#D9534F;font-size:13px;min-height:20px;margin-top:8px}
</style>
</head>
<body>
<form id="f"><span class="duo" id="duo"></span><small>FUTARI WARIKAN</small><h1>ふたりのワリカン</h1><p>合言葉を入れてください</p>
<input type="password" id="pw" autocomplete="current-password" required autofocus>
<label class="rem"><input type="checkbox" id="rem" checked>この端末で記憶する</label>
<button type="submit" id="go">開く</button><div class="err" id="err"></div></form>
<script>
// 合言葉の画面のミニキャラ。アプリ本体と名前がぶつからないよう関数の中に閉じ込める
(()=>{
const HAIR={a:'#4A3428',b:'#5C3A48'},CHARA_BG={a:'#CDEFE5',b:'#FCD7E6'};
function chara(id,mood='normal',size=''){
  const h=HAIR[id]||'#444';
  const back=id==='b'?`<path d="M12 40C9 19 21 11 32 11s23 8 20 29l2 16c-6 2-10 0-12-4H22c-2 4-6 6-12 4z" fill="${h}"/>`:'';
  const front=id==='b'
    ?`<path d="M15 35c0-13 8-20 17-20s17 7 17 20c-3-6-8-9-14-9-2 3-8 4-12 2-4 1-7 4-8 7z" fill="${h}"/><circle cx="45" cy="19" r="4.4" fill="#FFD66B"/><circle cx="47.2" cy="17.6" r="3.8" fill="${h}"/>`
    :`<path d="M14 37c-1-15 8-23 18-23s19 8 18 23c-3-6-6-9-10-10-4 4-12 4-16 0-4 1-8 4-10 10z" fill="${h}"/><path d="M31 14c-3-6 4-10 7-6 2 3-1 6-3 4" fill="none" stroke="${h}" stroke-width="2.6" stroke-linecap="round"/>`;
  const eyes=mood==='happy'
    ?`<path d="M23 39q2.5-3.2 5 0M36 39q2.5-3.2 5 0" fill="none" stroke="#3B2F2A" stroke-width="2" stroke-linecap="round"/>`
    :`<ellipse cx="25.5" cy="38.5" rx="1.9" ry="2.5" fill="#3B2F2A"/><ellipse cx="38.5" cy="38.5" rx="1.9" ry="2.5" fill="#3B2F2A"/><circle cx="26.1" cy="37.6" r=".7" fill="#fff"/><circle cx="39.1" cy="37.6" r=".7" fill="#fff"/>`;
  const mouth=mood==='happy'?`<path d="M28.5 44q3.5 5 7 0z" fill="#E8706F"/>`
    :mood==='sweat'?`<path d="M28.5 46q1.75-1.6 3.5 0t3.5 0" fill="none" stroke="#3B2F2A" stroke-width="1.6" stroke-linecap="round"/>`
    :`<path d="M29.5 45q2.5 2 5 0" fill="none" stroke="#3B2F2A" stroke-width="1.6" stroke-linecap="round"/>`;
  const sweat=mood==='sweat'?`<path d="M50 27c2 3 3 5 1.5 6.5s-4 0-3.5-2c.3-1.5 1-2.6 2-4.5z" fill="#9FD3FF"/>`:'';
  return `<span class="av av-${id} ${size}" aria-hidden="true"><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="32" fill="${CHARA_BG[id]||'#eee'}"/><g transform="translate(32 35) scale(1.12) translate(-32 -35)">${back}<ellipse cx="32" cy="37.5" rx="16.5" ry="15.5" fill="#FFE7D9"/>${front}<ellipse cx="21.5" cy="43" rx="3" ry="1.8" fill="#FF9AAE" opacity=".55"/><ellipse cx="42.5" cy="43" rx="3" ry="1.8" fill="#FF9AAE" opacity=".55"/>${eyes}${mouth}${sweat}</g></svg></span>`;
}
document.getElementById('duo').innerHTML=chara('a','happy')+chara('b','happy');
})();
const P=__PAYLOAD__,K='warikan2_gate_key';
const d=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function open_(raw){const key=await crypto.subtle.importKey('raw',raw,'AES-GCM',false,['decrypt']);
 window.__WARIKAN_KEY=raw;try{sessionStorage.setItem('warikan2_key',btoa(String.fromCharCode(...raw)))}catch(e){}
 const buf=await crypto.subtle.decrypt({name:'AES-GCM',iv:d(P.i)},key,d(P.c));
 const html=new TextDecoder().decode(buf);document.open();document.write(html);document.close();}
async function derive(pw){const base=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveBits']);
 return new Uint8Array(await crypto.subtle.deriveBits({name:'PBKDF2',salt:d(P.s),iterations:P.n,hash:'SHA-256'},base,256));}
(async()=>{let saved=null;try{saved=localStorage.getItem(K)}catch(e){}
 if(saved){try{await open_(d(saved));return}catch(e){try{localStorage.removeItem(K)}catch(_){}}}})();
document.getElementById('f').addEventListener('submit',async e=>{e.preventDefault();const go=document.getElementById('go'),err=document.getElementById('err');
 go.disabled=true;go.textContent='確認中…';err.textContent='';
 try{const raw=await derive(document.getElementById('pw').value);
  const rem=document.getElementById('rem').checked;
  await crypto.subtle.decrypt({name:'AES-GCM',iv:d(P.i)},await crypto.subtle.importKey('raw',raw,'AES-GCM',false,['decrypt']),d(P.c));
  if(rem){try{localStorage.setItem(K,btoa(String.fromCharCode(...raw)))}catch(_){}}
  await open_(raw);
 }catch(x){err.textContent='パスワードが違います';go.disabled=false;go.textContent='開く'}});
</script>
</body>
</html>
'''.replace('__PAYLOAD__', payload)
open(out, 'w').write(page)
print(len(page))
