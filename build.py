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
<meta name="theme-color" content="#FFF6F8">
<meta name="robots" content="noindex,nofollow">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="ふたりのワリカン">
<title>ふたりのワリカン</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap" rel="stylesheet">
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;color:#1D1D1F;font:400 16px/1.55 "Zen Kaku Gothic New",-apple-system,"Hiragino Sans",sans-serif;padding:16px;box-sizing:border-box;-webkit-font-smoothing:antialiased;
  background:radial-gradient(90% 360px at 0% 0%,rgba(255,176,196,.36),rgba(255,176,196,0) 70%),radial-gradient(90% 360px at 100% 0%,rgba(190,176,255,.32),rgba(190,176,255,0) 70%),linear-gradient(180deg,#fff 0,#F5F4F7 480px) no-repeat,#F5F4F7}
form{position:relative;background:#fff;border-radius:28px;padding:22px 22px 24px;width:min(360px,100%);box-sizing:border-box;box-shadow:0 1px 2px rgba(20,16,40,.04),0 8px 24px rgba(20,16,40,.06);text-align:center}
.duo{display:block;position:relative;margin-bottom:4px}.duo:before{content:"";position:absolute;left:50%;top:0;width:180px;height:150px;margin-left:-90px;background:radial-gradient(closest-side,rgba(255,122,149,.26),rgba(255,122,149,0));filter:blur(6px)}
.mascot{position:relative;display:inline-block;width:116px;height:116px;line-height:0;animation:bob 3.4s ease-in-out infinite}.mascot svg{width:100%;height:100%;overflow:visible}@keyframes bob{50%{transform:translateY(-4px)}}
small{display:block;font-family:-apple-system,"SF Pro Text","Helvetica Neue",sans-serif;font-size:11px;letter-spacing:.2em;color:#A1A1A6;font-weight:500}
h1{font-size:22px;margin:2px 0 4px;font-weight:700;letter-spacing:.02em}p{font-size:13px;color:#6E6E73;margin:0 0 18px}
input[type=password]{width:100%;box-sizing:border-box;font:inherit;font-size:17px;padding:12px 16px;border:0;border-radius:14px;background:rgba(118,118,128,.1);min-height:50px;outline:0;text-align:center}
input[type=password]:focus{box-shadow:0 0 0 3px rgba(224,87,125,.25)}
label.rem{display:flex;gap:8px;align-items:center;justify-content:center;font-size:13px;color:#6E6E73;margin:12px 0 0}
label.rem input{accent-color:#E0577D}
button{margin-top:16px;width:100%;min-height:50px;border:0;border-radius:999px;background:#1D1D1F;color:#fff;font:inherit;font-size:16px;font-weight:700;letter-spacing:.06em;box-shadow:0 8px 20px rgba(29,29,31,.16)}
.err{color:#FF3B30;font-size:13px;min-height:20px;margin-top:8px}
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
let mascotSeq=0;
function mascot(mood='normal',size=''){
  const k='m'+(++mascotSeq);
  const eye=(x,shut)=>shut?`<path d="M${x-4} 61q4-4.5 8 0" fill="none" stroke="#2B2440" stroke-width="2.6" stroke-linecap="round"/>`:`<ellipse cx="${x}" cy="60" rx="3.3" ry="4.4" fill="#2B2440"/><circle cx="${x+1.1}" cy="58.4" r="1.2" fill="#fff"/>`;
  const eyes=mood==='happy'?eye(40,1)+eye(60,1):mood==='wink'?eye(40,0)+eye(60,1):eye(40,0)+eye(60,0);
  const mouth=mood==='normal'?`<path d="M46 68q4 3.5 8 0" fill="none" stroke="#2B2440" stroke-width="2.2" stroke-linecap="round"/>`:`<path d="M44.5 67q5.5 7 11 0z" fill="#E35D7A"/>`;
  return `<span class="mascot ${size}" aria-hidden="true"><svg viewBox="0 0 100 100"><defs><linearGradient id="${k}b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFC6D6"/><stop offset=".55" stop-color="#E7C3FF"/><stop offset="1" stop-color="#B7AAFF"/></linearGradient><linearGradient id="${k}c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9A6"/><stop offset="1" stop-color="#F3B33F"/></linearGradient><radialGradient id="${k}h" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>
  <ellipse cx="50" cy="94" rx="24" ry="3.5" fill="#5D4A86" opacity=".12"/>
  <ellipse cx="18" cy="68" rx="6" ry="8" fill="#D8B9FF" transform="rotate(-20 18 68)"/><ellipse cx="82" cy="68" rx="6" ry="8" fill="#C9B6FF" transform="rotate(20 82 68)"/>
  <path d="M50 28c22 0 35 16 35 35 0 18-13 28-35 28S15 81 15 63c0-19 13-35 35-35z" fill="url(#${k}b)"/>
  <ellipse cx="38" cy="42" rx="14" ry="8" fill="url(#${k}h)"/>
  <ellipse cx="39" cy="91" rx="7.5" ry="3.6" fill="#AE9BF5"/><ellipse cx="61" cy="91" rx="7.5" ry="3.6" fill="#AE9BF5"/>
  ${eyes}<ellipse cx="31" cy="68" rx="5" ry="3" fill="#FF8FB1" opacity=".55"/><ellipse cx="69" cy="68" rx="5" ry="3" fill="#FF8FB1" opacity=".55"/>${mouth}
  <g transform="rotate(-12 54 20)"><circle cx="54" cy="20" r="12" fill="url(#${k}c)"/><circle cx="54" cy="20" r="8.6" fill="none" stroke="#E7A12E" stroke-width="1.4" opacity=".7"/><path d="M50 14.5l4 5 4-5M54 19.5v8M50 21.5h8M50 24.5h8" fill="none" stroke="#B7791F" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>
  </svg></span>`;
}
document.getElementById('duo').innerHTML=mascot('happy','xl');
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
