# -*- coding: utf-8 -*-
"""HTML-шаблоны панели управления и страницы авторизации."""

ADMIN_LOGIN_HTML = r"""<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><link rel="icon" type="image/jpeg" sizes="256x256" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Вход — Кухни Островский</title><style id="ostrovskyLoginUnified2026">
:root{color-scheme:dark}*{box-sizing:border-box}html,body{min-height:100%;margin:0}
body{min-height:100vh;display:grid;place-items:center;padding:22px;background:linear-gradient(145deg,#26312d,#1b2421 64%,#202825);color:#F1F2EC;font:15px/1.55 Manrope,system-ui,sans-serif}
body:before{content:"";position:fixed;inset:0;pointer-events:none;background:radial-gradient(ellipse at 82% 0%,rgba(85,155,152,.14),transparent 52%),radial-gradient(ellipse at 0% 70%,rgba(185,166,139,.06),transparent 55%)}
.card{position:relative;width:min(100%,440px);padding:clamp(26px,5vw,42px);background:#293530;border:1px solid rgba(190,221,214,.18);border-radius:12px;box-shadow:0 24px 70px rgba(0,0,0,.28)}
h1{margin:0 0 9px;color:#F1F2EC;font-size:27px;letter-spacing:-.04em;text-align:center}p.sub{margin:0 0 28px;color:#b7c3bc;text-align:center;font-size:13px}
label{display:block;margin:0 0 8px;color:#c0ddd5;font-size:12px;font-weight:650;letter-spacing:.06em}
input{display:block;width:100%;min-height:50px;margin:0 0 18px;padding:13px 14px;background:#202b27;color:#F1F2EC;border:1px solid rgba(190,221,214,.2);border-radius:7px;font:inherit}
input:focus{outline:none;border-color:#78b6ad;box-shadow:0 0 0 3px rgba(120,182,173,.12)}
button{width:100%;min-height:52px;padding:13px 18px;background:#6eaaa1;color:#17221e;border:1px solid #6eaaa1;border-radius:7px;font:inherit;font-weight:650;font-size:14px;line-height:1.2;cursor:pointer;transition:background .2s,border-color .2s,transform .2s}
button:hover{background:#8ac0b7;border-color:#8ac0b7;transform:translateY(-1px)}
.err{margin:0 0 16px;padding:11px 13px;background:rgba(175,63,63,.16);border:1px solid rgba(230,110,110,.3);border-radius:7px;color:#ffb5b5;text-align:center}.hint{margin-top:17px;color:#93a49c;font-size:11.5px;text-align:center;line-height:1.5}
@media(max-width:420px){.card{padding:25px 20px}h1{font-size:24px}}
</style></head><body class="admin-login">
<form class="card" method="POST" action="/admin/login">
<h1>Кухни Островский</h1><p class="sub">Панель управления сайтом</p>__ERROR__
<label>Логин</label><input type="text" name="login" required autofocus autocomplete="username">
<label>Пароль</label><input type="password" name="password" required autocomplete="current-password">
<label>Код 2FA (если включён)</label><input type="text" name="code" inputmode="numeric" maxlength="6" autocomplete="one-time-code">
<button>Войти</button>
<div class="hint">Логин и пароль задаются переменными ADMIN_LOGIN и ADMIN_PASSWORD на хостинге.</div>
</form></body></html>"""

ADMIN_HTML = r"""<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><link rel="icon" type="image/jpeg" sizes="256x256" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Админка — Кухни Островский</title><style>
*{margin:0;padding:0;box-sizing:border-box}
:root{--g:#d4af6a;--gs:#eccfa0;--gd:#a37c3f;--bd:rgba(236,207,160,.14);--mut:#a2988a}
html{scroll-behavior:smooth}
body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#0c0a07;color:#f3ede2;line-height:1.55;min-height:100vh;overflow-x:hidden}
html{min-height:100%;overflow-y:auto;-webkit-overflow-scrolling:touch;touch-action:pan-y}body{touch-action:pan-y;overscroll-behavior-y:auto;-webkit-overflow-scrolling:touch}main,.main,.content,.workspace,.editor,.section-content{touch-action:pan-y;min-width:0}textarea,input,select{touch-action:pan-y}nav.side{overscroll-behavior:contain;-webkit-overflow-scrolling:touch;touch-action:pan-y}
body::before{content:"";position:fixed;inset:0;z-index:-2;background:radial-gradient(1100px 620px at 88% -14%,rgba(212,175,106,.13),transparent 60%),radial-gradient(900px 560px at -10% 30%,rgba(212,175,106,.07),transparent 58%),radial-gradient(1200px 700px at 50% 120%,rgba(163,124,63,.13),transparent 62%),linear-gradient(180deg,#0e0c08,#0a0806 55%,#0c0a07)}
body::after{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:.45;background-image:radial-gradient(rgba(255,255,255,.04) 1px,transparent 1px);background-size:3px 3px}
@keyframes fadeUp{from{opacity:0;transform:translate3d(0,14px,0)}to{opacity:1;transform:none}}
@keyframes softPulse{0%,100%{box-shadow:0 0 0 0 rgba(236,207,160,.45)}50%{box-shadow:0 0 0 6px rgba(236,207,160,0)}}
@keyframes skel{0%{background-position:-200% 0}100%{background-position:200% 0}}
header{position:sticky;top:0;z-index:30;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:11px 20px;background:rgba(12,10,7,.86);backdrop-filter:blur(14px);border-bottom:1px solid var(--bd)}
.brand{font-family:Georgia,serif;font-size:19px;color:var(--gs);display:flex;align-items:center;gap:11px}
.brand .mark{width:26px;height:26px;border-radius:50%;background:linear-gradient(140deg,#e7d2a7,#c69f5a);box-shadow:inset 0 1px 0 rgba(255,255,255,.45),0 5px 16px -7px rgba(0,0,0,.9);animation:softPulse 5s ease-in-out infinite;flex-shrink:0}
.brand span{font-size:11px;opacity:.6;font-family:system-ui;letter-spacing:1.4px;text-transform:uppercase}
.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.btn{padding:9px 15px;border-radius:6px;border:1px solid rgba(236,207,160,.18);background:rgba(255,255,255,.03);color:#f3ede2;font-size:13px;font-weight:500;cursor:pointer;text-decoration:none;font-family:inherit;display:inline-flex;align-items:center;gap:6px;transition:background .35s cubic-bezier(.16,1,.3,1),border-color .35s,color .35s,transform .35s cubic-bezier(.16,1,.3,1),box-shadow .35s}
.btn:hover{border-color:rgba(212,175,106,.5);background:rgba(212,175,106,.08);transform:translateY(-1px)}
.btn:active{transform:translateY(0)}
.btn:disabled{opacity:.5;cursor:default;transform:none}
@media(hover:hover) and (pointer:fine){.overview-card,.dash,.lead-card,.item,.info,.diag-row,.field,.preview-frame{transition:transform .32s cubic-bezier(.16,1,.3,1),box-shadow .32s,border-color .32s,background .32s}.overview-card:hover,.dash:hover,.lead-card:hover,.item:hover{transform:translateY(-2px);box-shadow:0 18px 45px -32px #000;border-color:rgba(236,207,160,.24)}.btn:hover{transform:translateY(-1px) translateZ(0)}}
.btn-gold{background:linear-gradient(180deg,#d8b677,#c9a260);color:#14100a;border-color:rgba(255,255,255,.14);box-shadow:inset 0 1px 0 rgba(255,255,255,.3),0 8px 20px -14px rgba(0,0,0,.85)}
.btn-gold:hover{background:linear-gradient(180deg,#e0bf82,#d0aa68);box-shadow:inset 0 1px 0 rgba(255,255,255,.36),0 12px 24px -15px rgba(0,0,0,.9)}
.btn-red{background:rgba(220,70,70,.09);border-color:rgba(220,70,70,.28);color:#ff9d9d}
.btn-red:hover{background:rgba(220,70,70,.16);border-color:rgba(220,70,70,.45)}
/* Soft dimensional controls: restrained highlights, depth and tactile press feedback. */
.btn{position:relative;transition:transform .18s ease,box-shadow .18s ease,background .18s ease;border-radius:11px;box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 3px 0 rgba(0,0,0,.2),0 8px 18px -14px rgba(0,0,0,.85)}
.btn:hover{transform:translateY(-2px);box-shadow:inset 0 1px 0 rgba(255,255,255,.1),0 4px 0 rgba(0,0,0,.2),0 12px 24px -15px rgba(0,0,0,.9)}
.btn:active{transform:translateY(1px);box-shadow:inset 0 2px 5px rgba(0,0,0,.2),0 1px 0 rgba(0,0,0,.18)}
.btn-gold{box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 3px 0 #98743e,0 10px 22px -14px rgba(0,0,0,.85)}
.btn-gold:hover{box-shadow:inset 0 1px 0 rgba(255,255,255,.42),0 4px 0 #98743e,0 13px 25px -14px rgba(0,0,0,.9)}
.consult-inline-link{color:var(--gold-soft);text-decoration:underline;text-decoration-color:rgba(236,207,160,.45);text-underline-offset:4px;font-weight:700;transition:color .2s ease}
.consult-inline-link:hover{color:#fff}
.lead-delete{border-color:rgba(255,115,115,.28)!important;color:#ffb1b1!important;background:linear-gradient(180deg,rgba(150,38,38,.24),rgba(90,18,18,.18))!important}
.lead-delete:hover{background:linear-gradient(180deg,rgba(180,48,48,.34),rgba(100,18,18,.25))!important}

.btn.pulse{animation:softPulse 2s ease-in-out infinite}
.layout{display:flex;gap:10px;min-height:calc(100vh - 56px);align-items:flex-start}
nav.side{width:254px;flex-shrink:0;position:sticky;top:56px;max-height:calc(100vh - 56px);overflow-y:auto;padding:12px 0 40px;background:rgba(0,0,0,.26);border-right:1px solid var(--bd);scrollbar-width:thin}
nav.side::-webkit-scrollbar{width:8px}
nav.side::-webkit-scrollbar-thumb{background:rgba(236,207,160,.16);border-radius:4px}
.side-search{position:relative;margin:0 14px 12px;animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both}
.side-search input{width:100%;padding:10px 12px 10px 33px;background:rgba(0,0,0,.4);border:1px solid var(--bd);border-radius:8px;color:#fff;font-size:13px;font-family:inherit;transition:border-color .35s,box-shadow .35s,background .35s}
.side-search input:focus{outline:none;border-color:rgba(212,175,106,.5);box-shadow:0 0 0 3px rgba(212,175,106,.09);background:rgba(0,0,0,.55)}

nav.side a.changed{box-shadow:inset 0 0 0 1px rgba(236,207,160,.18);margin:2px 8px;border-radius:8px;padding-left:18px}
nav.side a.changed:after{content:"ВНИМАНИЕ";font-size:8px;letter-spacing:.7px;color:#ecd09c;opacity:.85;animation:adminAttention 1.8s infinite}
.side-search .ic{position:absolute;left:11px;top:50%;transform:translateY(-50%);color:var(--g);opacity:.75;font-size:14px;pointer-events:none}
nav.side a{position:relative;display:flex;align-items:center;gap:9px;padding:10px 18px;color:var(--mut);font-size:13.5px;cursor:pointer;border-left:2px solid transparent;transition:color .35s,background .35s,padding-left .35s,border-color .35s}
nav.side a:hover{color:#fff;background:rgba(255,255,255,.035);padding-left:22px}
nav.side a.active{color:var(--gs);border-left-color:var(--g);background:linear-gradient(90deg,rgba(212,175,106,.13),transparent)}
/* Боковая панель — современная карточка в стиле референса */
nav.side{margin:10px 0 10px 10px;width:236px;top:66px;max-height:calc(100vh - 76px);border:1px solid rgba(150,177,205,.13);border-radius:18px;background:linear-gradient(180deg,rgba(20,39,58,.97),rgba(10,24,38,.98));box-shadow:0 24px 70px -35px #000,inset 0 1px 0 rgba(255,255,255,.04);padding:10px 7px 16px}
nav.side .nav-group{padding:14px 12px 7px;color:#718297;letter-spacing:1.7px}
nav.side a{margin:2px 0;padding:9px 10px;border-left:0;border-radius:11px;color:#8290a0;gap:9px}
nav.side a:hover{padding-left:13px;background:rgba(255,255,255,.045);color:#dbe3eb}
nav.side a.active{padding-left:10px;color:#f0eadf;border-left:0;background:linear-gradient(135deg,rgba(236,207,160,.15),rgba(255,255,255,.055));box-shadow:inset 0 1px 0 rgba(255,255,255,.06),0 8px 22px -16px #000}
nav.side a.changed{margin:2px 0;padding-left:10px}
nav.side a.changed:hover{padding-left:13px}
nav.side .nav-ico{background:rgba(255,255,255,.025);border-color:rgba(255,255,255,.045);color:#73869a}
nav.side::-webkit-scrollbar-thumb{background:rgba(170,191,214,.16)}

nav.side a .cap{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
nav.side a .dot{width:6px;height:6px;border-radius:50%;background:var(--g);opacity:0;transform:scale(.4);transition:opacity .35s,transform .35s;flex-shrink:0}
nav.side a .nav-ico{width:23px;height:23px;display:grid;place-items:center;border-radius:8px;color:#718093;background:rgba(255,255,255,.025);border:1px solid rgba(255,255,255,.035);font-size:12px;font-weight:700;transition:color .35s,background .35s,border-color .35s,transform .35s;flex-shrink:0}nav.side a:hover .nav-ico,nav.side a.active .nav-ico{color:var(--gs);background:rgba(236,207,160,.08);border-color:rgba(236,207,160,.16);transform:translateY(-1px)}
nav.side a.changed .dot{opacity:1;transform:none;box-shadow:0 0 10px rgba(212,175,106,.85)}
.nav-group{padding:14px 18px 6px;font-size:10.5px;letter-spacing:2px;text-transform:uppercase;color:#6f6659;font-weight:700}
main{flex:1;min-width:0;max-width:1080px;padding:24px clamp(16px,3vw,30px) 150px;animation:fadeUp .5s cubic-bezier(.16,1,.3,1)}
.page-head{display:flex;align-items:flex-start;justify-content:space-between;gap:18px;margin-bottom:18px}.eyebrow-admin{display:inline-flex;align-items:center;gap:7px;color:#738193;font-size:10px;letter-spacing:2px;font-weight:800}.live-pill{display:inline-flex;align-items:center;gap:8px;padding:8px 11px;border:1px solid rgba(236,207,160,.12);background:rgba(255,255,255,.025);border-radius:999px;color:#9e9588;font-size:11px}.live-pill i{width:7px;height:7px;border-radius:50%;background:#7bd69c;box-shadow:0 0 0 0 rgba(123,214,156,.5);animation:softPulse 2s infinite}.empty-leads{display:flex;flex-direction:column;gap:5px;align-items:center;justify-content:center;min-height:180px;text-align:center}.empty-leads strong{font-size:16px;color:#eee4d5}.empty-leads span{font-size:12px;color:#776f63}
h2{font-family:Georgia,serif;font-size:24px;color:#fff;margin-bottom:6px}
p.hint{color:var(--mut);font-size:13px;margin-bottom:18px}
.field{margin-bottom:15px;position:relative;animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both;animation-delay:var(--d,0s)}
.field>label{display:flex;align-items:center;gap:8px;color:var(--gs);font-size:11px;letter-spacing:1.2px;text-transform:uppercase;margin-bottom:6px;font-weight:600}
.field input,.field textarea,.field select{width:100%;padding:10px 13px;background:rgba(0,0,0,.38);border:1px solid rgba(255,255,255,.1);border-radius:8px;color:#fff;font-size:14px;font-family:inherit;transition:border-color .35s,box-shadow .35s,background .35s}
.field textarea{resize:vertical;min-height:64px;line-height:1.55}
.field input:focus,.field textarea:focus,.field select:focus{outline:none;border-color:rgba(212,175,106,.55);box-shadow:0 0 0 3px rgba(212,175,106,.09);background:rgba(0,0,0,.5)}
.field .mono{font-family:ui-monospace,Consolas,monospace;font-size:12.5px}
.changed-field{animation:fieldFlash .8s ease both}.char-count{position:absolute;right:2px;bottom:3px;color:#6f6659;font-size:10px;pointer-events:none}@keyframes fieldFlash{0%{box-shadow:0 0 0 0 rgba(236,207,160,0)}35%{box-shadow:0 0 0 3px rgba(236,207,160,.12)}100%{box-shadow:none}}
.fhint{color:#6f6659;font-size:11.5px;margin-top:5px}
.img-row{display:flex;gap:6px;align-items:stretch}
.img-row input{flex:1}
.prev{margin-top:8px}.prev img{max-width:190px;border-radius:8px;display:block;border:1px solid rgba(255,255,255,.1);animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both}
.color-row{display:flex;gap:8px;align-items:center}.color-row input[type=color]{width:52px;height:40px;padding:2px;cursor:pointer}
.chk{display:flex;align-items:center;gap:9px;font-size:14px;color:#d8cfbe;cursor:pointer}
.chk input{width:18px;height:18px;accent-color:#d4af6a;cursor:pointer}
.ai{padding:2px 8px;font-size:12px;border-radius:6px;background:rgba(212,175,106,.12);border-color:rgba(212,175,106,.35);color:var(--gs)}
.mini{padding:5px 10px;font-size:12px;border-radius:6px}
.item{background:rgba(255,255,255,.028);border:1px solid rgba(255,255,255,.075);border-radius:11px;padding:15px;margin-bottom:12px;animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both;animation-delay:var(--d,0s);transition:border-color .4s,background .4s,transform .4s cubic-bezier(.16,1,.3,1)}
.item:hover{border-color:rgba(236,207,160,.2);background:rgba(255,255,255,.04)}
.item-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:8px;flex-wrap:wrap}
.item-head strong{color:var(--gs);font-size:13px;word-break:break-word}
.item-tools{display:flex;gap:6px}
.list-head{display:flex;justify-content:space-between;align-items:baseline;margin:24px 0 10px;border-top:1px solid var(--bd);padding-top:14px}
.list-head strong{color:#fff;font-family:Georgia,serif;font-size:17px}
.list-head .muted{color:#6f6659;font-size:12px}
.info{background:rgba(212,175,106,.06);border:1px solid rgba(212,175,106,.2);border-radius:10px;padding:14px 16px;font-size:13px;color:#e0d6c4;margin-bottom:14px;white-space:pre-wrap;animation:fadeUp .5s cubic-bezier(.16,1,.3,1) both}
.info b{color:var(--gs)}
.status{font-size:11.5px;padding:4px 10px;border-radius:6px;display:inline-block;font-weight:600}
.status.ok{background:rgba(80,200,120,.14);color:#7ee0a0;border:1px solid rgba(80,200,120,.35)}
.status.bad{background:rgba(220,60,60,.14);color:#ff9a9a;border:1px solid rgba(220,60,60,.35)}
.status.saving{background:rgba(212,175,106,.18);color:var(--gs);border:1px solid rgba(212,175,106,.45)}
.toast{position:fixed;bottom:22px;left:50%;transform:translate(-50%,150%);background:linear-gradient(180deg,#e0bf82,#cfa968);color:#14100a;padding:12px 22px;border-radius:8px;font-weight:600;font-size:13.5px;z-index:9999;transition:transform .4s cubic-bezier(.16,1,.3,1);max-width:92vw;text-align:center;box-shadow:0 18px 40px -18px rgba(0,0,0,.9)}
.toast.show{transform:translate(-50%,0)}
.toast.err{background:linear-gradient(180deg,#ff9a9a,#e0574a);color:#fff}
.modal{position:fixed;inset:0;background:rgba(6,5,3,.86);display:none;align-items:center;justify-content:center;z-index:9000;padding:18px}
.modal.open{display:flex;animation:fadeUp .35s ease both}
.modal-card{background:#15120d;border:1px solid rgba(236,207,160,.2);border-radius:14px;width:min(920px,100%);max-height:86vh;display:flex;flex-direction:column;box-shadow:0 40px 90px -40px rgba(0,0,0,.95)}
.modal-head{display:flex;justify-content:space-between;align-items:center;padding:14px 18px;border-bottom:1px solid var(--bd)}
.media-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;padding:16px;overflow-y:auto}
.media-grid button{padding:0;border:1px solid rgba(255,255,255,.1);border-radius:9px;overflow:hidden;background:#0b0907;cursor:pointer;transition:transform .4s cubic-bezier(.16,1,.3,1),border-color .4s}
.media-grid button:hover{transform:translateY(-3px);border-color:rgba(212,175,106,.45)}
.media-grid img{width:100%;height:110px;object-fit:cover;display:block}
.media-grid .nm{font-size:10.5px;color:var(--mut);padding:5px;word-break:break-all}
.savebar{position:fixed;left:50%;bottom:-100px;transform:translateX(-50%);display:flex;align-items:center;gap:10px;padding:10px 14px;background:rgba(20,16,11,.94);border:1px solid rgba(236,207,160,.22);border-radius:11px;box-shadow:0 26px 60px -26px rgba(0,0,0,.95);z-index:8000;transition:bottom .5s cubic-bezier(.16,1,.3,1);max-width:94vw;flex-wrap:wrap;justify-content:center}
.savebar.show{bottom:18px}
.savebar .bt{font-size:13px;color:var(--gs)}
.skel{height:16px;border-radius:6px;background:linear-gradient(90deg,rgba(255,255,255,.05),rgba(255,255,255,.12),rgba(255,255,255,.05));background-size:200% 100%;animation:skel 1.3s linear infinite;margin-bottom:12px}
.skel.w40{width:40%}.skel.w70{width:70%}.skel.big{height:42px}
.srctab{color:#6f6659;font-size:11px}
mark.hit{background:rgba(212,175,106,.25);color:#fff;border-radius:3px;padding:0 2px}
.lead-toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 12px}.lead-search{flex:1;min-width:180px;padding:10px 12px;border-radius:9px;border:1px solid rgba(255,255,255,.1);background:rgba(0,0,0,.35);color:#fff}.lead-filter{padding:10px 12px;border-radius:9px;border:1px solid rgba(255,255,255,.1);background:#111;color:#eee}.lead-card.unread{border-color:rgba(236,207,160,.34);box-shadow:0 14px 34px -28px rgba(236,207,160,.5)}.lead-name{font-size:16px;font-weight:700;color:#f5efe3}.lead-phone{color:#ecd09c;text-decoration:none;font-weight:600}.lead-date{font-size:11px;color:#776f63}.lead-msg{margin-top:10px;color:#c7beaf;white-space:pre-wrap}.lead-actions{display:flex;gap:7px;flex-wrap:wrap;margin-top:12px}.preview-frame{width:100%;height:72vh;border:1px solid rgba(236,207,160,.16);background:#080706;border-radius:14px}.device-switch{display:flex;gap:7px;flex-wrap:wrap}.device-switch .active{background:rgba(212,175,106,.16);color:#fff;border-color:rgba(212,175,106,.4)}
@media(max-width:820px){
 .layout{flex-direction:column}
 nav.side{width:100%;max-height:none;position:static;display:flex;flex-wrap:wrap;gap:6px;padding:8px;border-right:none;border-bottom:1px solid var(--bd);overflow:visible}
 nav.side a{white-space:nowrap;border-left:none;border-bottom:2px solid transparent;padding:8px 12px;border-radius:6px;background:rgba(255,255,255,.03)}
 nav.side a:hover{padding-left:12px}
 nav.side a.active{border-left:none;border-bottom-color:var(--g);background:rgba(212,175,106,.12)}
 nav.side a .dot{display:none}
 .side-search{width:100%;margin:0 0 8px;order:-1}
 .nav-group{display:none}
 main{padding:16px 14px 130px;max-width:none}
 .savebar{left:12px;right:12px;transform:none;max-width:none}
 .savebar.show{bottom:12px}
}
<style id="ostAdminUpgrade">
.noticePulse{position:relative;border-color:rgba(236,207,160,.38)!important;box-shadow:0 0 0 1px rgba(236,207,160,.05) inset,0 10px 35px -24px #000}
.noticePulse:after{content:"";position:absolute;right:10px;top:10px;width:7px;height:7px;border-radius:50%;background:#e5bd70;box-shadow:0 0 0 0 rgba(229,189,112,.55);animation:adminAttention 1.8s infinite}
@keyframes adminAttention{0%,65%,100%{box-shadow:0 0 0 0 rgba(229,189,112,0)}35%{box-shadow:0 0 0 7px rgba(229,189,112,.0)}}
.dashboard{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:0 0 22px}
.dash{position:relative;overflow:hidden;border:1px solid rgba(236,207,160,.12);background:linear-gradient(145deg,rgba(255,255,255,.045),rgba(255,255,255,.018));border-radius:16px;padding:16px;box-shadow:0 20px 45px -38px #000}
.dash b{display:block;font:600 25px/1 Georgia,serif;color:#fff}.dash span{display:block;margin-top:5px;color:#8f8577;font-size:11px}
.lead-card,.audit-row{border:1px solid rgba(236,207,160,.12);background:linear-gradient(145deg,rgba(255,255,255,.035),rgba(255,255,255,.018));border-radius:15px;padding:15px;margin-bottom:10px;transition:.25s}
.lead-card.unread{border-color:rgba(236,207,160,.38);box-shadow:0 0 0 1px rgba(236,207,160,.04) inset}
.lead-top{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}.lead-name{font-weight:700;color:#fff}.lead-date{font-size:11px;color:#756d61}
.lead-phone{display:inline-flex;margin-top:8px;color:#ecd09c;font-weight:700;text-decoration:none}.lead-msg{margin-top:10px;color:#c7bdaf;font-size:13px;white-space:pre-wrap}.lead-actions{display:flex;gap:7px;margin-top:12px;flex-wrap:wrap}.lead-manage{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:12px}.lead-note-edit{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;margin-top:8px}.lead-note-edit input{min-width:0;min-height:36px;border:1px solid rgba(236,207,160,.12);border-radius:9px;background:#111216;color:#e8dfd1;padding:8px 10px}.lead-note-edit input:focus{outline:none;border-color:rgba(236,207,160,.4)}.lead-manage select,.lead-manage input{min-height:38px;border:1px solid rgba(236,207,160,.12);border-radius:9px;background:#111216;color:#e8dfd1;padding:8px 10px}.lead-photo-link{margin-top:10px;font-size:12px}.lead-photo-link a{color:#ecd09c;text-decoration:none}@media(max-width:620px){.lead-manage,.lead-note-edit{grid-template-columns:1fr}}
.audit-row{display:grid;grid-template-columns:145px 180px 1fr;gap:12px;color:#c7bdaf;font-size:12px}.audit-row b{color:#ecd09c}
@media(max-width:700px){.dashboard{grid-template-columns:1fr 1fr}.audit-row{grid-template-columns:1fr}.lead-top{display:block}}
@media(max-width:480px){.dashboard{grid-template-columns:1fr}}
.side-head{display:flex;align-items:center;gap:8px;padding:7px 8px 12px;color:#8e9baa;font-size:10px;letter-spacing:1.5px}.side-collapse{width:29px;height:29px;border-radius:8px;border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.035);color:#9aa8b7;cursor:pointer}.overview-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:10px 0 20px}.overview-card{border:1px solid rgba(236,207,160,.12);border-radius:16px;padding:18px;background:linear-gradient(145deg,rgba(255,255,255,.045),rgba(255,255,255,.015));box-shadow:0 20px 50px -38px #000;animation:fadeUp .45s cubic-bezier(.16,1,.3,1) both}.overview-card span{display:block;color:#7e8997;font-size:10px;text-transform:uppercase;letter-spacing:1.4px}.overview-card b{display:block;margin-top:8px;color:#f5ecdf;font:600 23px/1 Georgia,serif}.overview-card small{display:block;margin-top:7px;color:#756e64;font-size:11px}.side-collapsed nav.side{width:68px}.side-collapsed nav.side .cap,.side-collapsed nav.side .nav-group,.side-collapsed nav.side .side-head b,.side-collapsed nav.side .side-search input{display:none}.side-collapsed nav.side a{justify-content:center}@media(max-width:820px){.overview-grid{grid-template-columns:1fr 1fr}}
/* ====== Новая полировка CMS: единая визуальная система, без «кирпичей» ====== */
.lead-meta-line{margin-top:8px;color:#9fb0bf;font-size:11px;line-height:1.55}.lead-files-admin{display:flex;gap:8px;flex-wrap:wrap;margin-top:9px}.lead-file-link{color:#ecd09c;font-size:11px}.lead-manage select{min-width:0}
/* ====== Dashboard UI: dark-blue control room, лёгкая и быстрая ====== */
body{background:#07111b!important;color:#e7edf4!important}body::before{background:radial-gradient(900px 520px at 80% -10%,rgba(54,98,137,.25),transparent 62%),linear-gradient(180deg,#07111b,#08131f 60%,#07101a)!important}body::after{opacity:.12!important;background-image:radial-gradient(rgba(170,200,225,.12) 1px,transparent 1px)!important}
header{background:rgba(7,14,22,.92)!important;border-bottom:1px solid rgba(150,177,205,.13)!important;backdrop-filter:none!important}nav.side{background:linear-gradient(180deg,#13283d,#0d1d2d)!important;border-color:rgba(150,177,205,.16)!important;box-shadow:0 24px 70px -35px #000,inset 0 1px 0 rgba(255,255,255,.04)!important}main{max-width:1120px}.field,.overview-card,.info,.item,.lead-card,.audit-row{background:linear-gradient(145deg,rgba(25,43,59,.78),rgba(10,23,35,.72))!important;border-color:rgba(150,177,205,.13)!important;border-radius:16px}.field input,.field textarea,.field select,.lead-search,.lead-filter{background:#0b1723!important;border-color:rgba(150,177,205,.16)!important}.btn{border-color:rgba(150,177,205,.16);background:rgba(255,255,255,.035)}.btn:hover{background:rgba(110,160,200,.08)}.btn-gold{background:linear-gradient(180deg,#d8b677,#c9a260)!important;color:#14100a!important}.page-head h2,h2{color:#edf3f8!important}.hint{color:#8091a3!important}.nav-group{color:#6f8397!important}.live-pill{border-color:rgba(150,177,205,.16)!important;background:rgba(255,255,255,.035)!important}.dashboard .dash{background:linear-gradient(145deg,#14283a,#0d1d2d)!important;border-color:rgba(150,177,205,.16)!important}.dashboard,.overview-grid{gap:12px}

.admin-shell{background:radial-gradient(900px 520px at 82% -10%,rgba(236,207,160,.08),transparent 60%),radial-gradient(700px 520px at -8% 60%,rgba(236,207,160,.045),transparent 60%),#0a0b0d!important}
.admin-shell:before{content:"";position:fixed;inset:0;pointer-events:none;background:linear-gradient(120deg,transparent 0 48%,rgba(255,255,255,.012) 50%,transparent 52%);opacity:.45}
.page-head{border-bottom:1px solid rgba(236,207,160,.09);padding-bottom:18px;margin-bottom:22px}
.field,.overview-card,.info,.item,.lead-card,.audit-row{backdrop-filter:none!important;background:linear-gradient(145deg,rgba(255,255,255,.035),rgba(255,255,255,.012))!important}
.field:focus-within{border-color:rgba(236,207,160,.32)!important;box-shadow:0 0 0 3px rgba(236,207,160,.045),0 18px 50px -35px #000}
.drop-ready{border-color:rgba(236,207,160,.7)!important;background:rgba(236,207,160,.055)!important;transform:translateY(-1px)}
.diag-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;color:#f3eadc}.diag-head span{font-size:11px;color:#7f8a97}.diag-row{display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid rgba(255,255,255,.055)}.diag-row>b{width:22px;height:22px;border-radius:50%;display:grid;place-items:center;font-size:12px}.diag-row.ok>b{background:rgba(100,190,130,.12);color:#8ee0a6}.diag-row.bad>b{background:rgba(255,190,80,.12);color:#ffd27c}.diag-row span{display:grid;gap:2px}.diag-row small{color:#77818d;font-size:11px}.diag-spin{opacity:.75}
.saveBtn.pulse{box-shadow:0 0 0 4px rgba(236,207,160,.08),0 10px 35px -18px rgba(236,207,160,.55)}
@media(max-width:820px){.admin-shell{background:#0a0b0d!important}.page-head{padding-bottom:14px}.field,.overview-card,.info,.item,.lead-card,.audit-row{border-radius:14px}}


/* Кнопки админки: компактные, мягкие, без тяжёлого блеска и «кирпичной» геометрии. */
.admin-shell .btn{border-radius:999px!important;min-height:36px;padding:9px 15px;letter-spacing:.25px;font-weight:600;box-shadow:0 5px 16px -13px #000;transition:transform .2s ease,background .2s ease,border-color .2s ease,color .2s ease!important}
.admin-shell .btn:hover{transform:translateY(-1px)!important;box-shadow:0 8px 20px -15px #000!important}
.admin-shell .btn:active{transform:scale(.985)!important}
.admin-shell .btn-gold{box-shadow:0 8px 18px -14px rgba(216,182,119,.7)!important}
.admin-shell nav.side a{border-radius:999px!important}
@media(prefers-reduced-motion:reduce){.admin-shell .btn{transition:none!important}}
/* Refined glass admin: consistent rounded controls, quiet 3D edge and better hierarchy. */
:root{--g:#dfbd7b;--gs:#f1d9a7;--gd:#b58b4b;--bd:rgba(183,207,228,.17);--mut:#93a4b6}
header{padding:13px clamp(14px,2.2vw,28px)!important;background:rgba(7,15,24,.94)!important;border-bottom:1px solid rgba(181,205,227,.15)!important;box-shadow:0 12px 38px -30px #000,inset 0 1px 0 rgba(255,255,255,.055)!important}
.brand .mark{background-image:url("/favicon.svg"),linear-gradient(145deg,#e8d3a7,#bf9658)!important;background-size:contain,cover!important;background-position:center!important;background-repeat:no-repeat!important;border:1px solid rgba(255,255,255,.3)!important;box-shadow:inset 0 1px 0 #fff8,0 0 0 4px rgba(223,189,123,.06),0 8px 22px -14px #000!important;animation:none!important}
.layout{gap:clamp(12px,1.5vw,22px)!important;padding:14px clamp(10px,1.2vw,18px)!important;align-items:start}
nav.side{border-radius:24px!important;border:1px solid rgba(165,196,222,.19)!important;background:linear-gradient(155deg,rgba(24,47,68,.96),rgba(10,25,39,.97))!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.08),0 24px 60px -42px #000!important;padding:12px!important}
nav.side a{border:1px solid transparent!important;border-radius:14px!important;margin:3px 0!important;padding:10px 12px!important;transition:background .18s ease,border-color .18s ease,color .18s ease,transform .18s ease!important}
nav.side a:hover{background:rgba(184,211,234,.075)!important;border-color:rgba(184,211,234,.12)!important;transform:translateX(2px)}
nav.side a.active{background:linear-gradient(110deg,rgba(180,211,235,.16),rgba(180,211,235,.055))!important;border-color:rgba(180,211,235,.2)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.065),0 8px 20px -18px #000!important;color:#f5f8fc!important}
main{max-width:1360px!important;padding:clamp(14px,2vw,26px)!important}
.page-head{padding-bottom:20px!important;margin-bottom:22px!important;border-color:rgba(173,201,225,.13)!important}
.field,.overview-card,.info,.item,.lead-card,.audit-row,.dash,.preview-frame{border-radius:20px!important;border:1px solid rgba(170,201,227,.17)!important;background:linear-gradient(145deg,rgba(25,46,65,.76),rgba(10,24,37,.78))!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.055),0 18px 42px -34px #000!important}
.field{padding:16px!important}.field label{color:#d8e2ec!important;letter-spacing:.035em}
.field input,.field textarea,.field select,.lead-search,.lead-filter,.lead-note-edit input,.lead-manage select,.lead-manage input{border-radius:13px!important;background:rgba(5,16,27,.78)!important;border:1px solid rgba(169,200,225,.2)!important;color:#eef4fa!important;min-height:42px!important;box-shadow:inset 0 1px 3px rgba(0,0,0,.22)!important}
.field input:focus,.field textarea:focus,.field select:focus,.lead-search:focus,.lead-filter:focus{outline:none!important;border-color:rgba(223,189,123,.65)!important;box-shadow:0 0 0 3px rgba(223,189,123,.1),inset 0 1px 3px rgba(0,0,0,.2)!important}
.btn{border-radius:999px!important;min-height:38px;padding:9px 16px!important;border:1px solid rgba(172,203,228,.2)!important;background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.025))!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.09),0 3px 0 rgba(0,0,0,.18),0 10px 22px -19px #000!important;font-weight:650!important;letter-spacing:.01em}
.btn:hover{border-color:rgba(223,189,123,.45)!important;background:linear-gradient(180deg,rgba(223,189,123,.12),rgba(255,255,255,.035))!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.12),0 5px 0 rgba(0,0,0,.12),0 14px 24px -18px #000!important;transform:translateY(-1px)!important}.btn:active{transform:translateY(1px)!important;box-shadow:inset 0 2px 5px rgba(0,0,0,.18)!important}
.btn-gold{background:linear-gradient(180deg,#f0d39a,#d2a85f)!important;color:#1a160f!important;border-color:rgba(255,255,255,.32)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.48),0 2px 0 #8c6935,0 10px 24px -17px #d9b36f!important}
.btn-red{border-color:rgba(235,129,129,.24)!important;background:linear-gradient(180deg,rgba(153,58,58,.18),rgba(153,58,58,.07))!important}
.info{padding:16px 18px!important;color:#b8c8d8!important}.toast,.modal-card,.savebar{border:1px solid rgba(178,206,229,.22)!important;border-radius:20px!important;background:rgba(12,27,41,.96)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 24px 70px -32px #000!important;backdrop-filter:blur(16px)}
input,textarea,select,button,a{-webkit-tap-highlight-color:transparent}
@media(max-width:820px){.layout{display:block!important;padding:9px!important}nav.side{border-radius:18px!important;margin-bottom:10px!important}main{padding:13px 8px 120px!important}.field,.overview-card,.info,.item,.lead-card,.audit-row,.dash{border-radius:17px!important}.btn{min-height:42px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{scroll-behavior:auto!important;animation:none!important;transition:none!important}}

/* Admin workspace — editorial light system */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{color-scheme:light;--g:#5E624D;--gs:#747761;--gd:#4F5540;--bd:rgba(36,35,31,.12);--mut:#777168;--paper:#FDFBF7;--ivory:#F4F0E8;--ink:#24231F;--line:#E6E1DA}
html,body{background:var(--ivory)!important;color:var(--ink)!important;font-family:'DM Sans',sans-serif!important}
body:before{display:none!important}
header{background:rgba(253,251,247,.96)!important;border-bottom:1px solid var(--line)!important;box-shadow:none!important;backdrop-filter:blur(18px)!important}
header h1,header strong,.top h1{font-family:'Manrope',sans-serif!important;color:var(--ink)!important}
.layout{gap:0!important}
nav.side,.side{background:var(--paper)!important;border-right:1px solid var(--line)!important;color:var(--ink)!important}
#main,main{background:var(--ivory)!important;color:var(--ink)!important}
.side a,.side button,.side .item{color:var(--ink-soft,#514E47)!important;border-radius:3px!important}
.side a:hover,.side button:hover,.side .active{background:#eeebe4!important;color:var(--ink)!important}
button,.btn{font-family:'DM Sans',sans-serif!important;border-radius:3px!important;box-shadow:none!important}
.btn-gold,button.primary{background:var(--olive-deep)!important;color:var(--paper)!important;border:1px solid var(--olive-deep)!important}
.btn-red{background:#A66F59!important;color:#fff!important}
.btn:not(.btn-gold):not(.btn-red){background:var(--paper)!important;color:var(--ink)!important;border:1px solid var(--line)!important}
input,textarea,select{background:var(--paper)!important;color:var(--ink)!important;border:1px solid var(--line)!important;border-radius:3px!important}
input:focus,textarea:focus,select:focus{outline:2px solid rgba(116,119,97,.18)!important;border-color:var(--olive)!important}
.card,.box,.panel,.widget,.stat,.tile,.modal-card,.table-wrap,.editor-card,.section-card{background:var(--paper)!important;color:var(--ink)!important;border:1px solid var(--line)!important;border-radius:4px!important;box-shadow:none!important}
h1,h2,h3,h4,.title{font-family:'Manrope',sans-serif!important;color:var(--ink)!important;letter-spacing:-.035em!important}
p,small,.muted,.hint{color:#69645c}
table{border-collapse:collapse!important}
th{background:#F0EDE6!important;color:#5b574f!important;font-size:11px!important;letter-spacing:.08em!important;text-transform:uppercase}
td,th{border-color:var(--line)!important}
tr:hover td{background:#F8F6F1!important}
.badge,.tag,.pill{border-radius:3px!important;box-shadow:none!important}
.modal{background:rgba(36,35,31,.38)!important;backdrop-filter:blur(5px)!important}
.modal-card{max-width:min(1100px,94vw)!important}
.toast{background:var(--ink)!important;color:var(--paper)!important;border-radius:3px!important}
.savebar{background:rgba(253,251,247,.97)!important;border-top:1px solid var(--line)!important;color:var(--ink)!important}
@media(max-width:760px){.layout{display:block!important}.side{position:relative!important;width:100%!important;border-right:0!important;border-bottom:1px solid var(--line)!important;overflow-x:auto!important}.side nav,.side ul{display:flex!important;gap:8px!important;white-space:nowrap!important}.side a{flex:0 0 auto!important}#main{min-width:0!important;padding:16px!important}}
</style><style id="ostrovskyAdminUnified2026">
:root{color-scheme:dark;--g:#78b6ad;--gs:#c0ddd5;--gd:#438a83;--bd:rgba(190,221,214,.16);--mut:#aebbb5}
html,body.admin-shell{background:#202825!important;color:#F1F2EC!important;font-family:Manrope,system-ui,sans-serif!important}body.admin-shell{background:linear-gradient(145deg,#242e2a,#1b2421 62%,#202825)!important}
body.admin-shell:before{background:radial-gradient(900px 520px at 84% -10%,rgba(85,155,152,.12),transparent 60%),radial-gradient(760px 480px at 0% 40%,rgba(185,166,139,.055),transparent 65%)!important}body.admin-shell:after{opacity:.16!important}
.admin-shell header{background:rgba(29,39,35,.94)!important;border-color:var(--bd)!important;color:#F1F2EC!important;backdrop-filter:blur(16px)!important}.admin-shell .brand{color:var(--gs)!important}.admin-shell .brand .mark{background:linear-gradient(145deg,#9acbc1,#4e9188)!important;box-shadow:none!important;animation:none!important}
.admin-shell nav.side{background:#222e29!important;border:1px solid var(--bd)!important;border-radius:12px!important;box-shadow:none!important}.admin-shell nav.side a{color:#b4c0b9!important;border-radius:7px!important}.admin-shell nav.side a.active{background:rgba(120,182,173,.12)!important;color:#e5f1ec!important;border-left-color:var(--g)!important}.admin-shell nav.side a:hover{background:rgba(255,255,255,.045)!important;color:#fff!important}
.admin-shell .field,.admin-shell .overview-card,.admin-shell .info,.admin-shell .item,.admin-shell .lead-card,.admin-shell .audit-row,.admin-shell .dash,.admin-shell .preview-frame,.admin-shell .diag-row,.admin-shell .card,.admin-shell .box,.admin-shell .panel,.admin-shell .widget,.admin-shell .stat,.admin-shell .tile,.admin-shell .modal-card,.admin-shell .table-wrap,.admin-shell .editor-card,.admin-shell .section-card,.admin-shell .lead-detail,.admin-shell .lead-row{background:#293530!important;color:#F1F2EC!important;border:1px solid var(--bd)!important;border-radius:11px!important;box-shadow:0 10px 28px rgba(0,0,0,.14)!important;backdrop-filter:none!important}
.admin-shell input,.admin-shell textarea,.admin-shell select,.admin-shell .side-search input,.admin-shell .lead-search,.admin-shell .lead-filter{background:#202b27!important;color:#F1F2EC!important;border:1px solid rgba(190,221,214,.2)!important;border-radius:7px!important;box-shadow:none!important;color-scheme:dark}.admin-shell input::placeholder,.admin-shell textarea::placeholder{color:#93a49c!important}.admin-shell input:focus,.admin-shell textarea:focus,.admin-shell select:focus{outline:none!important;border-color:#78b6ad!important;box-shadow:0 0 0 3px rgba(120,182,173,.12)!important}
.admin-shell label,.admin-shell .hint,.admin-shell .muted,.admin-shell .eyebrow-admin{color:#b7c3bc!important}.admin-shell .btn,.admin-shell button{border-radius:7px!important;text-transform:none!important;letter-spacing:.01em!important;box-shadow:none!important}.admin-shell .btn-gold,.admin-shell .btn-primary{background:#6eaaa1!important;color:#17221e!important;border:1px solid #6eaaa1!important}.admin-shell .btn-gold:hover,.admin-shell .btn-primary:hover{background:#8ac0b7!important;border-color:#8ac0b7!important}.admin-shell .btn-red{background:rgba(175,63,63,.16)!important;color:#ffb5b5!important;border-color:rgba(230,110,110,.3)!important}
.admin-shell table{color:#e8eee8!important;border-collapse:collapse!important}.admin-shell th{background:#24312c!important;color:#c5d5cd!important}.admin-shell td{border-color:rgba(190,221,214,.12)!important}.admin-shell a{color:#a7d2c8!important}.admin-shell .status,.admin-shell .live-pill{color:#b9ddd3!important}
@media(max-width:900px){.admin-shell nav.side{background:#222e29!important}.admin-shell .layout{gap:8px!important}}
</style>
</head><body class="admin-shell">
<header>
<div class="brand"><span class="mark"></span>Кухни Островский<span>CMS</span><span class="status" id="status">Загрузка…</span><span class="status" id="revInfo" style="background:rgba(255,255,255,.05);color:#a2988a;border:1px solid rgba(255,255,255,.08)">rev —</span></div>
<div class="actions">
<a class="btn" href="/" target="_blank" rel="noopener">Открыть сайт</a>
<button class="btn" id="reloadBtn" title="Вернуть данные из базы (отменить изменения)">↻ Отменить</button>
<button class="btn btn-gold" id="saveBtn" title="Ctrl+S — сохранить на сайт">Сохранить</button>
<a class="btn btn-red" href="/admin/logout">Выйти</a>
</div>
</header>
<div class="layout"><nav class="side" id="side"></nav><main id="main"><div class="skel w40 big"></div><div class="skel w70"></div><div class="skel"></div><div class="skel w40"></div></main></div>
<div class="savebar" id="savebar"><span class="bt">Есть несохранённые изменения</span><button class="btn btn-gold" id="barSave">Сохранить</button><button class="btn" id="barUndo">Отменить</button></div>
<div class="toast" id="toast"></div>
<div class="modal" id="modal"><div class="modal-card"><div class="modal-head"><strong>Медиатека (Supabase Storage)</strong><button class="btn mini" id="mClose">Закрыть</button></div><div class="media-grid" id="mediaGrid"></div></div></div>
<input type="file" id="importFile" accept="application/json,.json" hidden>
<script>
document.addEventListener('input',function(e){
  if(e.target&&e.target.id==='search'){
    SEARCH=e.target.value;
    var pos=e.target.selectionStart;
    render();
    var n=q('#search');if(n){n.focus();try{n.setSelectionRange(pos,pos)}catch(x){}}
  }
});
document.addEventListener('keydown',function(e){
  if(e.key==='/'&&!/input|textarea|select/i.test((e.target.tagName||''))){var n=q('#search');if(n){e.preventDefault();n.focus()}}
});
document.addEventListener('click',function(e){
  var b=e.target.closest&&e.target.closest('#barSave,#barUndo');
  if(b){ if(b.id==='barSave')save(); else {var r=q('#reloadBtn');if(r)r.click();} }
});
var SCHEMA=__SCHEMA__, DATA=__FALLBACK_DATA__, ORIG=JSON.parse(JSON.stringify(__FALLBACK_DATA__)), TAB=(__SCHEMA__[0]||{}).id, dirty=false, mediaTarget=null, REV=(DATA._meta&&DATA._meta.rev)||0, SERVER_AT=(DATA._meta&&DATA._meta.at)||'', SEARCH='';

function q(s){return document.querySelector(s)}
function qa(s){return Array.prototype.slice.call(document.querySelectorAll(s))}
function esc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
function getPath(o,p){if(!p)return o;return p.split('.').reduce(function(a,k){if(a==null)return undefined;if(Array.isArray(a))return a[parseInt(k,10)];return a[k]},o)}
function setPath(o,p,v){var a=p.split('.'),c=o;for(var i=0;i<a.length-1;i++){var k=a[i],n=a[i+1];if(c[k]==null)c[k]=/^\d+$/.test(n)?[]:{};c=c[k]}c[a[a.length-1]]=v}
function toast(m,bad){var t=q('#toast');t.textContent=m;t.classList.toggle('err',!!bad);t.classList.add('show');clearTimeout(t._h);t._h=setTimeout(function(){t.classList.remove('show')},3000)}
function setStatus(txt,cls){var el=q('#status');el.className='status '+(cls||'ok');el.textContent=txt}
function setDirty(v){dirty=v;document.title=(v?'* ':'')+'Админка — Кухни Островский';var sb=q('#saveBtn');if(sb)sb.classList.toggle('pulse',v);updateBar();var act=q('nav.side a.active');if(act)act.classList.toggle('changed',tabChanged(SCHEMA.filter(function(t){return t.id===TAB})[0]||{}))}
function api(url,requestOptions){
  var requestConfig={credentials:'same-origin',cache:'no-store'};
  if(requestOptions&&typeof requestOptions==='object'){Object.keys(requestOptions).forEach(function(k){requestConfig[k]=requestOptions[k]})}
  var controller=typeof AbortController!=='undefined'?new AbortController():null;
  var requestTimer=controller?setTimeout(function(){try{controller.abort()}catch(e){}},10000):null;
  if(controller)requestConfig.signal=controller.signal;
  return fetch(url,requestConfig).then(function(r){
    if(requestTimer)clearTimeout(requestTimer);
    if(r.status===401){location.href='/admin/login';throw new Error('Нужно войти')}
    return r.text().then(function(raw){var j={};try{j=JSON.parse(raw||'{}')}catch(e){throw new Error('Сервер вернул некорректный ответ ('+r.status+')')};if(!r.ok)throw new Error(j.error||j.message||('HTTP '+r.status));return j});
  }).catch(function(e){if(requestTimer)clearTimeout(requestTimer);if(e&&e.name==='AbortError')throw new Error('Сервер админки не ответил за 10 секунд');throw e});
}
// Журнал клиентских ошибок: не перехватывает пароли/поля формы, передаёт только текст ошибки и URL страницы.
(function(){var last='';function report(kind,msg,src,line){var item={kind:String(kind||'error').slice(0,40),message:String(msg||'').slice(0,700),source:String(src||location.pathname).slice(0,300),line:Number(line)||0,at:new Date().toISOString()};var sig=item.kind+'|'+item.message+'|'+item.source+'|'+item.line;if(sig===last)return;last=sig;try{fetch('/admin/api/error-log',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify(item),keepalive:true}).catch(function(){})}catch(e){}}if(location.pathname.indexOf('/admin')===0){window.addEventListener('error',function(e){report('javascript',e.message,e.filename,e.lineno)});window.addEventListener('unhandledrejection',function(e){var r=e.reason;report('promise',r&&r.message?r.message:String(r||'Unhandled rejection'),location.pathname,0)})}})();
function normColor(v){v=String(v||'').trim();return /^#[0-9a-f]{6}$/i.test(v)?v:'#000000'}

function stagger(html){
  var n=0;
  return html.replace(/class="field"/g,function(){return 'style="--d:'+((n++)*0.018).toFixed(3)+'s" class="field"'})
             .replace(/class="item"/g,function(){return 'style="--d:'+((n++)*0.02).toFixed(3)+'s" class="item"'});
}
function pathDiff(p){
  if(!ORIG)return false;
  var a=getPath(ORIG,p),b=getPath(DATA,p);
  return JSON.stringify(a===undefined?null:a)!==JSON.stringify(b===undefined?null:b);
}
function tabChanged(t){
  if(!ORIG)return false;
  var hit=false;
  (t.fields||[]).forEach(function(f){if(!hit&&f.path&&f.type!=='info'&&f.type!=='buttons'&&pathDiff(f.path))hit=true});
  (t.lists||[]).forEach(function(l){if(!hit&&pathDiff(l.path))hit=true});
  return hit;
}
function searchHTML(){
  var needle=SEARCH.trim().toLowerCase(),hits=[],MAX=90;
  SCHEMA.forEach(function(t){
    (t.fields||[]).forEach(function(f){
      if(hits.length>=MAX||f.type==='info'||f.type==='buttons')return;
      if(((f.label||'')+' '+(f.path||'')+' '+(t.title||'')).toLowerCase().indexOf(needle)>=0)hits.push({f:f,base:'',where:t.title});
    });
    (t.lists||[]).forEach(function(l){
      var arr=getPath(DATA,l.path);
      if(!Array.isArray(arr))return;
      (l.fields||[]).forEach(function(f){
        if(hits.length>=MAX)return;
        if(((f.label||'')+' '+(l.label||'')+' '+(t.title||'')).toLowerCase().indexOf(needle)<0)return;
        arr.forEach(function(it,i){ if(hits.length<MAX)hits.push({f:f,base:l.path+'.'+i,where:t.title+' · '+(i+1)+' · '+(it.title||it.name||'')}); });
      });
    });
  });
  var h='<h2>Поиск: '+esc(SEARCH)+'</h2><p class="hint">Найдено полей: '+hits.length+(hits.length>=MAX?' (показаны первые '+MAX+', уточните запрос)':'')+' · <a href="#" id="clearSearch" style="color:#eccfa0">сбросить поиск</a></p>';
  hits.forEach(function(x){
    var f={};for(var k in x.f)f[k]=x.f[k];
    f.label='<span class="srctab">'+esc(x.where)+'</span> '+esc(f.label||f.path||'');
    h+=fieldHTML(f,x.base,true);
  });
  return h;
}
var LEADS_CACHE=[];
function renderLeads(){
  q('#main').innerHTML='<div class="page-head"><div><span class="eyebrow-admin">ВХОДЯЩИЕ · CRM</span><h2>Заявки</h2><p class="hint">Поиск, контакт клиента, удобный способ связи, статус и заметки — всё в одной карточке.</p></div><div class="live-pill"><i></i> Форма онлайн</div></div><div class="dashboard"><div class="dash"><b id="leadTotal">0</b><span>всего заявок</span></div><div class="dash"><b id="leadUnread">0</b><span>новых</span></div><div class="dash"><b id="leadToday">0</b><span>сегодня</span></div><div class="dash"><b id="leadWork">0</b><span>в работе</span></div></div><div class="lead-toolbar"><input id="leadSearch" class="lead-search" placeholder="Поиск: имя, телефон, задача, город…"><select id="leadFilter" class="lead-filter"><option value="all">Все</option><option value="new">Новые</option><option value="read">Прочитанные</option></select><select id="leadStatusFilter" class="lead-filter"><option value="all">Все статусы</option><option value="new">Новая</option><option value="in_work">В работе</option><option value="measurement">Замер</option><option value="calculation">Расчёт</option><option value="contract">Договор</option><option value="done">Завершена</option></select><button class="btn btn-gold" id="refreshLeads">Обновить</button><button class="btn" id="exportLeads">Экспорт CSV</button><button class="btn" id="readAllLeads">Отметить всё прочитанным</button></div><div id="leadsOut"><div class="empty-leads info"><strong>Загружаем список…</strong><span>Если заявок нет — это состояние покажется автоматически.</span></div></div>';
  q('#refreshLeads').onclick=loadLeads;q('#readAllLeads').onclick=function(){api('/admin/api/leads/read',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}).then(loadLeads)};
  q('#exportLeads').onclick=function(){location.href='/admin/api/leads/export'};
  q('#leadSearch').oninput=renderLeadList;q('#leadFilter').onchange=renderLeadList;q('#leadStatusFilter').onchange=renderLeadList;
  loadLeads();
}
function renderLeadList(){
  var out=q('#leadsOut');if(!out)return;
  var needle=String((q('#leadSearch')||{}).value||'').toLowerCase().trim(),filter=(q('#leadFilter')||{}).value||'all',statusFilter=(q('#leadStatusFilter')||{}).value||'all';
  var items=LEADS_CACHE.filter(function(it){if(filter==='new'&&it.read)return false;if(filter==='read'&&!it.read)return false;if(statusFilter!=='all'&&String(it.status||'new')!==statusFilter)return false;if(!needle)return true;return [it.name,it.phone,it.message,it.city,it.furniture_type,it.style,it.shape,it.at].join(' ').toLowerCase().indexOf(needle)>=0;});
  if(!items.length){out.innerHTML='<div class="info empty-leads"><strong>'+(LEADS_CACHE.length?'Ничего не найдено':'Пока заявок нет')+'</strong><span>'+(LEADS_CACHE.length?'Измените поиск или фильтр.':'Когда посетитель заполнит форму, обращение появится здесь.')+'</span></div>';return;}
  
  var renderedCards=items.map(function(it){
    var cls=it.read?'':' unread',dt=esc(String(it.at||'').replace('T',' ')),name=esc(it.name||'Без имени'),phone=esc(it.phone||''),msg=esc(it.message||'Без комментария');
    var files=(it.attachments||[]).map(function(u,i){return '<a class="lead-file-link" href="'+esc(u)+'" target="_blank" rel="noopener">Вложение '+(i+1)+' ↗</a>'}).join(' ');
    var meta=[it.city,it.furniture_type,it.contact_method?('Связь: '+it.contact_method):'',it.style,it.color,it.shape,it.sections_count?('секций: '+it.sections_count):'',it.appliances,it.facade,it.countertop,it.handle,it.additional].filter(Boolean).map(esc).join(' · ');
    var actions='<div class="lead-actions">'+(it.read?'':'<button class="btn mini" data-lead-read="'+esc(it.id)+'">Прочитано</button>')+'<a class="btn mini btn-gold" href="tel:'+esc(phone)+'">Позвонить</a><button class="btn mini" data-copy-phone="'+esc(phone)+'">Копировать номер</button><button class="btn mini lead-delete" data-delete-lead="'+esc(it.id)+'">Удалить навсегда</button></div>';
    
    return '<article class="lead-card'+cls+'"><div class="lead-top"><div><div class="lead-name">'+name+'</div><a class="lead-phone" href="tel:'+esc(phone)+'">'+phone+'</a></div><span class="lead-date">'+dt+'</span></div><div class="lead-meta-line">'+(meta||'Параметры не указаны')+'</div><div class="lead-msg">'+msg+'</div>'+(files?'<div class="lead-files-admin">'+files+'</div>':'')+'<div class="lead-manage"><label class="lead-status-label">Статус заявки<select data-lstatus="'+esc(it.id)+'"><option value="new">Новая</option><option value="in_work">В работе</option><option value="measurement">Замер</option><option value="calculation">Расчёт</option><option value="contract">Договор</option><option value="done">Завершена</option></select></label></div><div class="lead-note-edit"><input data-lnote="'+esc(it.id)+'" value="'+esc(it.notes||'')+'" placeholder="Внутренняя заметка…"><button class="btn mini" data-save-note="'+esc(it.id)+'">Сохранить заметку</button></div>'+actions+'</article>';
  }).join('');  var statuses=[['new','Новые'],['in_work','В работе'],['measurement','Замер'],['calculation','Расчёт'],['contract','Договор'],['done','Завершены']];
  out.innerHTML='<div class="lead-kanban">'+statuses.map(function(st){var group=items.filter(function(it){return String(it.status||'new')===st[0]});return '<section class="kanban-column" data-kanban-status="'+st[0]+'"><header><strong>'+st[1]+'</strong><span>'+group.length+'</span></header><div class="kanban-stack">'+(group.length?group.map(function(it){return renderedCards[items.indexOf(it)]}).join(''):'<div class="kanban-empty">Нет заявок</div>')+'</div></section>'}).join('')+'</div>';
  qa('[data-lstatus]').forEach(function(x){x.value=((LEADS_CACHE.filter(function(a){return a.id===x.dataset.lstatus})[0]||{}).status||'new');x.onchange=function(){var row=LEADS_CACHE.filter(function(a){return a.id===x.dataset.lstatus})[0]||{},prev=row.status||'new';x.disabled=true;api('/admin/api/leads/update',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:x.dataset.lstatus,status:x.value})}).then(function(){toast('Статус сохранён');loadLeads()}).catch(function(e){x.value=prev;toast('Не удалось сохранить статус: '+e.message,true)}).finally(function(){x.disabled=false})}});
  qa('[data-save-note]').forEach(function(b){b.onclick=function(){var i=q('[data-lnote="'+b.dataset.saveNote+'"]');b.disabled=true;api('/admin/api/leads/update',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:b.dataset.saveNote,notes:i?i.value:''})}).then(function(){toast('Заметка сохранена');loadLeads()}).catch(function(e){toast('Не удалось сохранить заметку: '+e.message,true)}).finally(function(){b.disabled=false})}});
  qa('[data-delete-lead]').forEach(function(b){b.onclick=function(){var id=b.dataset.deleteLead;if(!id||!confirm('Удалить заявку навсегда? Это действие нельзя отменить.'))return;b.disabled=true;b.textContent='Удаляем…';api('/admin/api/leads/delete',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:id})}).then(function(){LEADS_CACHE=LEADS_CACHE.filter(function(it){return String(it.id)!==String(id)});toast('Заявка удалена');loadLeads()}).catch(function(e){toast('Не удалось удалить заявку: '+e.message,true);b.disabled=false;b.textContent='Удалить навсегда'})}});
  qa('[data-lead-read]').forEach(function(b){b.onclick=function(){api('/admin/api/leads/read',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:b.dataset.leadRead})}).then(loadLeads)}});
  qa('[data-copy-phone]').forEach(function(b){b.onclick=function(){var v=b.dataset.copyPhone||'';if(navigator.clipboard)navigator.clipboard.writeText(v).then(function(){toast('Номер скопирован')});else{var ta=document.createElement('textarea');ta.value=v;document.body.appendChild(ta);ta.select();document.execCommand('copy');ta.remove();toast('Номер скопирован')}}});
}
function loadLeads(){
  api('/admin/api/leads').then(function(j){window.LEAD_RESPONSIBLES=Array.isArray(j.responsibles)?j.responsibles:[];LEADS_CACHE=Array.isArray(j.items)?j.items:[];var today=new Date().toISOString().slice(0,10);var total=q('#leadTotal'),un=q('#leadUnread'),td=q('#leadToday'),work=q('#leadWork');if(total)total.textContent=LEADS_CACHE.length;if(un)un.textContent=j.unread||0;if(work)work.textContent=LEADS_CACHE.filter(function(x){return String(x.status||'new')==='in_work'}).length;if(td)td.textContent=LEADS_CACHE.filter(function(x){return String(x.at||'').slice(0,10)===today}).length;var badge=q('#leadBadge');if(badge){badge.textContent=j.unread||0;badge.style.display=(j.unread||0)?'inline-flex':'none'}renderLeadList();}).catch(function(e){var out=q('#leadsOut');if(out)out.innerHTML='<div class="info status bad">Не удалось загрузить заявки: '+esc(e.message)+'</div>'});
}
function renderAudit(){
  q('#main').innerHTML='<h2>Журнал действий</h2><p class="hint">Кто и когда сохранял изменения в админке. Последние 300 записей.</p><div class="actions" style="margin-bottom:16px"><button class="btn btn-gold" id="refreshAudit">Обновить журнал</button></div><div id="auditOut"><div class="skel big"></div></div>';
  q('#refreshAudit').onclick=loadAudit;loadAudit();
}
function loadAudit(){
  api('/admin/api/audit').then(function(j){
    var out=q('#auditOut'),items=Array.isArray(j.items)?j.items:[];
    if(!items.length){out.innerHTML='<div class="info">Журнал пока пуст. Первая запись появится после сохранения.</div>';return}
    out.innerHTML=items.map(function(x){return '<div class="audit-row"><b>'+esc(x.at||'')+'</b><span>'+esc(x.action||'')+'</span><span>'+esc(x.who||'администратор')+(x.details?' · '+esc(x.details):'')+'</span></div>'}).join('');
  }).catch(function(e){q('#auditOut').innerHTML='<div class="info">'+esc(e.message)+'</div>'});
}
function refreshLeadBadge(){
  api('/admin/api/leads').then(function(j){var b=q('#leadBadge');if(!b)return;b.textContent=j.unread||0;b.style.display=(j.unread||0)?'inline-flex':'none'}).catch(function(){});
}

function renderOverview(){q('#main').innerHTML='<div class="page-head"><div><span class="eyebrow-admin">ЦЕНТР УПРАВЛЕНИЯ</span><h2>Обзор</h2><p class="hint">Сайт, заявки, версия, сохранение и GitHub.</p></div><div class="live-pill"><i></i> Система</div></div><div class="overview-grid"><article class="overview-card"><span>Сайт</span><b id="ovSite">…</b><small>сервер / база</small></article><article class="overview-card"><span>Заявки</span><b id="ovLeads">…</b><small>новые / всего</small></article><article class="overview-card"><span>Версия</span><b>rev '+REV+'</b><small>последняя публикация</small></article><article class="overview-card"><span>Сохранение</span><b>'+(dirty?'ВНИМАНИЕ':'ГОТОВО')+'</b><small>'+(dirty?'есть изменения':'всё сохранено')+'</small></article><article class="overview-card"><span>GitHub</span><b id="ovGit">…</b><small>mebel.py</small></article><article class="overview-card"><span>Анимации</span><b>'+(((DATA.animations||{}).safe_mode)?'SAFE':'FULL')+'</b><small>режим плавности</small></article></div><div class="actions"><button class="btn btn-gold" id="ovOpen">Открыть сайт</button><button class="btn" id="ovPreview">Предпросмотр</button><button class="btn" id="ovCheck">Проверить</button><button class="btn" id="ovDiag">Диагностика</button><button class="btn" id="ovLead">Заявки</button></div><div id="ovOut" class="info">Проверяем…</div>';q('#ovOpen').onclick=function(){window.open('/','_blank')};q('#ovPreview').onclick=function(){window.open('/?preview=1','_blank')};q('#ovCheck').onclick=function(){showStatus()};q('#ovDiag').onclick=function(){TAB='diagnostics';render()};q('#ovLead').onclick=function(){TAB='leads';render()};api('/admin/api/status').then(function(j){q('#ovSite').textContent=j.db_read?'Онлайн':'Ошибка';q('#ovGit').textContent=j.github&&j.github.configured?(j.github.last_ok===false?'Ошибка':'Подключён'):'Не настроен';q('#ovOut').innerHTML='<b>Готово.</b> Supabase: '+(j.db_read?'OK':'ошибка')+' · Storage: '+(j.storage?'OK':('ошибка — '+(j.storage_reason||'причина не получена')))+' · GitHub: '+(j.github&&j.github.configured?'подключён':'не настроен')}).catch(function(e){q('#ovOut').textContent=e.message});api('/admin/api/leads').then(function(j){q('#ovLeads').textContent=(j.unread||0)+' / '+((j.items||[]).length)}).catch(function(){})}
function renderEmployees(){q('#main').innerHTML='<h2>Сотрудники и роли</h2><p class="hint">Только руководитель создаёт логины, пароли и права.</p><button class="btn btn-gold" id="leader2fa">Настроить 2FA руководителя</button><div class="item"><div class="field"><label>Логин</label><input id="eLogin"></div><div class="field"><label>Имя</label><input id="eName"></div><div class="field"><label>Роль</label><select id="eRole"><option value="manager">Менеджер</option><option value="designer">Дизайнер</option></select></div><div class="field"><label>Пароль</label><input id="ePass" type="password"></div><button class="btn btn-gold" id="eCreate">Создать сотрудника</button></div><div id="eList"></div>';api('/admin/api/employees').then(function(j){q('#eList').innerHTML=(j.items||[]).map(function(e){return '<div class="item"><b>'+esc(e.name||e.login)+'</b> · '+esc(e.role_title||e.role)+' · '+(e.disabled?'отключён':'активен')+'<div class="hint">Логин: '+esc(e.login)+' · 2FA: '+(e.twofa_enabled?'включён':'выключен')+'</div><button class="btn mini" data-e2fa="'+esc(e.id)+'">Выдать 2FA</button><button class="btn mini btn-red" data-ed="'+esc(e.id)+'">'+(e.disabled?'Включить':'Отключить')+'</button></div>'}).join('');qa('[data-e2fa]').forEach(function(b){b.onclick=function(){api('/admin/api/employees',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'setup_2fa',id:b.dataset.e2fa})}).then(function(x){alert('Секрет 2FA: '+x.secret)})}});qa('[data-ed]').forEach(function(b){b.onclick=function(){api('/admin/api/employees',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'update',id:b.dataset.ed,disabled:b.textContent.indexOf('Отключить')>=0})}).then(renderEmployees)}});});q('#leader2fa').onclick=function(){api('/admin/api/2fa').then(function(x){var code=prompt('Секрет 2FA руководителя: '+x.secret+'\nВведите код из приложения, чтобы включить 2FA:');if(code)api('/admin/api/2fa',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'toggle',enabled:true,code:code})}).then(function(){toast('2FA включён')})})};q('#eCreate').onclick=function(){api('/admin/api/employees',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'create',login:q('#eLogin').value,name:q('#eName').value,role:q('#eRole').value,password:q('#ePass').value,permissions:['content_edit','leads_manage']})}).then(function(x){if(x.ok){toast('Сотрудник создан');renderEmployees()}else toast(x.error||'Ошибка',true)})}}
function renderPeople(){q('#main').innerHTML='<div class="page-head"><div><span class="eyebrow-admin">АНАЛИТИКА ПОСЕЩЕНИЙ</span><h2>Люди</h2><p class="hint">Анонимные браузерные посетители и просмотренные страницы. Сайт не устанавливает личность человека и не собирает IP-адреса; один человек с разных браузеров/устройств может отображаться отдельно.</p></div><button class="btn btn-gold" id="peopleRefresh">Обновить</button></div><div class="overview-grid"><article class="overview-card"><span>Уникальные браузеры</span><b id="peopleUnique">…</b></article><article class="overview-card"><span>Просмотры страниц</span><b id="peopleViews">…</b></article><article class="overview-card"><span>За последние 24 часа</span><b id="peopleRecent">…</b></article></div><div id="peopleOut" class="info">Загружаем историю посещений…</div>';function load(){api('/admin/api/people').then(function(j){q('#peopleUnique').textContent=j.unique||0;q('#peopleViews').textContent=j.views||0;q('#peopleRecent').textContent=j.recent||0;var a=j.items||[];q('#peopleOut').innerHTML=a.length?a.map(function(v){return '<article class="item"><div class="item-head"><strong>Посетитель '+esc(v.visitor||'—')+'</strong><span class="status">'+esc(v.last_seen||'')+'</span></div><div class="hint">Последняя страница: <b>'+esc(v.path||'/')+'</b> · Просмотров: '+esc(v.views||1)+'</div><div class="hint">Первое посещение: '+esc(v.first_seen||'—')+' · Источник: '+esc(v.referrer||'прямой переход')+'</div></article>'}).join(''):'Пока нет записей. Новые посещения начнут отображаться после включения этой версии на сервере.'}).catch(function(e){q('#peopleOut').textContent='Не удалось загрузить аналитику: '+e.message})}q('#peopleRefresh').onclick=load;load()}
function render(){
  var groups={},order=[];
  SCHEMA.forEach(function(t){if(!groups[t.group]){groups[t.group]=[];order.push(t.group)}groups[t.group].push(t)});
  var nav='<div class="side-head"><button class="side-collapse" id="sideCollapse">☰</button><b>CMS</b></div><div class="side-search"><span class="ic">⌕</span><input id="search" type="search" placeholder="Поиск по всем полям…" value="'+esc(SEARCH)+'"></div>';
  nav+='<div class="nav-group">Рабочее</div><a data-tab="overview" class="'+(TAB==='overview'?'active':'')+'"><span class="nav-ico">⌂</span><span class="cap">Обзор</span></a>';
  nav+='<a data-tab="leads" class="'+(TAB==='leads'?'active':'')+'"><span class="nav-ico">◉</span><span class="cap">Заявки</span><span id="leadBadge" class="status" style="display:none;padding:2px 7px;margin-left:auto;background:rgba(236,207,160,.15);color:#ecd09c;border:1px solid rgba(236,207,160,.25)">0</span></a>';
  nav+='<a data-tab="audit" class="'+(TAB==='audit'?'active':'')+'"><span class="nav-ico">◌</span><span class="cap">Журнал действий</span></a>';
  nav+='<a data-tab="people" class="'+(TAB==='people'?'active':'')+'"><span class="nav-ico">♧</span><span class="cap">Люди</span></a>'; 
   nav+='<a data-tab="employees" class="'+(TAB==='employees'?'active':'')+'"><span class="nav-ico">♙</span><span class="cap">Сотрудники</span></a>';
  order.forEach(function(g){
    nav+='<div class="nav-group">'+esc(g)+'</div>';
    groups[g].forEach(function(t){
      if(['overview','leads','audit','employees','people'].indexOf(t.id)>=0)return;
      var cls=(t.id===TAB?' active':'')+(tabChanged(t)?' changed':'');
      var icons={seo:'⌁',code:'</>',design:'✦',animations:'✦',brand:'◈',hero:'⌂',stats:'◫',about:'◎',consult:'◌',works:'▧',reviews:'☆',services:'✣',process:'↝',guarantees:'◇',cities:'⌖',cta:'↗',contacts:'⌂',footer:'▤',cookie:'◍',lead_settings:'✉',guide:'?',media:'▦',history:'↶'};
      nav+='<a data-tab="'+t.id+'" class="'+(cls.trim()||'')+'"><span class="nav-ico">'+(icons[t.id]||'•')+'</span><span class="cap">'+esc(t.title)+'</span></a>';
    });
  });
  q('#side').innerHTML=nav;
  if(SEARCH.trim()){
    q('#main').innerHTML=stagger(searchHTML());
    bind();
    var cs=q('#clearSearch');
    if(cs)cs.addEventListener('click',function(e){e.preventDefault();SEARCH='';render()});
    updateBar();refreshLeadBadge();
    return;
  }
  if(TAB==='overview'){renderOverview();updateBar();refreshLeadBadge();return}
  if(TAB==='leads'){renderLeads();updateBar();refreshLeadBadge();return}
  if(TAB==='audit'){renderAudit();updateBar();refreshLeadBadge();return}
  if(TAB==='people'){renderPeople();updateBar();refreshLeadBadge();return}
   if(TAB==='employees'){renderEmployees();updateBar();refreshLeadBadge();return}
  var tab=SCHEMA.filter(function(t){return t.id===TAB})[0]||SCHEMA[0];
  var h='<div class="page-head"><div><span class="eyebrow-admin">РАЗДЕЛ НАСТРОЕК</span><h2>'+esc(tab.title)+'</h2>'+(tab.hint?'<p class="hint">'+tab.hint+'</p>':'')+'</div></div>'; 
  (tab.fields||[]).forEach(function(f){h+=fieldHTML(f,'')});
  (tab.lists||[]).forEach(function(l){h+=listHTML(l)});
  q('#main').innerHTML=stagger(h);
  bind();
  var act=q('nav.side a.active');
  if(act&&act.scrollIntoView)try{act.scrollIntoView({block:'nearest'})}catch(e){}
  updateBar();
  if(!document.querySelector('.field:focus'))window.scrollTo(0,0);
}
function updateBar(){
  var b=q('#savebar');if(b)b.classList.toggle('show',dirty);
  var s2=q('#status');
  if(s2&&dirty&&!s2.classList.contains('saving')){s2.className='status saving';s2.textContent='Есть изменения'}
  var ri=q('#revInfo');if(ri)ri.textContent='rev '+REV+(SERVER_AT?(' · '+SERVER_AT.slice(5,16).replace('T',' ')):'');
}

function aiBtn(p,task){return '<button class="btn mini ai" data-ai="'+task+'" data-ai-path="'+p+'" title="Сгенерировать через AI">AI</button>'}

function fieldHTML(f,base,rawLabel){
  var p=f.path?(base?base+'.'+f.path:f.path):base;
  if(f.type==='info')return '<div class="info">'+(f.text||'')+'</div>';
  var LBL=rawLabel?String(f.label||''):esc(f.label);
  if(f.type==='buttons'){
    var b='<div class="actions" style="margin-bottom:14px">';
    (f.buttons||[]).forEach(function(x){b+='<button class="btn '+(x.cls||'')+'" data-act="'+x.act+'">'+esc(x.label)+'</button>'});
    return b+'</div>';
  }
  var v=getPath(DATA,p),inp; if(f.type==='select' && v && typeof v==='object'){v=(typeof v.value==='string'||typeof v.value==='number')?String(v.value):(typeof v.label==='string'?v.label:((f.options&&f.options[0]&&typeof f.options[0]==='object')?String(f.options[0].value||''):''))}
  if(f.type==='image'){
    return '<div class="field"><label>'+LBL+'</label><div class="img-row">'
      +'<input type="text" data-path="'+p+'" value="'+esc(v)+'" placeholder="https://... или загрузите файл">'
      +'<label class="btn mini" title="Загрузить файл">Файл<input type="file" accept="image/*" data-upload="'+p+'" hidden></label>'
      +'<button class="btn mini" data-media="'+p+'" title="Выбрать из медиатеки">Медиа</button></div>'
      +'<div class="prev" data-prev="'+p+'">'+(v?'<img src="'+esc(v)+'" loading="lazy">':'')+'</div>'
      +(f.hint?'<div class="fhint">'+f.hint+'</div>':'')+'</div>';
  }
  if(f.type==='textarea')inp='<textarea data-path="'+p+'" rows="'+(f.rows||3)+'"'+(f.mono?' class="mono"':'')+' placeholder="'+esc(f.placeholder||'')+'">'+esc(v)+'</textarea>'+(p.endsWith('.icon')?'<div class="fhint">Иконка SVG хранится отдельно. Если поле пустое — на сайте используется аккуратная базовая иконка.</div>':'');
  else if(f.type==='check')inp='<label class="chk"><input type="checkbox" data-path="'+p+'"'+(v?' checked':'')+'> '+(f.chkLabel||'включено')+'</label>';
  else if(f.type==='select')inp='<select data-path="'+p+'">'+(f.options||[]).map(function(o){var ov=(o&&typeof o==='object')?String(o.value==null?'':o.value):String(o==null?'':o), ol=(o&&typeof o==='object')?String(o.label==null?ov:o.label):String(o==null?'':o);return '<option value="'+esc(ov)+'"'+(String(v)===ov?' selected':'')+'>'+esc(ol)+'</option>'}).join('')+'</select>';
  else if(f.type==='color')inp='<div class="color-row"><input type="color" data-path="'+p+'" value="'+esc(normColor(v))+'"><input type="text" data-path="'+p+'" value="'+esc(v)+'"></div>';
  else inp='<input type="text" data-path="'+p+'" value="'+esc(v)+'" placeholder="'+esc(f.placeholder||'')+'">';
  return '<div class="field" data-field-wrap="'+p+'">'+(f.label?'<label>'+f.label+(f.ai?aiBtn(p,f.ai):'')+'</label>':'')+inp+(f.type==='textarea'?'<div class="char-count" data-char-for="'+p+'">'+String(v||'').length+'</div>':'')+(f.hint?'<div class="fhint">'+f.hint+'</div>':'')+'</div>';
}

function listHTML(l){
  var arr=getPath(DATA,l.path); if(!Array.isArray(arr))arr=[];
  var h='<div class="list-head"><strong>'+esc(l.label)+' ('+arr.length+')</strong><span class="muted">стрелки — порядок</span></div>';
  arr.forEach(function(item,i){
    var t=l.titleField?String(getPath(item,l.titleField)||''):'';
    h+='<div class="item" draggable="true" data-drag-path="'+esc(l.path)+'" data-drag-index="'+i+'"><div class="item-head"><strong><span class="drag-handle">⠿</span>#'+(i+1)+(t?' · '+esc(t):'')+'</strong><div class="item-tools">'
      +'<button class="btn mini" data-mv="'+l.path+'" data-i="'+i+'" data-d="-1">&#8593;</button>'
      +'<button class="btn mini" data-mv="'+l.path+'" data-i="'+i+'" data-d="1">&#8595;</button>'
      +'<button class="btn btn-red mini" data-del="'+l.path+'" data-i="'+i+'">Удалить</button></div></div>';
    (l.item||[]).forEach(function(f){h+=fieldHTML(f,l.path+'.'+i)});
    h+='</div>';
  });
  var tpl=typeof l.tpl==='string'?l.tpl:JSON.stringify(l.tpl||{});
  h+='<button class="btn" data-add="'+l.path+'" data-tpl="'+esc(tpl)+'">+ Добавить</button>';
  return h;
}

function bind(){
  qa('[data-path]').forEach(function(el){
    el.addEventListener(el.tagName==='SELECT'||el.type==='checkbox'?'change':'input',function(){
      var p=el.dataset.path;
      var val=(el.type==='checkbox')?!!el.checked:el.value;
      setPath(DATA,p,val); setDirty(true);
      var fw=q('[data-field-wrap="'+p+'"]');if(fw)fw.classList.add('changed-field');
      var cc=q('[data-char-for="'+p+'"]');if(cc)cc.textContent=String(val||'').length;
      qa('[data-path="'+p+'"]').forEach(function(o){if(o!==el){if(o.type==='checkbox')o.checked=!!val;else o.value=val}});
      var pv=q('[data-prev="'+p+'"]'); if(pv)pv.innerHTML=val?'<img src="'+esc(val)+'" loading="lazy">':'';
    });
  });
  qa('[data-upload]').forEach(function(inp){inp.addEventListener('change',function(){upload(inp)})});
  qa('[data-media]').forEach(function(b){b.addEventListener('click',function(){openMedia(b.dataset.media)})});
  qa('[data-ai]').forEach(function(b){b.addEventListener('click',function(){runAI(b)})});
  qa('[data-del]').forEach(function(b){b.addEventListener('click',function(){delItem(b.dataset.del,+b.dataset.i)})});
  qa('[data-mv]').forEach(function(b){b.addEventListener('click',function(){moveItem(b.dataset.mv,+b.dataset.i,+b.dataset.d)})});
  qa('[data-add]').forEach(function(b){b.addEventListener('click',function(){addItem(b.dataset.add,b.dataset.tpl)})});
  qa('[data-act]').forEach(function(b){b.addEventListener('click',function(){doAction(b.dataset.act)})});
  /* Drag & Drop фотографий: можно бросить файл прямо на поле загрузки. */
  qa('[data-upload]').forEach(function(inp){
    var wrap=inp.closest('.field'); if(!wrap)return;
    ['dragenter','dragover'].forEach(function(ev){wrap.addEventListener(ev,function(e){e.preventDefault();wrap.classList.add('drop-ready')})});
    ['dragleave','drop'].forEach(function(ev){wrap.addEventListener(ev,function(e){e.preventDefault();if(ev==='dragleave'&&e.relatedTarget&&wrap.contains(e.relatedTarget))return;wrap.classList.remove('drop-ready')})});
    wrap.addEventListener('drop',function(e){var files=e.dataTransfer&&e.dataTransfer.files;if(!files||!files.length)return;try{var dt=new DataTransfer();dt.items.add(files[0]);inp.files=dt.files;inp.dispatchEvent(new Event('change',{bubbles:true}))}catch(err){toast('Не удалось принять файл. Нажмите «Файл».',true)}});
  });

  qa('[data-drag-path]').forEach(function(el){el.addEventListener('dragstart',function(e){e.dataTransfer.setData('text/plain',el.dataset.dragPath+'|'+el.dataset.dragIndex)});el.addEventListener('dragover',function(e){e.preventDefault();el.classList.add('drag-over')});el.addEventListener('dragleave',function(){el.classList.remove('drag-over')});el.addEventListener('drop',function(e){e.preventDefault();el.classList.remove('drag-over');var a=e.dataTransfer.getData('text/plain').split('|'),arr=getPath(DATA,a[0]),from=+a[1],to=+el.dataset.dragIndex;if(!arr||a[0]!==el.dataset.dragPath||from===to)return;var x=arr.splice(from,1)[0];arr.splice(to,0,x);setDirty(true);render()})});
}

function addItem(path,tpl){
  var arr=getPath(DATA,path); if(!Array.isArray(arr)){arr=[];setPath(DATA,path,arr)}
  var item; try{item=JSON.parse(tpl)}catch(e){item=tpl}
  arr.push(item); setDirty(true); render();
}
function delItem(path,i){ if(!confirm('Удалить этот элемент?'))return; getPath(DATA,path).splice(i,1); setDirty(true); render(); }
function moveItem(path,i,d){ var arr=getPath(DATA,path),j=i+d; if(j<0||j>=arr.length)return; var x=arr[i];arr[i]=arr[j];arr[j]=x; setDirty(true); render(); }
function refreshField(p,val){ qa('[data-path="'+p+'"]').forEach(function(o){o.value=val}); var pv=q('[data-prev="'+p+'"]'); if(pv)pv.innerHTML=val?'<img src="'+esc(val)+'" loading="lazy">':''; }

function upload(inp){
  var p=inp.dataset.upload,f=inp.files[0];
  if(!f)return;
  if(f.size>8*1024*1024){toast('Файл больше 8 МБ',true);return}
  var fd=new FormData(); fd.append('file',f);
  toast('Загружаю...');
  fetch('/admin/api/upload',{method:'POST',body:fd,credentials:'same-origin'})
    .then(function(r){return r.json()})
    .then(function(j){
      if(j&&j.url){setPath(DATA,p,j.url);setDirty(true);refreshField(p,j.url);toast(j.storage?'Загружено в Supabase Storage':'Загружено (data-URL)')}
      else toast('Не загрузилось: '+((j&&j.error)||'ошибка'),true);
    }).catch(function(e){toast('Ошибка: '+e.message,true)});
  inp.value='';
}

function runAI(b){
  var p=b.dataset.aiPath,task=b.dataset.ai,cur=String(getPath(DATA,p)||'');
  b.disabled=true; var old=b.textContent; b.textContent='...';
  api('/admin/api/ai',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({task:task,path:p,value:cur})})
    .then(function(j){
      if(j&&j.text){setPath(DATA,p,j.text);setDirty(true);refreshField(p,j.text);toast('AI ('+j.provider+'): готово')}
      else toast('AI: '+((j&&j.error)||'пустой ответ'),true);
    })
    .catch(function(e){toast('AI ошибка: '+e.message,true)})
    .then(function(){b.disabled=false;b.textContent=old});
}

function openMedia(p){
  mediaTarget=p;
  q('#mediaGrid').innerHTML='<p class="hint" style="padding:16px">Загружаю список...</p>';
  q('#modal').classList.add('open');
  api('/admin/api/media').then(function(j){
    if(!j||!j.items||!j.items.length){q('#mediaGrid').innerHTML='<p class="hint" style="padding:16px">В хранилище пока нет файлов. Загрузите первый кнопкой «Файл».</p>';return}
    q('#mediaGrid').innerHTML=j.items.map(function(it){
      return '<button data-pick="'+esc(it.url)+'"><img src="'+esc(it.url)+'" loading="lazy"><div class="nm">'+esc(it.name)+'</div></button>';
    }).join('');
    qa('[data-pick]').forEach(function(b){b.addEventListener('click',function(){
      setPath(DATA,mediaTarget,b.dataset.pick);setDirty(true);refreshField(mediaTarget,b.dataset.pick);
      q('#modal').classList.remove('open');toast('Картинка выбрана');
    })});
  }).catch(function(e){q('#mediaGrid').innerHTML='<p class="hint" style="padding:16px">Ошибка: '+esc(e.message)+'</p>'});
}

function out(html){var el=q('#toolsOut'); if(el)el.innerHTML=html; else toast('Откройте вкладку «Инструменты»')}

function showStatus(){
  out('Проверяю...');
  api('/admin/api/status').then(function(j){
    function row(ok,txt){return '<div>'+(ok?'[OK]':'[--]')+' '+txt+'</div>'}
    out('<b>Состояние</b>\n'
      +row(j.db_read,'Чтение Supabase: '+(j.db_read?'OK':'ошибка'))
      +row(j.db_write!==false,'Запись Supabase: '+(j.db_write===false?'была ошибка':'OK'))
      +row(j.storage,'Хранилище картинок: '+(j.storage?('бакет '+j.bucket):'недоступно: '+(j.storage_reason||'проверьте SUPABASE_SERVICE_KEY и права Storage')))
      +row(j.ai.yandex||j.ai.gigachat,'AI: '+(j.ai.yandex?'YandexGPT готов':'YandexGPT нет ключа')+', '+(j.ai.gigachat?'GigaChat готов':'GigaChat нет ключа'))
      +'\n<b>Контент</b>\n'
      +'<div>Размер данных: '+Math.round((j.size||0)/1024)+' КБ · работ: '+(j.counts.works||0)+' · отзывов: '+(j.counts.reviews||0)+' · услуг: '+(j.counts.services||0)+'</div>'
      +'<div>Домен: '+esc(j.domain)+' · адресов в sitemap: '+j.sitemap_urls+' · картинок в sitemap: '+j.sitemap_images+'</div>'
      +'\n<b>Версии</b>\n<div>Версия в базе: rev '+(j.rev||0)+(j.at?(' · '+esc(j.at)):'')+' · резервных копий: '+(j.backups||0)+'</div>');
  }).catch(function(e){out('Ошибка проверки: '+esc(e.message))});
}

function aiSeo(){
  var tasks=[['seo.title','seo_title'],['seo.description','seo_description'],['seo.keywords','seo_keywords']];
  out('Генерирую SEO... (10-30 секунд)');
  var i=0,done=[];
  (function next(){
    if(i>=tasks.length){out('<b>SEO обновлён</b>\n'+done.join('\n')+'\n\nНе забудьте нажать «Сохранить».');return}
    var p=tasks[i][0],t=tasks[i][1];
    api('/admin/api/ai',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({task:t,path:p,value:String(getPath(DATA,p)||'')})})
      .then(function(j){
        if(j&&j.text){setPath(DATA,p,j.text);setDirty(true);done.push('+ '+p+': '+esc(j.text.slice(0,90)))}
        else done.push('- '+p+': ошибка '+esc((j&&j.error)||''));
      }).catch(function(e){done.push('- '+p+': '+esc(e.message))})
      .then(function(){i++;next()});
  })();
}

function runDiagnostics(){
  var out=q('#diagnosticsOut');
  if(out)out.innerHTML='<span class="diag-spin">Проверяем…</span>';
  api('/admin/api/diagnostics').then(function(j){
    var a=(j.checks||[]).map(function(x){return '<div class="diag-row '+(x.ok?'ok':'bad')+'"><b>'+(x.ok?'✓':'!')+'</b><span><strong>'+esc(x.name)+'</strong><small>'+esc(x.detail)+'</small></span></div>'}).join('');
    if(out)out.innerHTML='<div class="diag-head"><b>'+(j.ok?'Система в порядке':'Найдены проблемы')+'</b><span>'+esc(String(j.ms||0))+' мс</span></div>'+a+'<div class="actions"><button class="btn" id="refreshErrorJournal">Обновить журнал ошибок</button><button class="btn" id="clearErrorJournal">Очистить журнал</button></div><div id="errorJournal" class="diag-list">Загружаем журнал…</div>';
    function journal(){api('/admin/api/error-log').then(function(x){var box=q('#errorJournal');if(!box)return;box.innerHTML=(x.items||[]).length?(x.items||[]).map(function(it){return '<div class="diag-row bad"><b>!</b><span><strong>'+esc(it.kind||'ошибка')+' · '+esc(it.received_at||it.at||'')+'</strong><small>'+esc(it.message||'')+'<br>Источник: '+esc(it.source||'')+(it.line?' · строка '+esc(it.line):'')+'</small></span></div>'}).join(''):'<div class="info">Ошибок в журнале нет.</div>'}).catch(function(e){var box=q('#errorJournal');if(box)box.textContent='Журнал недоступен: '+e.message})}
    var rb=q('#refreshErrorJournal'),cb=q('#clearErrorJournal');if(rb)rb.onclick=journal;if(cb)cb.onclick=function(){if(!confirm('Очистить журнал ошибок?'))return;api('/admin/api/error-log/clear',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}).then(journal).catch(function(e){toast(e.message,true)})};journal();
  }).catch(function(e){if(out)out.textContent='Диагностика недоступна: '+e.message});
}

function openSitePreview(device){
  var w=device==='mobile'?390:(device==='tablet'?768:'100%');
  var h='<div class="page-head"><div><span class="eyebrow-admin">ПРЕДПРОСМОТР</span><h2>Проверка сайта</h2><p class="hint">Открывается текущая опубликованная версия сайта.</p></div><div class="device-switch"><button class="btn '+(device==='desktop'?'active':'')+'" data-preview-device="desktop">ПК</button><button class="btn '+(device==='tablet'?'active':'')+'" data-preview-device="tablet">Планшет</button><button class="btn '+(device==='mobile'?'active':'')+'" data-preview-device="mobile">Телефон</button><button class="btn btn-gold" data-preview-open>Открыть в новой вкладке</button></div></div><div style="display:flex;justify-content:center"><iframe class="preview-frame" style="max-width:'+w+'" src="/" title="Предпросмотр сайта"></iframe></div>';
  q('#main').innerHTML=h;qa('[data-preview-device]').forEach(function(b){b.onclick=function(){openSitePreview(b.dataset.previewDevice)}});q('[data-preview-open]').onclick=function(){window.open('/','_blank')};updateBar();
}
function doAction(act){
  if(act==='preview'){openSitePreview('desktop');return}
  if(act==='open'){window.open('/','_blank');return}
  if(act==='preview'){window.open('/?preview=1','_blank');return}
  if(act==='preview-mobile'){window.open('/?preview=mobile','_blank');return}
  if(act==='reload'){if(!confirm('Отменить несохранённые изменения?'))return;load();return}
  if(act==='export'){location.href='/admin/api/export';return}
  if(act==='import'){q('#importFile').click();return}
  if(act==='status'){showStatus();return}
  if(act==='diagnostics'){runDiagnostics();return}
  if(act==='history'){loadBackups();return}
  if(act==='ai-seo'){aiSeo();return}
}

function save(force){
  if(window.__ostSaving)return;
  if(!DATA){toast('Данные ещё не загрузились',true);return}
  window.__ostSaving=true; setStatus(force?'Перезапись...':'Сохранение...','saving');
  fetch('/admin/api/save',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({data:DATA,rev:REV,force:!!force})})
    .then(function(r){return r.json()})
    .then(function(j){
      if(j&&j.ok){
        REV=j.rev||REV+1; setDirty(false); clearDraft(); window.__ostSaving=false;
        setStatus('Сохранено · rev '+REV,'ok');
        toast((j.warning?j.warning+' ': '')+(j.verified?('Сохранено и проверено в базе (rev '+REV+')'):('Сохранено (rev '+REV+')'))+(j.github_sync==='queued'?' · GitHub синхронизируется…':''),!!j.warning);
      }else if(j&&j.conflict){ window.__ostSaving=false;
        setStatus('Конфликт версий','bad');
        var msg='В базе уже версия rev '+j.server_rev+(j.server_at?(' от '+j.server_at):'')+', а у вас открыт снимок rev '+j.client_rev+'.\n\n'
          +'Такое бывает, если админка открыта в двух вкладках/окнах или на двух устройствах.\n\n'
          +'OK — перезаписать базу тем, что сейчас в этой вкладке.\n'
          +'Отмена — загрузить свежие данные из базы (несохранённые правки этой вкладки пропадут).';
        if(confirm(msg)){save(true);}else{load();}
      }else{ window.__ostSaving=false;
        setStatus('Не сохранилось','bad');
        toast('Ошибка записи: '+((j&&(j.error||j.message))||'проверьте SUPABASE_SERVICE_KEY на хостинге'),true);
      }
    }).catch(function(e){window.__ostSaving=false;setStatus('Ошибка','bad');toast('Ошибка: '+e.message,true)});
}

document.addEventListener('keydown',function(e){
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){e.preventDefault();save(false)}
});


var DRAFT_KEY='ostrovsky_admin_draft_v3';
function saveDraft(){if(!DATA||!dirty)return;try{localStorage.setItem(DRAFT_KEY,JSON.stringify({rev:REV,at:Date.now(),data:DATA}))}catch(e){}}
function clearDraft(){try{localStorage.removeItem(DRAFT_KEY)}catch(e){}}
function maybeRestoreDraft(){try{var x=JSON.parse(localStorage.getItem(DRAFT_KEY)||'null');if(!x||!x.data)return false;if(Date.now()-Number(x.at||0)>7*86400000){clearDraft();return false}if(confirm('Найден черновик админки от '+new Date(x.at).toLocaleString()+'. Восстановить его?')){DATA=x.data;setDirty(true);toast('Черновик восстановлен');return true}clearDraft()}catch(e){}return false}
function load(){
  api('/admin/api/data').then(function(j){
    if(!j||typeof j!=='object'){throw new Error('пустой ответ')}
    DATA=j; ORIG=JSON.parse(JSON.stringify(j)); REV=(j._meta&&j._meta.rev)||0; SERVER_AT=(j._meta&&j._meta.at)||'';
    setDirty(false);render();setStatus('Готово · rev '+REV,'ok'); maybeRestoreDraft();
  }).catch(function(e){
    setStatus('Ошибка загрузки','bad');
    q('#main').innerHTML='<div class="page-head"><div><h2>Не удалось загрузить данные CMS</h2><p class="hint">'+esc(e.message)+'</p><p class="hint">Редактор не должен бесконечно показывать загрузку. Можно повторить запрос или открыть локальный снимок только для просмотра.</p></div></div><div class="actions"><button class="btn btn-gold" id="retryAdminLoad">Повторить загрузку</button><button class="btn" id="openCachedEditor">Открыть редактор из снимка</button></div><div class="info">Если повторная загрузка не работает, проверьте вкладку «Диагностика»: время ответа Supabase, доступность таблицы site_content и состояние сети.</div>';var retry=q('#retryAdminLoad');if(retry)retry.onclick=load;var cached=q('#openCachedEditor');if(cached)cached.onclick=function(){DATA=JSON.parse(JSON.stringify(__FALLBACK_DATA__));ORIG=JSON.parse(JSON.stringify(DATA));render();setStatus('Локальный снимок · изменения не сохранены в БД','bad');toast('Режим снимка: после правок нужна рабочая база',true)};
  });
}

/* тихо подтягиваем свежие данные, когда возвращаемся в окно */
function checkRemote(){
  if(dirty)return;
  api('/admin/api/data').then(function(j){
    var r=(j&&j._meta&&j._meta.rev)||0;
    if(r!==REV){
      DATA=j;REV=r;SERVER_AT=(j._meta&&j._meta.at)||'';render();
      setStatus('Обновлено из базы · rev '+REV,'ok');
      toast('Данные обновлены из базы (rev '+REV+')');
    }
  }).catch(function(){});
}
window.addEventListener('focus',checkRemote);
if(window.setInterval){window.setInterval(saveDraft,1500);window.setInterval(function(){if(!dirty)checkRemote()},4000);}
document.addEventListener('visibilitychange',function(){if(!document.hidden)checkRemote();});

/* история версий */
function out2(html){var el=q('#histOut'); if(el)el.innerHTML=html; else toast('Откройте вкладку «История версий»')}
function loadBackups(){
  out2('Загружаю список...');
  api('/admin/api/history').then(function(j){
    if(!j||!j.items||!j.items.length){out2('Резервных копий пока нет — они появятся после первого сохранения.');return}
    var h='<b>Резервные копии: '+j.items.length+'</b>\n';
    j.items.forEach(function(it){
      var dt=String(it.at||'').replace('T',' ').slice(0,19);
      var kb=it.size?(' · '+Math.round(it.size/1024)+' КБ'):'';
      h+='<div style="display:flex;justify-content:space-between;gap:10px;align-items:center;border-bottom:1px solid rgba(236,207,160,.12);padding:6px 0">'
        +'<span>'+esc(it.name)+'<span style="color:#6f6659"> · '+esc(dt)+kb+'</span></span>'
        +'<span><button class="btn mini" data-restore="'+esc(it.name)+'">Подставить</button></span></div>';
    });
    out2(h+'\n«Подставить» загрузит копию в редактор — затем нажмите «Сохранить».');
    qa('[data-restore]').forEach(function(b){b.addEventListener('click',function(){restore(b.dataset.restore)})});
  }).catch(function(e){out2('Ошибка: '+esc(e.message))});
}
function restore(name){
  api('/admin/api/history?name='+encodeURIComponent(name)).then(function(j){
    if(!j||typeof j!=='object'){toast('Копия пустая',true);return}
    if(!confirm('Подставить копию '+name+' в редактор? Несохранённые правки пропадут.'))return;
    DATA=j;REV=(j._meta&&j._meta.rev)||0;setDirty(true);render();
    toast('Копия загружена — нажмите «Сохранить»');
  }).catch(function(e){toast('Ошибка: '+e.message,true)});
}

document.addEventListener('click',function(e){
  if(e.target.closest&&e.target.closest('#sideCollapse')){document.documentElement.classList.toggle('side-collapsed');return}
  var tab=e.target.closest('nav.side a[data-tab]');
  if(tab){TAB=tab.dataset.tab;render();return}
  if(e.target.closest('#saveBtn')){save();return}
  if(e.target.closest('#reloadBtn')){doAction('reload');return}
  if(e.target.closest('#mClose')||e.target.id==='modal'){q('#modal').classList.remove('open');return}
});
q('#importFile').addEventListener('change',function(){
  var f=this.files[0]; if(!f)return;
  var r=new FileReader();
  r.onload=function(){
    try{
      var obj=JSON.parse(r.result);
      if(!obj||typeof obj!=='object')throw new Error('это не объект');
      DATA=obj;setDirty(true);render();toast('Бэкап загружен — нажмите «Сохранить»');
    }catch(err){toast('Не разобрал JSON: '+err.message,true)}
  };
  r.readAsText(f,'utf-8');
  this.value='';
});
document.addEventListener('keydown',function(e){
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){e.preventDefault();save()}
  if(e.key==='Escape')q('#modal').classList.remove('open');
});
window.addEventListener('beforeunload',function(e){if(dirty){e.preventDefault();e.returnValue=''}});
render();setStatus('Подключение к CMS…','saving');
load();
setInterval(refreshLeadBadge,15000);
</script></body></html>"""
