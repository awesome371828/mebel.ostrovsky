# -*- coding: utf-8 -*-
"""Шаблон публичного сайта «Кухни Островский»."""

PAGE = r"""<!DOCTYPE html>
<html lang="ru" class="js" data-build="2026-11-17-r8">
<head>
<meta charset="UTF-8">
<script>/* шим: если браузер не умеет IntersectionObserver, показываем блоки сразу (без «мёртвых» скрытых секций) */
window.IntersectionObserver=window.IntersectionObserver||function(cb){return{observe:function(el){try{cb([{isIntersecting:true,target:el}],this);}catch(e){}},unobserve:function(){},disconnect:function(){}};};
</script>
<!-- Кухни Островский · сборка 2026-10-07-v10: анимации, аватарка и favicon из Supabase, защита сохранения (rev), история версий -->
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{seo.title}}</title>
<meta name="description" content="{{seo.description}}">
{{#if seo.keywords}}<meta name="keywords" content="{{seo.keywords}}">{{/if}}
<meta name="robots" content="{{seo.robots_meta}}">
<meta name="geo.region" content="{{seo.geo_region}}">
<meta name="geo.placename" content="{{seo.geo_placename}}">
<meta name="geo.position" content="{{seo.geo_lat}};{{seo.geo_lon}}">
<meta name="ICBM" content="{{seo.geo_lat}}, {{seo.geo_lon}}">
<meta name="theme-color" content="{{design.bg}}">
<meta name="msapplication-TileColor" content="{{design.bg}}">
{{#if seo.canonical}}<link rel="canonical" href="{{seo.canonical}}">
<link rel="alternate" hreflang="ru" href="{{seo.canonical}}">
<link rel="alternate" hreflang="x-default" href="{{seo.canonical}}">{{/if}}
{{#if seo.yandex_verification}}<meta name="yandex-verification" content="{{seo.yandex_verification}}">{{/if}}
{{#if seo.google_verification}}<meta name="google-site-verification" content="{{seo.google_verification}}">{{/if}}
<link rel="shortcut icon" type="image/jpeg" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg">
<link rel="icon" type="image/jpeg" sizes="256x256" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg">




<link rel="apple-touch-icon" sizes="256x256" href="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg">

<meta name="msapplication-TileImage" content="https://hliafkrpvmntpctmqwfu.supabase.co/storage/v1/object/public/site-images/logo/logo-256.jpg">
<link rel="manifest" href="/manifest.webmanifest">
<meta property="og:type" content="website">
<meta property="og:locale" content="ru_RU">
<meta property="og:site_name" content="{{brand.name}}">
<meta property="og:title" content="{{seo.og_title}}">
<meta property="og:description" content="{{seo.og_description}}">
<meta property="og:image" content="{{seo.og_image}}">
{{#if seo.canonical}}<meta property="og:url" content="{{seo.canonical}}">{{/if}}
<meta property="og:image:alt" content="{{seo.og_title}}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{{seo.og_title}}">
<meta name="twitter:description" content="{{seo.og_description}}">
<meta name="twitter:image" content="{{seo.og_image}}">
<script type="application/ld+json">
[
{
  "@context": "https://schema.org",
  "@type": ["LocalBusiness", "HomeAndConstructionBusiness"],
  "@id": "{{seo.canonical|json}}#business",
  "name": "{{brand.name|json}}",
  "alternateName": "{{seo.og_title|json}}",
  "url": "{{seo.canonical|json}}",
  "logo": "{{brand.logo_url|json}}",
  "image": "{{seo.og_image|json}}",
  "description": "{{seo.description|json}}",
  "telephone": "{{brand.phone_raw|json}}",
  "founder": {"@type": "Person", "name": "Роман Островский"},
  "areaServed": [{{#each cities.items}}{"@type": "City", "name": "{{this.name|json}}"}{{#unless @last}},{{/unless}}{{/each}}],
  "sameAs": ["{{brand.vk|json}}"{{#if brand.telegram}}, "{{brand.telegram|json}}"{{/if}}{{#if brand.max}}, "{{brand.max|json}}"{{/if}}],
  "contactPoint": {"@type": "ContactPoint", "telephone": "{{brand.phone_raw|json}}", "contactType": "customer service", "availableLanguage": "Russian"}
},
{
  "@context": "https://schema.org",
  "@type": "Service",
  "@id": "{{seo.canonical|json}}#kitchens-service",
  "name": "Изготовление кухонь и корпусной мебели на заказ под ключ",
  "serviceType": "Проектирование, изготовление и установка кухонь и корпусной мебели на заказ",
  "provider": {"@id": "{{seo.canonical|json}}#business"},
  "areaServed": [
    {"@type": "City", "name": "Ростов-на-Дону"},
    {"@type": "City", "name": "Батайск"},
    {"@type": "City", "name": "Азов"}
  ],
  "description": "Изготовление кухонь и корпусной мебели на заказ под ключ в Ростове-на-Дону, Батайске и Азове. Руководитель мастерской — Роман Островский."
},
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "@id": "{{seo.canonical|json}}#org",
  "name": "{{brand.name|json}}",
  "url": "{{seo.canonical|json}}",
  "logo": "{{brand.logo_url|json}}",
  "sameAs": ["{{brand.vk|json}}"{{#if brand.telegram}}, "{{brand.telegram|json}}"{{/if}}],
  "contactPoint": {"@type": "ContactPoint", "telephone": "{{brand.phone_raw|json}}", "contactType": "customer service", "availableLanguage": "Russian"}
},
{
  "@context": "https://schema.org",
  "@type": "ContactPage",
  "@id": "{{seo.canonical|json}}#contacts",
  "url": "{{seo.canonical|json}}#contacts",
  "name": "Контакты — {{brand.name|json}}",
  "inLanguage": "ru-RU",
  "mainEntity": {"@id": "{{seo.canonical|json}}#business"}
},
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Главная", "item": "{{domain|json}}/"}{{#if local_seo_current}},
    {"@type": "ListItem", "position": 2, "name": "{{local_seo_current.name|json}}", "item": "{{seo.canonical|json}}"}{{/if}}
  ]
},
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "@id": "{{seo.canonical|json}}#website",
  "url": "{{seo.canonical|json}}",
  "name": "{{brand.name|json}}",
  "inLanguage": "ru-RU",
  "potentialAction": {
    "@type": "SearchAction",
    "target": {"@type": "EntryPoint", "urlTemplate": "{{seo.canonical|json}}?q={search_term_string}"},
    "query-input": "required name=search_term_string"
  }
}
]
</script>
{{#if img_origin}}<link rel="preconnect" href="{{img_origin}}" crossorigin>
<link rel="dns-prefetch" href="{{img_origin}}">{{/if}}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{{design.fonts_url}}" rel="stylesheet">
{{#if hero.bg}}<link rel="preload" as="image" fetchpriority="high" href="{{{hero.bg}}}">{{else}}<link rel="preload" as="image" fetchpriority="high" href="https://sun9-49.vkuserphoto.ru/s/v1/ig2/54RqB_cEOPzF_Xj9-FdI8pIegVBTKXk1KqQ7UYCmZ6CO7lzkigXLPoiQurkUnKJRXvN60EnbppdZ61nbnwiuVh6I.jpg?quality=95&amp;as=1448x1086&amp;from=bu&amp;u=3cGCCyzcPcdydR6nNijaiupMvTquIwYh9wVg-sQITaM&amp;cs=1448x0">{{/if}}
<style>
:root{
  --bg:#0e0c09;
  --gold:#d4af6a;
  --gold-soft:#eccfa0;
  --gold-deep:#a37c3f;
  --text:#f5efe3;
  --muted:#b9ad9a;
  --line:rgba(212,175,106,.14);
  --line-strong:rgba(236,207,160,.38);
  --r-lg:24px;--r-md:16px;--r-sm:12px;
  --shadow-lg:0 34px 80px rgba(0,0,0,.5);
  --shadow-md:0 18px 46px rgba(0,0,0,.36);
  --shadow-gold:0 16px 42px rgba(212,175,106,.26);
  --serif:'Cormorant Garamond',Georgia,serif;
  --sans:'Manrope',system-ui,sans-serif;
}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth;overflow-x:hidden}
html,body{touch-action:pan-y pinch-zoom;-webkit-overflow-scrolling:touch}body{overscroll-behavior-y:auto}
section{scroll-margin-top:92px}
body{font-family:var(--sans);color:var(--text);line-height:1.72;-webkit-font-smoothing:antialiased;overflow-x:hidden;position:relative;min-height:100vh}
body::before{content:"";position:fixed;inset:0;z-index:-2;background:
radial-gradient(1200px 700px at 85% -10%,rgba(212,175,106,.16),transparent 60%),
radial-gradient(1000px 640px at -10% 30%,rgba(212,175,106,.09),transparent 55%),
radial-gradient(1400px 900px at 50% 120%,rgba(163,124,63,.14),transparent 60%),
linear-gradient(180deg,#12100b,#0c0a07 45%,#100d09)}
body::after{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:
linear-gradient(115deg,transparent 30%,rgba(236,207,160,.028) 50%,transparent 70%),
radial-gradient(900px 600px at 50% 0%,rgba(0,0,0,0),rgba(0,0,0,.28))}
.orb{position:fixed;border-radius:50%;pointer-events:none;z-index:-1;will-change:transform}
.orb-1{width:560px;height:560px;left:-180px;top:10%;background:radial-gradient(circle,rgba(212,175,106,.13),transparent 65%);animation:orbFloat 18s ease-in-out infinite alternate}
.orb-2{width:480px;height:480px;right:-160px;top:40%;background:radial-gradient(circle,rgba(163,124,63,.12),transparent 65%);animation:orbFloat 24s ease-in-out infinite alternate-reverse}
.orb-3{width:640px;height:640px;left:28%;bottom:-240px;background:radial-gradient(circle,rgba(212,175,106,.08),transparent 65%);animation:orbFloat 30s ease-in-out infinite alternate}
@keyframes orbFloat{from{transform:translateY(-36px)}to{transform:translateY(44px)}}
.grain{position:fixed;inset:0;z-index:2147480000;pointer-events:none;opacity:.03;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.6'/%3E%3C/svg%3E")}
::selection{background:rgba(212,175,106,.32);color:#fff}
h1,h2,h3{font-family:var(--serif);overflow-wrap:break-word;word-break:break-word;letter-spacing:.3px}
img{max-width:100%;display:block}
a{text-decoration:none;color:inherit}
ul{list-style:none}
button{font-family:inherit;cursor:pointer}
.wrap{width:100%;max-width:1180px;margin:0 auto;padding:0 20px}
.progress{position:fixed;top:0;left:0;height:3px;z-index:300;background:linear-gradient(90deg,var(--gold-deep),var(--gold-soft),var(--gold));width:0%;box-shadow:0 0 14px rgba(236,207,160,.7);will-change:width}
#cursorGlow{position:fixed;left:0;top:0;width:340px;height:340px;border-radius:50%;pointer-events:none;z-index:55;background:radial-gradient(circle,rgba(212,175,106,.09),transparent 66%);mix-blend-mode:screen;will-change:transform;display:none}
@media(hover:hover) and (pointer:fine){#cursorGlow{display:block}}
header{position:fixed;top:0;left:0;right:0;z-index:200;background:rgba(14,12,9,.55);backdrop-filter:blur(18px) saturate(150%);-webkit-backdrop-filter:blur(18px) saturate(150%);transition:background .45s,box-shadow .45s}
header.solid{background:rgba(14,12,9,.92);box-shadow:0 12px 44px rgba(0,0,0,.45),inset 0 -1px 0 var(--line)}
.nav{display:flex;align-items:center;justify-content:space-between;height:78px;gap:12px}
.logo{display:flex;align-items:center;gap:13px;min-width:0;max-width:100%;cursor:pointer;transition:opacity .3s}
.logo:hover{opacity:.86}
.brand-ava-w{position:relative;flex-shrink:0;display:inline-flex}
.brand-ava-w::before{content:"";position:absolute;inset:-5px;border-radius:50%;border:1px solid rgba(236,207,160,.5);opacity:.7;animation:ringPulse 3.6s ease-in-out infinite}
@keyframes ringPulse{0%,100%{transform:scale(.94);opacity:.35}50%{transform:scale(1.08);opacity:.75}}
.brand-ava{width:46px;height:46px;border-radius:50%;object-fit:cover;border:1.5px solid rgba(236,207,160,.65);box-shadow:0 0 0 5px rgba(212,175,106,.1),0 0 24px rgba(212,175,106,.4);position:relative;z-index:1}
.logo .brand-txt{display:flex;flex-direction:column;min-width:0;line-height:1.15}
.logo .brand-txt .name{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-family:var(--serif);font-size:26px;font-weight:600;color:#fff;line-height:1.05;background:linear-gradient(120deg,#fff,var(--gold-soft));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;letter-spacing:.3px}
.logo .brand-txt .sub{color:var(--gold-soft);font-size:11px;font-weight:600;letter-spacing:2px;text-transform:uppercase;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:62vw;margin-top:3px;opacity:.85}
.menu{position:fixed;top:0;height:78px;right:max(20px,calc((100vw - 1220px)/2));display:flex;gap:24px;align-items:center;z-index:201}
.menu a{position:relative;color:rgba(255,255,255,.8);font-size:13px;font-weight:600;letter-spacing:.5px;transition:.3s;padding:6px 0;white-space:nowrap}
.menu a::after{content:"";position:absolute;left:0;bottom:0;width:100%;height:1.5px;background:linear-gradient(90deg,var(--gold-soft),var(--gold));transform:scaleX(0);transform-origin:left;transition:transform .4s cubic-bezier(.22,.61,.36,1);border-radius:2px}
.menu a:hover{color:#fff}
.menu a:hover::after{transform:scaleX(1)}
.menu a.active{color:var(--gold-soft)}
.menu a.active::after{transform:scaleX(1)}
.sheet-handle{display:none}
.menu-call{display:none}
.burger{display:none;background:none;border:none;cursor:pointer;width:44px;height:44px;position:relative;z-index:210;flex-shrink:0}
.burger span{position:absolute;left:7px;right:7px;height:2px;background:#fff;transition:.3s;border-radius:2px}
.burger span:nth-child(1){top:13px}
.burger span:nth-child(2){top:21px}
.burger span:nth-child(3){top:29px}
.burger.open span:nth-child(1){top:21px;transform:rotate(45deg)}
.burger.open span:nth-child(2){opacity:0}
.burger.open span:nth-child(3){top:21px;transform:rotate(-45deg)}
.scrim{position:fixed;inset:0;background:rgba(0,0,0,.5);opacity:0;visibility:hidden;transition:.35s;z-index:195;backdrop-filter:blur(3px)}
.scrim.show{opacity:1;visibility:visible}
[data-watermark]{position:relative}
[data-watermark]::before{content:attr(data-watermark);position:absolute;top:4%;right:2%;font-family:var(--serif);font-size:clamp(110px,16vw,230px);line-height:1;font-weight:600;color:transparent;-webkit-text-stroke:1px rgba(212,175,106,.07);white-space:nowrap;pointer-events:none;user-select:none;z-index:0}
[data-watermark] .wrap{position:relative;z-index:1}
.panel{position:relative;min-height:100vh;display:flex;align-items:center;padding:150px 0;overflow:hidden}
.panel .bg{position:absolute;inset:-14% 0;z-index:0;background-size:cover;background-position:center;will-change:transform;transform:translateZ(0)}
.panel .bg::after{content:"";position:absolute;inset:0;background:linear-gradient(to right,rgba(10,8,6,.94) 22%,rgba(10,8,6,.6) 58%,rgba(10,8,6,.75))}
.panel--hero .bg::before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(10,8,6,.12),transparent 45%,rgba(10,8,6,.2));pointer-events:none}
@keyframes kenburns{from{transform:scale(1)}to{transform:scale(1.1)}}
.panel--hero .bg::after{z-index:1}
.panel .content{position:relative;z-index:2;width:100%;will-change:transform;transform:translateZ(0)}
.panel--center .content{text-align:center}
.panel--center .bg::after{background:linear-gradient(180deg,rgba(10,8,6,.86),rgba(10,8,6,.62))}
.panel--dark .bg::after{background:linear-gradient(180deg,rgba(10,8,6,.9),rgba(10,8,6,.7))}
.panel + .panel{margin-top:16px}
.eyebrow{display:inline-flex;align-items:center;gap:12px;color:var(--gold-soft);letter-spacing:5px;text-transform:uppercase;font-size:12px;font-weight:600;margin-bottom:20px}
.eyebrow::before{content:"";width:42px;height:1px;background:linear-gradient(90deg,transparent,var(--gold))}
.eyebrow::after{content:"";width:42px;height:1px;background:linear-gradient(90deg,var(--gold),transparent)}
h1{font-size:clamp(34px,6vw,76px);font-weight:500;line-height:1.08;color:#fff;letter-spacing:.4px;text-shadow:0 5px 30px rgba(0,0,0,.5);overflow-wrap:break-word;word-break:break-word;max-width:100%}
h1 em{font-style:italic}
.sub{color:rgba(245,239,227,.9);font-size:clamp(16px,1.8vw,19.5px);font-weight:300;margin:24px 0 34px;max-width:580px;text-shadow:0 2px 16px rgba(0,0,0,.55);letter-spacing:.3px}
.btn-row{display:flex;gap:16px;flex-wrap:wrap}
.btn{position:relative;overflow:hidden;display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:48px;padding:15px 30px;font-size:13px;font-weight:700;letter-spacing:1.3px;text-transform:uppercase;transition:transform .4s cubic-bezier(.22,.61,.36,1),box-shadow .4s,filter .4s,background .4s,color .4s;cursor:pointer;border-radius:13px;border:none}
.btn-solid{background:linear-gradient(135deg,#e6ca91,var(--gold) 58%,var(--gold-deep));color:#17120b;box-shadow:0 8px 22px -15px rgba(212,175,106,.55);animation:none}
@keyframes btnGlow{0%,100%{box-shadow:0 16px 42px rgba(212,175,106,.26)}50%{box-shadow:0 24px 62px rgba(236,207,160,.5)}}
.btn-solid:hover{transform:translateY(-2px);box-shadow:0 12px 28px -17px rgba(212,175,106,.65);filter:brightness(1.035)}
.btn-line{border:1px solid rgba(255,255,255,.4);color:#fff;background:rgba(255,255,255,.04)}
.btn-line:hover{background:rgba(255,255,255,.075);color:#fff;transform:translateY(-2px);box-shadow:0 12px 28px -20px rgba(0,0,0,.5)}
.btn::after{content:"";position:absolute;top:0;left:-130%;width:55%;height:100%;background:linear-gradient(120deg,transparent,rgba(255,255,255,.4),transparent);transform:skewX(-20deg);transition:left .7s ease}
.btn:hover::after{left:145%}
.shimmer{background:linear-gradient(90deg,var(--gold-soft),#fff 35%,var(--gold-soft) 70%);background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:shimmerMove 3.4s linear infinite}
@keyframes shimmerMove{0%{background-position:0% center}100%{background-position:-220% center}}
h1 em.shimmer{-webkit-text-fill-color:transparent}
.cta h2.shimmer{-webkit-text-fill-color:transparent}
.scroll-cue{position:absolute;bottom:26px;left:50%;transform:translateX(-50%);z-index:5;color:rgba(255,255,255,.75);font-size:11px;letter-spacing:4px;text-transform:uppercase;text-align:center;animation:fadeInUp 1s ease .8s both}
.scroll-cue .line{width:1px;height:46px;background:linear-gradient(180deg,var(--gold-soft),transparent);margin:10px auto 0;animation:drip 2.4s infinite}
@keyframes drip{0%{transform:scaleY(0);transform-origin:top}50%{transform:scaleY(1);transform-origin:top}51%{transform-origin:bottom}100%{transform:scaleY(0);transform-origin:bottom}}
@keyframes fadeInUp{from{opacity:0;transform:translate(-50%,10px)}to{opacity:1;transform:translate(-50%,0)}}
.sec-head{max-width:740px;margin:0 auto 52px;text-align:center}
.sec-head .kicker{color:var(--gold-soft);letter-spacing:5px;text-transform:uppercase;font-size:11px;font-weight:600}
.sec-head h2{position:relative;font-size:clamp(30px,4.4vw,48px);font-weight:500;margin:16px 0 14px;line-height:1.14;color:#faf3e6;text-shadow:0 4px 22px rgba(0,0,0,.45),0 0 40px rgba(212,175,106,.14);letter-spacing:.3px}
.sec-head h2::before,.sec-head h2::after{content:"";position:absolute;top:50%;width:56px;height:1px;background:linear-gradient(90deg,transparent,var(--gold));transform:translateY(-50%);opacity:.7}
.sec-head h2::before{right:calc(100% + 26px)}
.sec-head h2::after{left:calc(100% + 26px)}
.sec-head p{color:var(--muted);font-size:15.5px;max-width:620px;margin:0 auto;letter-spacing:.2px}
h2.k{position:relative;font-size:clamp(32px,4.6vw,48px);color:#faf3e6;font-weight:500;margin:16px 0 14px;text-align:center;text-shadow:0 4px 22px rgba(0,0,0,.45),0 0 40px rgba(212,175,106,.14);letter-spacing:.3px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;text-align:center}
.stat{padding:32px 16px;border-radius:var(--r-md);background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);transition:transform .45s,border-color .45s,box-shadow .45s}
.stat:hover{transform:translateY(-6px);border-color:rgba(236,207,160,.3);box-shadow:0 22px 54px rgba(0,0,0,.42),0 0 34px rgba(212,175,106,.05)}
.stat .num{font-family:var(--serif);font-size:58px;font-weight:500;line-height:1;background:linear-gradient(160deg,var(--gold-soft),var(--gold) 60%,var(--gold-deep));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 5px 16px rgba(212,175,106,.35))}
.stat .lbl{color:var(--muted);font-size:13.5px;margin-top:12px;letter-spacing:.3px}
.about{display:grid;grid-template-columns:1fr 1.1fr;gap:64px;align-items:center}
.about-card{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);padding:48px 40px;text-align:center;border-radius:var(--r-lg);box-shadow:var(--shadow-md);position:relative;overflow:hidden}
.about-card::before{content:"";position:absolute;top:0;left:20%;right:20%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:.6}
.avatar{width:130px;height:130px;border-radius:50%;margin:0 auto 22px;overflow:hidden;border:1.5px solid rgba(236,207,160,.65);box-shadow:0 0 0 7px rgba(212,175,106,.12),0 16px 40px rgba(0,0,0,.5);position:relative}
.avatar img{width:100%;height:100%;object-fit:cover}
.avatar::after{content:"";position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 0 0 3px rgba(236,207,160,.4)}
.about-card h3{font-size:29px;color:#fff;letter-spacing:.3px}
.about-card .role{color:var(--gold-soft);font-size:13px;margin-top:5px;letter-spacing:.7px}
.about-card .sep{width:52px;height:1px;background:linear-gradient(90deg,transparent,var(--gold),transparent);margin:22px auto}
.about-card p{color:var(--muted);font-size:14.5px;line-height:1.76}
.about-body .kicker{color:var(--gold-soft);letter-spacing:5px;text-transform:uppercase;font-size:11px;font-weight:600}
.about-body h2{font-size:clamp(30px,3.6vw,44px);font-weight:500;margin:16px 0 22px;line-height:1.14;color:#faf3e6;text-shadow:0 4px 22px rgba(0,0,0,.45);letter-spacing:.3px}
.about-body p{color:var(--muted);font-size:15.5px;margin-bottom:26px;letter-spacing:.2px}
.features{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.features li{position:relative;padding-left:36px;color:var(--text);font-size:14.5px;overflow-wrap:break-word;transition:transform .3s;letter-spacing:.2px}
.features li:hover{transform:translateX(5px)}
.features li::before{content:"";position:absolute;left:0;top:4px;width:18px;height:18px;border:1.5px solid rgba(212,175,106,.6);border-radius:50%;background:rgba(212,175,106,.08)}
.features li::after{content:"✓";position:absolute;left:4px;top:4px;font-size:11px;color:var(--gold-soft);font-weight:800}
.consult .phone{display:inline-block;font-family:var(--sans);font-weight:800;font-size:clamp(30px,4.4vw,52px);letter-spacing:1px;margin-top:12px;white-space:nowrap;background:linear-gradient(120deg,var(--gold-soft),var(--gold));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(0 7px 22px rgba(212,175,106,.35))}
.consult p{color:var(--muted);font-size:15.5px;margin:30px auto 0;max-width:630px;line-height:1.82;overflow-wrap:break-word;letter-spacing:.2px}
.carousel{position:relative;max-width:1120px;margin:0 auto}
.car-track{display:flex;gap:20px;overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain;touch-action:pan-x pan-y;padding:12px 8px 24px;scrollbar-width:none}
.car-track::-webkit-scrollbar{display:none}
.car-nav{position:absolute;top:38%;transform:translateY(-50%);width:48px;height:48px;border-radius:50%;background:rgba(14,12,9,.68);border:1px solid rgba(236,207,160,.35);color:var(--gold-soft);font-size:21px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:transform .4s,border-color .4s,background .4s;z-index:5;box-shadow:var(--shadow-md)}
.car-nav:hover{background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;transform:translateY(-50%) scale(1.08)}
.car-prev{left:-16px}.car-next{right:-16px}
.car-dots{display:flex;justify-content:center;gap:10px;margin-top:12px;flex-wrap:wrap}
.car-dot{width:8px;height:8px;min-width:8px;border-radius:99px;background:rgba(255,255,255,.2);cursor:pointer;transition:width .35s,background .35s,transform .35s;border:none;padding:0}
.car-dot:hover{background:rgba(236,207,160,.55)}
.car-dot.active{width:26px;background:linear-gradient(135deg,var(--gold-soft),var(--gold));box-shadow:0 0 12px rgba(236,207,160,.6)}
.swipe-hint{display:flex;align-items:center;justify-content:center;gap:8px;color:var(--muted);font-size:12px;letter-spacing:1.5px;text-transform:uppercase;margin-top:10px;animation:hintPulse 1.8s ease-in-out infinite}
.swipe-hint::after{content:"→";display:inline-block;animation:hintArrow 1.4s ease-in-out infinite}
@keyframes hintArrow{0%,100%{transform:translateX(0);opacity:.5}50%{transform:translateX(7px);opacity:1}}
@keyframes hintPulse{0%,100%{opacity:.55}50%{opacity:1}}
.car-slide{flex:0 0 auto;width:min(78vw,440px);scroll-snap-align:center;border-radius:var(--r-lg);overflow:hidden;border:1px solid rgba(255,255,255,.08);background:rgba(14,12,9,.55);cursor:zoom-in;transition:transform .5s cubic-bezier(.22,.61,.36,1),box-shadow .5s,border-color .5s;box-shadow:var(--shadow-md);position:relative}
.car-slide::before{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(100deg,rgba(255,255,255,.02),rgba(255,255,255,.07),rgba(255,255,255,.02));background-size:200% 100%;animation:shim 1.4s infinite}
@keyframes shim{0%{background-position:120% 0}100%{background-position:-120% 0}}
.car-slide:hover{transform:translateY(-8px);border-color:rgba(236,207,160,.3);box-shadow:var(--shadow-lg)}
.car-slide img{width:100%;height:300px;object-fit:cover;display:block;position:relative;z-index:2}
.car-slide:hover img{transform:scale(1.07)}
.rev-track{align-items:flex-start}
.rev-card{scroll-snap-align:center;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);border-radius:var(--r-lg);padding:24px 26px;width:min(82vw,520px);flex:0 0 auto;display:flex;flex-direction:column;box-shadow:var(--shadow-md);position:relative;overflow:hidden;transition:transform .5s,box-shadow .5s,border-color .5s}
.rev-card:hover{transform:translateY(-8px);border-color:rgba(236,207,160,.28);box-shadow:var(--shadow-lg)}
.rev-card::before{content:"";position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:.75}
.rev-head{display:flex;align-items:center;gap:14px;margin-bottom:14px;flex-wrap:wrap}
.rev-ava{width:50px;height:50px;border-radius:50%;object-fit:cover;border:1.5px solid rgba(236,207,160,.6);box-shadow:0 0 0 4px rgba(212,175,106,.1),0 0 14px rgba(212,175,106,.32);flex-shrink:0}
.rev-name{color:#fff;font-weight:700;font-size:14.5px}
.rev-sub{color:var(--muted);font-size:11px;margin-top:2px}
.rev-stars{color:var(--gold-soft);letter-spacing:3px;font-size:14px;margin-left:auto;white-space:nowrap;text-shadow:0 0 14px rgba(236,207,160,.45)}
.rev-text{color:#ece2cd;font-size:13.5px;line-height:1.66;font-weight:300;text-align:left;overflow-wrap:break-word;word-break:break-word;letter-spacing:.1px}
.rev-video{margin-top:14px;border-radius:var(--r-md);overflow:hidden;border:1px solid rgba(255,255,255,.08);box-shadow:var(--shadow-md)}
.video-box{position:relative;width:100%;height:260px;background-size:cover;background-position:center;cursor:pointer;display:flex;align-items:center;justify-content:center;background-color:#0b0907}
.video-box::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,8,6,.12),rgba(10,8,6,.34));transition:.3s}
.video-box:hover::after{background:linear-gradient(180deg,rgba(10,8,6,.02),rgba(10,8,6,.2))}
.vb-play{position:relative;z-index:2;width:64px;height:64px;border-radius:50%;border:1px solid rgba(236,207,160,.7);background:rgba(14,12,9,.55);color:var(--gold-soft);display:flex;align-items:center;justify-content:center;cursor:pointer;transition:transform .35s,background .35s;box-shadow:0 0 0 8px rgba(212,175,106,.14),0 0 30px rgba(212,175,106,.4);animation:playPulse 2.4s ease-in-out infinite}
@keyframes playPulse{0%,100%{box-shadow:0 0 0 8px rgba(212,175,106,.14),0 0 30px rgba(212,175,106,.4)}50%{box-shadow:0 0 0 14px rgba(212,175,106,.08),0 0 44px rgba(212,175,106,.6)}}
.video-box:hover .vb-play{transform:scale(1.1);background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b}
.vb-play svg{width:22px;height:22px;fill:currentColor;margin-left:3px}
.video-box iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.svc-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.svc{position:relative;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);padding:38px 30px;transition:transform .5s cubic-bezier(.22,.61,.36,1),box-shadow .5s,border-color .5s;border-radius:var(--r-lg);overflow-wrap:break-word;overflow:hidden}
.svc::before{content:"";position:absolute;top:0;left:22%;right:22%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:0;transition:.5s}
.svc:hover{transform:translateY(-8px);background:rgba(255,255,255,.05);box-shadow:var(--shadow-lg);border-color:rgba(236,207,160,.26)}
.svc:hover::before{opacity:.7}
.svc svg{width:34px;height:34px;stroke:var(--gold-soft);fill:none;stroke-width:1.4;margin-bottom:20px;transition:transform .55s cubic-bezier(.22,.61,.36,1)}
.svc:hover svg{transform:scale(1.12) rotate(-4deg)}
.svc h3{font-size:23px;color:#fff;margin-bottom:9px;letter-spacing:.3px}
.svc p{color:var(--muted);font-size:14px;line-height:1.7;letter-spacing:.1px}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.step{position:relative;padding:34px 26px;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.07);border-radius:var(--r-lg);transition:transform .45s cubic-bezier(.22,.61,.36,1),box-shadow .45s,border-color .45s;overflow-wrap:break-word;overflow:hidden}
.step:hover{transform:translateY(-7px);border-color:rgba(236,207,160,.28);box-shadow:var(--shadow-md)}
.step .n{font-family:var(--serif);font-size:54px;line-height:1;background:linear-gradient(160deg,var(--gold-soft),var(--gold-deep));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;transition:transform .45s}
.step:hover .n{transform:scale(1.1)}
.step h3{font-size:22px;color:#fff;margin:14px 0 8px;letter-spacing:.3px}
.step p{color:var(--muted);font-size:14px;line-height:1.7;letter-spacing:.1px}
.guar-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:22px}
.guar{position:relative;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);padding:38px 26px;text-align:center;transition:transform .45s,box-shadow .45s,border-color .45s;border-radius:var(--r-lg);overflow-wrap:break-word;overflow:hidden}
.guar::before{content:"";position:absolute;top:0;left:25%;right:25%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:0;transition:.45s}
.guar:hover{transform:translateY(-8px);box-shadow:var(--shadow-lg);border-color:rgba(236,207,160,.26)}
.guar:hover::before{opacity:.7}
.guar .ico{width:54px;height:54px;margin:0 auto 18px;border:1px solid rgba(236,207,160,.35);border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--gold-soft);background:radial-gradient(circle at 30% 30%,rgba(236,207,160,.16),rgba(212,175,106,.03));box-shadow:0 0 22px rgba(212,175,106,.16);transition:transform .45s}
.guar:hover .ico{transform:scale(1.12) rotate(6deg)}
.guar .ico svg{width:23px;height:23px;stroke:currentColor;fill:none;stroke-width:1.5}
.guar h3{font-size:18px;color:#fff;margin-bottom:8px;letter-spacing:.2px}
.guar p{color:var(--muted);font-size:13px;line-height:1.7;letter-spacing:.1px}
.city-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.city{position:relative;padding:38px 28px;border-radius:var(--r-lg);background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);text-align:center;transition:transform .45s,box-shadow .45s,border-color .45s;overflow:hidden}
.city::before{content:"";position:absolute;top:0;left:25%;right:25%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:0;transition:.45s}
.city:hover{transform:translateY(-7px);box-shadow:var(--shadow-lg);border-color:rgba(236,207,160,.26)}
.city:hover::before{opacity:.7}
.city .city-name{font-family:var(--serif);font-size:28px;color:#fff;font-weight:500;letter-spacing:.4px}
.city .city-line{width:42px;height:1px;background:linear-gradient(90deg,transparent,var(--gold),transparent);margin:14px auto}
.city p{color:var(--muted);font-size:14px;line-height:1.68;letter-spacing:.1px}
.contact-grid{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:start}
.contact-info h2{font-size:clamp(30px,4.1vw,46px);color:#faf3e6;margin:16px 0 14px;line-height:1.12;text-shadow:0 4px 22px rgba(0,0,0,.45);letter-spacing:.3px}
.contact-info .kicker{color:var(--gold-soft);letter-spacing:5px;text-transform:uppercase;font-size:11px;font-weight:600}
.contact-info>p{color:var(--muted);font-size:15.5px;margin-bottom:32px;letter-spacing:.2px}
.c-line{display:flex;align-items:flex-start;gap:20px;margin-bottom:24px;transition:transform .4s}
.c-line:hover{transform:translateX(6px)}
.c-ico{width:44px;height:44px;border:1px solid rgba(236,207,160,.35);border-radius:50%;display:flex;align-items:center;justify-content:center;color:var(--gold-soft);background:radial-gradient(circle at 30% 30%,rgba(236,207,160,.15),rgba(212,175,106,.02));flex-shrink:0;box-shadow:0 0 18px rgba(212,175,106,.14);transition:transform .45s}
.c-line:hover .c-ico{transform:scale(1.1)}
.c-ico svg{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:1.5}
.c-line .lab{font-size:10.5px;letter-spacing:2.5px;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.c-line .val{font-size:18px;font-weight:600;color:var(--text);overflow-wrap:break-word;word-break:break-word;letter-spacing:.2px}
.c-line a.val:hover{color:var(--gold-soft)}
.call-block{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);padding:46px 36px;text-align:center;border-radius:var(--r-lg);box-shadow:var(--shadow-md);position:relative;overflow:hidden}
.call-block::before{content:"";position:absolute;top:0;left:20%;right:20%;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:.6}
.call-block .cb-lab{font-size:12px;letter-spacing:4px;text-transform:uppercase;color:var(--gold-soft)}
.call-block .cb-num{display:block;font-family:var(--sans);font-weight:800;font-size:clamp(27px,3.6vw,44px);color:#fff;margin:14px 0 18px;white-space:nowrap;transition:color .3s,text-shadow .3s;text-shadow:0 5px 22px rgba(0,0,0,.42);letter-spacing:.4px}
.call-block .cb-num:hover{color:var(--gold-soft);text-shadow:0 0 30px rgba(236,207,160,.5)}
.call-block .cb-hint{color:var(--muted);font-size:14px;line-height:1.82;overflow-wrap:break-word;letter-spacing:.1px}
.contact-actions{display:flex;flex-direction:column;gap:12px;margin-top:24px}
.c-action{display:flex;align-items:center;justify-content:center;gap:11px;width:100%;min-height:52px;padding:15px 18px;border-radius:var(--r-sm);font-weight:700;font-size:14.5px;letter-spacing:.4px;transition:transform .4s,background .4s,filter .4s,box-shadow .4s;color:#fff}
.c-action svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.8}
.c-action.c-call{background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;box-shadow:var(--shadow-gold)}
.c-action.c-call:hover{filter:brightness(1.08);transform:translateY(-4px);box-shadow:0 22px 50px rgba(212,175,106,.42)}
.c-action.c-tg{background:rgba(64,169,242,.12);border:1px solid rgba(64,169,242,.38);color:#8fd0ff}
.c-action.c-tg:hover{background:rgba(64,169,242,.24);transform:translateY(-4px)}
.c-action.c-max{background:rgba(177,88,252,.12);border:1px solid rgba(177,88,252,.38);color:#e0b8ff}
.c-action.c-max:hover{background:rgba(177,88,252,.24);transform:translateY(-4px)}
.cta{text-align:center;padding:110px 0;position:relative}
.cta h2{font-size:clamp(32px,4.6vw,52px);color:#faf3e6;font-weight:500;margin-bottom:16px;text-shadow:0 5px 26px rgba(0,0,0,.45);letter-spacing:.3px}
.cta p{color:var(--muted);font-size:16.5px;max-width:630px;margin:0 auto 34px;overflow-wrap:break-word;letter-spacing:.2px}
footer{position:relative;background:linear-gradient(180deg,rgba(14,12,9,.4),rgba(10,8,6,.97));color:var(--muted);padding:52px 20px 60px;text-align:center;font-size:13px;border-top:1px solid rgba(255,255,255,.06)}
footer::before{content:"";position:absolute;top:-1px;left:50%;transform:translateX(-50%);width:min(420px,72%);height:1px;background:linear-gradient(90deg,transparent,var(--gold),transparent)}
footer .flogo{font-family:var(--serif);font-size:28px;color:#fff;margin-bottom:8px;line-height:1.3;letter-spacing:.3px}
.developer-credit{display:flex;justify-content:center;align-items:center;gap:5px;margin:22px auto 0;padding-top:15px;max-width:440px;border-top:1px solid rgba(236,207,160,.10);font-size:11px;letter-spacing:.025em;color:rgba(201,189,171,.68)}
.developer-credit a{display:inline-flex;align-items:center;gap:4px;color:var(--gold-soft);text-decoration:none;transition:color .18s ease,opacity .18s ease}
.developer-credit a span{font-size:12px;opacity:.65;transition:transform .18s ease,opacity .18s ease}
.developer-credit a:hover{color:#fff}.developer-credit a:hover span{transform:translate(2px,-2px);opacity:1}
.hosting-credit{margin:10px auto 0;font-size:10px;letter-spacing:.025em;color:rgba(201,189,171,.52);line-height:1.6}
.hosting-credit a{color:#36b95b;text-decoration:none;transition:color .18s ease}
.hosting-credit a:hover{color:#62dc80}
/* Лёгкие микроанимации: без тяжёлых фильтров и постоянных перерисовок */
.btn,.soc,.choice,.menu a,.work-card,.review-card,.svc,.step,.guar{transition:transform .18s ease,border-color .18s ease,background-color .18s ease,color .18s ease,box-shadow .18s ease}
@media(max-width:700px){.developer-credit{margin-top:17px}.brand-ava-w::before,.rev-ava-w::after,.rev-stars,[data-watermark]::before{animation:none!important}.menu a:hover,.btn:hover,.choice:hover{transform:none}}
@media(prefers-reduced-motion:reduce){.developer-credit a,.developer-credit a span,.btn,.soc,.choice,.menu a,.work-card,.review-card,.svc,.step,.guar{transition:none!important}.developer-credit a:hover span{transform:none}}

footer .flogo span{color:var(--gold-soft);font-size:13px;font-family:var(--sans);font-weight:500;letter-spacing:1px}
.social-row{display:flex;justify-content:center;gap:14px;margin:22px 0 18px;flex-wrap:wrap}
.soc{display:inline-flex;align-items:center;justify-content:center;width:46px;height:46px;min-width:46px;min-height:46px;border-radius:50%;border:1px solid rgba(236,207,160,.32);color:var(--gold-soft);background:rgba(212,175,106,.06);transition:transform .35s,background .35s,box-shadow .35s}
.soc svg{width:19px;height:19px;stroke:currentColor;fill:none;stroke-width:1.6}
.soc:hover{background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;transform:translateY(-4px);box-shadow:var(--shadow-gold)}
.cookie-bar{position:fixed;bottom:16px;left:50%;transform:translate(-50%,140%);z-index:400;background:rgba(14,12,9,.93);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);border:1px solid rgba(255,255,255,.08);border-radius:var(--r-md);padding:16px 20px;display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap;box-shadow:var(--shadow-lg);width:min(680px,calc(100vw - 32px));transition:transform .6s cubic-bezier(.22,.61,.36,1)}
.cookie-bar.show{transform:translate(-50%,0)}
.cookie-bar p{color:var(--muted);font-size:13px;max-width:720px;line-height:1.5}
.cookie-bar .btn{flex-shrink:0;padding:12px 26px}
.lightbox{position:fixed;inset:0;z-index:3000;background:rgba(8,6,4,.96);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);display:none;align-items:center;justify-content:center;flex-direction:column;gap:14px}
.lightbox.open{display:flex;animation:lbFade .3s ease}
@keyframes lbFade{from{opacity:0}to{opacity:1}}
.lb-stage{position:relative;width:100%;max-width:1180px;height:calc(100vh - 130px);display:flex;align-items:center;justify-content:center;overflow:hidden;touch-action:none}
.lb-stage img{max-width:94%;max-height:100%;border-radius:var(--r-lg);border:1px solid rgba(236,207,160,.55);box-shadow:0 26px 90px rgba(0,0,0,.8);cursor:grab;transition:transform .18s ease-out;will-change:transform;user-select:none;-webkit-user-drag:none}
.lb-stage img:active{cursor:grabbing}
.lb-bar{display:flex;align-items:center;justify-content:center;gap:20px}
.lb-count{color:var(--muted);font-size:13px;min-width:70px;text-align:center}
.lb-close{position:absolute;top:18px;right:24px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);color:#fff;font-size:28px;cursor:pointer;z-index:5;line-height:1;width:48px;height:48px;min-width:48px;min-height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;transition:transform .3s,background .3s}
.lb-close:hover{transform:rotate(90deg);background:rgba(236,207,160,.18)}
.lb-nav{width:50px;height:50px;min-width:50px;min-height:50px;border-radius:50%;background:rgba(14,12,9,.6);border:1px solid rgba(236,207,160,.5);color:var(--gold-soft);font-size:24px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:background .3s,transform .3s}
.lb-nav:hover{background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;transform:scale(1.06)}
.js .reveal{opacity:0;transform:translateY(26px);filter:blur(10px);transition:opacity .8s ease,transform .8s cubic-bezier(.22,.61,.36,1),filter .8s ease}
.js .reveal.in{opacity:1;transform:none;filter:none}
.stats .reveal:nth-child(1){transition-delay:.05s}.stats .reveal:nth-child(2){transition-delay:.15s}.stats .reveal:nth-child(3){transition-delay:.25s}.stats .reveal:nth-child(4){transition-delay:.35s}
.steps .reveal:nth-child(2){transition-delay:.08s}.steps .reveal:nth-child(3){transition-delay:.16s}.steps .reveal:nth-child(4){transition-delay:.24s}.steps .reveal:nth-child(5){transition-delay:.32s}.steps .reveal:nth-child(6){transition-delay:.4s}
.svc-grid .reveal:nth-child(2){transition-delay:.08s}.svc-grid .reveal:nth-child(3){transition-delay:.16s}.svc-grid .reveal:nth-child(4){transition-delay:.24s}.svc-grid .reveal:nth-child(5){transition-delay:.32s}.svc-grid .reveal:nth-child(6){transition-delay:.4s}
.guar-grid .reveal:nth-child(2){transition-delay:.08s}.guar-grid .reveal:nth-child(3){transition-delay:.16s}.guar-grid .reveal:nth-child(4){transition-delay:.24s}
.city-grid .reveal:nth-child(2){transition-delay:.12s}.city-grid .reveal:nth-child(3){transition-delay:.24s}
@supports (content-visibility:auto){.panel{content-visibility:auto;contain-intrinsic-size:auto 820px}}
@media(max-width:1180px){.menu{right:max(16px,calc((100vw - 1080px)/2));gap:20px}}
@media(max-width:1024px){.stats{grid-template-columns:repeat(2,1fr);gap:30px}.svc-grid{grid-template-columns:repeat(2,1fr)}.guar-grid{grid-template-columns:repeat(2,1fr)}.city-grid{grid-template-columns:repeat(3,1fr)}.panel{padding:132px 0}}
@media(max-width:860px){.menu{position:fixed;top:auto;left:0;right:0;bottom:0;width:100%;max-height:82vh;background:linear-gradient(180deg,#16130e,#0b0907);flex-direction:column;justify-content:flex-start;gap:4px;padding:12px 24px calc(22px + env(safe-area-inset-bottom));transform:translateY(105%);transition:transform .45s cubic-bezier(.22,.61,.36,1);z-index:205;opacity:1;visibility:visible;box-shadow:0 -22px 54px rgba(0,0,0,.55);border-radius:26px 26px 0 0;overflow-y:auto;height:auto;border-top:1px solid rgba(236,207,160,.2)}.menu.open{transform:none}.sheet-handle{display:flex;justify-content:center;padding:4px 0 8px}.sheet-handle span{width:42px;height:4px;border-radius:99px;background:rgba(236,207,160,.35)}.menu a{font-size:19px;font-family:var(--serif);color:#fff;border-bottom:1px solid rgba(236,207,160,.12);padding:13px 6px;display:flex;align-items:center;min-height:48px}.menu a::after{display:none}.menu a:hover{color:var(--gold-soft)}.menu a.active{color:var(--gold-soft)}.menu-call{display:block;margin-top:10px;padding-top:10px;border-top:1px solid rgba(236,207,160,.14)}.menu-call a{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;min-height:52px;background:linear-gradient(135deg,var(--gold-soft),var(--gold));color:#17120b;font-family:var(--sans);font-size:14.5px;font-weight:700;letter-spacing:.5px;text-transform:uppercase;border:none;border-radius:var(--r-sm);padding:15px 18px;box-shadow:var(--shadow-gold)}.burger{display:block}.scrim{display:block}.about{grid-template-columns:1fr;gap:36px}.features{grid-template-columns:1fr}.steps{grid-template-columns:1fr;gap:20px}.contact-grid{grid-template-columns:1fr;gap:36px}.city-grid{grid-template-columns:1fr}.panel{padding:116px 0}.car-nav{display:none}.rev-card{width:86vw}.video-box{height:230px}}
@media(max-width:768px){.stats{grid-template-columns:1fr 1fr}.guar-grid{grid-template-columns:1fr 1fr}.svc-grid{grid-template-columns:1fr}.steps{grid-template-columns:1fr}.panel{padding:104px 0 60px}}
@media(max-width:520px){.logo .brand-ava{width:40px;height:40px}.logo .brand-txt .name{font-size:20px}.logo .brand-txt .sub{font-size:9.5px;max-width:54vw;letter-spacing:1.2px}.nav{height:64px}.panel{min-height:auto;padding:96px 0 56px}h1{font-size:31px}.sub{font-size:15px;margin:18px 0 26px}.btn-row{width:100%}.btn{width:100%;text-align:center;padding:14px 20px;font-size:12px}.stat .num{font-size:44px}.sec-head{margin-bottom:38px}.sec-head h2::before,.sec-head h2::after{display:none}.scroll-cue{display:none}.car-slide{width:84vw}.car-slide img{height:205px}.rev-card{width:92vw;padding:17px}.rev-head{gap:10px}.rev-ava{width:44px;height:44px}.rev-name{font-size:13.5px}.rev-sub{font-size:10px}.rev-stars{font-size:12.5px;display:block;margin:6px 0 0}.rev-text{font-size:12.5px;line-height:1.56}.video-box{height:190px}.consult .phone{font-size:25px}.call-block .cb-num{font-size:22px}.menu{padding:10px 20px calc(18px + env(safe-area-inset-bottom))}.lb-nav{width:44px;height:44px;min-width:44px;min-height:44px;font-size:22px}.lb-close{width:44px;height:44px;min-width:44px;min-height:44px}.cookie-bar{bottom:10px;padding:14px 16px}.city{padding:28px 22px}.contact-info>p{margin-bottom:24px}}
@media(max-width:380px){.car-slide{width:88vw}.car-slide img{height:190px}.rev-card{width:94vw;padding:14px}.rev-text{font-size:12px}.video-box{height:170px}.btn{font-size:11px}}

.local-seo-panel{min-height:auto;padding:80px 0}.local-seo-copy{max-width:820px;margin:18px auto;color:#bdb2a0}
</style>
<style id="designVars">
:root{--bg:{{design.bg}};--gold:{{design.gold}};--gold-soft:{{design.gold_soft}};--gold-deep:{{design.gold_deep}};--text:{{design.text}};--muted:{{design.muted}};--r-lg:{{design.radius}};--r-md:{{design.radius}};--r-sm:{{design.radius}}}
.wrap{max-width:{{design.container}}}
body::before{background:radial-gradient(1200px 700px at 85% -10%,rgba(212,175,106,.16),transparent 60%),radial-gradient(1000px 640px at -10% 30%,rgba(212,175,106,.09),transparent 55%),radial-gradient(1400px 900px at 50% 120%,rgba(163,124,63,.14),transparent 60%),linear-gradient(180deg,#12100b,{{design.bg}} 45%,#100d09)}
header{background:{{design.bg}}8c}
header.solid{background:{{design.bg}}eb}
</style>
<style id="cmsExtras">
.empty{color:var(--muted);font-size:15px;text-align:center;max-width:560px;margin:0 auto;padding:28px;border:1px dashed rgba(236,207,160,.25);border-radius:var(--r-lg)}
.section-note{color:var(--muted);margin-top:24px;text-align:center;font-size:13.5px}
.section-note a{color:var(--gold-soft);font-weight:600}
</style>
<style id="beautyCSS">
/* ====== Анимации и оформление (CMS) ====== */
@keyframes rvUp{from{opacity:0;transform:translateY(36px);filter:blur(12px)}to{opacity:1;transform:none;filter:none}}
@keyframes rvR{from{opacity:0;transform:translateX(42px)}to{opacity:1;transform:none}}
@keyframes rvZ{from{opacity:0;transform:scale(.9)}to{opacity:1;transform:scale(1)}}
@keyframes floatY{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}
@keyframes sweepX{0%{background-position:160% 0}100%{background-position:-160% 0}}
@keyframes shineMove{0%{transform:translateX(-160%) skewX(-18deg)}100%{transform:translateX(320%) skewX(-18deg)}}
@keyframes rippleGo{to{transform:scale(3.4);opacity:0}}
@keyframes pulseGold{0%,100%{box-shadow:0 16px 42px rgba(212,175,106,.26)}50%{box-shadow:0 22px 58px rgba(236,207,160,.5),0 0 34px rgba(212,175,106,.32)}}
@keyframes numGlow{0%,100%{filter:drop-shadow(0 5px 16px rgba(212,175,106,.35))}50%{filter:drop-shadow(0 10px 30px rgba(236,207,160,.62))}}
@keyframes driftGlow{0%,100%{opacity:.35}50%{opacity:.9}}
@keyframes wordUp{0%{opacity:0;transform:translate3d(0,24px,0) scale(.97)}55%{opacity:1}100%{opacity:1;transform:none}}
@keyframes lineGrow{from{transform:scaleX(0);opacity:0}to{transform:scaleX(1);opacity:.75}}

/* появление по скроллу */
.js .rv{opacity:0;transform:translateY(36px);filter:none;transition:opacity .72s cubic-bezier(.22,.61,.36,1),transform .95s cubic-bezier(.22,.61,.36,1),filter .72s cubic-bezier(.22,.61,.36,1)}
.js .rv.rv-right{transform:translateX(42px)}
.js .rv.rv-zoom{transform:scale(.92)}
.js .rv.in{opacity:1;transform:none;filter:none}

/* карточки: подъём, свечение, бегущий блик (исправляет перебитый hover у .reveal) */
.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat{position:relative;transition:transform .55s cubic-bezier(.22,.61,.36,1),box-shadow .55s,border-color .55s,background .55s}
.js .svc.reveal.in:hover,.js .step.reveal.in:hover,.js .guar.reveal.in:hover,.js .city.reveal.in:hover,
.js .rev-card.reveal.in:hover,.js .stat.reveal.in:hover,.js .about-card.reveal.in:hover,.js .call-block.reveal.in:hover,
.svc:hover,.step:hover,.guar:hover,.city:hover,.rev-card:hover,.about-card:hover,.call-block:hover,.stat:hover{transform:translateY(-5px);border-color:rgba(236,207,160,.26);box-shadow:0 20px 50px rgba(0,0,0,.42),0 0 28px rgba(212,175,106,.09)}
.svc::after,.step::after,.guar::after,.city::after,.rev-card::after,.stat::after,.about-card::after,.call-block::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;background:linear-gradient(115deg,transparent 34%,rgba(236,207,160,.12) 50%,transparent 66%);background-size:260% 100%;background-position:160% 0;transition:opacity .45s}
.svc:hover::after,.step:hover::after,.guar:hover::after,.city:hover::after,.rev-card:hover::after,.stat:hover::after,.about-card:hover::after,.call-block:hover::after{opacity:1;animation:sweepX 1.7s ease-in-out}
.svc svg,.guar .ico,.c-ico,.step .n{animation:floatY 5.2s ease-in-out infinite}
.svc:nth-child(2n) svg,.guar:nth-child(2n) .ico,.c-line:nth-child(2n) .c-ico,.step:nth-child(2n) .n{animation-delay:-1.4s}
.svc:nth-child(3n) svg,.guar:nth-child(3n) .ico,.c-line:nth-child(3n) .c-ico,.step:nth-child(3n) .n{animation-delay:-2.7s}
.c-line:hover .c-ico{animation-play-state:paused}

/* заголовки секций: золотые линии «прорастают» */
.sec-head h2::before,.sec-head h2::after{transform:translateY(-50%) scaleX(0);opacity:0;transition:transform .95s cubic-bezier(.22,.61,.36,1),opacity .7s}
.sec-head.in h2::before,.sec-head.in h2::after{transform:translateY(-50%) scaleX(1);opacity:.75}
.sec-head h2{text-shadow:0 6px 26px rgba(0,0,0,.5),0 0 46px rgba(212,175,106,.18)}

/* кнопки: блик, отклик, свечение */
.btn{transition:transform .42s cubic-bezier(.22,.61,.36,1),box-shadow .42s,filter .42s,background .42s,color .42s}
.btn:hover{transform:translateY(-2px)}
.btn:active{transform:translateY(-1px) scale(.985)}
.btn-solid{overflow:hidden}
.btn-solid::before{content:"";position:absolute;top:0;left:-40%;width:45%;height:100%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.6),transparent);animation:shineMove 3.9s ease-in-out infinite;pointer-events:none;z-index:1}
.btn-solid:hover::before{animation-duration:1.3s}
.btn-line{overflow:hidden}
.btn-line::before{content:"";position:absolute;inset:0;background:linear-gradient(120deg,rgba(236,207,160,.18),transparent 55%);opacity:0;transition:opacity .45s}
.btn-line:hover::before{opacity:1}
.c-action,.soc,.car-dot,.lb-nav,.menu a,.svc,.step,.guar,.city,.rev-card,.stat,.c-line,.btn{position:relative;overflow:hidden}
.ripple-el{position:absolute;border-radius:50%;pointer-events:none;z-index:4;background:radial-gradient(circle,rgba(255,255,255,.55),rgba(255,255,255,0) 70%);transform:scale(0);animation:rippleGo .8s cubic-bezier(.2,.6,.3,1) forwards}
.btn-solid>.ripple-el,.c-action.c-call>.ripple-el,.soc>.ripple-el,.car-dot.active>.ripple-el{background:radial-gradient(circle,rgba(23,18,11,.38),rgba(23,18,11,0) 70%)}
.c-action:hover{transform:translateY(-4px) scale(1.015)}
.soc:hover{transform:translateY(-5px) rotate(6deg) scale(1.06)}
.car-dot:hover{transform:scale(1.3)}
.car-nav{transition:background .35s,transform .35s,box-shadow .35s}
.car-nav:hover{transform:translateY(-50%) scale(1.12)}
.lb-nav:hover{transform:scale(1.12)}
.lb-close:hover{transform:rotate(90deg) scale(1.06)}
.lb-close{overflow:hidden}
.c-line:hover{transform:translateX(8px)}

/* подчёркивание «прорастает» у ссылок */
.c-line a.val,.section-note a,footer a,.cookie-bar a{background-image:linear-gradient(90deg,var(--gold-soft),var(--gold));background-repeat:no-repeat;background-size:0 1px;background-position:0 100%;transition:background-size .45s,color .3s}
.c-line a.val:hover,.section-note a:hover,footer a:hover,.cookie-bar a:hover{background-size:100% 1px;color:var(--gold-soft)}

/* главный экран, цифры, подсказки */
#heroTitle{text-shadow:0 8px 42px rgba(0,0,0,.62),0 0 80px rgba(212,175,106,.16)}
#heroTitle.split .w{display:inline-block;opacity:0;animation:wordUp .72s cubic-bezier(.22,1,.36,1) forwards}
#heroTitle.split-done .w{opacity:1!important;animation:none!important}
.stat .num{animation:numGlow 3.6s ease-in-out infinite}
.stat:hover .num{transform:scale(1.06)}
.swipe-hint,.scroll-cue{animation:hintPulse 2s ease-in-out infinite}
.about-card .avatar{animation:floatY 6s ease-in-out infinite}
.empty{animation:driftGlow 3s ease-in-out infinite}
.city .city-name{background:linear-gradient(120deg,#fff 18%,var(--gold-soft) 55%,#fff 92%);background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:sweepX 7s linear infinite}
.call-block .cb-num{background:linear-gradient(120deg,#fff 8%,var(--gold-soft) 55%,#fff 95%);background-size:230% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:sweepX 7.5s linear infinite}
.cookie-bar .btn{animation:pulseGold 3.4s ease-in-out infinite}
.cookie-bar.show{animation:rvUp .6s cubic-bezier(.22,.61,.36,1)}
.lightbox.open .lb-stage img{animation:rvZ .5s cubic-bezier(.22,.61,.36,1)}
.menu.open li{animation:rvR .5s cubic-bezier(.22,.61,.36,1) both}
.menu.open li:nth-child(1){animation-delay:.02s}.menu.open li:nth-child(2){animation-delay:.06s}.menu.open li:nth-child(3){animation-delay:.1s}
.menu.open li:nth-child(4){animation-delay:.14s}.menu.open li:nth-child(5){animation-delay:.18s}.menu.open li:nth-child(6){animation-delay:.22s}
.menu.open li:nth-child(7){animation-delay:.26s}.menu.open li:nth-child(8){animation-delay:.3s}.menu.open li:nth-child(9){animation-delay:.34s}
.ost-safe-anim .spark,.ost-safe-anim #cursorGlow{display:none!important}.ost-safe-anim .panel .bg{transform:none!important}.ost-safe-anim *{scroll-behavior:auto!important}.ost-safe-anim .svc,.ost-safe-anim .step,.ost-safe-anim .guar,.ost-safe-anim .city,.ost-safe-anim .rev-card,.ost-safe-anim .about-card,.ost-safe-anim .call-block,.ost-safe-anim .stat{transition:opacity .42s ease,transform .42s ease,box-shadow .42s ease,border-color .42s ease}
/* ====== усиленные анимации ====== */
@keyframes h2sweep{0%{background-position:180% 0}100%{background-position:-180% 0}}
@keyframes starShine{0%{background-position:190% 0}100%{background-position:-190% 0}}
@keyframes logoPop{0%{opacity:0;transform:scale(.72) translateY(-10px)}60%{opacity:1;transform:scale(1.07)}100%{opacity:1;transform:none}}
@keyframes headerDown{from{transform:translateY(-104%)}to{transform:none}}
@keyframes sparkFly{0%{transform:translate(0,0) scale(1);opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(.15);opacity:0}}
@keyframes slideIn{from{opacity:0;transform:translateY(34px) scale(.96)}to{opacity:1;transform:none}}
@keyframes navGlow{0%,100%{box-shadow:0 0 0 0 rgba(212,175,106,0)}50%{box-shadow:0 0 18px 2px rgba(212,175,106,.35)}}
header{animation:headerDown .75s cubic-bezier(.22,.61,.36,1) both}
.brand-ava-w{animation:logoPop .95s cubic-bezier(.34,1.56,.64,1) .1s both}
.brand-ava-w::before{animation:ringPulse 3.6s ease-in-out infinite,ringSpin 14s linear infinite}
.eyebrow,.sec-head .kicker,.about-body .kicker,.contact-info .kicker,.consult .kicker,.carousel .kicker{background:linear-gradient(90deg,rgba(236,207,160,.85),#fff 50%,rgba(236,207,160,.85));background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:h2sweep 5.5s linear infinite}
.sec-head h2,.about-body h2,.contact-info h2,h2.k{background-image:linear-gradient(100deg,#faf3e6 0%,#faf3e6 36%,#eccfa0 50%,#faf3e6 64%,#faf3e6 100%);background-size:230% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:h2sweep 8s linear infinite}
.cta h2.shimmer,h1 em.shimmer{background-image:linear-gradient(90deg,#eccfa0,#fff 35%,#eccfa0 70%,#eccfa0 100%);background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:h2sweep 4.5s linear infinite}
.rev-stars{background:linear-gradient(90deg,var(--gold-soft),#fff 50%,var(--gold-soft));background-size:200% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:starShine 3.4s linear infinite}
[data-watermark]::before{animation:driftGlow 7s ease-in-out infinite}
.menu a:hover{transform:translateY(-2px);text-shadow:0 0 16px rgba(236,207,160,.55)}
.menu a.active{animation:navGlow 3.4s ease-in-out infinite;border-radius:8px}
.car-slide.pop,.rev-card.pop{animation:slideIn .85s cubic-bezier(.22,.61,.36,1) both}
.spark{position:fixed;width:7px;height:7px;border-radius:50%;pointer-events:none;z-index:9998;background:radial-gradient(circle,#fff,rgba(236,207,160,.95) 40%,transparent 72%);box-shadow:0 0 12px rgba(236,207,160,.95);animation:sparkFly .75s cubic-bezier(.2,.6,.3,1) forwards}
.cta .btn-solid,.cookie-bar .btn{animation:pulseGold 3.2s ease-in-out infinite}
.footer,.flogo{animation:none}
footer .flogo{background:linear-gradient(100deg,#fff 20%,var(--gold-soft) 55%,#fff 90%);background-size:220% auto;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:h2sweep 7s linear infinite}
.svc h3,.step h3,.guar h3{transition:text-shadow .4s}
.svc:hover h3,.step:hover h3,.guar:hover h3{text-shadow:0 0 22px rgba(236,207,160,.5)}
/* ====== плавность и полировка ====== */
.js .rv{transition:opacity 1.15s cubic-bezier(.16,1,.3,1),transform 1.15s cubic-bezier(.16,1,.3,1),filter 1.15s cubic-bezier(.16,1,.3,1)}
.js .reveal{transition:opacity 1.15s cubic-bezier(.16,1,.3,1),transform 1.15s cubic-bezier(.16,1,.3,1),filter 1.15s cubic-bezier(.16,1,.3,1)}
.rev-ava-w{position:relative;display:inline-flex;width:50px;height:50px;flex-shrink:0}
.rev-ava-w::after{content:"";position:absolute;inset:-4px;border-radius:50%;border:1px solid rgba(236,207,160,.35);opacity:.55;animation:ringPulse 4s ease-in-out infinite}
.rev-ava-txt{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;border-radius:50%;border:1.5px solid rgba(236,207,160,.6);background:linear-gradient(135deg,rgba(212,175,106,.3),rgba(14,12,9,.92));color:var(--gold-soft);font-family:var(--serif);font-size:23px;font-weight:600;box-shadow:0 0 0 4px rgba(212,175,106,.1),0 0 16px rgba(212,175,106,.3)}
.rev-ava{position:absolute;inset:0;z-index:1}
.rev-photo{margin-top:14px;border-radius:var(--r-md);overflow:hidden;border:1px solid rgba(255,255,255,.08);box-shadow:var(--shadow-md)}
.rev-photo img{width:100%;height:180px;object-fit:cover;transition:transform .8s cubic-bezier(.16,1,.3,1)}
.rev-photo:hover img{transform:scale(1.07)}
.img-fade{opacity:0}
.img-ready{opacity:1;transition:opacity 1s cubic-bezier(.16,1,.3,1)}

.car-slide{transition:transform .7s cubic-bezier(.16,1,.3,1),box-shadow .7s,border-color .7s}
.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat{transition:transform .7s cubic-bezier(.16,1,.3,1),box-shadow .7s,border-color .7s,background .7s}
.btn{transition:transform .55s cubic-bezier(.16,1,.3,1),box-shadow .55s,filter .55s,background .55s,color .55s}
.c-action,.soc,.car-dot,.car-nav,.lb-nav,.lb-close,.menu a{transition:transform .5s cubic-bezier(.16,1,.3,1),background .5s,color .5s,box-shadow .5s,border-color .5s}
.stat::before{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;background:radial-gradient(circle at 50% -10%,rgba(236,207,160,.16),transparent 62%);transition:opacity .7s}
.stat:hover::before{opacity:1}
.city::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;background:radial-gradient(circle at 50% 120%,rgba(212,175,106,.18),transparent 62%);transition:opacity .7s}
.city:hover::after{opacity:1}
.panel--dark .bg::before{content:"";position:absolute;inset:0;pointer-events:none;background:radial-gradient(900px 420px at 50% -12%,rgba(212,175,106,.13),transparent 70%)}
.about-card .avatar,.call-block{transition:transform .8s cubic-bezier(.16,1,.3,1),box-shadow .8s,border-color .8s}
.about-card:hover .avatar{transform:translateY(-6px) scale(1.03)}
.sec-head h2,.about-body h2,.contact-info h2,h2.k{transition:letter-spacing .8s cubic-bezier(.16,1,.3,1)}
.sec-head.in h2{letter-spacing:.6px}
.car-track{scroll-behavior:smooth}
.car-slide img,.rev-photo img,.avatar img{transition:transform .9s cubic-bezier(.16,1,.3,1),opacity 1s cubic-bezier(.16,1,.3,1)}
.svc svg,.guar .ico,.c-ico{transition:transform .7s cubic-bezier(.16,1,.3,1),filter .7s,box-shadow .7s}
/* ====== финальные штрихи плавности ====== */
a{transition:color .45s cubic-bezier(.16,1,.3,1),opacity .45s cubic-bezier(.16,1,.3,1)}
img{transition:opacity 1s cubic-bezier(.16,1,.3,1),transform .95s cubic-bezier(.16,1,.3,1)}
.car-nav{animation:navGlow 3.8s ease-in-out infinite}
.gold-divider i{transition:transform 1.1s cubic-bezier(.16,1,.3,1),opacity 1.1s}
.soc,.c-action,.car-dot,.lb-nav,.lb-close{will-change:transform}
.panel .content{transition:transform .6s cubic-bezier(.16,1,.3,1)}
.swipe-hint,.scroll-cue{transition:opacity .6s ease}
.rev-head{transition:gap .5s cubic-bezier(.16,1,.3,1)}
.rev-card:hover .rev-head{gap:18px}
.step:hover .n,.stat:hover .num{transition:transform .8s cubic-bezier(.16,1,.3,1)}
.svc:hover h3,.step:hover h3,.guar:hover h3,.city:hover .city-name{color:#fff}
/* ====== стрелки карусели по бокам ====== */
.carousel{position:relative}
.car-nav{position:absolute;top:50%;left:-18px;transform:translateY(-50%);overflow:hidden;width:54px;height:54px;border-radius:50%;background:rgba(18,15,11,.72);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border:1px solid rgba(236,207,160,.3);color:var(--gold-soft);font-size:20px;line-height:1;display:flex;align-items:center;justify-content:center;box-shadow:0 16px 36px rgba(0,0,0,.5);z-index:6;transition:background .45s cubic-bezier(.16,1,.3,1),color .45s,border-color .45s,transform .45s cubic-bezier(.16,1,.3,1),opacity .45s}
.car-next{left:auto;right:-18px}
.car-nav:hover{background:var(--gold);border-color:var(--gold);color:#17120b;transform:translateY(-50%) scale(1.07)}
.car-nav:active{transform:translateY(-50%) scale(.94)}
.car-nav.is-off{opacity:.28;pointer-events:none}
.car-track{scroll-padding:0 8px}
@media(max-width:1200px){.car-nav{left:-8px}.car-next{left:auto;right:-8px}}
@media(max-width:860px){.car-nav{display:flex;left:0;width:44px;height:44px;font-size:17px}.car-next{left:auto;right:0}.car-track{padding-left:6px;padding-right:6px}}
@media(max-width:520px){.car-nav{width:38px;height:38px;font-size:15px;background:rgba(18,15,11,.82)}.rev-track,.car-track{padding-left:2px;padding-right:2px}}

/* ====== сдержанные, «не-иишные» кнопки ====== */
.btn{border-radius:11px;letter-spacing:1px;font-size:12.5px;font-weight:700;padding:15px 28px;min-height:48px;transition:transform .5s cubic-bezier(.16,1,.3,1),box-shadow .5s,background .5s,border-color .5s,color .5s}
.btn-solid{background:linear-gradient(180deg,#e7d2a7 0%,#d4af6a 62%,#c09a53 100%);color:#1b1509;box-shadow:0 10px 26px rgba(0,0,0,.34),inset 0 1px 0 rgba(255,255,255,.34);animation:btnGlow 3.6s ease-in-out infinite}
.btn-solid:hover{transform:translateY(-2px);box-shadow:0 16px 34px rgba(0,0,0,.42),inset 0 1px 0 rgba(255,255,255,.42);filter:none}
.btn-solid:active{transform:translateY(0);box-shadow:0 6px 16px rgba(0,0,0,.34),inset 0 1px 0 rgba(255,255,255,.3)}
.btn-solid::before{display:none}
.btn-line{border:1px solid rgba(236,207,160,.32);background:rgba(255,255,255,.025);color:#fff}
.btn-line:hover{background:rgba(236,207,160,.1);border-color:rgba(236,207,160,.55);transform:translateY(-2px);box-shadow:0 12px 30px rgba(0,0,0,.34)}
.btn::after{background:linear-gradient(120deg,transparent,rgba(255,255,255,.22),transparent)}
.c-action{border-radius:11px;letter-spacing:.3px;font-weight:700}
.c-action.c-call{background:linear-gradient(180deg,#e7d2a7,#d4af6a 62%,#c09a53);color:#1b1509;box-shadow:0 10px 26px rgba(0,0,0,.3),inset 0 1px 0 rgba(255,255,255,.3)}
.c-action.c-call:hover{filter:none;transform:translateY(-2px);box-shadow:0 16px 34px rgba(0,0,0,.4)}
.c-action.c-tg{background:rgba(64,169,242,.09);border:1px solid rgba(64,169,242,.3)}
.c-action.c-tg:hover{background:rgba(64,169,242,.17);transform:translateY(-2px)}
.c-action.c-max{background:rgba(177,88,252,.09);border:1px solid rgba(177,88,252,.3)}
.c-action.c-max:hover{background:rgba(177,88,252,.17);transform:translateY(-2px)}
.cta .btn-solid,.cookie-bar .btn{animation:pulseGold 3.2s ease-in-out infinite}
.menu a.active{animation:navGlow 3.4s ease-in-out infinite;color:var(--gold-soft)}
.stat .num{animation:numGlow 3.6s ease-in-out infinite;filter:drop-shadow(0 6px 18px rgba(212,175,106,.28))}
.stat:hover .num{filter:drop-shadow(0 8px 24px rgba(236,207,160,.45))}
.empty{animation:driftGlow 3s ease-in-out infinite}.swipe-hint{animation:hintPulse 1.8s ease-in-out infinite}.scroll-cue{animation:fadeInUp 1s ease .8s both}.car-nav{animation:navGlow 3.8s ease-in-out infinite}
.brand-ava-w::before{animation:ringPulse 5s ease-in-out infinite}
.rev-ava-w::after{animation:ringPulse 5.5s ease-in-out infinite}
.soc{background:rgba(255,255,255,.03)}
.soc:hover{background:var(--gold);color:#17120b;transform:translateY(-3px);box-shadow:0 12px 28px rgba(0,0,0,.35)}
.car-dot{background:rgba(255,255,255,.18)}
.car-dot.active{background:var(--gold);box-shadow:none}

/* ====== меньше «картона»: глубина вместо рамок ====== */
.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat{border-color:rgba(255,255,255,.055);background:linear-gradient(180deg,rgba(255,255,255,.05),rgba(255,255,255,.018));box-shadow:inset 0 1px 0 rgba(255,255,255,.05),0 22px 48px -26px rgba(0,0,0,.75)}
.svc:hover,.step:hover,.guar:hover,.city:hover,.rev-card:hover,.about-card:hover,.call-block:hover,.stat:hover{background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.025));box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 30px 62px -24px rgba(0,0,0,.8),0 0 42px rgba(212,175,106,.1)}
.svc::before,.guar::before,.city::before,.step::before{background:linear-gradient(90deg,transparent,rgba(236,207,160,.55),transparent)}
.sec-head p,.about-body p,.city p,.svc p,.step p,.guar p{color:#bdb2a0}
h2.k,.sec-head h2,.about-body h2,.contact-info h2{text-shadow:0 4px 20px rgba(0,0,0,.5)}
.panel .bg::after{background:linear-gradient(to right,rgba(10,8,6,.93) 18%,rgba(10,8,6,.62) 58%,rgba(10,8,6,.8))}

/* ====== полная адаптация ====== */
*{min-width:0}
html,body{max-width:100%;overflow-x:hidden}
img,svg,video,iframe{max-width:100%}
.wrap{padding:0 clamp(14px,3.4vw,20px)}
@media(min-width:1600px){.wrap{max-width:1260px}.menu{right:max(24px,calc((100vw - 1300px)/2))}}
@media(max-width:1200px){.car-slide img{height:280px}}
@media(max-width:1024px){
 .about{gap:44px}.contact-grid{gap:40px}.panel{padding:126px 0}
 .stats{gap:20px}.svc-grid,.steps{gap:18px}.guar-grid,.city-grid{gap:18px}
}
@media(max-width:900px){
 .svc-grid{grid-template-columns:1fr 1fr}.guar-grid{grid-template-columns:1fr 1fr}
 .city-grid{grid-template-columns:1fr 1fr}.car-slide{width:min(74vw,420px)}
}
@media(max-width:860px){
 .about-card{padding:38px 26px}.call-block{padding:38px 24px}
 .rev-card{width:88vw}.car-slide{width:80vw}
 .panel{padding:112px 0}
 .sec-head{margin-bottom:40px}
 .menu.open li a{padding:12px 6px}
}
@media(max-width:640px){
 .stats{grid-template-columns:1fr 1fr;gap:14px}.stat{padding:24px 12px}
 .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:1fr}
 .features{grid-template-columns:1fr}
 .panel{padding:96px 0 64px}
 h1{font-size:clamp(28px,8.4vw,40px)}
 .sub{font-size:15px;margin:16px 0 24px}
 .btn{padding:14px 20px;font-size:12px}
 .btn-row{gap:10px}
 .car-slide{width:84vw}.car-slide img{height:230px}
 .rev-card{width:90vw;padding:18px}.rev-text{font-size:13px}
 .video-box{height:210px}
 .consult .phone{font-size:clamp(24px,7.4vw,32px)}
 .call-block .cb-num{font-size:clamp(20px,6.4vw,26px)}
 .city{padding:30px 22px}.stat .num{font-size:42px}
  .cookie-bar{flex-direction:column;align-items:stretch;gap:12px;bottom:calc(10px + env(safe-area-inset-bottom))}
 .cookie-bar .btn{width:100%}
 .lb-stage{height:calc(100vh - 132px)}.lb-stage img{max-width:96%;border-radius:16px}
 .lb-bar{gap:14px}
}
@media(max-width:420px){
 .wrap{padding:0 14px}
 .logo .brand-txt .name{font-size:19px}.logo .brand-txt .sub{font-size:9px;letter-spacing:1.1px}
 .brand-ava{width:40px;height:40px}
 .stats{grid-template-columns:1fr 1fr;gap:12px}
 .car-slide{width:88vw}.car-slide img{height:200px}
 .rev-card{width:92vw;padding:15px}.rev-head{gap:10px}
 .rev-ava-w{width:44px;height:44px}.rev-ava-txt{font-size:20px}
 .video-box{height:180px}
 .city .city-name{font-size:24px}
 .step{padding:26px 20px}.svc{padding:28px 22px}.guar{padding:28px 20px}
 .menu{padding:10px 18px calc(16px + env(safe-area-inset-bottom))}
 .menu a{font-size:17px;padding:11px 6px}
 .footer{padding:40px 16px 48px}
}
@media(max-width:340px){
 .car-slide{width:90vw}.car-slide img{height:180px}
 h1{font-size:26px}.btn{font-size:11px;letter-spacing:.6px}
 .stat .num{font-size:36px}
}
@media(orientation:landscape) and (max-height:560px){
 .panel{min-height:auto;padding:96px 0 56px}
 .menu{max-height:88vh}
 .lb-stage{height:calc(100vh - 96px)}
}
@media(hover:none){
 .svc,.step,.guar,.city,.rev-card,.stat,.about-card,.call-block{transform:none!important}
 .btn,.c-action,.soc,.car-dot,.car-nav,.lb-nav,.lb-close{min-height:44px}
 .car-nav{display:flex}
 .menu a{min-height:48px}
}
@media print{
 .menu,header,.cookie-bar,.car-nav,#goldParticles,#cursorGlow,.grain,.orb{display:none!important}
 body{background:#fff;color:#000}
}
/* Мягкий режим при «уменьшенном движении» в системе: анимации не выключаются полностью,
   а становятся спокойными (только прозрачность + короткие переходы). */
/* ====== изящные кнопки (без «кирпича») ====== */
.btn{font-family:var(--sans);font-size:11.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;
 padding:13px 30px;min-height:46px;border-radius:9px;border:1px solid transparent;
 transition:transform .5s cubic-bezier(.16,1,.3,1),background .45s,border-color .45s,color .45s,box-shadow .45s}
.btn-solid{background:linear-gradient(180deg,#ecd9b2 0%,#d8b473 55%,#c69f5a 100%);color:#151006;
 border-color:rgba(255,255,255,.16);box-shadow:inset 0 1px 0 rgba(255,255,255,.45),0 6px 18px -8px rgba(0,0,0,.7)}
.btn-solid:hover{background:linear-gradient(180deg,#f3e2c0 0%,#e0bd7f 55%,#cfa763 100%);transform:translateY(-1px);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 10px 24px -10px rgba(0,0,0,.75)}
.btn-solid:active{transform:translateY(0);box-shadow:inset 0 1px 0 rgba(255,255,255,.4),0 4px 12px -6px rgba(0,0,0,.7)}
.btn-line{border-color:rgba(236,207,160,.28);background:transparent;color:#f3e9d8}
.btn-line:hover{border-color:rgba(236,207,160,.6);background:rgba(236,207,160,.07);color:#fff;transform:translateY(-1px);box-shadow:none}
.btn::after{display:none}
.btn .ripple-el{opacity:.5}
.c-action{border-radius:9px;font-size:13.5px;font-weight:600;letter-spacing:.02em;border:1px solid transparent}
.c-action.c-call{background:linear-gradient(180deg,#ecd9b2,#d8b473 55%,#c69f5a);color:#151006;border-color:rgba(255,255,255,.16);box-shadow:inset 0 1px 0 rgba(255,255,255,.42),0 6px 18px -10px rgba(0,0,0,.7)}
.c-action.c-call:hover{transform:translateY(-1px);filter:none;box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 10px 24px -10px rgba(0,0,0,.75)}
.c-action.c-tg{background:rgba(64,169,242,.07);border-color:rgba(64,169,242,.26)}
.c-action.c-tg:hover{background:rgba(64,169,242,.14);transform:translateY(-1px)}
.c-action.c-max{background:rgba(177,88,252,.07);border-color:rgba(177,88,252,.26)}
.c-action.c-max:hover{background:rgba(177,88,252,.14);transform:translateY(-1px)}
.cookie-bar .btn{padding:12px 26px;min-height:42px}

.section-rail{position:fixed;right:18px;top:50%;transform:translateY(-50%);z-index:150;display:flex;flex-direction:column;gap:10px;padding:10px 8px;border:1px solid rgba(236,207,160,.12);background:rgba(12,10,7,.45);border-radius:999px}.section-rail a{width:7px;height:7px;border-radius:50%;background:#756852;border:1px solid rgba(236,207,160,.35);transition:transform .25s,background .25s}.section-rail a:hover{transform:scale(1.5);background:#ecd09c}.section-rail a.active{background:#ecd09c;box-shadow:0 0 10px rgba(236,207,160,.35)}@media(max-width:900px){.section-rail{display:none}}
@media(prefers-reduced-motion:reduce){.section-rail a{transition:none!important}.panel--hero .bg::before{animation:none!important}}
.site-breadcrumbs{padding:0 0 12px;background:#0c0a07}.site-breadcrumbs .wrap{display:flex;gap:8px;color:#827767;font-size:11px}.site-breadcrumbs a:hover{color:#ecd09c}.site-breadcrumbs span:nth-child(2){color:#c69f5a}

/* ====== золотые разделители (везде) ====== */
.gold-divider{position:relative;display:flex;align-items:center;justify-content:center;gap:16px;padding:26px 0}
.gold-divider i{position:relative;overflow:hidden;display:inline-block;width:clamp(70px,13vw,150px);height:1px;
 background:linear-gradient(90deg,transparent,rgba(212,175,106,.7));opacity:1}
.gold-divider i:last-child{background:linear-gradient(90deg,rgba(212,175,106,.7),transparent)}
.gold-divider i::after{content:"";position:absolute;top:0;left:-35%;width:35%;height:100%;
 background:linear-gradient(90deg,transparent,rgba(255,246,230,.95),transparent);animation:divShine 5.5s ease-in-out infinite}
.gold-divider i:last-child::after{left:auto;right:-35%;animation-direction:reverse}
.gold-divider b{width:8px;height:8px;transform:rotate(45deg);background:linear-gradient(135deg,#f2e0ba,#c69f5a);
 box-shadow:0 0 14px rgba(236,207,160,.45);animation:divPulse 4s ease-in-out infinite}
@keyframes divShine{0%{transform:translateX(0);opacity:0}18%{opacity:.9}82%{opacity:.9}100%{transform:translateX(420%);opacity:0}}
@keyframes divPulse{0%,100%{opacity:.7;transform:rotate(45deg) scale(1)}50%{opacity:1;transform:rotate(45deg) scale(1.22)}}
.js .gold-divider.rv{opacity:0;transform:translateY(10px);transition:opacity .9s cubic-bezier(.16,1,.3,1),transform .9s cubic-bezier(.16,1,.3,1)}
.js .gold-divider.rv.in{opacity:1;transform:none}

/* ====== производительность: только transform/opacity, без blur и тяжёлых теней ====== */
.js .reveal,.js .rv{filter:none!important;will-change:transform,opacity}
.js .reveal.in,.js .rv.in{will-change:auto}
.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat,
.car-slide,.rev-photo img,.svc svg,.guar .ico,.c-ico,.stat .num,.btn,.c-action,.soc,.car-dot,.car-nav,.lb-nav,.lb-close,
.c-line,.features li,.gold-divider,.sec-head h2,.menu a,.soc svg,.car-slide img{transition-property:transform,opacity,border-color,background-color,color}
.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat{box-shadow:inset 0 1px 0 rgba(255,255,255,.05),0 18px 40px -26px rgba(0,0,0,.8)}
.svc:hover,.step:hover,.guar:hover,.city:hover,.rev-card:hover,.about-card:hover,.call-block:hover,.stat:hover{
 transform:translateY(-8px);box-shadow:inset 0 1px 0 rgba(255,255,255,.06),0 22px 44px -24px rgba(0,0,0,.85)}
.car-slide{box-shadow:0 14px 30px -20px rgba(0,0,0,.85)}
.car-slide:hover{box-shadow:0 22px 44px -22px rgba(0,0,0,.9)}


/* Режимы анимаций из админки */
html.ost-anim-calm .orb{animation-duration:30s!important}html.ost-anim-calm .panel--hero .bg::before{animation-duration:30s!important}html.ost-anim-calm .spark{opacity:.72}
html.ost-anim-luxury .orb{animation-duration:12s!important}html.ost-anim-luxury .panel--hero .bg::before{animation-duration:15s!important}html.ost-anim-luxury .spark{filter:drop-shadow(0 0 10px rgba(236,207,160,.9))}

/* ====== анимации всегда включены; выключить можно только ?anim=0 ====== */
html.no-anim *,html.no-anim *::before,html.no-anim *::after{animation:none!important;transition-duration:.2s!important}
html.no-anim .js .rv,html.no-anim .js .reveal{opacity:1!important;transform:none!important}
html.no-anim .spark{display:none}

/* ====== большая форма заявки: отдельный блок под консультацией ====== */
.lead-panel{min-height:auto;padding-top:clamp(80px,9vw,125px);padding-bottom:clamp(80px,9vw,125px)}
.lead-panel .lead-bg{opacity:.18;filter:saturate(.75) contrast(1.05)}
.lead-content{width:100%}
.lead-shell{position:relative;display:grid;grid-template-columns:minmax(240px,.82fr) minmax(0,1.18fr);gap:clamp(30px,5vw,78px);align-items:center;width:min(980px,100%);margin:0 auto;padding:clamp(28px,4vw,48px);border:1px solid rgba(236,207,160,.2);border-radius:28px;background:linear-gradient(145deg,rgba(21,17,12,.92),rgba(10,9,7,.86));box-shadow:0 32px 90px -50px #000,inset 0 1px 0 rgba(255,255,255,.06);overflow:hidden}
.lead-shell::before{content:"";position:absolute;inset:-40%;background:radial-gradient(circle at 28% 35%,rgba(236,207,160,.1),transparent 26%),radial-gradient(circle at 85% 70%,rgba(163,124,63,.1),transparent 28%);animation:orbFloat 18s ease-in-out infinite alternate;pointer-events:none}
.lead-copy,.site-lead-form{position:relative;z-index:1}
.lead-copy .kicker{display:block;margin-bottom:13px}
.lead-copy h2{margin:0 0 12px}
.lead-copy p{margin:0;color:var(--muted);font-size:15px;line-height:1.75;max-width:430px}
.lead-accent{display:flex;align-items:center;gap:8px;margin-top:28px}
.lead-accent i{height:1px;width:48px;background:linear-gradient(90deg,transparent,var(--gold));opacity:.75}
.lead-accent i:last-child{background:linear-gradient(90deg,var(--gold),transparent)}
.lead-accent b{width:6px;height:6px;transform:rotate(45deg);background:var(--gold-soft);box-shadow:0 0 16px rgba(236,207,160,.45);animation:divPulse 3s ease-in-out infinite}
.site-lead-form{padding:22px;border:1px solid rgba(236,207,160,.13);border-radius:20px;background:rgba(0,0,0,.22);backdrop-filter:blur(9px)}
.lead-fields{display:grid;grid-template-columns:1fr 1fr;gap:13px}
.site-lead-form label{display:block}
.site-lead-form label span{display:block;margin:0 0 7px;color:var(--gold-soft);font:700 10px/1 system-ui;letter-spacing:1.4px;text-transform:uppercase}
.site-lead-form input,.site-lead-form textarea{width:100%;border:1px solid rgba(255,255,255,.1);border-radius:12px;background:rgba(255,255,255,.035);color:#fff;padding:13px 14px;font:14px var(--sans);outline:none;transition:border-color .35s,box-shadow .35s,background .35s,transform .35s}
.site-lead-form input:focus,.site-lead-form textarea:focus{border-color:rgba(236,207,160,.6);box-shadow:0 0 0 4px rgba(236,207,160,.08);background:rgba(255,255,255,.055);transform:translateY(-1px)}
.site-lead-form textarea{min-height:104px;resize:vertical}
.lead-wide{grid-column:1/-1}
.lead-submit{position:relative;overflow:hidden;width:100%;margin-top:15px;display:flex;justify-content:center;align-items:center;gap:9px}
.lead-submit.loading{pointer-events:none;opacity:.85}
.lead-spinner{display:none;width:14px;height:14px;border:2px solid rgba(23,16,9,.28);border-top-color:#171009;border-radius:50%;animation:spinLead .7s linear infinite}
.lead-submit.loading .lead-spinner{display:block}
.lead-note{margin:10px 0 0;text-align:center;color:#71685c;font:11px/1.45 var(--sans)}
.lead-result{min-height:20px;margin-top:8px;text-align:center;font:600 12px/1.45 var(--sans);color:var(--gold-soft)}
.lead-result.error{color:#e5a0a0}
.lead-hp{position:absolute;left:-10000px;top:auto;width:1px;height:1px;overflow:hidden}
@keyframes spinLead{to{transform:rotate(360deg)}}
@media(max-width:800px){.lead-shell{grid-template-columns:1fr;gap:26px}.lead-copy p{max-width:none}}
@media(max-width:560px){.lead-shell{padding:20px;border-radius:22px}.site-lead-form{padding:16px}.lead-fields{grid-template-columns:1fr}.lead-wide{grid-column:auto}.lead-panel{padding-top:65px;padding-bottom:65px}}
/* ====== Редизайн формы: лёгкая редакционная композиция ====== */
.lead-panel{padding-top:clamp(74px,8vw,112px)!important;padding-bottom:clamp(74px,8vw,112px)!important}
.lead-shell{width:min(1120px,100%);grid-template-columns:minmax(280px,.72fr) minmax(0,1.28fr);gap:clamp(36px,7vw,110px);padding:clamp(20px,2.5vw,34px) 0;border:0;border-radius:0;background:transparent;box-shadow:none;overflow:visible}
.lead-shell::before{display:none}.lead-copy{padding:10px 0 0 2px}.lead-copy h2{font-size:clamp(42px,5vw,68px);line-height:.98;letter-spacing:-.03em;font-weight:500;max-width:520px}.lead-copy p{font-size:16px;max-width:360px;line-height:1.8}.lead-copy .kicker{letter-spacing:.28em}
.site-lead-form{padding:0;border:0;border-radius:0;background:transparent;backdrop-filter:none}.lead-step{display:flex;align-items:center;gap:14px;margin:0 0 13px}.lead-step-next{margin-top:28px}.lead-step-no{font:600 10px/1 var(--sans);letter-spacing:.14em;color:var(--gold-soft);opacity:.8}.lead-step b{display:block;font:600 14px/1.2 var(--sans);color:#f5ecdd}.lead-step small{display:block;margin-top:4px;color:#7f766a;font:12px/1.4 var(--sans)}
.choice-grid{display:flex;flex-wrap:wrap;gap:8px}.choice{appearance:none;border:1px solid rgba(236,207,160,.17);background:rgba(255,255,255,.018);color:#cfc4b2;min-height:44px;padding:11px 15px;border-radius:999px;font:500 12px/1 var(--sans);letter-spacing:.02em;cursor:pointer;transition:color .28s,border-color .28s,background .28s,transform .28s}.choice:hover{border-color:rgba(236,207,160,.38);color:#fff;transform:translateY(-1px)}.choice.is-selected{background:rgba(214,177,105,.12);border-color:rgba(236,207,160,.62);color:#f6e8cc;box-shadow:0 8px 22px -18px rgba(236,207,160,.55)}
.lead-person-row{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:28px}.site-lead-form label span{font-size:9px;letter-spacing:.16em;color:#9c917f}.site-lead-form input,.site-lead-form textarea{border-radius:0;border-width:0 0 1px 0;border-color:rgba(236,207,160,.18)!important;background:transparent!important;padding:13px 2px;box-shadow:none!important;transform:none!important}.site-lead-form input:focus,.site-lead-form textarea:focus{border-color:rgba(236,207,160,.58)!important;background:transparent!important;box-shadow:none!important}.site-lead-form textarea{min-height:76px;resize:vertical}.lead-message{margin-top:20px}.lead-photo{margin-top:20px;padding:14px 0;border-top:1px solid rgba(236,207,160,.11);border-bottom:1px solid rgba(236,207,160,.11)}.lead-photo input{border:0!important;padding:8px 0 2px;font-size:12px}.lead-photo em{font-style:normal;color:#6f675d;font-weight:400;letter-spacing:0}.lead-photo small{display:block;color:#6f675d;font:11px/1.4 var(--sans);margin-top:4px}.lead-submit{margin-top:24px;border-radius:2px;min-height:50px}.lead-note{text-align:left;margin-top:11px}.lead-result{text-align:left}
@media(max-width:800px){.lead-shell{grid-template-columns:1fr;gap:34px;padding:0}.lead-copy{padding:0}.lead-copy h2{max-width:620px}.lead-copy p{max-width:560px}.lead-person-row{grid-template-columns:1fr}}
@media(max-width:560px){.choice-grid{gap:7px}.choice{min-height:42px;padding:10px 13px}.lead-copy h2{font-size:clamp(39px,13vw,56px)}.lead-step-next{margin-top:23px}.lead-person-row{gap:6px}.lead-panel{padding-top:62px!important;padding-bottom:62px!important}}
@media (hover:none),(pointer:coarse){
  .panel .bg{background-attachment:scroll!important}
  .svc:hover,.step:hover,.guar:hover,.city:hover,.rev-card:hover,.about-card:hover,.call-block:hover,.stat:hover{transform:none!important}
  .choice:hover{transform:none}
  .choice.is-selected{animation:choiceSettle .45s cubic-bezier(.16,1,.3,1)}
  .lead-step,.lead-person-row,.lead-message,.lead-photo,.lead-submit{animation:mobileRise .65s cubic-bezier(.16,1,.3,1) both}
  .lead-step-next{animation-delay:.06s}.lead-person-row{animation-delay:.1s}.lead-message{animation-delay:.14s}.lead-photo{animation-delay:.18s}.lead-submit{animation-delay:.22s}
}
@keyframes mobileRise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes choiceSettle{0%{transform:translateY(0) scale(.98)}65%{transform:translateY(-1px) scale(1.02)}100%{transform:translateY(-1px) scale(1)}}
@media (prefers-reduced-motion:reduce){html,html *{scroll-behavior:auto!important}.js .reveal{opacity:1!important;transform:none!important;filter:none!important}.panel .bg,.orb,.grain{animation:none!important}.choice,.btn{transition:none!important}}
@media(max-width:800px){.grain{opacity:.14}.panel{contain:paint}.panel--hero,.stats,.about,.services,.process,.guarantees,.cities,.consult,.lead-panel,.works,.reviews{content-visibility:auto;contain-intrinsic-size:720px}}
/* ====== компактный разделитель и мягкие стыки секций ====== */
.panel + .panel{margin-top:0}
.gold-divider{position:relative;z-index:3;display:flex;align-items:center;justify-content:center;gap:9px;
 height:1px;padding:0;margin:0;overflow:visible;pointer-events:none}
.gold-divider i{width:clamp(34px,5.6vw,78px);height:1px;opacity:.85}
.gold-divider b{width:5px;height:5px;box-shadow:0 0 10px rgba(236,207,160,.5)}
@media(max-width:640px){.gold-divider i{width:clamp(26px,9vw,54px)}}
.panel::before,.panel::after{content:"";position:absolute;left:0;right:0;pointer-events:none;z-index:1;height:clamp(46px,7vw,96px)}
.panel::before{top:0;background:linear-gradient(180deg,rgba(12,10,7,.92),rgba(12,10,7,0))}
.panel::after{bottom:0;background:linear-gradient(0deg,rgba(12,10,7,.92),rgba(12,10,7,0))}
.panel--hero::before{height:clamp(70px,11vw,150px);background:linear-gradient(180deg,rgba(10,8,6,.88),rgba(10,8,6,0))}
.panel .bg::after{background:linear-gradient(to right,rgba(10,8,6,.9) 18%,rgba(10,8,6,.56) 58%,rgba(10,8,6,.74))}
/* ====== кнопки: спокойный премиум (без «иишности», кирпича и картона) ====== */
.btn{font-family:var(--sans);font-size:11px;font-weight:500;letter-spacing:.09em;text-transform:uppercase;
 padding:13px 26px;min-height:44px;border-radius:6px;border:1px solid transparent;background:none;
 transition:background .45s cubic-bezier(.16,1,.3,1),border-color .45s,color .45s,transform .45s cubic-bezier(.16,1,.3,1),box-shadow .45s}
.btn-solid{background:linear-gradient(180deg,#d8b677 0%,#c9a260 100%);color:#14100a;border-color:rgba(255,255,255,.14);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.3),0 8px 20px -14px rgba(0,0,0,.8)}
.btn-solid:hover{background:linear-gradient(180deg,#e0bf82 0%,#d0aa68 100%);transform:translateY(-1px);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.36),0 12px 26px -16px rgba(0,0,0,.85)}
.btn-solid:active{transform:translateY(0);background:linear-gradient(180deg,#cfa96a,#c19b58)}
.btn-line{background:rgba(255,255,255,.015);border-color:rgba(236,207,160,.22);color:#e9dfca}
.btn-line:hover{border-color:rgba(236,207,160,.46);background:rgba(236,207,160,.055);color:#fff;transform:translateY(-1px);box-shadow:none}
.btn-line:active{transform:translateY(0)}
.btn::after{display:none}
.btn .ripple-el{opacity:.35}
.c-action{font-size:13px;font-weight:500;letter-spacing:.02em;border-radius:6px;border:1px solid transparent}
.c-action.c-call{background:linear-gradient(180deg,#d8b677,#c9a260);color:#14100a;border-color:rgba(255,255,255,.14);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.28),0 8px 20px -14px rgba(0,0,0,.8)}
.c-action.c-call:hover{background:linear-gradient(180deg,#e0bf82,#d0aa68);transform:translateY(-1px);filter:none;box-shadow:inset 0 1px 0 rgba(255,255,255,.34),0 12px 26px -16px rgba(0,0,0,.85)}
.c-action.c-tg{background:rgba(64,169,242,.06);border-color:rgba(64,169,242,.22);color:#9ccdf5}
.c-action.c-tg:hover{background:rgba(64,169,242,.12);border-color:rgba(64,169,242,.34);transform:translateY(-1px)}
.c-action.c-max{background:rgba(177,88,252,.06);border-color:rgba(177,88,252,.22);color:#d3b0f7}
.c-action.c-max:hover{background:rgba(177,88,252,.12);border-color:rgba(177,88,252,.34);transform:translateY(-1px)}
.cookie-bar .btn{padding:11px 22px;min-height:40px}
.btn-row{gap:14px}
@media(max-width:520px){.btn{font-size:10.5px;letter-spacing:.06em;padding:13px 18px}}

/* Форма заявки — открытая редакционная композиция, без «карточного кирпича». */
.lead-panel{background:transparent!important}.lead-panel .lead-bg{opacity:.045!important;filter:none!important}
.lead-shell{position:relative;border:0!important;background:transparent!important;box-shadow:none!important;border-radius:0!important;padding:clamp(20px,3vw,42px) 0!important}
.lead-shell::after{content:"";position:absolute;left:calc(28% + 8px);top:10%;bottom:10%;width:1px;background:linear-gradient(180deg,transparent,rgba(236,207,160,.16) 18%,rgba(236,207,160,.08) 82%,transparent);pointer-events:none}
.site-lead-form{position:relative}.site-lead-form input,.site-lead-form textarea{background:rgba(255,255,255,.018)!important;border-color:rgba(236,207,160,.12)!important}.site-lead-form input:focus,.site-lead-form textarea:focus{background:rgba(255,255,255,.035)!important;border-color:rgba(236,207,160,.38)!important;box-shadow:0 0 0 3px rgba(236,207,160,.035)!important}
.choice{will-change:transform}.choice.is-selected{transform:translateY(-1px)}
@media(max-width:800px){.lead-shell::after{display:none}.lead-shell{padding:0!important}.lead-copy{padding-bottom:8px}}
</style>
<style id="ostLuxuryEnhancements">
.panel .bg{background-size:cover;background-position:center center;background-repeat:no-repeat;transform:none!important}
.panel .bg::before{transform:none!important}
.lead-panel .lead-bg{opacity:.34!important;filter:saturate(.9) contrast(1.04);background-position:center!important}
.lead-panel .lead-bg::after{background:linear-gradient(90deg,rgba(8,7,5,.94) 0%,rgba(8,7,5,.68) 48%,rgba(8,7,5,.72) 100%)!important}

.consult-inline-link{color:var(--gold-soft)!important;text-decoration:none!important;border-bottom:1px solid rgba(236,207,160,.58);padding-bottom:1px;transition:color .22s,border-color .22s,text-shadow .22s}.consult-inline-link:hover,.consult-inline-link:focus-visible{color:#fff!important;border-color:#fff;text-shadow:0 0 18px rgba(236,207,160,.35);outline:none}
.about-ip-link{margin:8px 0 0;font-size:12px}.lead-legal-links{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:16px 0 10px;font-size:10px;line-height:1.5}.lead-legal-links a,.footer-legal a{color:var(--gold-soft);text-decoration:none;border-bottom:1px solid rgba(236,207,160,.25);transition:color .2s,border-color .2s}.lead-legal-links a:hover,.footer-legal a:hover{color:#fff;border-color:var(--gold-soft)}.lead-consent{display:flex!important;align-items:flex-start;gap:9px;margin:8px 0 12px!important;color:#a99e8c;font:11px/1.5 var(--sans);text-transform:none!important;letter-spacing:0!important}.lead-consent input{width:15px!important;height:15px;flex:0 0 15px;margin:2px 0 0;accent-color:var(--gold);padding:0!important}.lead-consent span{display:inline!important;font-size:11px!important;letter-spacing:0!important;text-transform:none!important;color:#a99e8c!important}.footer-legal{display:flex;justify-content:center;align-items:center;gap:10px;flex-wrap:wrap;margin:16px auto 0;font-size:11px}.legal-page{min-height:100vh;background:radial-gradient(ellipse at 80% 0,rgba(212,175,106,.12),transparent 42%),#0e0c09;color:#f5efe3;padding:34px 18px 70px;font:15px/1.75 Manrope,system-ui,sans-serif}.legal-wrap{max-width:900px;margin:0 auto}.legal-top{display:flex;justify-content:space-between;gap:18px;align-items:center;margin-bottom:38px}.legal-top a,.legal-page a{color:#eccfa0}.legal-card{padding:clamp(22px,5vw,52px);border:1px solid rgba(236,207,160,.22);border-radius:22px;background:linear-gradient(145deg,rgba(31,25,17,.9),rgba(13,12,10,.96));box-shadow:0 24px 80px rgba(0,0,0,.22)}.legal-card h1,.legal-card h2{font-family:'Cormorant Garamond',Georgia,serif;line-height:1.12}.legal-card h1{font-size:clamp(34px,5vw,54px);margin:0 0 20px}.legal-card h2{font-size:25px;margin:30px 0 8px}.legal-card p,.legal-card li{color:#c9bdab}.legal-sections{display:grid;gap:14px;margin-top:26px}.legal-section{display:grid;grid-template-columns:48px minmax(0,1fr);gap:18px;padding:22px 24px;border:1px solid rgba(236,207,160,.15);border-radius:18px;background:linear-gradient(135deg,rgba(236,207,160,.055),rgba(255,255,255,.012));box-shadow:inset 0 1px 0 rgba(255,255,255,.025)}.legal-section p{margin:0;line-height:1.9}.legal-index{display:grid;place-items:center;width:42px;height:42px;border-radius:14px;border:1px solid rgba(236,207,160,.25);background:rgba(236,207,160,.08);color:#eccfa0;font-size:12px;font-weight:800}.legal-profile a{display:inline-block;margin-top:8px}.legal-profile span{display:block;color:#c9bdab;margin-top:4px}@media(max-width:600px){.legal-section{grid-template-columns:1fr;padding:17px;gap:10px}.legal-index{width:34px;height:34px}}.legal-profile{display:flex;align-items:center;gap:20px;margin:0 0 28px}.legal-profile img{width:96px;height:96px;object-fit:cover;border-radius:50%;border:2px solid #d4af6a;box-shadow:0 0 0 7px rgba(212,175,106,.1)}.legal-profile strong{display:block;font-size:18px}.legal-note{font-size:12px;color:#a99e8c!important;border-top:1px solid rgba(236,207,160,.14);padding-top:18px;margin-top:28px}@media(max-width:600px){.lead-legal-links{flex-direction:column;align-items:flex-start}.legal-top{align-items:flex-start;flex-direction:column}.legal-profile{align-items:flex-start}.legal-profile img{width:76px;height:76px}}

.lead-simple-form{max-width:560px;margin-left:auto;padding:30px;border:1px solid rgba(236,207,160,.18);border-radius:22px;background:linear-gradient(145deg,rgba(18,15,11,.86),rgba(8,8,7,.74));box-shadow:0 28px 80px -46px #000,inset 0 1px 0 rgba(255,255,255,.055);backdrop-filter:blur(7px);-webkit-backdrop-filter:blur(7px)}
.consult-messengers{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-top:20px}.consult-messengers a{display:inline-flex;align-items:center;gap:6px;padding:10px 15px;border:1px solid rgba(236,207,160,.25);border-radius:999px;color:#ecd09c;text-decoration:none;font-size:12px;transition:transform .25s,border-color .25s,background .25s}.consult-messengers a:hover{transform:translateY(-2px);border-color:rgba(236,207,160,.55);background:rgba(236,207,160,.07)}@media(prefers-reduced-motion:reduce){.consult-messengers a{transition:none}}
.lead-simple-kicker{display:grid;grid-template-columns:36px 1fr;column-gap:10px;align-items:center;margin-bottom:22px}.lead-simple-kicker span{grid-row:span 2;color:var(--gold);font-size:11px;letter-spacing:.18em}.lead-simple-kicker b{font-size:18px;font-weight:600}.lead-simple-kicker small{color:#887d6e;font-size:11px}.lead-simple-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}.lead-simple-form label{display:block;margin-bottom:14px}.lead-simple-form label>span{display:block;margin:0 0 7px;color:#b7aa97;font-size:10px;letter-spacing:.14em;text-transform:uppercase}.lead-simple-form input,.lead-simple-form textarea,.lead-simple-form select{width:100%;border:1px solid rgba(236,207,160,.14);background:rgba(255,255,255,.035);color:#f7f0e4;border-radius:11px;padding:13px 14px;outline:none;transition:border-color .25s,box-shadow .25s,background .25s;font:500 13px/1.4 var(--sans)}.lead-simple-form textarea{min-height:104px;resize:vertical}.lead-simple-form select{appearance:none;min-height:45px;color:#f7f0e4;background-color:#17140f}.lead-simple-form select option{background:#17140f;color:#f7f0e4}.lead-contact-choice{margin-top:4px}.lead-simple-form input:focus,.lead-simple-form textarea:focus,.lead-simple-form select:focus{border-color:rgba(236,207,160,.48);background:rgba(255,255,255,.055);box-shadow:0 0 0 3px rgba(236,207,160,.055)}.lead-simple-choice{margin:5px 0 17px}.lead-simple-choice>span{display:block;color:#8e8374;font-size:10px;letter-spacing:.08em;margin-bottom:9px}.lead-simple-choice .choice-grid{gap:6px}.lead-simple-choice .choice{min-height:35px;padding:8px 11px;font-size:11px}.lead-simple-city{color:#71685c;font-size:10px;line-height:1.5;margin:-2px 0 16px}.lead-simple-form .lead-submit{margin-top:4px;min-height:49px}.lead-simple-form .lead-note{font-size:9px}.lead-result.error{color:#e99b9b}.lead-result{line-height:1.5}
@media(hover:hover) and (pointer:fine){.ost-depth{transform-style:preserve-3d;transition:transform .45s cubic-bezier(.16,1,.3,1),box-shadow .45s,border-color .45s}.ost-depth:hover{transform:perspective(900px) rotateX(1.5deg) rotateY(-1.5deg) translateY(-4px);box-shadow:0 22px 55px -34px #000;border-color:rgba(236,207,160,.28)!important}}
@media(max-width:600px){.lead-simple-form{padding:21px;border-radius:18px}.lead-simple-grid{grid-template-columns:1fr}.lead-simple-kicker{margin-bottom:17px}.lead-simple-kicker b{font-size:16px}}
@media(prefers-reduced-motion:reduce){.ost-depth{transition:none!important;transform:none!important}}
</style>
<style id="ostNavPolish">
#menu a{position:relative;transition:color .22s ease,background .22s ease,border-color .22s ease;}
#menu a.active{color:var(--gold-soft)!important;background:linear-gradient(90deg,rgba(236,207,160,.075),transparent);}
#menu a.active:after{content:"";position:absolute;left:16px;right:16px;bottom:5px;height:1px;background:linear-gradient(90deg,transparent,var(--gold-soft),transparent);opacity:.85;}
#menu a:focus-visible,.btn:focus-visible{outline:2px solid rgba(236,207,160,.8);outline-offset:3px}
.btn{border-radius:999px;letter-spacing:.8px;font-weight:650;box-shadow:none;}
.btn::after{opacity:.3}
.btn:active{transform:translateY(0) scale(.99)}
@media(max-width:820px){#menu a.active:after{left:20px;right:20px;bottom:2px}#menu a.active{border-radius:14px}}
@media(prefers-reduced-motion:reduce){#menu a,.btn{transition:none!important}}
</style>
<style id="customCss">{{{design.custom_css}}}</style>
{{#if seo.metrika_id}}<script>(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return}}k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,'script','https://mc.yandex.ru/metrika/tag.js','ym');ym({{seo.metrika_id}},'init',{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:true});</script><noscript><div><img src="https://mc.yandex.ru/watch/{{seo.metrika_id}}" style="position:absolute;left:-9999px" alt=""></div></noscript>{{/if}}
{{{code.head}}}
<style id="ostSoftVisualPolish">
:root{scroll-behavior:smooth}
.site-lead-form .lead-consent{display:grid!important;grid-template-columns:18px minmax(0,1fr);align-items:start;gap:10px;padding:7px 0!important;border:0!important;background:transparent!important;border-radius:0!important;box-shadow:none!important}
.site-lead-form .lead-consent input[type="checkbox"]{appearance:none;-webkit-appearance:none;display:grid;place-content:center;width:17px!important;height:17px!important;min-width:17px;flex:none;margin:1px 0 0!important;padding:0!important;border:1px solid rgba(236,207,160,.48)!important;border-radius:5px!important;background:rgba(255,255,255,.025)!important;box-shadow:none!important;cursor:pointer;transition:background .2s,border-color .2s,transform .2s}
.site-lead-form .lead-consent input[type="checkbox"]::before{content:"";width:8px;height:5px;border:solid #17120a;border-width:0 0 2px 2px;transform:rotate(-45deg) scale(0);transition:transform .16s ease}
.site-lead-form .lead-consent input[type="checkbox"]:checked{background:var(--gold,#d4af6a)!important;border-color:var(--gold,#d4af6a)!important}
.site-lead-form .lead-consent input[type="checkbox"]:checked::before{transform:rotate(-45deg) scale(1)}
.site-lead-form .lead-consent input[type="checkbox"]:focus-visible{outline:2px solid rgba(236,207,160,.65);outline-offset:3px}
.site-lead-form .lead-consent span{font-size:11px!important;line-height:1.65!important;color:rgba(230,220,203,.76)!important;letter-spacing:0!important;text-transform:none!important}
.site-lead-form .lead-legal-links{align-items:center;gap:10px 20px;margin:15px 0 9px!important}
.site-lead-form .lead-legal-links a{font-size:10px;line-height:1.65}
/* Менее «кирпичная» подача: меньше жёстких рамок, больше воздуха и мягкие переходы. */
.site-lead-form,.lead-simple-form,.legal-card,.about-card,.work-card,.review-card{transition:border-color .3s ease,background-color .3s ease,box-shadow .3s ease}
.site-lead-form input,.site-lead-form textarea,.site-lead-form select{border-radius:9px!important}
.site-lead-form .lead-submit,.btn,.choice,.consult-messengers a,.footer-legal a{transition:transform .24s ease,background-color .24s ease,border-color .24s ease,color .24s ease,box-shadow .24s ease}
.site-lead-form .lead-submit:hover,.btn:hover{transform:translateY(-1px)}
.site-lead-form .lead-submit:active,.btn:active{transform:translateY(0) scale(.99)}
@media(max-width:600px){.site-lead-form .lead-legal-links{display:grid;grid-template-columns:1fr;gap:8px}.site-lead-form .lead-consent{gap:9px}}
@media(prefers-reduced-motion:reduce){:root{scroll-behavior:auto}.site-lead-form .lead-consent input[type="checkbox"]::before{transition:none}.site-lead-form,.lead-simple-form,.legal-card,.about-card,.work-card,.review-card,.btn,.choice,.consult-messengers a{transition:none!important}}
</style>

<style id="ostrovskyEditorialPremium2026">
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
:root{--ep-bg:#F3EEE7;--ep-paper:#FBF9F5;--ep-linen:#E7E4DD;--ep-white:#363432;--ep-muted:#827466;--ep-gold:#54919C;--ep-warm:#B59C88;--ep-line:rgba(54,52,50,.14);--ep-ease:cubic-bezier(.16,1,.3,1);--ep-radius:22px;--ep-shadow:0 18px 48px rgba(54,52,50,.075)}
*{box-sizing:border-box}html{scroll-behavior:smooth;background:var(--ep-bg)}body{margin:0;background:var(--ep-bg)!important;color:#363432!important;font-family:'Manrope','DM Sans',sans-serif;-webkit-font-smoothing:antialiased}h1,h2,h3,.num,.n{font-family:'Manrope','DM Sans',sans-serif;letter-spacing:-.04em}
.wrap{max-width:1280px!important}.panel{position:relative;isolation:isolate;overflow:hidden;min-height:0!important;background:var(--ep-bg)!important;color:#363432!important;padding-top:clamp(52px,5.2vw,82px)!important;padding-bottom:clamp(52px,5.2vw,82px)!important}.panel>.bg{position:absolute;inset:0;z-index:-2;display:block;opacity:.075!important;background-position:center;background-size:cover;background-repeat:no-repeat;pointer-events:none;filter:saturate(.55)}.panel>.bg:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(246,244,239,.8),rgba(246,244,239,.96))}.panel>.wrap{position:relative;z-index:1}.panel .content{position:relative;z-index:1}
.panel--hero{padding:0!important;min-height:min(780px,92svh)!important;min-height:min(780px,92vh)!important;background:#343B36!important;color:#fff!important}.panel--hero>.bg{display:none!important}.panel--hero .hero-photo{position:absolute!important;inset:0!important;z-index:0!important;overflow:hidden!important}.panel--hero .hero-photo:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(19,27,23,.72) 0%,rgba(19,27,23,.40) 54%,rgba(19,27,23,.12) 100%),linear-gradient(0deg,rgba(19,27,23,.30),transparent 42%)}.panel--hero .wrap{position:relative;z-index:2;min-height:min(780px,92svh);display:flex;align-items:center;padding-top:104px;padding-bottom:92px}.panel--hero .content{width:100%;padding:0!important;position:relative;z-index:3}.panel--hero .eyebrow,.panel--hero h1,.panel--hero h1 em,.panel--hero .sub{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 2px 22px rgba(0,0,0,.24)}.panel--hero .eyebrow{letter-spacing:.18em!important}.panel--hero h1{max-width:850px;font-size:clamp(42px,5.7vw,76px);line-height:1.02;letter-spacing:-.06em;text-wrap:balance}.panel--hero h1 em{font-style:normal;color:#E9DDD0!important;-webkit-text-fill-color:#E9DDD0!important}.panel--hero .sub{max-width:590px;color:rgba(255,255,255,.88)!important;font-size:clamp(16px,1.35vw,19px);line-height:1.75}.panel--hero .scroll-cue{position:absolute!important;left:auto!important;right:clamp(22px,5vw,76px)!important;bottom:34px!important;z-index:5!important;width:auto!important;height:auto!important;min-width:0!important;min-height:0!important;padding:0!important;display:flex!important;align-items:center!important;gap:12px!important;border:0!important;border-radius:0!important;background:none!important;color:#fff!important;font:600 10px/1.2 'DM Sans',sans-serif!important;letter-spacing:.16em!important;text-transform:uppercase;transform:none!important;pointer-events:none!important}.panel--hero .scroll-cue-arrow{font-size:20px!important;color:#E9DDD0!important}
.panel--dark{background:var(--ep-bg)!important;color:#363432!important}.panel--dark>.bg{opacity:.055!important}.panel--dark>.bg:after{background:rgba(246,244,239,.88)!important}#about,#process,.local-seo-panel{background:#E7E4DD!important;color:#363432!important}#about>.bg,#process>.bg,.local-seo-panel>.bg{opacity:.035!important}
.gold-divider{height:1px!important;margin:0 auto!important;max-width:1240px!important;background:rgba(54,52,50,.1)!important;display:flex!important;align-items:center!important;justify-content:center!important}.gold-divider i,.gold-divider b{display:none!important}
.sec-head{max-width:760px;margin:0 auto 30px!important;text-align:center}.sec-head h2,.about-body h2,.panel h2{color:#363432!important;font-size:clamp(32px,4.2vw,56px)!important;line-height:1.08!important;letter-spacing:-.055em!important}.sec-head p,.about-body p,.panel .section-note,.panel .sub{color:#827466!important}.kicker,.sec-head .kicker,.about-body .kicker,.contact-info .kicker,.consult .kicker{color:#54919C!important;-webkit-text-fill-color:#54919C!important;letter-spacing:.15em!important;font-size:11px!important;font-weight:700!important;text-transform:uppercase}
.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.empty,.city,.call-block,#lead .lead-shell{border:1px solid var(--ep-line)!important;border-radius:var(--ep-radius)!important;background:var(--ep-paper)!important;box-shadow:var(--ep-shadow)!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;color:#363432!important;overflow:hidden}.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.city,.call-block{transition:transform .45s var(--ep-ease),border-color .45s var(--ep-ease),box-shadow .45s var(--ep-ease)}.stat:hover,.svc:hover,.guar:hover,.step:hover,.about-card:hover,.rev-card:hover,.car-slide:hover,.city:hover,.call-block:hover{transform:translateY(-4px);border-color:rgba(104,135,125,.42)!important;box-shadow:0 22px 52px rgba(54,52,50,.12)!important}
.stat .num,.step .n{color:#54919C!important;-webkit-text-fill-color:#54919C!important;background:none!important}.stat .lbl,.svc p,.guar p,.step p,.rev-sub,.rev-text,.about-card p,.features li,.section-note{color:#827466!important}.svc h3,.guar h3,.step h3,.rev-name,.about-card h3,#about .about-body h2,#process h2{color:#363432!important}.about-card{padding:24px!important}.about-card .role,.rev-stars{color:#54919C!important}.features li::marker{color:#54919C}
.car-slide{padding:0!important;position:relative}.car-slide img{display:block;width:100%;height:clamp(220px,25vw,360px);object-fit:cover;transition:transform .8s var(--ep-ease)}.car-slide:hover img{transform:scale(1.025)}.rev-card{width:min(82vw,520px);padding:28px!important}.rev-text{font-size:14px;line-height:1.8}.rev-video,.video-box,.rev-photo{overflow:hidden;border-radius:16px}.video-box{background-size:cover;background-position:center}
.car-nav{width:46px;height:46px;border-radius:50%!important;background:#FBF9F5!important;border:1px solid var(--ep-line)!important;color:#363432!important;box-shadow:0 8px 22px rgba(54,52,50,.08)!important}.car-nav:hover{background:#E6EFEE!important;transform:translateY(-50%) scale(1.03)}.car-dot{background:rgba(54,52,50,.22)}.car-dot.active{background:#54919C!important;box-shadow:0 0 0 4px rgba(120,149,141,.13)}
.btn,.panel .btn{border-radius:999px!important;min-height:48px!important;padding:14px 25px!important;font-size:11px!important;font-weight:700!important;letter-spacing:.09em!important;transition:transform .35s var(--ep-ease),background .35s var(--ep-ease),border-color .35s var(--ep-ease),box-shadow .35s var(--ep-ease)}.btn:hover,.panel .btn:hover{transform:translateY(-2px)}.btn-solid,.panel .btn-solid{background:#54919C!important;color:#fff!important;border:1px solid #54919C!important;box-shadow:0 8px 20px rgba(76,110,98,.18)!important}.btn-solid:hover,.panel .btn-solid:hover{background:#487E88!important;border-color:#487E88!important}.btn-line,.panel .btn-line{background:rgba(255,255,255,.12)!important;color:#fff!important;border:1px solid rgba(255,255,255,.62)!important;backdrop-filter:blur(8px)}.panel:not(.panel--hero) .btn-line{background:transparent!important;color:#363432!important;border-color:rgba(57,68,61,.28)!important}
#top .hero-layout{display:grid!important;grid-template-columns:minmax(0,1.2fr) minmax(260px,.8fr)!important;align-items:end!important;gap:clamp(24px,4vw,64px)!important;width:100%!important}#top .hero-main{min-width:0!important;max-width:850px!important}#top .hero-proof{display:block!important;align-self:end!important;min-width:0!important;margin:0 0 12px!important;padding:24px!important;border:1px solid rgba(255,255,255,.3)!important;border-radius:20px!important;background:rgba(25,34,29,.48)!important;box-shadow:0 16px 48px rgba(0,0,0,.13)!important;backdrop-filter:blur(14px)!important;color:#fff!important}#top .hero-proof-label{margin:0 0 18px!important;color:#E9DDD0!important;font-size:10px!important;letter-spacing:.13em!important;text-transform:uppercase}#top .hero-proof-grid{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:16px!important}#top .hero-proof-item{display:flex!important;flex-direction:column!important;gap:5px!important}#top .hero-proof-item strong{display:block!important;color:#E2EDE6!important;font:600 clamp(22px,2.4vw,32px)/1.05 'Manrope',sans-serif!important;white-space:nowrap!important}#top .hero-proof-item span{color:rgba(255,255,255,.8)!important;font-size:11px!important;line-height:1.45!important}#top .hero-proof-link{display:inline-flex!important;gap:9px!important;margin-top:18px!important;padding-top:14px!important;border-top:1px solid rgba(255,255,255,.2)!important;color:#E2EDE6!important;font-size:11px!important;text-decoration:none!important}
#lead,#quiz{background:#E7E4DD!important;color:#363432!important}#lead .lead-shell{background:#FBF9F5!important;display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.15fr);gap:clamp(24px,4vw,64px);padding:clamp(22px,4vw,52px)}#lead .lead-copy h2,#lead .lead-copy p{color:#363432!important}#lead .site-lead-form label>span,#lead .lead-simple-kicker b,#lead .lead-simple-choice>span{color:#363432!important}
#lead input,#lead textarea,#lead select,#quiz .quiz-field input:not([type=radio]),#quiz .quiz-field textarea,#quiz .quiz-field select{color:#363432!important;background:#fff!important;border:1px solid rgba(54,52,50,.2)!important;border-radius:12px!important;box-shadow:none!important}#lead input:focus,#lead textarea:focus,#lead select:focus,#quiz .quiz-field input:focus,#quiz .quiz-field textarea:focus,#quiz .quiz-field select:focus{outline:none!important;border-color:#54919C!important;box-shadow:0 0 0 3px rgba(120,149,141,.13)!important}#lead input::placeholder,#lead textarea::placeholder,#quiz .quiz-field input::placeholder,#quiz .quiz-field textarea::placeholder{color:#92958D!important;opacity:1}#lead .choice{border:1px solid rgba(54,52,50,.18)!important;border-radius:999px!important;background:#fff!important;color:#363432!important}#lead .choice.is-selected,#lead .choice[aria-pressed=true]{background:#E6EFEE!important;border-color:#54919C!important;color:#363432!important}#lead .lead-legal-links a,#lead .lead-consent span,#lead .lead-note{color:#827466!important}
#quiz .project-quiz{width:min(100%,850px)!important;margin:34px auto 0!important;padding:clamp(20px,3vw,34px)!important;border:1px solid var(--ep-line)!important;border-radius:22px!important;background:#FBF9F5!important;box-shadow:var(--ep-shadow)!important;backdrop-filter:none!important}#quiz .quiz-progress{height:4px!important;border-radius:99px!important;background:#E8E5DD!important;margin:0 0 26px!important}#quiz .quiz-progress span{background:#54919C!important}#quiz .quiz-step-label{color:#363432!important}#quiz .quiz-step-label b{background:#E6EFEE!important;border:1px solid rgba(120,149,141,.3)!important;color:#487E88!important}#quiz .quiz-field>span,#quiz .quiz-field legend{color:#363432!important}#quiz .quiz-field input:not([type=radio]),#quiz .quiz-field textarea,#quiz .quiz-field select{min-height:52px!important;padding:14px 16px!important;font:500 14px/1.45 'DM Sans',sans-serif!important}#quiz .quiz-select-trigger{background:#fff!important;color:#363432!important;border:1px solid rgba(54,52,50,.2)!important;border-radius:12px!important}#quiz .quiz-select-trigger .select-arrow{border-color:#54919C!important}#quiz .quiz-select-options{background:#fff!important;border:1px solid var(--ep-line)!important;box-shadow:0 16px 42px rgba(54,52,50,.15)!important}#quiz .quiz-select-option{color:#363432!important}#quiz .quiz-select-option:hover,#quiz .quiz-select-option[aria-selected=true]{background:#E6EFEE!important;color:#363432!important}#quiz .quiz-options label span{background:#fff!important;border:1px solid rgba(54,52,50,.17)!important;color:#363432!important;border-radius:12px!important}#quiz .quiz-options input:checked+span{background:#E6EFEE!important;border-color:#54919C!important;color:#363432!important}#quiz .quiz-consent{color:#827466!important}#quiz .quiz-consent a{color:#487E88!important}#quiz .quiz-controls button{background:#fff!important;color:#363432!important;border:1px solid var(--ep-line)!important}#quiz #quizNext,#quiz #quizSubmit{background:#54919C!important;color:#fff!important;border-color:#54919C!important}#quiz .quiz-status{color:#487E88!important}#quiz .quiz-success h3{color:#363432!important}#quiz .quiz-success p{color:#827466!important}
#header{transition:background .35s var(--ep-ease),box-shadow .35s var(--ep-ease)}#header,#header.solid{background:rgba(250,249,245,.94)!important;backdrop-filter:blur(16px)!important;-webkit-backdrop-filter:blur(16px)!important;border-bottom:1px solid rgba(54,52,50,.1)!important;box-shadow:0 5px 24px rgba(54,52,50,.035)!important}#header a,#menu a{color:#363432!important}#menu{border-radius:0 0 18px 18px}#menu a.active{color:#54919C!important}#header .header-call{color:#363432!important}#header .header-messengers>a{background:#fff!important;border-color:var(--ep-line)!important;color:#363432!important}
footer,.footer{background:#EAE7DF!important;color:#62675F!important;border-top:1px solid rgba(54,52,50,.1)!important}footer .flogo{color:#363432!important}footer a{color:#363432!important}.site-breadcrumbs{background:transparent!important;border:0!important;color:#827466!important}.site-breadcrumbs a,.site-breadcrumbs span{color:#827466!important}
#contacts .c-ico{display:flex!important;align-items:center!important;justify-content:center!important;flex:0 0 44px!important;width:44px!important;height:44px!important;min-width:44px!important;min-height:44px!important;border-radius:50%!important;background:#E6EFEE!important;color:#487E88!important}#contacts .c-ico svg,#contacts .c-action svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}#contacts .c-action{color:#363432!important}#contacts .c-action.c-tg,#contacts .c-action.c-max{background:#fff!important;border:1px solid var(--ep-line)!important;color:#363432!important}#contacts .c-line .val{color:#363432!important}#contacts .c-line a.val:hover{color:#54919C!important}.call-block .cb-num{display:block!important;max-width:100%!important;font-size:clamp(22px,3vw,38px)!important;white-space:normal!important;overflow-wrap:anywhere!important;color:#363432!important}
#header .header-call svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}#header .header-messengers>a svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}.quiz-messengers>a svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}footer .footer-contact-icons>a svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}#contacts .c-ico svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}#contacts .c-action svg{display:block!important;width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;flex:0 0 18px!important}html body a svg{display:block!important;width:18px!important;height:18px!important;max-width:20px!important;max-height:20px!important;flex:0 0 18px!important}#header .header-messengers>a{display:inline-flex!important;align-items:center!important;justify-content:center!important;width:38px!important;height:38px!important;min-width:38px!important;min-height:38px!important;border-radius:50%!important;overflow:hidden!important}#header .header-messengers .max-mark,.quiz-messengers .max-mark,footer .footer-contact-icons .max-mark{width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important;object-fit:contain!important}#contacts .c-action svg{max-width:18px!important;max-height:18px!important}
.quiz-messengers{display:flex!important;align-items:center!important;justify-content:center!important;gap:9px!important;flex-wrap:wrap!important}.quiz-messengers>a,footer .footer-contact-icons>a{display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:8px!important;min-height:42px!important;padding:10px 15px!important;border:1px solid var(--ep-line)!important;border-radius:999px!important;background:#fff!important;color:#363432!important;font-size:12px!important;text-decoration:none!important}
html body svg{max-width:34px!important;max-height:34px!important}html body .svc svg{width:34px!important;height:34px!important;max-width:34px!important;max-height:34px!important}html body .footer-contact-icons svg,html body .quiz-messengers svg{width:18px!important;height:18px!important;max-width:18px!important;max-height:18px!important}html body .guar .ico svg{width:23px!important;height:23px!important;max-width:23px!important;max-height:23px!important}html body .c-ico svg{width:18px!important;height:18px!important}
html.js .reveal,html.js .rv,html.js .reveal:not(.in),html.js .rv:not(.in){opacity:1!important;visibility:visible!important;transform:none!important;filter:none!important}.panel{content-visibility:visible!important;contain-intrinsic-size:none!important}
#top .hero-photo{position:absolute!important;inset:0!important;z-index:0!important;overflow:hidden!important;pointer-events:none!important}#top .hero-photo img{display:block!important;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;object-fit:cover!important;object-position:center!important}#header .burger{margin-left:auto!important}footer .footer-contact-icons{display:flex!important;align-items:center!important;justify-content:center!important;gap:10px!important;flex-wrap:wrap!important;margin:22px auto 18px!important}@media(max-width:1000px){#top .hero-layout{grid-template-columns:1fr!important;gap:22px!important}#top .hero-proof{max-width:620px!important;margin:0 0 6px!important}#top .hero-proof-grid{grid-template-columns:repeat(4,minmax(0,1fr))!important}.panel{padding-top:76px!important;padding-bottom:76px!important}}
@media(max-width:860px){#menu{background:#F3EEE7!important;backdrop-filter:blur(18px)!important;border:1px solid rgba(54,52,50,.12)!important;border-top:0!important}#menu a{color:#363432!important}#header .header-call{min-height:40px!important}#header .header-messengers>a{width:36px!important;height:36px!important;min-width:36px!important;min-height:36px!important;flex-basis:36px!important}}
@media(max-width:600px){.panel--hero{min-height:min(760px,100svh)!important}.panel--hero .wrap{min-height:min(760px,100svh);padding-top:96px;padding-bottom:82px}.panel--hero h1{font-size:clamp(40px,11vw,58px)!important}.panel--hero .scroll-cue{right:18px!important;bottom:22px!important}.panel{padding-top:62px!important;padding-bottom:62px!important}.sec-head{margin-bottom:26px!important}.sec-head h2,.about-body h2,.panel h2{font-size:clamp(30px,8vw,42px)!important}#top .hero-layout{display:flex!important;flex-direction:column!important;align-items:stretch!important;gap:18px!important}#top .hero-proof{padding:18px!important}#top .hero-proof-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:13px!important}#top .hero-proof-item strong{font-size:25px!important}#lead .lead-shell{grid-template-columns:1fr!important;padding:20px!important}#quiz .project-quiz{padding:18px!important;border-radius:18px!important}#quiz .quiz-options{grid-template-columns:1fr!important}#quiz .quiz-controls button{padding:11px 16px!important;min-height:46px!important}.rev-card{width:90vw;padding:22px!important}.car-nav{display:none}.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.city,.call-block{border-radius:18px!important}#header .header-call{gap:6px!important;font-size:11px!important}#header .header-messengers{display:none!important}}
@media(max-width:380px){.wrap{padding-left:14px!important;padding-right:14px!important}.panel--hero h1{font-size:38px!important}.btn{padding:12px 16px!important;font-size:10px!important}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto!important}.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.btn{transition:none!important}}
/* Responsive system: shared container, shorter sections, deliberate alignment */
.wrap{width:min(100% - 64px,1160px)!important;max-width:1160px!important;margin-inline:auto!important;padding-left:0!important;padding-right:0!important}
.panel{min-height:0!important;padding:clamp(48px,5.2vw,76px) 0!important}
.panel+.panel{margin-top:0!important}
.panel--hero{min-height:min(760px,92svh)!important;padding:0!important}
.panel--hero .wrap{min-height:min(760px,92svh)!important;padding-top:100px!important;padding-bottom:72px!important}
#top .hero-layout{grid-template-columns:minmax(0,1.35fr) minmax(300px,.72fr)!important;align-items:center!important;gap:clamp(28px,4vw,60px)!important}
#top .hero-main{max-width:760px!important}
.panel--hero h1{max-width:780px!important;font-size:clamp(44px,5.15vw,76px)!important;line-height:1.04!important}
.panel--hero .sub{max-width:560px!important;margin:22px 0 28px!important}
#top .hero-proof{width:100%!important;max-width:390px!important;justify-self:end!important;margin:0!important;padding:22px!important}
#top .hero-proof-grid{gap:14px 18px!important}
#top .hero-proof-item strong{font-size:clamp(23px,2.2vw,31px)!important}
#top .btn-row{gap:10px!important}
#top .btn-row .btn{min-height:44px!important;padding:12px 19px!important;font-size:10px!important;letter-spacing:.07em!important}
.sec-head{margin-bottom:30px!important}
.stats{gap:16px!important}.stat{padding:24px 16px!important}
.svc-grid,.steps,.guar-grid,.city-grid{gap:16px!important}
.svc,.step,.guar,.city{padding:26px 22px!important}
.about{gap:38px!important}.about-card{padding:30px 26px!important}
.contact-grid{gap:32px!important}.call-block{padding:30px 24px!important}
#lead .lead-shell{gap:30px!important}
.car-slide img{height:clamp(220px,25vw,340px)!important}
.rev-card{padding:24px!important}
#header .nav{height:68px!important}
@media(max-width:1100px){
 .wrap{width:min(100% - 48px,1000px)!important}
 #top .hero-layout{grid-template-columns:minmax(0,1.15fr) minmax(270px,.8fr)!important;gap:26px!important}
 .panel--hero h1{font-size:clamp(42px,5.5vw,64px)!important}
 #menu{position:fixed!important;top:auto!important;left:0!important;right:0!important;bottom:0!important;width:100%!important;height:auto!important;max-height:82vh!important;display:flex!important;flex-direction:column!important;align-items:stretch!important;justify-content:flex-start!important;gap:4px!important;padding:12px 24px calc(22px + env(safe-area-inset-bottom))!important;background:#F3EEE7!important;border:1px solid rgba(54,52,50,.12)!important;border-radius:24px 24px 0 0!important;box-shadow:0 -18px 50px rgba(54,52,50,.16)!important;transform:translateY(105%)!important;transition:transform .4s var(--ep-ease)!important;overflow-y:auto!important;opacity:1!important;visibility:visible!important;z-index:205!important}
 #menu.open{transform:translateY(0)!important}
 #menu a{display:flex!important;min-height:46px!important;padding:11px 8px!important;border-bottom:1px solid rgba(54,52,50,.09)!important;color:#363432!important;font:600 15px/1.3 'DM Sans',sans-serif!important}
 #menu a:after{display:none!important}
 #menu .sheet-handle{display:flex!important;justify-content:center!important;padding:4px 0 10px!important}
 #menu .sheet-handle span{width:42px!important;height:4px!important;border-radius:9px!important;background:#C8CEC8!important}
 #header .burger{display:block!important}
 #header .header-call,#header .header-messengers{display:none!important}
 #header .nav{height:68px!important}
}
@media(max-width:760px){
 .wrap{width:calc(100% - 40px)!important}
 .panel{padding:44px 0!important}
 .panel--hero{min-height:auto!important;min-height:100svh!important}
 .panel--hero .wrap{min-height:min(760px,100svh)!important;padding-top:94px!important;padding-bottom:66px!important;align-items:center!important}
 #top .hero-layout{display:flex!important;flex-direction:column!important;align-items:stretch!important;gap:22px!important}
 #top .hero-main{max-width:100%!important}
 .panel--hero h1{max-width:650px!important;font-size:clamp(38px,8.5vw,58px)!important;line-height:1.04!important}
 .panel--hero .eyebrow{font-size:9px!important;letter-spacing:.13em!important;margin-bottom:14px!important}
 .panel--hero .sub{font-size:15px!important;line-height:1.6!important;margin:16px 0 20px!important;max-width:540px!important}
 #top .hero-proof{max-width:100%!important;justify-self:stretch!important;padding:17px 18px!important;border-radius:17px!important}
 #top .hero-proof-label{font-size:9px!important;margin-bottom:12px!important}
 #top .hero-proof-grid{grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:10px!important}
 #top .hero-proof-item strong{font-size:clamp(19px,4.6vw,25px)!important}
 #top .hero-proof-item span{font-size:9px!important}
 #top .hero-proof-link{margin-top:12px!important;padding-top:10px!important}
 #top .btn-row{display:grid!important;grid-template-columns:1fr 1fr!important;gap:9px!important}
 #top .btn-row .btn{width:100%!important;min-height:44px!important;padding:11px 12px!important;font-size:9px!important;white-space:normal!important;text-align:center!important}
 #top .btn-row .btn:first-child{grid-column:1/-1!important}
 .panel--hero .scroll-cue{display:none!important}
 .sec-head{margin-bottom:24px!important}
 .sec-head h2,.about-body h2,.panel h2{font-size:clamp(29px,7vw,40px)!important}
 .stats{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important}
 .stat{padding:19px 12px!important}.stat .num{font-size:36px!important}
 .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important}
 .svc,.step,.guar,.city{padding:20px 16px!important}
 .svc h3,.step h3{font-size:18px!important}
 .svc p,.step p,.guar p,.city p{font-size:12.5px!important;line-height:1.6!important}
 .about{grid-template-columns:1fr!important;gap:22px!important}
 .features{grid-template-columns:1fr 1fr!important;gap:10px!important}
 .contact-grid{grid-template-columns:1fr!important;gap:22px!important}
 #lead .lead-shell{grid-template-columns:1fr!important;padding:18px!important;gap:20px!important}
 .car-slide{width:min(82vw,360px)!important}.car-slide img{height:220px!important}
 .rev-card{width:min(88vw,440px)!important;padding:19px!important}
 .call-block{padding:24px 18px!important}
 .section-rail{display:none!important}
 #header .nav{height:64px!important}
 #header .brand-ava{width:38px!important;height:38px!important}
 #header .logo .brand-txt .name{font-size:20px!important}
 #header .logo .brand-txt .sub{font-size:8px!important;letter-spacing:.09em!important;max-width:58vw!important}
}
@media(max-width:480px){
 .wrap{width:calc(100% - 32px)!important}
 .panel{padding:38px 0!important}
 .panel--hero .wrap{padding-top:88px!important;padding-bottom:48px!important}
 .panel--hero h1{font-size:clamp(34px,9vw,44px)!important}
 #top .hero-proof-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important}
 #top .hero-proof-item strong{font-size:24px!important}
 #top .hero-proof-item span{font-size:10px!important}
 #top .btn-row{grid-template-columns:1fr!important}
 #top .btn-row .btn:first-child{grid-column:auto!important}
 #top .btn-row .btn{min-height:46px!important;font-size:10px!important}
 .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:1fr!important}
 .features{grid-template-columns:1fr!important}
 .stats{gap:10px!important}
 .stat{padding:17px 10px!important}
 .stat .num{font-size:32px!important}
 .sec-head h2,.about-body h2,.panel h2{font-size:30px!important}
 .sec-head p{font-size:13px!important}
 .about-card{padding:24px 18px!important}
 .rev-card{width:calc(100vw - 32px)!important}
 .car-slide{width:calc(100vw - 44px)!important}
 #header .logo{gap:9px!important}
 #header .logo .brand-txt .name{font-size:18px!important}
 #header .logo .brand-txt .sub{font-size:7px!important;letter-spacing:.07em!important}
}
@media(max-width:360px){
 .wrap{width:calc(100% - 28px)!important}
 .panel--hero h1{font-size:35px!important}
 #top .hero-proof{padding:14px!important}
 #top .hero-proof-item strong{font-size:21px!important}
 #header .logo .brand-txt .name{font-size:16px!important}
 #header .logo .brand-txt .sub{font-size:6.5px!important}
}

/* Integrated editorial layout refinements */
.wrap{width:min(calc(100% - 64px),1280px)!important;margin-inline:auto!important}
.panel:not(.panel--hero)>.wrap>.content{width:100%;max-width:100%}
.panel:not(.panel--hero) .sec-head h2{max-width:760px;margin-inline:auto}
.panel:not(.panel--hero) .sec-head p{max-width:620px;margin:14px auto 0;line-height:1.7}
#about .about{display:grid;grid-template-columns:minmax(250px,.72fr) minmax(0,1.28fr);align-items:center;gap:clamp(32px,6vw,88px)}
#about .about-card{max-width:390px;width:100%;margin-inline:auto}
#about .about-body{max-width:680px}
#about .features{gap:10px 24px}
#works .carousel{max-width:1120px;margin-inline:auto}
#works .car-track{align-items:stretch}
#services .svc-grid,.svc-grid{align-items:stretch}
.svc,.step,.guar,.city{min-width:0}
.svc h3,.step h3,.guar h3{line-height:1.22;text-wrap:balance}
.svc p,.step p,.guar p,.city p{line-height:1.65}
#process .steps{align-items:stretch}
#contacts .contact-grid{align-items:start}
#contacts .call-block{min-width:0}
#lead .lead-shell{align-items:center}
#quiz .project-quiz{max-width:820px}
#header .nav{display:flex;align-items:center;gap:clamp(14px,2vw,28px)}
#header .logo{flex:0 1 auto;min-width:0}
#header .header-call{white-space:nowrap}
#header .header-messengers{flex:0 0 auto}
html{scroll-padding-top:82px}
@media(max-width:1100px){
 .wrap{width:calc(100% - 48px)!important}
 #about .about{gap:30px}
 .panel{padding-top:64px!important;padding-bottom:64px!important}
}
@media(max-width:760px){
 .wrap{width:calc(100% - 40px)!important}
 .panel{padding-top:46px!important;padding-bottom:46px!important}
 #about .about{grid-template-columns:minmax(0,1fr);gap:22px}
 #about .about-card{max-width:460px}
 #about .about-body{max-width:none}
 #works .car-slide img{height:clamp(205px,58vw,290px)!important}
 #header .nav{gap:10px}
 #header .logo{max-width:calc(100% - 58px)}
 #header .brand-txt{min-width:0}
 #header .brand-txt .name,#header .brand-txt .sub{overflow:hidden;text-overflow:ellipsis}
}
@media(max-width:480px){
 .wrap{width:calc(100% - 32px)!important}
 .panel{padding-top:38px!important;padding-bottom:38px!important}
 .sec-head{margin-bottom:20px!important}
 #about .about-card{padding:20px 17px!important}
 #quiz .project-quiz{padding:18px!important;margin-top:22px!important}
 #works .car-slide img{height:220px!important}
}
@media(max-width:360px){
 .wrap{width:calc(100% - 28px)!important}
 .panel{padding-top:34px!important;padding-bottom:34px!important}
 .panel--hero h1{font-size:32px!important}
}
@media(prefers-reduced-motion:reduce){
 html{scroll-behavior:auto!important}
 *,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}
}


/* Unified site system — single palette, rhythm, grids and photo treatment */
:root{
 --ep-bg:#252a25!important;
 --ep-paper:#303730!important;
 --ep-linen:#343b34!important;
 --ep-ink:#f0eee7!important;
 --ep-white:#f0eee7!important;
 --ep-muted:#b8beb4!important;
 --ep-gold:#91aaa0!important;
 --ep-warm:#c0b49c!important;
 --ep-line:rgba(232,235,224,.15)!important;
 --bg:#252a25!important;
 --text:#f0eee7!important;
 --muted:#b8beb4!important;
 --gold:#91aaa0!important;
 --gold-soft:#b5c8bd!important;
 --gold-deep:#66877c!important;
 --line:rgba(232,235,224,.15)!important;
}
html,body{background:#252a25!important;color:#f0eee7!important}
body{background-image:linear-gradient(180deg,#272d27 0%,#242923 48%,#272d27 100%)!important}
#header,#header.solid{
 height:76px!important;
 background:rgba(37,42,37,.96)!important;
 border-bottom:1px solid rgba(232,235,224,.14)!important;
 box-shadow:0 8px 28px rgba(0,0,0,.18)!important;
 backdrop-filter:blur(18px)!important;
}
#header .nav{
 width:min(calc(100% - 64px),1280px)!important;
 max-width:1280px!important;
 height:76px!important;
 display:flex!important;
 align-items:center!important;
 justify-content:space-between!important;
 gap:clamp(14px,2vw,28px)!important;
 position:relative!important;
}
#header .logo{
 flex:0 1 270px!important;
 min-width:190px!important;
 max-width:270px!important;
 margin:0!important;
}
#header .logo .name{
 color:#f0eee7!important;
 -webkit-text-fill-color:#f0eee7!important;
 background:none!important;
}
#header .logo .sub{color:#aeb9ae!important}
#header .header-call{
 position:static!important;
 transform:none!important;
 margin-left:auto!important;
 display:inline-flex!important;
 flex:0 0 auto!important;
 align-items:center!important;
 gap:9px!important;
 white-space:nowrap!important;
 color:#e7eae2!important;
}
#header .header-messengers{
 position:static!important;
 transform:none!important;
 display:flex!important;
 flex:0 0 auto!important;
 align-items:center!important;
 gap:8px!important;
}
#header .header-messengers>a{
 width:38px!important;height:38px!important;
 display:grid!important;place-items:center!important;
 border:1px solid rgba(232,235,224,.16)!important;
 border-radius:50%!important;
 background:rgba(255,255,255,.055)!important;
 color:#e7eae2!important;
}
#menu{
 position:fixed!important;
 top:0!important;
 left:52.5%!important;
 right:auto!important;
 transform:translateX(-50%)!important;
 width:max-content!important;
 max-width:calc(100vw - 610px)!important;
 height:76px!important;
 display:flex!important;
 align-items:center!important;
 justify-content:center!important;
 gap:clamp(8px,.82vw,14px)!important;
 margin:0!important;
 padding:0!important;
}
#menu li{flex:0 0 auto!important}
#menu a{
 color:#dce1d8!important;
 font-size:clamp(10px,.72vw,12px)!important;
 line-height:1.2!important;
 letter-spacing:0!important;
 white-space:nowrap!important;
}
#menu a:hover,#menu a.active{color:#b5c8bd!important}
#menu a.active:after{background:linear-gradient(90deg,transparent,#91aaa0,transparent)!important}
#header .header-call svg,#header .header-messengers>a svg{color:#b5c8bd!important}
.panel:not(.panel--hero),
.panel:not(.panel--hero):nth-of-type(even),
.panel:not(.panel--hero):nth-of-type(odd){
 position:relative!important;
 min-height:0!important;
 padding-top:clamp(68px,7vw,100px)!important;
 padding-bottom:clamp(68px,7vw,100px)!important;
 background:#252a25!important;
 color:#f0eee7!important;
}
.panel:not(.panel--hero)>.bg{
 display:block!important;
 position:absolute!important;
 inset:0!important;
 z-index:0!important;
 opacity:1!important;
 filter:saturate(.82) brightness(.88)!important;
 background-size:cover!important;
 background-position:center center!important;
 background-repeat:no-repeat!important;
 pointer-events:none!important;
}
.panel:not(.panel--hero)>.bg:after{
 content:""!important;
 position:absolute!important;
 inset:0!important;
 background:
  linear-gradient(90deg,rgba(19,24,20,.78) 0%,rgba(19,24,20,.59) 48%,rgba(19,24,20,.72) 100%),
  linear-gradient(180deg,rgba(19,24,20,.16),rgba(19,24,20,.38))!important;
}
.panel:not(.panel--hero)>.wrap{
 position:relative!important;
 z-index:2!important;
 width:100%!important;
 max-width:1280px!important;
 margin-inline:auto!important;
 padding-inline:clamp(20px,3.8vw,48px)!important;
}
.panel:not(.panel--hero)>.wrap>.content{
 position:relative!important;
 z-index:2!important;
 width:100%!important;
 max-width:100%!important;
 margin-inline:auto!important;
}
.panel:not(.panel--hero) .sec-head{
 width:100%!important;
 max-width:760px!important;
 margin:0 auto clamp(30px,3.6vw,46px)!important;
 text-align:center!important;
}
.panel:not(.panel--hero) .sec-head h2,
.panel:not(.panel--hero) h2,
.panel:not(.panel--hero) .about-body h2,
.panel:not(.panel--hero) .contact-info h2{
 color:#f0eee7!important;
 -webkit-text-fill-color:#f0eee7!important;
 background:none!important;
 text-shadow:none!important;
 line-height:1.12!important;
 text-wrap:balance;
}
.panel:not(.panel--hero) .sec-head p,
.panel:not(.panel--hero) .sub,
.panel:not(.panel--hero) .section-note,
.panel:not(.panel--hero) .about-body p,
.panel:not(.panel--hero) .contact-info>p,
.panel:not(.panel--hero) .features li{
 color:rgba(240,238,231,.78)!important;
}
.panel:not(.panel--hero) .kicker,
.panel:not(.panel--hero) .sec-head .kicker,
.panel:not(.panel--hero) .about-body .kicker{
 color:#b5c8bd!important;
}
.panel:not(.panel--hero) .stats,
.panel:not(.panel--hero) .svc-grid,
.panel:not(.panel--hero) .steps,
.panel:not(.panel--hero) .guar-grid,
.panel:not(.panel--hero) .city-grid{
 align-items:stretch!important;
}
.stats{
 display:grid!important;
 grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:18px!important;
}
.svc-grid{
 display:grid!important;
 grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:20px!important;
}
.steps{
 display:grid!important;
 grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:20px!important;
}
.guar-grid{
 display:grid!important;
 grid-template-columns:repeat(4,minmax(0,1fr))!important;
 gap:18px!important;
}
.city-grid{
 display:grid!important;
 grid-template-columns:repeat(3,minmax(0,1fr))!important;
 gap:18px!important;
}
.about{
 display:grid!important;
 grid-template-columns:minmax(250px,.78fr) minmax(0,1.22fr)!important;
 align-items:center!important;
 gap:clamp(28px,5vw,68px)!important;
}
.contact-grid{
 display:grid!important;
 grid-template-columns:repeat(2,minmax(0,1fr))!important;
 align-items:start!important;
 gap:clamp(28px,5vw,64px)!important;
}
.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.call-block{
 box-sizing:border-box!important;
 border:1px solid rgba(232,235,224,.16)!important;
 border-radius:20px!important;
 background:linear-gradient(145deg,rgba(49,57,50,.92),rgba(37,44,38,.94))!important;
 box-shadow:0 16px 38px rgba(0,0,0,.16)!important;
 color:#f0eee7!important;
}
.stat,.svc,.step,.guar,.city{
 height:100%!important;
 min-width:0!important;
}
.stat{
 min-height:158px!important;
 padding:26px 20px!important;
 display:flex!important;
 flex-direction:column!important;
 align-items:center!important;
 justify-content:center!important;
 gap:8px!important;
 text-align:center!important;
}
.svc,.step,.guar,.city{
 min-height:220px!important;
 padding:clamp(22px,2.3vw,30px)!important;
 display:flex!important;
 flex-direction:column!important;
 align-items:flex-start!important;
}
.about-card{height:100%!important;padding:clamp(22px,2.4vw,32px)!important}
.rev-card{
 min-height:250px!important;
 padding:clamp(22px,2.4vw,30px)!important;
}
.call-block{padding:clamp(22px,2.4vw,32px)!important}
.stat .num{
 color:#b5c8bd!important;
 background:none!important;
 -webkit-background-clip:initial!important;
 -webkit-text-fill-color:#b5c8bd!important;
 filter:none!important;
}
.stat .lbl,.panel:not(.panel--hero) .stat .lbl{color:#b8beb4!important}
.about-card h3,.svc h3,.step h3,.guar h3,.city h3,.rev-card h3{
 color:#f0eee7!important;
 line-height:1.25!important;
}
.about-card p,.svc p,.step p,.guar p,.city p,.rev-card p{
 color:rgba(240,238,231,.76)!important;
}
.car-slide{
 overflow:hidden!important;
 border:1px solid rgba(232,235,224,.18)!important;
 border-radius:20px!important;
 background:#303730!important;
 box-shadow:0 16px 38px rgba(0,0,0,.2)!important;
}
.car-slide img{display:block!important;width:100%!important;object-fit:cover!important}
.project-quiz,#lead .lead-shell{
 background:linear-gradient(145deg,rgba(49,57,50,.97),rgba(37,44,38,.98))!important;
 border:1px solid rgba(232,235,224,.17)!important;
 border-radius:22px!important;
 box-shadow:0 18px 48px rgba(0,0,0,.2)!important;
 color:#f0eee7!important;
}
#quiz .quiz-field>span,#quiz .quiz-field legend,#quiz .quiz-step-label,
#lead .lead-copy h2,#lead .lead-copy p,#lead .site-lead-form label>span,
#lead .lead-simple-kicker b,#lead .lead-simple-choice>span{
 color:#edf0e9!important;
}
#quiz input:not([type=radio]),#quiz textarea,#quiz select,#quiz .quiz-select-trigger,
#lead input,#lead textarea,#lead select{
 background:#202720!important;
 color:#f0eee7!important;
 border:1px solid rgba(232,235,224,.2)!important;
 border-radius:12px!important;
 box-shadow:none!important;
}
#quiz input::placeholder,#quiz textarea::placeholder,#lead input::placeholder,#lead textarea::placeholder{color:#98a397!important}
#quiz .quiz-options label span,#quiz .quiz-controls button,#lead .choice{
 background:#303930!important;
 color:#e9ede5!important;
 border:1px solid rgba(232,235,224,.18)!important;
 border-radius:12px!important;
}
#quiz .quiz-options input:checked+span,#lead .choice.is-selected,#lead .choice[aria-pressed=true]{
 background:rgba(145,170,160,.2)!important;
 border-color:#91aaa0!important;
 color:#f0eee7!important;
}
#quiz .quiz-select-options{background:#303930!important;border:1px solid rgba(232,235,224,.18)!important}
#quiz .quiz-select-option{color:#e9ede5!important}
#quiz .quiz-select-option:hover,#quiz .quiz-select-option[aria-selected=true]{background:rgba(145,170,160,.18)!important;color:#fff!important}
#quiz .quiz-consent,#lead .lead-legal-links a,#lead .lead-consent span,#lead .lead-note{color:#b8beb4!important}
#quiz #quizNext,#quiz #quizSubmit,.btn-solid,.panel .btn-solid{
 background:#78958a!important;
 border-color:#78958a!important;
 color:#fff!important;
 box-shadow:0 9px 24px rgba(0,0,0,.18)!important;
}
#quiz #quizNext:hover,#quiz #quizSubmit:hover,.btn-solid:hover,.panel .btn-solid:hover{
 background:#66877c!important;border-color:#66877c!important;
}
.panel:not(.panel--hero) .btn-line{
 background:rgba(255,255,255,.035)!important;
 color:#edf0e9!important;
 border-color:rgba(232,235,224,.36)!important;
}
footer,.footer{
 background:#202620!important;
 color:#b8beb4!important;
 border-top:1px solid rgba(232,235,224,.14)!important;
}
footer a,.footer a{color:#e7ebe3!important}
@media(max-width:1250px){
 #header .nav{width:calc(100% - 40px)!important}
 #header .header-call,#header .header-messengers{display:none!important}
 #menu{max-width:calc(100vw - 280px)!important;gap:clamp(7px,.8vw,12px)!important}
 #menu a{font-size:10px!important}
 .stats,.guar-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}
 .svc-grid,.steps,.city-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important}
}
@media(max-width:1050px){
 #header .header-call,#header .header-messengers{display:none!important}
 #menu{max-width:calc(100vw - 260px)!important}
}
@media(max-width:860px){
 #header,#header.solid{height:68px!important}
 #header .nav{height:68px!important;width:calc(100% - 36px)!important}
 #header .logo{max-width:calc(100% - 64px)!important}
 #header .burger{display:block!important;margin-left:auto!important}
 #menu{
  position:fixed!important;
  top:auto!important;
  left:0!important;
  right:0!important;
  bottom:0!important;
  transform:translateY(105%)!important;
  width:100%!important;
  max-width:none!important;
  height:auto!important;
  display:flex!important;
  flex-direction:column!important;
  align-items:stretch!important;
  gap:4px!important;
  padding:18px 20px calc(22px + env(safe-area-inset-bottom))!important;
  background:#293129!important;
  border:1px solid rgba(232,235,224,.16)!important;
  border-radius:22px 22px 0 0!important;
  box-shadow:0 -18px 50px rgba(0,0,0,.36)!important;
 }
 #menu.open{transform:translateY(0)!important}
 #menu a{color:#e7ebe3!important;font-size:15px!important}
 #menu .sheet-handle span{background:#91aaa0!important}
 .panel:not(.panel--hero){padding-top:62px!important;padding-bottom:62px!important}
 .about,.contact-grid{grid-template-columns:1fr!important;gap:24px!important}
 .stats{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:12px!important}
 .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:14px!important}
 .stat{min-height:136px!important;padding:20px 14px!important}
 .svc,.step,.guar,.city{min-height:190px!important;padding:20px!important}
 .rev-card{padding:22px!important}
}
@media(max-width:600px){
 .panel:not(.panel--hero){padding-top:54px!important;padding-bottom:54px!important}
 .panel:not(.panel--hero)>.wrap{padding-inline:18px!important}
 .svc-grid,.steps,.guar-grid,.city-grid{grid-template-columns:1fr!important}
 .svc,.step,.guar,.city{min-height:0!important}
 .about-card,.call-block,.rev-card{border-radius:17px!important}
 .sec-head{margin-bottom:26px!important}
 .stat{min-height:124px!important}
}
@media(prefers-reduced-motion:reduce){.panel,.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.call-block,.car-slide{transition:none!important}}
/* FINAL PUBLIC PAGE OVERRIDES — real kitchen photography, unified copy typography and surfaces */
:root{
 --ep-bg:#252a25!important;--ep-paper:#303830!important;--ep-ink:#f0eee7!important;
 --ep-muted:#c0c4ba!important;--ep-line:rgba(232,235,224,.16)!important;
 --ep-accent:#91aaa0!important;--ep-font:'Manrope',Arial,sans-serif!important;
}
html,body{background:#252a25!important;color:#f0eee7!important;font-family:var(--ep-font)!important}
body,body *:not(svg):not(path):not(i):not(.icon){font-family:var(--ep-font)!important}
h1,h2,h3,h4,h5,h6{font-family:var(--ep-font)!important;font-weight:600!important;letter-spacing:-.035em!important}
p,li,a,button,label,input,textarea,select,small,strong,span{font-family:var(--ep-font)!important}
.panel:not(.panel--hero),#about,#process,.local-seo-panel,#lead,#quiz,#contacts{
 background:#252a25!important;color:var(--ep-ink)!important;
}
.panel:not(.panel--hero)>.bg,.panel--dark>.bg,
#about>.bg,#process>.bg,.local-seo-panel>.bg,
#lead>.bg,#quiz>.bg,#contacts>.bg{
 display:block!important;position:absolute!important;inset:0!important;z-index:0!important;
 opacity:1!important;visibility:visible!important;filter:saturate(.82) brightness(.66)!important;
 background-size:cover!important;background-position:center center!important;background-repeat:no-repeat!important;
 pointer-events:none!important;
}
.panel:not(.panel--hero)>.bg:after,.panel--dark>.bg:after,
#about>.bg:after,#process>.bg:after,.local-seo-panel>.bg:after,
#lead>.bg:after,#quiz>.bg:after,#contacts>.bg:after{
 content:""!important;position:absolute!important;inset:0!important;display:block!important;
 background:linear-gradient(90deg,rgba(20,25,21,.84),rgba(20,25,21,.68) 52%,rgba(20,25,21,.82))!important;
}
.panel:not(.panel--hero)>.wrap,.panel:not(.panel--hero)>.content,
#about>.wrap,#process>.wrap,.local-seo-panel>.wrap,
#lead>.wrap,#quiz>.wrap,#contacts>.wrap{position:relative!important;z-index:2!important}
.panel:not(.panel--hero) h2,.panel:not(.panel--hero) h3,
.panel:not(.panel--hero) .sec-head h2,.panel:not(.panel--hero) .about-body h2,
#about h2,#process h2,#lead h2,#quiz h2,#contacts h2{
 color:#f0eee7!important;-webkit-text-fill-color:#f0eee7!important;background:none!important;
}
.panel:not(.panel--hero) p,.panel:not(.panel--hero) .sub,
.panel:not(.panel--hero) .sec-head p,.panel:not(.panel--hero) .section-note,
.panel:not(.panel--hero) .about-body p,#lead p,#quiz p,#contacts p{color:#c0c4ba!important}
.panel .kicker,.panel .eyebrow,.sec-head .kicker,.about-body .kicker{color:#a9c1b5!important;-webkit-text-fill-color:#a9c1b5!important}
.stat,.svc,.guar,.step,.about-card,.rev-card,.car-slide,.empty,.city,.call-block,
#lead .lead-shell,#quiz .project-quiz{
 background:rgba(43,51,44,.94)!important;color:#f0eee7!important;
 border:1px solid rgba(232,235,224,.17)!important;border-radius:16px!important;
 box-shadow:0 14px 36px rgba(0,0,0,.2)!important;backdrop-filter:blur(8px)!important;
}
.stat .num,.step .n{color:#b5c8bd!important;-webkit-text-fill-color:#b5c8bd!important;background:none!important}
.stat .lbl,.svc p,.guar p,.step p,.rev-sub,.rev-text,.about-card p,.features li,.city p{color:#c0c4ba!important}
.stat h3,.svc h3,.guar h3,.step h3,.rev-name,.about-card h3,.city h3{color:#f0eee7!important}
#header,#header.solid{background:rgba(35,41,36,.96)!important;color:#f0eee7!important;border-bottom:1px solid var(--ep-line)!important;box-shadow:0 8px 26px rgba(0,0,0,.18)!important;backdrop-filter:blur(18px)!important}
#header a,#menu a,#header .header-call{color:#e8ebe4!important}
#menu{background:#292f29!important}
#menu a.active,#menu a:hover{color:#a9c1b5!important}
#header .header-messengers>a{background:#303830!important;border:1px solid var(--ep-line)!important;color:#f0eee7!important}
footer,.footer{background:#202620!important;color:#c0c4ba!important;border-top:1px solid var(--ep-line)!important}
footer a,.footer a,footer .flogo{color:#e8ebe4!important}
#lead .lead-copy h2,#lead .lead-copy p,#lead .site-lead-form label>span,
#lead .lead-simple-kicker b,#lead .lead-simple-choice>span,
#quiz .quiz-field>span,#quiz .quiz-field legend,#quiz .quiz-step-label{color:#f0eee7!important}
#lead input,#lead textarea,#lead select,#quiz input:not([type=radio]),#quiz textarea,#quiz select,#quiz .quiz-select-trigger{
 background:#222922!important;color:#f0eee7!important;border:1px solid var(--ep-line)!important;
 border-radius:9px!important;box-shadow:none!important;font:500 14px/1.5 var(--ep-font)!important;
}
#lead input::placeholder,#lead textarea::placeholder,#quiz input::placeholder,#quiz textarea::placeholder{color:#a0a99f!important}
#lead .choice,#quiz .quiz-options label span,#quiz .quiz-controls button,#quiz .quiz-select-options{
 background:#303830!important;color:#f0eee7!important;border:1px solid var(--ep-line)!important;
}
#lead .choice.is-selected,#lead .choice[aria-pressed=true],#quiz .quiz-options input:checked+span,
#quiz .quiz-select-option:hover,#quiz .quiz-select-option[aria-selected=true]{
 background:rgba(145,170,160,.2)!important;border-color:#91aaa0!important;color:#fff!important;
}
#quiz .quiz-select-option{color:#f0eee7!important}
#quiz .quiz-consent,#lead .lead-legal-links a,#lead .lead-consent span,#lead .lead-note{color:#c0c4ba!important}
#quiz #quizNext,#quiz #quizSubmit{background:#829d91!important;color:#172019!important;border-color:#829d91!important}
.btn,.panel .btn,.c-action,.site-lead-form .lead-submit,#quiz button,
.quiz-messengers>a,.footer-contact-icons>a,.car-nav,.lb-nav,.lb-close,.cookie-bar .btn{
 font-family:var(--ep-font)!important;font-weight:650!important;letter-spacing:.01em!important;
 text-transform:none!important;box-shadow:none!important;transition:background .2s ease,border-color .2s ease,color .2s ease,transform .2s ease!important;
}
.btn,.panel .btn,.site-lead-form .lead-submit,#quiz button:not(.quiz-select-option),.cookie-bar .btn{
 min-height:46px!important;padding:12px 21px!important;border-radius:9px!important;
 border:1px solid rgba(145,170,160,.42)!important;font-size:13px!important;line-height:1.25!important;
}
.btn-solid,.panel .btn-solid,.site-lead-form .lead-submit,#quiz #quizNext,#quiz #quizSubmit,.cookie-bar .btn{
 background:#829d91!important;color:#172019!important;border-color:#829d91!important;
}
.btn-solid:hover,.panel .btn-solid:hover,.site-lead-form .lead-submit:hover,#quiz #quizNext:hover,#quiz #quizSubmit:hover,.cookie-bar .btn:hover{
 background:#a0b7aa!important;color:#172019!important;transform:translateY(-1px)!important;
}
.btn-line,.panel:not(.panel--hero) .btn-line{
 background:rgba(255,255,255,.035)!important;color:#f0eee7!important;border:1px solid rgba(232,235,224,.34)!important;
}
.btn-line:hover,.panel:not(.panel--hero) .btn-line:hover{background:rgba(145,170,160,.14)!important;border-color:#91aaa0!important;transform:translateY(-1px)!important}
.c-action,.quiz-messengers>a,.footer-contact-icons>a,.car-nav,.lb-nav,.lb-close{
 background:#303830!important;color:#f0eee7!important;border:1px solid var(--ep-line)!important;border-radius:9px!important;
}
.c-action.c-call{background:#829d91!important;color:#172019!important;border-color:#829d91!important}
.car-nav:hover,.lb-nav:hover,.lb-close:hover{background:#829d91!important;color:#172019!important}
.scroll-cue{color:#f0eee7!important;font:700 10px/1.2 var(--ep-font)!important;letter-spacing:.16em!important;text-transform:uppercase!important}
.scroll-cue span{color:inherit!important}
.scroll-cue-arrow{color:#a9c1b5!important}
.btn:focus-visible,button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{outline:2px solid #91aaa0!important;outline-offset:3px!important}
@media(max-width:860px){#menu{background:#292f29!important}#menu a{color:#f0eee7!important}}
@media(max-width:600px){.panel:not(.panel--hero){padding-top:62px!important;padding-bottom:62px!important}.btn,.panel .btn,.site-lead-form .lead-submit,#quiz button:not(.quiz-select-option),.cookie-bar .btn{min-height:46px!important;padding:12px 16px!important;font-size:12px!important}}



/* SITE-WIDE FINAL REPAIR: consistent photo sections, copy and typography */
:root{--site-deep:#242923!important;--site-deep-2:#292f29!important;--site-card:#303830!important;--site-ink:#f0eee7!important;--site-muted:#c0c4ba!important;--site-line:rgba(232,235,224,.16)!important;--site-accent:#91aaa0!important}
html,body{background:#242923!important;color:#f0eee7!important}
body{font-family:'Manrope',Arial,sans-serif!important}
body *:not(svg):not(path):not(i):not(.icon){font-family:'Manrope',Arial,sans-serif!important}
h1,h2,h3,h4,h5,h6{font-family:'Manrope',Arial,sans-serif!important;font-weight:600!important;letter-spacing:-.025em!important}
.panel:not(.panel--hero),.panel--dark,.panel--center,.project-quiz-panel,#about,#works,#reviews,#services,#process,#guarantees,#cities,#consult,#contacts,#quiz,.local-seo-panel{
 position:relative!important;background-color:#242923!important;color:#f0eee7!important;isolation:isolate!important
}
.panel--dark>.bg,.panel>.bg,#about>.bg,#works>.bg,#reviews>.bg,#services>.bg,#process>.bg,#guarantees>.bg,#cities>.bg,#consult>.bg,#contacts>.bg,#quiz>.bg{
 display:block!important;visibility:visible!important;opacity:1!important;position:absolute!important;inset:0!important;
 width:100%!important;height:100%!important;z-index:0!important;pointer-events:none!important;
 background-color:#242923!important;background-size:cover!important;background-position:center center!important;background-repeat:no-repeat!important;
 filter:saturate(.78) brightness(.66)!important
}
.panel--dark>.bg:after,.panel>.bg:after{
 content:""!important;display:block!important;position:absolute!important;inset:0!important;
 background:linear-gradient(90deg,rgba(20,25,21,.78),rgba(20,25,21,.62) 50%,rgba(20,25,21,.78))!important
}
.panel--dark>.wrap,.panel>.wrap,.panel>.content{position:relative!important;z-index:1!important}
.panel:not(.panel--hero) .content,.panel:not(.panel--hero) .wrap{color:#f0eee7!important}
.panel:not(.panel--hero) h2,.panel:not(.panel--hero) h3,.panel:not(.panel--hero) .sec-head h2,.panel:not(.panel--hero) .about-body h2{color:#f0eee7!important;-webkit-text-fill-color:#f0eee7!important;background:none!important}
.panel:not(.panel--hero) p,.panel:not(.panel--hero) .sub,.panel:not(.panel--hero) .sec-head p,.panel:not(.panel--hero) .about-body p,.panel:not(.panel--hero) li{color:#c0c4ba!important}
.panel:not(.panel--hero) .kicker,.panel:not(.panel--hero) .eyebrow{color:#a9c1b5!important;-webkit-text-fill-color:#a9c1b5!important}
.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.car-slide,.call-block,.lead-shell,.project-quiz{
 background:rgba(45,53,46,.94)!important;color:#f0eee7!important;border:1px solid rgba(232,235,224,.16)!important;border-radius:15px!important;box-shadow:0 12px 30px rgba(0,0,0,.18)!important
}
.stat h3,.svc h3,.step h3,.guar h3,.city h3,.about-card h3,.rev-name{color:#f0eee7!important}
.stat p,.svc p,.step p,.guar p,.city p,.about-card p,.rev-text{color:#c0c4ba!important}
#header,#header.solid{background:rgba(35,41,36,.97)!important;color:#f0eee7!important;border-bottom:1px solid var(--site-line)!important}
#menu{background:#292f29!important}
#menu a,#header a{color:#e8ebe4!important}
footer,.footer{background:#202620!important;color:#c0c4ba!important}
footer a,.footer a{color:#e8ebe4!important}
#lead,#quiz,#contacts{background-color:#242923!important;color:#f0eee7!important}
#lead input,#lead textarea,#lead select,#quiz input:not([type=radio]),#quiz textarea,#quiz select,#quiz .quiz-select-trigger{background:#202620!important;color:#f0eee7!important;border:1px solid var(--site-line)!important}
.btn,.btn-solid,.btn-line,.car-nav,.lb-nav,.lb-close,.c-action,.site-lead-form button,#quiz button,.cookie-bar button{
 font-family:'Manrope',Arial,sans-serif!important;font-weight:650!important;text-transform:none!important;letter-spacing:.01em!important;border-radius:9px!important;box-shadow:none!important;transition:background .18s ease,border-color .18s ease,color .18s ease,transform .18s ease!important
}
.btn-solid,.site-lead-form button[type=submit],#quiz button[type=submit],#quiz #quizNext,#quiz #quizSubmit{background:#829d91!important;color:#172019!important;border:1px solid #829d91!important}
.btn-line{background:rgba(255,255,255,.035)!important;color:#f0eee7!important;border:1px solid rgba(232,235,224,.32)!important}
.btn:hover,.car-nav:hover,.lb-nav:hover,.lb-close:hover,.c-action:hover{transform:translateY(-1px)!important}
.scroll-cue{font-family:'Manrope',Arial,sans-serif!important;color:#e8ebe4!important;letter-spacing:.14em!important}
.swipe-hint{font-family:'Manrope',Arial,sans-serif!important;color:#c0c4ba!important;letter-spacing:.1em!important}
@media(max-width:860px){#menu{background:#292f29!important}#menu a{color:#f0eee7!important}}



/* Refined, lighter photographic direction — no dark edge bands or heavy overlays. */
:root{--site-deep:#343a34!important;--site-deep-2:#3b423b!important;--site-card:rgba(48,57,49,.78)!important;--site-ink:#f4f1e9!important;--site-muted:#d0d2c8!important;--site-accent:#a8bdb0!important}
html,body{background:#343a34!important;color:#f4f1e9!important}
body{background:linear-gradient(180deg,#394039 0%,#343a34 48%,#394039 100%)!important}
.panel:not(.panel--hero),.panel:not(.panel--hero):nth-of-type(even),.panel:not(.panel--hero):nth-of-type(odd),#lead,#quiz,#contacts{background-color:#343a34!important}
.panel::before,.panel::after{display:none!important}
.panel:not(.panel--hero)>.bg,.panel--dark>.bg,#about>.bg,#works>.bg,#reviews>.bg,#services>.bg,#process>.bg,#guarantees>.bg,#cities>.bg,#consult>.bg,#contacts>.bg,#quiz>.bg{opacity:1!important;filter:saturate(.9) brightness(.96)!important;background-position:center!important}
.panel:not(.panel--hero)>.bg:after,.panel--dark>.bg:after,.panel>.bg:after{background:linear-gradient(90deg,rgba(31,37,32,.48),rgba(31,37,32,.30) 50%,rgba(31,37,32,.48))!important}
.panel:not(.panel--hero) h2,.panel:not(.panel--hero) h3,.panel:not(.panel--hero) .sec-head h2{color:#f4f1e9!important}
.panel:not(.panel--hero) p,.panel:not(.panel--hero) .sub,.panel:not(.panel--hero) li{color:#d0d2c8!important}
.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.call-block,.project-quiz,#lead .lead-shell{background:rgba(43,51,44,.78)!important;border:1px solid rgba(238,239,229,.13)!important;border-radius:18px!important;box-shadow:0 12px 30px rgba(0,0,0,.12)!important;backdrop-filter:blur(5px)!important;-webkit-backdrop-filter:blur(5px)!important}
.panel--hero .hero-photo:after{background:linear-gradient(90deg,rgba(24,31,26,.58) 0%,rgba(24,31,26,.30) 56%,rgba(24,31,26,.10) 100%),linear-gradient(0deg,rgba(24,31,26,.22),transparent 44%)!important}
.panel--hero .scroll-cue{left:50%!important;right:auto!important;bottom:30px!important;transform:translateX(-50%)!important;display:flex!important;align-items:center!important;justify-content:center!important;gap:10px!important;width:max-content!important;text-align:center!important}
.panel--hero .scroll-cue-arrow{animation:ostCue 1.8s ease-in-out infinite}
@keyframes ostCue{0%,100%{transform:translateY(0);opacity:.72}50%{transform:translateY(5px);opacity:1}}
html.js .reveal:not(.in),html.js .rv:not(.in){opacity:0!important;transform:translate3d(0,16px,0)!important;transition:opacity .58s cubic-bezier(.2,.7,.2,1),transform .68s cubic-bezier(.2,.7,.2,1)!important;will-change:opacity,transform}
html.js .reveal.in,html.js .rv.in{opacity:1!important;transform:translate3d(0,0,0)!important;will-change:auto}
.btn,.quiz-controls button,.car-nav,.lb-nav,.lb-close,.c-action,.quiz-messengers>a,.footer-contact-icons>a,#menu a,.header-messengers>a{transition:transform .22s ease,background-color .22s ease,border-color .22s ease,color .22s ease,box-shadow .22s ease!important}
@media(hover:hover) and (pointer:fine){.btn:hover,.quiz-controls button:hover,.car-nav:hover,.lb-nav:hover,.lb-close:hover,.c-action:hover,.quiz-messengers>a:hover,.footer-contact-icons>a:hover{transform:translateY(-2px)!important}.stat:hover,.svc:hover,.step:hover,.guar:hover,.city:hover,.about-card:hover,.rev-card:hover,.call-block:hover{transform:translateY(-3px)!important;border-color:rgba(168,189,176,.34)!important}.car-slide img{transition:transform .55s cubic-bezier(.2,.7,.2,1)!important}.car-slide:hover img{transform:scale(1.025)!important}}
.quiz-step-label{display:flex!important;align-items:center!important;gap:13px!important;margin-bottom:22px!important}
.quiz-step-label b{display:inline-flex!important;align-items:baseline!important;gap:4px!important;white-space:nowrap!important}
.quiz-step-label b i{font-style:normal!important;font-size:10px!important;opacity:.62!important}
.quiz-progress{overflow:hidden!important}
.quiz-progress span{display:block!important;height:100%!important;transition:width .38s cubic-bezier(.2,.7,.2,1)!important}
.quiz-step[hidden]{display:none!important}
#quiz .quiz-controls{display:flex!important;align-items:center!important;justify-content:space-between!important;gap:12px!important;margin-top:24px!important}
#quiz #quizNext,#quiz #quizSubmit{min-width:190px!important}
@media(max-width:760px){.panel--hero .scroll-cue{display:flex!important;bottom:20px!important}.panel--hero .wrap{padding-bottom:86px!important}}
@media(max-width:480px){.panel--hero .scroll-cue{bottom:15px!important;font-size:9px!important}.panel--hero .wrap{padding-bottom:82px!important}#quiz .quiz-controls{display:grid!important;grid-template-columns:1fr 1.5fr!important}#quiz #quizNext,#quiz #quizSubmit{min-width:0!important}}
@media(prefers-reduced-motion:reduce){.js .reveal{opacity:1!important;transform:none!important;transition:none!important}.panel--hero .scroll-cue-arrow{animation:none!important}*,*::before,*::after{scroll-behavior:auto!important;transition-duration:.01ms!important;animation-duration:.01ms!important;animation-iteration-count:1!important}}
</style>







<style id="responsive-premium-polish">
/* Responsive premium layer — keeps CMS content and form contract intact */
:root{--site-gutter:clamp(18px,4.2vw,76px);--site-max:1440px}
html{scroll-behavior:smooth;scroll-padding-top:88px}
body{overflow-x:clip}
.wrap{width:min(100% - 2*var(--site-gutter),var(--site-max));max-width:var(--site-max);padding-left:0;padding-right:0}
.panel{min-height:min(100svh,980px);padding-block:clamp(88px,10vw,148px)}
.panel .bg{inset:-8% 0}
.scroll-cue{left:50%!important;right:auto!important;bottom:clamp(20px,3.2vh,38px)!important;transform:translateX(-50%)!important;width:max-content;max-width:calc(100% - 32px);text-align:center!important;z-index:20}
.scroll-cue .line{margin-inline:auto!important}
.gold-divider{width:min(100% - 2*var(--site-gutter),var(--site-max));margin-inline:auto;display:flex;align-items:center;gap:14px;opacity:.72}
.gold-divider i{height:1px;flex:1;background:linear-gradient(90deg,transparent,rgba(181,156,136,.55))}
.gold-divider b{display:block;width:6px;height:6px;border:1px solid #b59c88;transform:rotate(45deg);background:#363432}
#quiz{padding-block:clamp(76px,9vw,132px);background:#e9e3da!important;color:#363432!important}
#quiz>.bg{opacity:.16;filter:saturate(.65)}
#quiz .wrap{position:relative;z-index:2}
#quiz .content{width:100%;max-width:980px;margin-inline:auto}
#quiz .sec-head{max-width:720px;margin:0 auto clamp(28px,4vw,48px);text-align:center}
#quiz .sec-head h2{font-size:clamp(34px,5vw,62px);line-height:1.04;margin:12px 0 16px;color:#363432}
#quiz .sec-head p{max-width:620px;margin-inline:auto;color:#6e6962;line-height:1.75}
#quiz .project-quiz{display:grid;gap:clamp(20px,3vw,34px);padding:clamp(22px,4.5vw,52px);background:linear-gradient(145deg,#f8f5ef,#e8e0d5);border:1px solid rgba(75,67,58,.15);border-radius:26px;box-shadow:0 28px 80px rgba(48,40,31,.13);color:#363432}
#quiz .quiz-progress{height:4px;border-radius:20px;background:rgba(54,52,50,.12);overflow:hidden}
#quiz .quiz-progress span{display:block;height:100%;border-radius:20px;background:linear-gradient(90deg,#78958d,#54919c);transition:width .45s ease}
#quiz .quiz-step{min-width:0;display:grid;gap:24px}
#quiz .quiz-step[hidden]{display:none!important}
#quiz .quiz-step-label{display:flex;align-items:center;gap:16px;padding-bottom:16px;border-bottom:1px solid rgba(54,52,50,.14)}
#quiz .quiz-step-label>b{font:600 13px/1 Manrope,Arial,sans-serif;letter-spacing:.12em;color:#78958d}
#quiz .quiz-step-label>b i{font-style:normal;color:#a49b90}
#quiz .quiz-step-label>span{font-size:clamp(16px,2vw,20px);font-weight:600;color:#363432}
#quiz .quiz-field{display:grid;gap:11px;min-width:0;margin:0;padding:0;border:0}
#quiz .quiz-field>span,#quiz .quiz-field legend{font-size:12px;font-weight:650;letter-spacing:.035em;color:#625d56}
#quiz .quiz-field select,#quiz .quiz-field input:not([type=radio]),#quiz .quiz-field textarea{width:100%;min-height:54px;padding:14px 17px;border:1px solid rgba(54,52,50,.2)!important;border-radius:13px!important;background:#fbfaf7!important;color:#363432!important;font-family:inherit;font-size:15px;font-weight:500;line-height:1.4;box-shadow:0 3px 12px rgba(54,52,50,.035)!important}
#quiz .quiz-field select{appearance:none;-webkit-appearance:none;padding-right:48px;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%2378958d' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E")!important;background-repeat:no-repeat!important;background-position:right 17px center!important}
#quiz .quiz-field select:focus,#quiz .quiz-field input:focus,#quiz .quiz-field textarea:focus{outline:0!important;border-color:#78958d!important;box-shadow:0 0 0 4px rgba(120,149,141,.14)!important}
#quiz .quiz-options{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
#quiz .quiz-options label{position:relative;display:flex;align-items:center;min-height:58px;padding:14px 16px;border:1px solid rgba(54,52,50,.16);border-radius:13px;background:rgba(255,255,255,.52);cursor:pointer;transition:border-color .2s,background .2s,transform .2s}
#quiz .quiz-options label:hover{transform:translateY(-2px);border-color:#78958d;background:#fff}
#quiz .quiz-options input{position:absolute;opacity:0;pointer-events:none}
#quiz .quiz-options label:has(input:checked){border-color:#78958d;background:#e4eeea;box-shadow:inset 0 0 0 1px #78958d}
#quiz .quiz-options label:has(input:checked) span{color:#365b55}
#quiz .quiz-options label span{font-size:14px;font-weight:600;color:#494640}
#quiz .quiz-actions{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
#quiz button,#quiz .btn{min-height:52px;border-radius:999px}
#quiz .quiz-step-label,#quiz .quiz-field,#quiz .quiz-options{min-width:0}
@media(min-width:1600px){.wrap{width:min(100% - 144px,1560px);max-width:1560px}.panel{padding-block:clamp(130px,9vw,180px)}}
@media(min-width:1920px){.wrap{width:min(100% - 180px,1680px);max-width:1680px}.panel{min-height:min(100svh,1080px)}}
@media(max-width:900px){.panel{min-height:auto;padding-block:100px}.panel#hero{min-height:100svh;padding-block:110px 100px}.wrap{width:calc(100% - 40px)}}
@media(max-width:600px){:root{--site-gutter:18px}.wrap{width:calc(100% - 36px)}.panel{padding-block:76px}.panel#hero{min-height:100svh;padding-block:100px 100px}.scroll-cue{font-size:9px;letter-spacing:3px;bottom:18px!important}.gold-divider{gap:9px}#quiz{padding-block:76px}#quiz .project-quiz{padding:21px 17px;border-radius:19px;gap:22px}#quiz .quiz-options{grid-template-columns:1fr;gap:8px}#quiz .quiz-options label{min-height:54px}#quiz .quiz-step{gap:19px}#quiz .quiz-step-label{gap:11px}#quiz .sec-head{margin-bottom:26px}#quiz .sec-head h2{font-size:clamp(32px,9vw,43px)}}
@media(max-width:380px){.wrap{width:calc(100% - 30px)}#quiz .project-quiz{padding:18px 14px}#quiz .quiz-options label{padding:12px 13px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}
</style>

<style id="ostrovsky-unified-design-system-2026">
:root{--site-bg:#F2EFE8;--site-bg-soft:#EAE5DC;--site-card:#FAF8F3;--site-ink:#2D302D;--site-muted:#706F68;--site-accent:#559B98;--site-accent-dark:#367C79;--site-line:rgba(45,48,45,.14);--site-shadow:0 16px 42px rgba(48,43,35,.09);--site-font:'Manrope',Arial,sans-serif}
html{scroll-behavior:smooth;scroll-padding-top:86px}html,body{background:var(--site-bg)!important;color:var(--site-ink)!important;font-family:var(--site-font)!important}
body{background-image:linear-gradient(180deg,#F5F2EC,#F0ECE4 54%,#F3F0E9)!important}
body::before{background:radial-gradient(900px 540px at 88% 0%,rgba(85,155,152,.075),transparent 66%),radial-gradient(780px 480px at 4% 48%,rgba(185,166,139,.08),transparent 68%),linear-gradient(180deg,#F5F2EC,#EEEAE2)!important}body::after{opacity:.16!important}
body,body *:not(svg):not(path):not(i):not(.icon){font-family:var(--site-font)}h1,h2,h3,h4,h5,h6{font-family:var(--site-font)!important;letter-spacing:-.035em!important;color:var(--site-ink)}p{line-height:1.72}
.panel:not(.panel--hero){background-color:var(--site-bg)!important;color:var(--site-ink)!important}.panel.panel--center:not(.panel--dark):not(.panel--hero){background-color:var(--site-bg-soft)!important}
.panel:not(.panel--hero)>.bg{opacity:.22!important;filter:saturate(.78) contrast(.96)!important;background-size:cover!important;background-position:center!important}
.panel:not(.panel--hero):not(.panel--dark)>.bg:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(242,239,232,.9),rgba(242,239,232,.7) 52%,rgba(242,239,232,.9))!important}
.panel.panel--dark:not(.panel--hero){background-color:#303835!important;color:#F4F1EA!important}.panel.panel--dark>.bg{opacity:.42!important;filter:saturate(.72) brightness(.78)!important}
.panel.panel--dark>.bg:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(32,40,36,.78),rgba(32,40,36,.55) 52%,rgba(32,40,36,.82))!important}
.panel.panel--dark h1,.panel.panel--dark h2,.panel.panel--dark h3,.panel.panel--dark .sec-head h2{color:#F4F1EA!important}.panel.panel--dark p,.panel.panel--dark .sec-head p,.panel.panel--dark .sub{color:#D0D0C8!important}
.panel:not(.panel--dark) .sec-head h2,.panel:not(.panel--dark) h2,.panel:not(.panel--dark) h3{color:var(--site-ink)!important}.panel:not(.panel--dark) p,.panel:not(.panel--dark) .sec-head p,.panel:not(.panel--dark) .section-note{color:var(--site-muted)!important}
.kicker,.eyebrow,.sec-head .kicker,.about-body .kicker{color:var(--site-accent-dark)!important;-webkit-text-fill-color:var(--site-accent-dark)!important;letter-spacing:.13em!important}
.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.call-block,.car-slide,#lead .lead-shell{background:var(--site-card)!important;color:var(--site-ink)!important;border:1px solid var(--site-line)!important;border-radius:12px!important;box-shadow:var(--site-shadow)!important;backdrop-filter:none!important}
.panel--dark .stat,.panel--dark .svc,.panel--dark .step,.panel--dark .guar,.panel--dark .city,.panel--dark .about-card,.panel--dark .rev-card,.panel--dark .call-block{background:rgba(248,246,239,.075)!important;color:#F4F1EA!important;border-color:rgba(244,241,234,.17)!important;box-shadow:0 12px 30px rgba(0,0,0,.12)!important}
.stat .num,.step .n{color:var(--site-accent-dark)!important;-webkit-text-fill-color:var(--site-accent-dark)!important;background:none!important}.stat .lbl,.svc p,.step p,.guar p,.city p,.about-card p,.rev-text,.rev-sub{color:var(--site-muted)!important}
.panel--dark .stat .lbl,.panel--dark .svc p,.panel--dark .step p,.panel--dark .guar p,.panel--dark .city p,.panel--dark .about-card p,.panel--dark .rev-text,.panel--dark .rev-sub{color:#D0D0C8!important}
.stat h3,.svc h3,.step h3,.guar h3,.city h3,.about-card h3,.rev-name{color:var(--site-ink)!important}.panel--dark .stat h3,.panel--dark .svc h3,.panel--dark .step h3,.panel--dark .guar h3,.panel--dark .city h3,.panel--dark .about-card h3,.panel--dark .rev-name{color:#F4F1EA!important}
#header,#header.solid{background:rgba(246,243,236,.93)!important;color:var(--site-ink)!important;border-bottom:1px solid var(--site-line)!important;box-shadow:0 5px 22px rgba(45,48,45,.055)!important;backdrop-filter:blur(16px)!important;-webkit-backdrop-filter:blur(16px)!important}
#header a,#menu a,#header .header-call{color:var(--site-ink)!important}#header .brand-txt .sub{color:var(--site-muted)!important}#header .header-messengers>a{background:#FAF8F3!important;border:1px solid var(--site-line)!important}
#menu{background:#F7F4EE!important;border:1px solid var(--site-line)!important;box-shadow:0 18px 48px rgba(45,48,45,.1)!important}#menu a.active,#menu a:hover{color:var(--site-accent-dark)!important;background:rgba(85,155,152,.08)!important}
footer,.footer{background:#E8E3DA!important;color:#66665F!important;border-top:1px solid var(--site-line)!important}footer a,.footer a,footer .flogo{color:var(--site-ink)!important}
.gold-divider{display:flex!important;align-items:center!important;gap:13px!important;max-width:var(--site-max,1440px)!important;margin:8px auto!important;opacity:.82!important}.gold-divider i{height:1px!important;flex:1!important;background:linear-gradient(90deg,transparent,rgba(143,132,112,.58),transparent)!important}.gold-divider b{display:block!important;width:6px!important;height:6px!important;border:1px solid var(--site-accent)!important;background:var(--site-bg)!important;transform:rotate(45deg)!important}
.btn,.panel .btn,.c-action,.site-lead-form .lead-submit,#quiz button,.quiz-messengers>a,.footer-contact-icons>a,.car-nav,.lb-nav,.lb-close,.cookie-bar .btn{font-family:var(--site-font)!important;font-weight:650!important;letter-spacing:.01em!important;text-transform:none!important;box-shadow:none!important;border-radius:8px!important;transition:background .2s ease,border-color .2s ease,color .2s ease,transform .2s ease!important}
.btn,.panel .btn,.site-lead-form .lead-submit,#quiz button:not(.quiz-select-option),.cookie-bar .btn{min-height:48px!important;padding:13px 22px!important;font-size:13px!important;line-height:1.25!important}
.btn-solid,.panel .btn-solid,.site-lead-form .lead-submit,#quiz #quizNext,#quiz #quizSubmit,.cookie-bar .btn{background:var(--site-accent-dark)!important;color:#fff!important;border:1px solid var(--site-accent-dark)!important}.btn-solid:hover,.panel .btn-solid:hover,.site-lead-form .lead-submit:hover,#quiz #quizNext:hover,#quiz #quizSubmit:hover,.cookie-bar .btn:hover{background:#2F706E!important;border-color:#2F706E!important;transform:translateY(-1px)!important}
.btn-line,.panel .btn-line,.btn-outline,.btn-ghost{background:transparent!important;color:var(--site-ink)!important;border:1px solid rgba(45,48,45,.28)!important}.panel--dark .btn-line,.panel--dark .btn-outline,.panel--dark .btn-ghost{color:#F4F1EA!important;border-color:rgba(244,241,234,.32)!important}.btn-line:hover,.btn-outline:hover,.btn-ghost:hover{background:rgba(85,155,152,.08)!important;border-color:var(--site-accent)!important}
#quiz{background:#EAE5DC!important;color:var(--site-ink)!important}#quiz>.bg{opacity:.14!important;filter:saturate(.68)!important}#quiz .sec-head h2{color:var(--site-ink)!important}#quiz .sec-head p{color:var(--site-muted)!important}
#quiz .project-quiz{background:#F9F6F0!important;color:var(--site-ink)!important;border:1px solid rgba(45,48,45,.15)!important;border-radius:14px!important;box-shadow:0 18px 46px rgba(48,43,35,.09)!important;backdrop-filter:none!important}
#quiz .quiz-step-label{color:var(--site-ink)!important}#quiz .quiz-step-label>b{background:rgba(85,155,152,.09)!important;color:var(--site-accent-dark)!important;border:1px solid rgba(85,155,152,.24)!important;border-radius:6px!important}
#quiz .quiz-field>label,#quiz .quiz-field>span,#quiz .quiz-field legend{color:var(--site-ink)!important;font-weight:650!important;font-size:14px!important}
#quiz .quiz-field input:not([type=radio]),#quiz .quiz-field textarea{background:#FFFDF9!important;color:var(--site-ink)!important;border:1px solid rgba(45,48,45,.2)!important;border-radius:8px!important;min-height:54px!important;padding:14px 16px!important;font:500 15px/1.5 var(--site-font)!important}
#quiz .quiz-field input::placeholder,#quiz .quiz-field textarea::placeholder{color:#8B8981!important;opacity:1!important}#quiz .quiz-field input:focus,#quiz .quiz-field textarea:focus{outline:none!important;border-color:var(--site-accent)!important;box-shadow:0 0 0 3px rgba(85,155,152,.13)!important}
#quiz .quiz-select-wrap{position:relative!important;min-width:0!important}#quiz .quiz-select-native{position:absolute!important;width:1px!important;height:1px!important;opacity:0!important;clip-path:inset(50%)!important;overflow:hidden!important;pointer-events:none!important;margin:0!important;padding:0!important;border:0!important}
#quiz .quiz-select-trigger{display:flex!important;align-items:center!important;justify-content:space-between!important;width:100%!important;min-height:54px!important;padding:14px 16px!important;background:#FFFDF9!important;color:var(--site-ink)!important;border:1px solid rgba(45,48,45,.2)!important;border-radius:8px!important;text-align:left!important}
#quiz .quiz-select-trigger:focus-visible,#quiz .quiz-select-option:focus-visible{outline:3px solid rgba(85,155,152,.25)!important;outline-offset:2px!important}
#quiz .quiz-select-options{background:#FFFDF9!important;border:1px solid var(--site-line)!important;border-radius:8px!important;box-shadow:0 14px 34px rgba(45,48,45,.14)!important;z-index:30!important}
#quiz .quiz-select-option{display:block!important;width:100%!important;min-height:46px!important;padding:12px 15px!important;color:var(--site-ink)!important;text-align:left!important}#quiz .quiz-select-option:hover,#quiz .quiz-select-option[aria-selected=true]{background:rgba(85,155,152,.1)!important;color:var(--site-accent-dark)!important}
#quiz .quiz-options{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:10px!important}#quiz .quiz-options label span{display:flex!important;align-items:center!important;min-height:58px!important;padding:14px 17px!important;background:#FFFDF9!important;border:1px solid rgba(45,48,45,.17)!important;border-radius:8px!important;color:var(--site-ink)!important;font-size:15px!important;line-height:1.35!important}
#quiz .quiz-options label:hover span{border-color:rgba(85,155,152,.55)!important;background:#F7FAF7!important}#quiz .quiz-options input:checked+span{background:rgba(85,155,152,.1)!important;border-color:var(--site-accent)!important;color:var(--site-accent-dark)!important}
#quiz .quiz-controls{display:flex!important;align-items:center!important;justify-content:space-between!important;gap:12px!important}#quiz .quiz-controls button{min-height:54px!important;padding:14px 22px!important;border-radius:8px!important;font-size:14px!important}#quiz #quizBack{background:transparent!important;color:var(--site-ink)!important;border:1px solid rgba(45,48,45,.22)!important}#quiz #quizBack:disabled{opacity:.45!important;cursor:not-allowed!important}
#quiz .quiz-status{min-height:24px!important;margin-top:12px!important;color:var(--site-accent-dark)!important;font-size:13px!important}#quiz .quiz-status:not(:empty){padding:9px 12px!important;background:rgba(85,155,152,.08)!important;border-radius:6px!important}
#quiz .quiz-status.is-error{color:#A34F3D!important;background:rgba(163,79,61,.09)!important;border:1px solid rgba(163,79,61,.16)!important}
#quiz .quiz-messengers{display:flex!important;align-items:center!important;justify-content:center!important;gap:10px!important;flex-wrap:wrap!important;color:var(--site-muted)!important}#quiz .quiz-messengers>a{min-height:44px!important;padding:10px 14px!important;background:#F8F5EF!important;color:var(--site-ink)!important;border:1px solid var(--site-line)!important}
.contact-brand-icon,#quiz .quiz-messengers img,#contacts .c-ico img,#contacts .c-action img,footer .footer-contact-icons img{display:inline-block!important;width:21px!important;height:21px!important;max-width:21px!important;max-height:21px!important;object-fit:contain!important;vertical-align:middle!important}
#contacts .c-ico{background:rgba(85,155,152,.09)!important;color:var(--site-accent-dark)!important;border-radius:8px!important}#contacts .c-action{background:#F8F5EF!important;color:var(--site-ink)!important;border:1px solid var(--site-line)!important}#contacts .c-action.c-call{background:var(--site-accent-dark)!important;color:#fff!important}#contacts .c-action.c-tg,#contacts .c-action.c-max{background:#F8F5EF!important;color:var(--site-ink)!important}
footer .footer-contact-icons>a{background:rgba(255,255,255,.36)!important;border:1px solid var(--site-line)!important}
#top .scroll-cue{left:50%!important;right:auto!important;transform:translateX(-50%)!important;text-align:center!important}#top .scroll-cue .line{margin-inline:auto!important}
@keyframes ostrovskyScrollDown{0%,100%{transform:translateY(0)}50%{transform:translateY(7px)}}#top .scroll-cue .arrow,#top .scroll-cue .scroll-cue-arrow,#top .scroll-cue span:last-child{animation:ostrovskyScrollDown 1.7s ease-in-out infinite!important}
.stat,.svc,.step,.guar,.city,.about-card,.rev-card,.car-slide{transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease!important}@media(hover:hover) and (pointer:fine){.stat:hover,.svc:hover,.step:hover,.guar:hover,.city:hover,.about-card:hover,.rev-card:hover,.car-slide:hover{transform:translateY(-2px)!important;border-color:rgba(85,155,152,.3)!important;box-shadow:0 18px 44px rgba(48,43,35,.12)!important}}
@media(max-width:760px){#quiz .quiz-options{grid-template-columns:1fr!important}#quiz .quiz-controls{display:grid!important;grid-template-columns:.8fr 1.4fr!important}#quiz .quiz-controls button{min-width:0!important;padding:13px 12px!important}#quiz .quiz-messengers{justify-content:flex-start!important}}@media(max-width:480px){#quiz .project-quiz{padding:20px 16px!important;border-radius:12px!important}#quiz .quiz-controls{grid-template-columns:.8fr 1.4fr!important}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto!important}*,*::before,*::after{transition-duration:.01ms!important;animation-duration:.01ms!important;animation-iteration-count:1!important}}
</style>
</head>
<body>

<div class="progress" id="progress"></div>
<div class="grain" aria-hidden="true"></div>
<div class="orb orb-1" aria-hidden="true"></div>
<div class="orb orb-2" aria-hidden="true"></div>
<div class="orb orb-3" aria-hidden="true"></div>

<header id="header">
  <div class="wrap nav">
    <a href="#top" class="logo" id="logo">
      <span class="brand-ava-w">
        <img class="brand-ava" src="{{brand.logo_url}}" width="46" height="46" alt="{{brand.name}}{{#if brand.sub}} — {{brand.sub}}{{/if}}">
      </span>
      <span class="brand-txt"><span class="name">{{brand.name}}</span><span class="sub">{{brand.sub}}</span></span>
    </a>
    <button class="burger" id="burger" aria-label="Меню"><span></span><span></span><span></span></button>
    <a class="header-call" href="tel:+79508465397" aria-label="Позвонить в мастерскую: +7 950 846-53-97">
      <img class="contact-brand-icon contact-phone-icon" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTDQLB5jPDLsFN7lDIyML7pfoLD14VdD3o2uBXcCcLX6g&amp;s=10" alt="" width="22" height="22" loading="lazy" decoding="async"><span>+7 950 846-53-97</span>
    </a>
    <div class="header-messengers" aria-label="Мессенджеры мастерской">
      <a class="telegram-link" href="{{brand.telegram}}" target="_blank" rel="noopener noreferrer" aria-label="Telegram"><img class="telegram-mark" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRnYrpwLTmU4XedNUe02vv2k5g0wXHmUPtUGZ6VnBvIng&amp;s=10" alt="" width="24" height="24" loading="lazy" decoding="async"></a>
      <a class="max-link" href="{{#if brand.max}}{{brand.max}}{{else}}https://max.ru/{{/if}}" target="_blank" rel="noopener noreferrer" aria-label="Написать в MAX"><img class="max-mark" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSMjcyn3EjLZQPbqynA3RI8DJKygMgRWxAB_a3Jzl1mlA&s=10" alt="" width="20" height="20" loading="lazy" decoding="async"></a>
      
      
    </div>
  </div>
</header>
<ul class="menu" id="menu">
  <li class="sheet-handle"><span></span></li>
  <li><a href="#about">О мастерской</a></li>
  <li><a href="#works">Работы</a></li>
  <li><a href="#reviews">Отзывы</a></li>
  <li><a href="#services">Услуги</a></li>
  <li><a href="#process">Как работаем</a></li>
  <li><a href="#cities">Города</a></li>
  <li><a href="#contacts">Контакты</a></li>
  <li><a href="#consult">Консультация</a></li>
  <li><a href="#quiz">Рассчитать проект</a></li>
</ul>
<div class="scrim" id="scrim"></div>
<nav class="section-rail" aria-label="Навигация по разделам"><a href="#top" aria-label="Главная"></a><a href="#about" aria-label="О мастерской"></a><a href="#works" aria-label="Работы"></a><a href="#reviews" aria-label="Отзывы"></a><a href="#services" aria-label="Услуги"></a><a href="#process" aria-label="Как работаем"></a><a href="#cities" aria-label="Города"></a><a href="#contacts" aria-label="Контакты"></a><a href="#quiz" aria-label="Рассчитать проект"></a></nav>

<section class="panel panel--hero" id="top"{{#if hero.watermark}} data-watermark="{{hero.watermark}}"{{/if}}>
  <div class="hero-photo" aria-hidden="true">{{#if hero.bg}}<img src="{{hero.bg}}" data-fallback="https://sun9-49.vkuserphoto.ru/s/v1/ig2/54RqB_cEOPzF_Xj9-FdI8pIegVBTKXk1KqQ7UYCmZ6CO7lzkigXLPoiQurkUnKJRXvN60EnbppdZ61nbnwiuVh6I.jpg?quality=95&amp;as=1448x1086&amp;from=bu&amp;u=3cGCCyzcPcdydR6nNijaiupMvTquIwYh9wVg-sQITaM&amp;cs=1448x0" alt="" fetchpriority="high" decoding="async">{{else}}<img src="https://sun9-49.vkuserphoto.ru/s/v1/ig2/54RqB_cEOPzF_Xj9-FdI8pIegVBTKXk1KqQ7UYCmZ6CO7lzkigXLPoiQurkUnKJRXvN60EnbppdZ61nbnwiuVh6I.jpg?quality=95&as=1448x1086&from=bu&u=3cGCCyzcPcdydR6nNijaiupMvTquIwYh9wVg-sQITaM&cs=1448x0" alt="" fetchpriority="high" decoding="async">{{/if}}</div>
  <div class="wrap hero-wrap"><div class="hero-layout">
    <div class="content hero-main">
      <span class="eyebrow">{{hero.eyebrow}}</span>
      <h1 id="heroTitle">{{hero.title_before}}{{#if hero.title_em}} <em class="shimmer">{{hero.title_em}}</em>{{/if}}</h1>
      <p class="sub">{{hero.sub|nl2br}}</p>
      <div class="btn-row">
        {{#if hero.btn1}}<a href="{{hero.btn1_href}}" class="btn btn-solid">{{hero.btn1}}</a>{{/if}}
        {{#if hero.btn2}}<a href="{{hero.btn2_href}}" class="btn btn-line">{{hero.btn2}}</a>{{/if}}
        <a href="#quiz" class="btn btn-line hero-calc">Рассчитать проект</a>
      </div>
    </div>
    {{#if stats.items}}<aside class="hero-proof" aria-label="О мастерской">
      <div class="hero-proof-label">Кухни и корпусная мебель на заказ</div>
      <div class="hero-proof-grid">{{#each stats.items}}<div class="hero-proof-item"><strong>{{this.prefix}}{{this.num}}{{#if this.decimal}}.{{this.decimal}}{{/if}}{{this.suffix}}</strong><span>{{this.label}}</span></div>{{/each}}</div>
      <a class="hero-proof-link" href="#about">Познакомиться с мастерской <span aria-hidden="true">↗</span></a>
    </aside>{{/if}}
  </div></div>
  <div class="scroll-cue" aria-label="Прокрутите страницу вниз"><span>ЛИСТАЙТЕ ВНИЗ</span><i class="scroll-cue-arrow" aria-hidden="true">↓</i></div>
</section>
{{#if local_seo_current}}<section class="panel panel--center local-seo-panel"><div class="wrap"><div class="content"><div class="kicker">{{local_seo_current.name}}</div><h2>{{local_seo_current.title}}</h2><p class="sub">{{local_seo_current.description}}</p><p class="local-seo-copy">Кухни на заказ, корпусная мебель и решения по индивидуальным размерам для жителей {{local_seo_current.name}}. Свяжитесь с мастерской, чтобы обсудить задачу и договориться о замере.</p></div></div></section>{{/if}}

<div class="gold-divider"><i></i><b></b><i></i></div>

{{!-- Цифры уже показаны в hero-proof: отдельную повторную секцию не выводим. --}}

{{#if sections.about}}<section class="panel panel--dark" id="about">
  <div class="bg" style="background-image:url('{{{about.bg}}}')"></div>
  <div class="wrap"><div class="content">
    <div class="about">
      <div class="about-card reveal">
        <div class="avatar"><img src="{{about.photo}}" width="130" height="130" loading="lazy" decoding="async" alt="{{about.name}}{{#if about.role}} — {{about.role}}{{/if}}"></div>
        <h3>{{about.name}}</h3>
        <div class="role">{{about.role}}</div>
        <p class="about-ip-link"><a class="consult-inline-link" href="/ip">Сведения об ИП руководителя ↗</a></p>
        <div class="sep"></div>
        <p>{{{about.card_text|html}}}</p>
      </div>
      <div class="about-body reveal">
        <div class="kicker">{{about.kicker}}</div>
        <h2>{{about.title}}</h2>
        <p>{{{about.text|html}}}</p>
        {{#if about.features}}<ul class="features">
          {{#each about.features}}<li>{{this}}</li>
          {{/each}}
        </ul>{{/if}}
      </div>
    </div>
  </div></div>
</section>{{/if}}

<div class="site-breadcrumbs"><div class="wrap"><a href="#top">Главная</a><span>›</span><span>Кухни и мебель на заказ</span></div></div>
<div class="gold-divider"><i></i><b></b><i></i></div>

<div class="gold-divider"><i></i><b></b><i></i></div>
{{#if sections.consult}}<section class="panel panel--center panel--dark" id="consult">
  <div class="bg" style="background-image:url('{{{consult.bg}}}')"></div>
  <div class="wrap"><div class="content consult">
    <span class="kicker reveal" style="color:var(--gold-soft);letter-spacing:6px;text-transform:uppercase;font-size:12px;font-weight:600">{{consult.kicker}}</span>
    <h2 class="k reveal">{{consult.title}}</h2>
    <a href="tel:{{consult.phone_raw}}" class="phone reveal">{{consult.phone}}</a>
    <p class="reveal">Позвоните или напишите нам в <a class="consult-inline-link" href="{{#if brand.max}}{{brand.max}}{{else}}https://max.ru/{{/if}}" target="_blank" rel="noopener noreferrer" aria-label="Написать в MAX">MAX</a> — расскажем про кухни и мебель, всё обсудим и договоримся о бесплатном замере.</p>
  </div></div>
</section>{{/if}}

{{#if sections.works}}<section class="panel panel--center panel--dark" id="works"{{#if works.watermark}} data-watermark="{{works.watermark}}"{{/if}}>
  <div class="bg" style="background-image:url('{{{works.bg}}}')"></div>
  <div class="wrap"><div class="content">
    <div class="sec-head reveal">
      <div class="kicker">{{works.kicker}}</div>
      <h2>{{works.title}}</h2>
      <p>{{works.subtitle}}</p>
    </div>
    {{#if works.items}}
    <div class="carousel reveal">
      <button class="car-nav car-prev" id="carPrev" aria-label="Назад">❮</button>
      <div class="car-track" id="carTrack">
        {{#each works.items}}<div class="car-slide"><img loading="lazy" decoding="async" src="{{this.url}}" alt="{{this.alt}}"></div>
        {{/each}}
      </div>
      <button class="car-nav car-next" id="carNext" aria-label="Вперёд">❯</button>
      <div class="car-dots" id="carDots"></div>
      <div class="swipe-hint" aria-label="Подсказка к галерее">{{works.hint}}</div>
    </div>
    {{/if}}
    {{#if works.more_label}}<p class="section-note">{{works.more_text}} <a href="{{works.more_href}}" target="_blank" rel="noopener">{{works.more_label}}</a></p>{{/if}}
  </div></div>
</section>{{/if}}

{{#if sections.quiz}}<section class="panel panel--dark project-quiz-panel" id="quiz">
  <div class="bg" style="background-image:url('{{{quiz.bg}}}')"></div>
  <div class="wrap"><div class="content">
    <div class="sec-head reveal"><div class="kicker">{{quiz.kicker}}</div><h2>{{quiz.title}}</h2><p>{{quiz.subtitle}}</p></div>
    <form class="project-quiz reveal" id="projectQuiz" novalidate>
      <div class="quiz-progress"><span id="quizProgressBar"></span></div>
      <div class="quiz-step is-active" data-quiz-step="0">
        <div class="quiz-step-label"><b>01 <i>/ 03</i></b><span>{{quiz.step1_title}}</span></div>
        <div class="quiz-field"><label for="quizCity">{{quiz.city_label}}</label><select id="quizCity" name="city" required><option value="" selected disabled>Выберите город</option><option>Ростов-на-Дону</option><option>Батайск</option><option>Азов</option></select></div>
        <fieldset class="quiz-field"><legend>{{quiz.type_label}}</legend><div class="quiz-options">
          <label><input type="radio" name="furniture_type" value="Кухня" required><span>Кухню</span></label>
          <label><input type="radio" name="furniture_type" value="Шкаф или гардеробную"><span>Шкаф / гардеробную</span></label>
          <label><input type="radio" name="furniture_type" value="Прихожую"><span>Прихожую</span></label>
          <label><input type="radio" name="furniture_type" value="Другая корпусная мебель"><span>Другую мебель</span></label>
        </div></fieldset>
      </div>
      <div class="quiz-step" data-quiz-step="1" hidden>
        <div class="quiz-step-label"><b>02 <i>/ 03</i></b><span>{{quiz.step2_title}}</span></div>
        <label class="quiz-field"><span>{{quiz.style_label}}</span><select name="style"><option value="">Пока не определились</option><option>Современный</option><option>Классический</option><option>Минимализм</option><option>Другой / нужна консультация</option></select></label>
        <label class="quiz-field"><span>{{quiz.dimensions_label}}</span><input name="dimensions" maxlength="180" placeholder="Например: прямая кухня, длина примерно 3 метра"></label>
        <label class="quiz-field"><span>{{quiz.details_label}}</span><textarea name="details" rows="3" maxlength="700" placeholder="Материалы, техника, хранение и другие важные детали"></textarea></label>
      </div>
      <div class="quiz-step" data-quiz-step="2" hidden>
        <div class="quiz-step-label"><b>03 <i>/ 03</i></b><span>{{quiz.step3_title}}</span></div>
        <label class="quiz-field"><span>{{quiz.name_label}}</span><input name="name" autocomplete="given-name" maxlength="80" required placeholder="Имя"></label>
        <label class="quiz-field"><span>{{quiz.phone_label}}</span><input name="phone" type="tel" autocomplete="tel" inputmode="tel" maxlength="40" required placeholder="+7 (___) ___-__-__"></label>
        <label class="quiz-consent"><input type="checkbox" name="personal_data_consent" required><span>Согласен(на) на обработку персональных данных согласно <a href="/personal-data-consent" target="_blank" rel="noopener">условиям согласия</a> и <a href="/privacy" target="_blank" rel="noopener">политике конфиденциальности</a>.</span></label>
        <label class="quiz-honeypot" aria-hidden="true">Сайт<input name="website" tabindex="-1" autocomplete="off"></label>
      </div>
      <div class="quiz-controls"><button type="button" class="quiz-back" id="quizBack" disabled>Назад</button><button type="button" class="quiz-next" id="quizNext">Продолжить дальше <span aria-hidden="true">→</span></button><button type="submit" class="quiz-submit" id="quizSubmit" hidden>{{quiz.submit_label}} <span aria-hidden="true">↗</span></button></div>
      <p class="quiz-status" id="quizStatus" role="status" aria-live="polite"></p>
    </form>
    <div class="quiz-messengers" aria-label="Другие способы связи">
      <span>Удобнее напрямую?</span>
      <a href="tel:+79508465397" aria-label="Позвонить"><img class="contact-brand-icon contact-phone-icon" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTDQLB5jPDLsFN7lDIyML7pfoLD14VdD3o2uBXcCcLX6g&amp;s=10" alt="" width="22" height="22" loading="lazy" decoding="async">Телефон</a>
      <a class="quiz-telegram" href="{{brand.telegram}}" target="_blank" rel="noopener noreferrer" aria-label="Telegram"><img src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRnYrpwLTmU4XedNUe02vv2k5g0wXHmUPtUGZ6VnBvIng&amp;s=10" alt="" width="19" height="19" loading="lazy" decoding="async">Telegram</a>
      <a href="{{brand.vk}}" target="_blank" rel="noopener noreferrer" aria-label="ВКонтакте"><img class="contact-brand-icon contact-vk-icon" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSlC4EWkQLGtNqnUiD-PDPvqf-pTS095tkv37AJGYU8AA&amp;s=10" alt="" width="22" height="22" loading="lazy" decoding="async">ВКонтакте</a>
       <a class="quiz-max" href="{{#if brand.max}}{{brand.max}}{{else}}https://max.ru/{{/if}}" target="_blank" rel="noopener noreferrer" aria-label="Написать в MAX"><img class="max-mark" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSMjcyn3EjLZQPbqynA3RI8DJKygMgRWxAB_a3Jzl1mlA&s=10" alt="" width="20" height="20" loading="lazy" decoding="async">MAX</a>

    </div>
  </div></div>
</section>{{/if}}

<div class="lightbox" id="lightbox">
  <button class="lb-close" id="lbClose" aria-label="Закрыть">×</button>
  <div class="lb-stage" id="lbStage">
    <img id="lbImg" alt="Работа">
  </div>
  <div class="lb-bar">
    <button class="lb-nav lb-prev" id="lbPrev" aria-label="Назад">❮</button>
    <div class="lb-count" id="lbCount"></div>
    <button class="lb-nav lb-next" id="lbNext" aria-label="Вперёд">❯</button>
  </div>
</div>

<div class="gold-divider"><i></i><b></b><i></i></div>

{{#if sections.reviews}}<section class="panel panel--center" id="reviews"{{#if reviews.watermark}} data-watermark="{{reviews.watermark}}"{{/if}}>
  <div class="bg" style="background-image:url('{{{reviews.bg}}}')"></div>
  <div class="wrap"><div class="content">
    <div class="sec-head reveal">
      <div class="kicker">{{reviews.kicker}}</div>
      <h2>{{reviews.title}}</h2>
      <p>{{reviews.subtitle}}</p>
    </div>
    {{#if reviews.items}}
    <div class="carousel reveal">
      <button class="car-nav car-prev" id="revPrev" aria-label="Назад">❮</button>
      <div class="car-track rev-track" id="revTrack">
        {{#each reviews.items}}<div class="rev-card">
          <div class="rev-head">
            <span class="rev-ava-w"><span class="rev-ava-txt" aria-hidden="true">{{this.initial}}</span>{{#if this.avatar}}<img class="rev-ava" loading="lazy" decoding="async" width="50" height="50" src="{{this.avatar}}" alt="" aria-hidden="true">{{/if}}</span>
            <div><div class="rev-name">{{this.name}}</div><div class="rev-sub">{{this.sub}}</div></div>
            {{#if this.stars}}<div class="rev-stars">{{this.stars|stars}}</div>{{/if}}
          </div>
          {{#if this.video}}<div class="rev-video">
            <div class="video-box" data-src="{{this.video}}" style="background-image:url('{{{this.poster}}}{{#unless this.poster}}{{{reviews.video_poster}}}{{/unless}}')" role="button" aria-label="Смотреть видеоотзыв {{this.name}}">
              <span class="vb-play"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></span>
            </div>
          </div>{{/if}}
          <p class="rev-text">{{this.text|nl2br}}</p>
          {{#if this.photo}}<div class="rev-photo"><img loading="lazy" decoding="async" src="{{this.photo}}" alt="Фото к отзыву {{this.name}}"></div>{{/if}}
        </div>
        {{/each}}
      </div>
      <button class="car-nav car-next" id="revNext" aria-label="Вперёд">❯</button>
      <div class="car-dots" id="revDots"></div>
      <div class="swipe-hint">{{reviews.hint}}</div>
    </div>
    {{/if}}
    {{#if reviews.more_label}}<p class="section-note">{{reviews.more_text}} <a href="{{reviews.more_href}}" target="_blank" rel="noopener">{{reviews.more_label}}</a></p>{{/if}}
  </div></div>
</section>{{/if}}

<div class="gold-divider"><i></i><b></b><i></i></div>

{{#if services.items}}
{{#if sections.services}}<section class="panel panel--dark" id="services"{{#if services.watermark}} data-watermark="{{services.watermark}}"{{/if}}>
  <div class="bg" style="background-image:url('{{{services.bg}}}')"></div>
  <div class="wrap"><div class="content">
    <div class="sec-head reveal">
      <div class="kicker">{{services.kicker}}</div>
      <h2>{{services.title}}</h2>
      <p>{{services.subtitle}}</p>
    </div>
    <div class="svc-grid">
      {{#each services.items}}<div class="svc reveal">{{{this.icon_svg}}}<h3>{{this.title}}</h3><p>{{this.text}}</p></div>
      {{/each}}
    </div>
  </div></div>
</section>{{/if}}
<div class="gold-divider"><i></i><b></b><i></i></div>
{{/if}}

{{#if process.items}}
{{#if sections.process}}<section class="panel panel--dark" id="process">
  <div class="bg" style="background-image:url('{{{process.bg}}}')"></div>
  <div class="wrap"><div class="content">
    <div class="sec-head reveal">
      <div class="kicker">{{process.kicker}}</div>
      <h2>{{process.title}}</h2>
    </div>
    <div class="steps">
      {{#each process.items}}<div class="step reveal"><div class="n">{{this.n}}</div><h3>{{this.title}}</h3><p>{{this.text}}</p></div>
      {{/each}}
    </div>
  </div></div>
</section>{{/if}}
<div class="gold-divider"><i></i><b></b><i></i></div>
{{/if}}

{{#if guarantees.items}}
{{#if sections.guarantees}}<section class="panel panel--dark">
  <div class="bg" style="background-image:url('{{{guarantees.bg}}}')"></div>
  <div class="wrap"><div class="content">
    <div class="sec-head reveal">
      <div class="kicker">{{guarantees.kicker}}</div>
      <h2>{{guarantees.title}}</h2>
    </div>
    <div class="guar-grid">
      {{#each guarantees.items}}<div class="guar reveal"><div class="ico">{{{this.icon_svg}}}</div><h3>{{this.title}}</h3><p>{{this.text}}</p></div>
      {{/each}}
    </div>
  </div></div>
</section>{{/if}}
<div class="gold-divider"><i></i><b></b><i></i></div>
{{/if}}

{{#if cities.items}}
{{#if sections.cities}}<section class="panel panel--center panel--dark" id="cities">
  <div class="bg" style="background-image:url('{{{cities.bg}}}')"></div>
  <div class="wrap"><div class="content">
    <div class="sec-head reveal">
      <div class="kicker">{{cities.kicker}}</div>
      <h2>{{cities.title}}</h2>
      <p>{{cities.subtitle}}</p>
    </div>
    <div class="city-grid">
      {{#each cities.items}}<div class="city reveal"><div class="city-name">{{this.name}}</div><div class="city-line"></div><p>{{this.text}}</p></div>
      {{/each}}
    </div>
  </div></div>
</section>{{/if}}
<div class="gold-divider"><i></i><b></b><i></i></div>
{{/if}}

{{#if sections.cta}}<section class="panel panel--center panel--dark">
  <div class="bg" style="background-image:url('{{{cta.bg}}}')"></div>
  <div class="wrap"><div class="content cta">
    <h2 class="reveal shimmer">{{cta.title}}</h2>
    <p class="reveal">{{{cta.text|html}}}</p>
    <a href="tel:{{cta.phone_raw}}" class="btn btn-solid reveal">{{cta.button}}</a>
  </div></div>
</section>{{/if}}

<div class="gold-divider"><i></i><b></b><i></i></div>

{{#if sections.contacts}}<section class="panel panel--dark" id="contacts">
  <div class="bg" style="background-image:url('{{{contacts.bg}}}')"></div>
  <div class="wrap"><div class="content">
    <div class="contact-grid">
      <div class="contact-info reveal">
        <div class="kicker">{{contacts.kicker}}</div>
        <h2>{{contacts.title}}</h2>
        <p>{{contacts.subtitle}}</p>
        {{#each contacts.lines}}<div class="c-line"><div class="c-ico">{{{this.icon_svg}}}</div><div><div class="lab">{{this.label}}</div>{{#if this.href}}<a class="val" href="{{this.href}}"{{#if this.external}} target="_blank" rel="noopener"{{/if}}>{{this.value}}</a>{{else}}<div class="val">{{this.value}}</div>{{/if}}</div></div>
        {{/each}}
      </div>
      <div class="reveal">
        <div class="call-block">
          <div class="cb-lab">{{contacts.call_label}}</div>
          <a class="cb-num" href="tel:{{brand.phone_raw}}">{{contacts.call_number}}</a>
          <div class="cb-hint">{{{contacts.call_hint|html}}}</div>
          <div class="contact-actions">
            {{#each contacts.buttons}}<a class="c-action {{this.cls}}" href="{{this.href}}"{{#if this.external}} target="_blank" rel="noopener"{{/if}}>{{{this.icon_svg}}}{{this.label}}</a>
            {{/each}}
          </div>
        </div>
      </div>
    </div>
  </div></div>
</section>{{/if}}

{{#if sections.footer}}<footer>
  <div class="flogo">{{brand.name}}<span> · {{brand.sub}}</span></div>
  <div class="footer-contact-icons" aria-label="Связаться с мастерской">
    <a href="tel:+79508465397" aria-label="Позвонить по телефону +7 950 846-53-97" title="Телефон"><img class="contact-brand-icon contact-phone-icon" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTDQLB5jPDLsFN7lDIyML7pfoLD14VdD3o2uBXcCcLX6g&amp;s=10" alt="" width="22" height="22" loading="lazy" decoding="async"><span>Позвонить</span></a>
    <a href="https://vk.com/mebel.ostrovsky" target="_blank" rel="noopener noreferrer" aria-label="Группа Кухни Островский во ВКонтакте" title="ВКонтакте"><img class="contact-brand-icon contact-vk-icon" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSlC4EWkQLGtNqnUiD-PDPvqf-pTS095tkv37AJGYU8AA&amp;s=10" alt="" width="22" height="22" loading="lazy" decoding="async"><span>ВКонтакте</span></a>
    
    <a class="footer-max" href="{{#if brand.max}}{{brand.max}}{{else}}https://max.ru/{{/if}}" target="_blank" rel="noopener noreferrer" aria-label="Написать в MAX" title="MAX"><img class="max-mark" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSMjcyn3EjLZQPbqynA3RI8DJKygMgRWxAB_a3Jzl1mlA&amp;s=10" alt="" width="20" height="20"><span>MAX</span></a>
    <a class="footer-telegram" href="{{brand.telegram}}" target="_blank" rel="noopener noreferrer" aria-label="Написать в Telegram" title="Telegram"><img class="telegram-mark" src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRnYrpwLTmU4XedNUe02vv2k5g0wXHmUPtUGZ6VnBvIng&amp;s=10" alt="" width="22" height="22" loading="lazy" decoding="async"><span>Telegram</span></a>
  </div>
  <p>{{footer.line}}</p>
  <p style="margin-top:8px">© <span id="year">{{year}}</span> {{footer.copyright}}</p>
  <nav class="footer-legal" aria-label="Правовая информация"><a href="/privacy">Политика конфиденциальности</a><span aria-hidden="true">·</span><a href="/personal-data-consent">Согласие на обработку персональных данных</a><span aria-hidden="true">·</span><a href="/ip">ИП руководителя</a></nav>
  <div class="developer-credit">Сайт разработан <a href="https://t.me/flidges" target="_blank" rel="noopener noreferrer" aria-label="Написать разработчику сайта в Telegram">@flidges <span aria-hidden="true">↗</span></a></div>
  <div class="hosting-credit">Сайт размещён на <a href="https://relaxdev.ru/" target="_blank" rel="noopener noreferrer">relaxdev.ru</a></div>
</footer>{{/if}}

{{#if sections.cookie}}<div class="cookie-bar" id="cookieBar">
  <p>{{cookie.text}}{{#if cookie.link_href}} <a href="{{cookie.link_href}}" style="color:var(--gold-soft)">{{cookie.link_label}}</a>.{{/if}}</p>
  <button class="btn btn-solid" id="cookieOk">{{cookie.button}}</button>
</div>{{/if}}

<script>
(function(){
const CFG0=window.__OST_ANIM||{enabled:true,parallax:false,hover3d:false,safe:true};
const touch=('ontouchstart' in window)||(navigator.maxTouchPoints>0);
const lowEnd=(navigator.hardwareConcurrency&&navigator.hardwareConcurrency<=4)||((navigator.deviceMemory||99)<=4);
const safe=CFG0.safe!==false;
const reduced=!(CFG0.enabled);
const parallax=!!CFG0.parallax&&!safe&&!touch&&!lowEnd;
const fine=!!CFG0.hover3d&&!safe&&!touch&&!lowEnd;
const progress=document.getElementById('progress');
const header=document.getElementById('header');
const burger=document.getElementById('burger'),menu=document.getElementById('menu'),scrim=document.getElementById('scrim');
let ticking=false,menuOpen=false;
function onScroll(){if(ticking)return;ticking=true;requestAnimationFrame(()=>{
  const h=document.documentElement;
  const sc=h.scrollHeight>h.clientHeight?h.scrollTop/(h.scrollHeight-h.clientHeight):0;
  if(progress)progress.style.width=(sc*100)+'%';
  if(header)header.classList.toggle('solid',h.scrollTop>40);
  /* Активный пункт определяется по фактическому расположению секций в DOM,
     а не по порядку массива: так меню не путает «Руководитель» и «Заявку». */
  const navLinks=menu?[...menu.querySelectorAll('a[href^="#"]')]:[];
  const ids=navLinks.map(a=>(a.getAttribute('href')||'').slice(1)).filter(id=>id&&id!=='top');
  const sections=ids.map(id=>document.getElementById(id)).filter(Boolean);
  const anchorY=Math.min(window.innerHeight*.38,Math.max(105,header?header.getBoundingClientRect().height+28:105));
  let activeSection=null, nearest=null, nearestDistance=Infinity;
  sections.forEach(el=>{
    const r=el.getBoundingClientRect();
    if(r.top<=anchorY && r.bottom>anchorY){activeSection=el;}
    const d=Math.abs(r.top-anchorY);if(d<nearestDistance){nearestDistance=d;nearest=el;}
  });
  if(!activeSection)activeSection=nearest;
  if((window.innerHeight+window.scrollY)>=document.documentElement.scrollHeight-3)activeSection=sections[sections.length-1]||activeSection;
  const current=activeSection?activeSection.id:'';
  navLinks.forEach(a=>{const isActive=a.getAttribute('href')==='#'+current;a.classList.toggle('active',isActive);if(isActive)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});
  ticking=false;
});}
window.addEventListener('scroll',onScroll,{passive:true});onScroll();
const logo=document.getElementById('logo');
if(logo)logo.addEventListener('click',e=>{e.preventDefault();window.scrollTo({top:0,behavior:'smooth'});});
function closeMenu(){if(!burger||!menu||!scrim)return;burger.classList.remove('open');menu.classList.remove('open');scrim.classList.remove('show');menuOpen=false;}
function openMenu(){burger.classList.add('open');menu.classList.add('open');scrim.classList.add('show');menuOpen=true;}
if(burger)burger.addEventListener('click',()=>{if(menuOpen)closeMenu();else openMenu();});
if(scrim)scrim.addEventListener('click',closeMenu);
if(menu)menu.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));
document.querySelectorAll('a[href^="#"]').forEach(a=>{
  a.addEventListener('click',function(e){
    const id=a.getAttribute('href');
    if(!id||id.length<2)return;
    const t=document.querySelector(id);
    if(!t)return;
    e.preventDefault();t.scrollIntoView({behavior:reduced?'auto':'smooth',block:'start'});
  });
});
if(parallax&&!reduced){
  /* параллакс без замеров на каждом кадре: позиции считаем заранее (дешёво и без лагов) */
  let items=[],vh=innerHeight;
  function measure(){
    vh=innerHeight;
    items=[];
    document.querySelectorAll('.panel .bg').forEach(function(bg){
      const p=bg.parentElement;let top=0,el=p;
      while(el){top+=el.offsetTop;el=el.offsetParent;}
      items.push({el:bg,top:top,h:p.offsetHeight,k:-0.22});
    });
    document.querySelectorAll('.panel .content').forEach(function(cn){
      const p=cn.parentElement;let top=0,el=p;
      while(el){top+=el.offsetTop;el=el.offsetParent;}
      items.push({el:cn,top:top,h:p.offsetHeight,k:-0.05});
    });
  }
  let pT=false;
  function parallax(){
    if(pT)return;pT=true;
    requestAnimationFrame(function(){
      const sy=window.scrollY||pageYOffset;
      for(let i=0;i<items.length;i++){
        const it=items[i];
        const c=(it.top+it.h/2)-(sy+vh/2);
        if(Math.abs(c)>vh*2.2)continue;
        it.el.style.transform='translate3d(0,'+(c*it.k).toFixed(1)+'px,0)';
      }
      pT=false;
    });
  }
  measure();parallax();
  window.addEventListener('scroll',parallax,{passive:true});
  let rz;window.addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(function(){measure();parallax();},300);});
  window.addEventListener('load',function(){setTimeout(function(){measure();parallax();},400);});
}
function animateCount(el){
  const target=parseFloat(el.dataset.count)||0;
  const dec=parseInt(el.dataset.decimal||'0',10);
  const suffix=el.dataset.suffix||'',prefix=el.dataset.prefix||'';
  const dur=1200,start=performance.now();
  function tick(t){let p=Math.min((t-start)/dur,1);p=1-Math.pow(1-p,3);const val=(target*p).toFixed(dec);el.textContent=prefix+(dec?val:Math.round(target*p))+suffix;if(p<1)requestAnimationFrame(tick);}
  requestAnimationFrame(tick);
}
const counters=document.querySelectorAll('.stat .num');
if('IntersectionObserver' in window){
  const statIO=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){animateCount(e.target);statIO.unobserve(e.target);}});},{threshold:.5});
  counters.forEach(el=>statIO.observe(el));
  const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12});
  document.querySelectorAll('.reveal').forEach(el=>io.observe(el));
}else{
  counters.forEach(animateCount);
  document.querySelectorAll('.reveal').forEach(el=>el.classList.add('in'));
}
function initCarousel(trackId,prevId,nextId,dotsId){
  const track=document.getElementById(trackId);
  if(!track)return;
  const prev=document.getElementById(prevId),next=document.getElementById(nextId),dotsBox=document.getElementById(dotsId);
  const items=[...track.children];
  if(!items.length){if(prev)prev.style.display='none';if(next)next.style.display='none';return;}
  if(dotsBox){
    dotsBox.innerHTML='';
    items.forEach((_,i)=>{
      const d=document.createElement('button');
      d.className='car-dot'+(i===0?' active':'');
      d.setAttribute('aria-label','Слайд '+(i+1));
      d.addEventListener('click',()=>items[i].scrollIntoView({behavior:reduced?'auto':'smooth',inline:'center',block:'nearest'}));
      dotsBox.appendChild(d);
    });
  }
  const dots=dotsBox?[...dotsBox.children]:[];
  const step=()=>items[0].offsetWidth+20;
  let sTick=false;
  track.addEventListener('scroll',()=>{if(sTick)return;sTick=true;requestAnimationFrame(()=>{const idx=Math.round(track.scrollLeft/step());dots.forEach((d,i)=>d.classList.toggle('active',i===idx));sTick=false;});},{passive:true});
  if(prev)prev.addEventListener('click',()=>track.scrollBy({left:-step(),behavior:reduced?'auto':'smooth'}));
  if(next)next.addEventListener('click',()=>track.scrollBy({left:step(),behavior:reduced?'auto':'smooth'}));
}
initCarousel('carTrack','carPrev','carNext','carDots');
initCarousel('revTrack','revPrev','revNext','revDots');
if(fine&&!reduced){
  document.querySelectorAll('.car-slide').forEach(slide=>{const img=slide.querySelector('img');slide.addEventListener('mousemove',e=>{const r=slide.getBoundingClientRect();const dx=(e.clientX-r.left)/r.width-.5;const dy=(e.clientY-r.top)/r.height-.5;img.style.transform='scale(1.07) translate('+(dx*8)+'px,'+(dy*8)+'px)';});slide.addEventListener('mouseleave',()=>{img.style.transform='';});});
}
const lightbox=document.getElementById('lightbox'),lbStage=document.getElementById('lbStage'),lbImg=document.getElementById('lbImg'),lbCount=document.getElementById('lbCount');
const lbItems=[...document.querySelectorAll('#carTrack .car-slide img')];
let lbIdx=0,scale=1,tx=0,ty=0,startX=0,startY=0,startDist=0,startScale=1,moved=false;
function lbApply(){lbImg.style.transform='translate('+tx+'px,'+ty+'px) scale('+scale+')';}
function lbReset(){scale=1;tx=0;ty=0;lbApply();lbImg.style.transition='transform .25s ease';setTimeout(()=>{lbImg.style.transition='transform .18s ease-out';},260);}
function openLb(i){if(!lbItems.length)return;lbIdx=(i+lbItems.length)%lbItems.length;lbImg.src=lbItems[lbIdx].src;lbImg.alt=lbItems[lbIdx].alt;if(lbCount)lbCount.textContent=(lbIdx+1)+' / '+lbItems.length;lbReset();if(lightbox){lightbox.classList.add('open');document.body.style.overflow='hidden';}}
function closeLb(){if(!lightbox)return;lightbox.classList.remove('open');document.body.style.overflow='';}
function lbStep(d){openLb(lbIdx+d);}
lbItems.forEach((img,i)=>img.addEventListener('click',()=>openLb(i)));
const lbCloseBtn=document.getElementById('lbClose'),lbPrevBtn=document.getElementById('lbPrev'),lbNextBtn=document.getElementById('lbNext');
if(lbCloseBtn)lbCloseBtn.addEventListener('click',closeLb);
if(lbPrevBtn)lbPrevBtn.addEventListener('click',e=>{e.stopPropagation();lbStep(-1);});
if(lbNextBtn)lbNextBtn.addEventListener('click',e=>{e.stopPropagation();lbStep(1);});
if(lightbox)lightbox.addEventListener('click',e=>{if(e.target===lightbox)closeLb();});
document.addEventListener('keydown',e=>{if(lightbox&&lightbox.classList.contains('open')){if(e.key==='Escape')closeLb();if(e.key==='ArrowLeft')lbStep(-1);if(e.key==='ArrowRight')lbStep(1);}});
if(lbStage){
  let lastTap=0;
  lbStage.addEventListener('touchstart',e=>{
    if(e.touches.length===2){startDist=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);startScale=scale;moved=true;}
    else if(e.touches.length===1){startX=e.touches[0].clientX;startY=e.touches[0].clientY;moved=false;}
    const now=Date.now();
    if(now-lastTap<280){if(scale>1){lbReset();}else{scale=2;tx=0;ty=0;lbApply();}lastTap=0;}else{lastTap=now;}
  },{passive:true});
  lbStage.addEventListener('touchmove',e=>{
    if(e.touches.length===2){e.preventDefault();const d=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);scale=Math.min(4,Math.max(1,startScale*d/startDist));tx=0;ty=0;lbApply();}
    else if(e.touches.length===1&&scale>1){const dx=e.touches[0].clientX-startX,dy=e.touches[0].clientY-startY;tx+=dx;ty+=dy;startX=e.touches[0].clientX;startY=e.touches[0].clientY;lbApply();}
  },{passive:false});
  lbStage.addEventListener('touchend',e=>{
    if(e.touches.length===0&&scale===1&&!moved){const dx=e.changedTouches[0].clientX-startX;if(Math.abs(dx)>60)lbStep(dx<0?1:-1);}
    if(e.touches.length===0&&scale<1)scale=1;
  },{passive:true});
}
document.querySelectorAll('.video-box').forEach(box=>{
  box.addEventListener('click',()=>{
    if(box.querySelector('iframe'))return;
    const iframe=document.createElement('iframe');
    iframe.src=box.dataset.src;
    iframe.setAttribute('allow','autoplay; encrypted-media; fullscreen; picture-in-picture');
    iframe.setAttribute('allowfullscreen','1');
    iframe.title='Видеоотзыв';
    box.innerHTML='';
    box.appendChild(iframe);
  });
});
/* cookie: помним и в localStorage, и в cookie; если браузер всё запрещает — не надоедаем */
const cookieBar=document.getElementById('cookieBar'),cookieOk=document.getElementById('cookieOk');
function ckAccepted(){
  try{if(localStorage.getItem('cookiesAccepted')==='1')return true;}catch(e){}
  return document.cookie.indexOf('cookiesAccepted=1')>=0;
}
function ckStore(){
  try{localStorage.setItem('cookiesAccepted','1');}catch(e){}
  try{document.cookie='cookiesAccepted=1; max-age=31536000; path=/; SameSite=Lax';}catch(e){}
}
function ckWorks(){
  try{localStorage.setItem('__ck','1');localStorage.removeItem('__ck');return true;}catch(e){return false;}
}
try{
  if(cookieBar&&cookieOk&&!ckAccepted()&&ckWorks()){
    setTimeout(function(){cookieBar.classList.add('show');},900);
    cookieOk.addEventListener('click',function(){
      ckStore();
      cookieBar.classList.remove('show');
      setTimeout(function(){if(cookieBar.parentNode)cookieBar.parentNode.removeChild(cookieBar);},700);
    });
  }else if(cookieBar&&cookieBar.parentNode){
    cookieBar.parentNode.removeChild(cookieBar);
  }
}catch(e){}
const y=document.getElementById('year');if(y)y.textContent=new Date().getFullYear();
})();
</script>
<script id="siteRailScript">
(function(){var links=[...document.querySelectorAll('.section-rail a')];if(!links.length)return;var ids=links.map(function(a){return (a.getAttribute('href')||'').slice(1)});function mark(){var y=window.scrollY+window.innerHeight*.42,active=ids[0];ids.forEach(function(id){var e=document.getElementById(id);if(e&&e.offsetTop<=y)active=id});links.forEach(function(a){a.classList.toggle('active',a.getAttribute('href')==='#'+active)})}window.addEventListener('scroll',mark,{passive:true});mark()})();
</script>
<script id="beautyScript">
(function(){
  var d=document;
  var CFG=window.__OST_ANIM||{enabled:true,parallax:false,hover3d:false,sparks:true,scroll:true,text:true,safe:true,intensity:'full'};
  var OFF=/[?&]anim=0/.test(location.search);
  var FORCE=/[?&]anim=1/.test(location.search);
  var prefersReduced=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var touch=('ontouchstart' in window)||(navigator.maxTouchPoints>0);
  var lowEnd=(navigator.hardwareConcurrency&&navigator.hardwareConcurrency<=4)||((navigator.deviceMemory||99)<=4);
  var safe=CFG.safe!==false;
  var heroCfg=window.__OST_HERO_ROTATION||null;/* Статичный фон первого экрана — без автоматической смены фото. */
  var reduced=OFF||prefersReduced||(!CFG.enabled&&!FORCE);
  var fine=!!CFG.hover3d&&!safe&&!touch&&!lowEnd;
  var parallax=!!CFG.parallax&&!safe&&!touch&&!lowEnd;
  if(reduced)d.documentElement.classList.add('no-anim');
  d.documentElement.classList.add('ost-anim-'+(CFG.intensity||'calm'));if(CFG.safe)d.documentElement.classList.add('ost-safe-anim');
  function all(sel,root){return Array.prototype.slice.call((root||d).querySelectorAll(sel));}
  if(!reduced&&CFG.hover3d){all('.svc,.guar,.city,.rev-card,.about-card,.stat,.call-block').forEach(function(el){el.classList.add('ost-depth')})}

  /* 1. Заголовок героя — появление по словам */
  var h1=d.getElementById('heroTitle');
  if(h1&&!reduced&&CFG.text){
    var texts=[];
    (function collect(n){for(var i=0;i<n.childNodes.length;i++){var c=n.childNodes[i];
      if(c.nodeType===3&&c.nodeValue.trim())texts.push(c);else if(c.nodeType===1)collect(c);}})(h1);
    var idx=0;
    texts.forEach(function(txt){
      var parts=txt.nodeValue.split(/(\s+)/),frag=d.createDocumentFragment();
      parts.forEach(function(p){
        if(!p)return;
        if(/^\s+$/.test(p)){frag.appendChild(d.createTextNode(p));return;}
        var sp=d.createElement('span');sp.className='w';sp.textContent=p;
        sp.style.animationDelay=(0.04+idx*0.05).toFixed(2)+'s';idx++;
        frag.appendChild(sp);
      });
      txt.parentNode.replaceChild(frag,txt);
    });
    if(idx)h1.classList.add('split');
    setTimeout(function(){h1.classList.add('split-done');},1800);
  }
  /* плавное появление первого экрана */
  if(!reduced){
    ['.panel--hero .eyebrow','.panel--hero .sub','.panel--hero .btn-row','.panel--hero .scroll-cue'].forEach(function(sel,i){
      all(sel).forEach(function(el){
        el.style.opacity='0';el.style.transform='translate3d(0,18px,0)';
        el.style.transition='opacity .8s cubic-bezier(.22,1,.36,1) '+(0.1+i*0.1)+'s,transform .8s cubic-bezier(.22,1,.36,1) '+(0.1+i*0.1)+'s';
        setTimeout(function(){el.style.opacity='1';el.style.transform='none';},40);
      });
    });
  }

  /* 2. Появление блоков по скроллу (у .reveal уже своё — его не трогаем) */
  var RV='.c-line,.features li,.gold-divider,.section-note,.swipe-hint,.lb-bar,.eyebrow,.sub,.btn-row,.scroll-cue,.rev-text,.svc p,.step p,.guar p,.city p,.stat .lbl,footer .flogo,footer .social-row,footer p,.cookie-bar';
  var rvEls=all(RV).filter(function(el){return !el.classList.contains('reveal')&&!el.closest('#heroTitle');});
  if(reduced||!CFG.scroll||!('IntersectionObserver' in window)){rvEls.forEach(function(el){el.classList.add('rv','in')});}
  else{
    rvEls.forEach(function(el,i){el.classList.add('rv');el.style.transitionDelay=((i%6)*70)+'ms';});
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12,rootMargin:'0px 0px -40px 0px'});
    rvEls.forEach(function(el){io.observe(el)});
  }
  /* ступенчатая задержка карточек в сетках */
  all('.svc-grid,.steps,.guar-grid,.city-grid,.stats,.features').forEach(function(grid){
    all(':scope > *',grid).forEach(function(el,i){ if(!el.style.transitionDelay) el.style.transitionDelay=(Math.min(i,6)*80)+'ms'; });
  });

  /* 3. Волна от клика на всех кнопках и ссылках */
  d.addEventListener('click',function(e){
    if(reduced)return;
    var t=e.target.closest('.btn,.c-action,.soc,.car-dot,.car-nav,.lb-nav,.lb-close,.menu a,.svc,.step,.guar,.city,.rev-card,.stat,.c-line');
    if(!t||t.tagName==='A'&&t.getAttribute('href')&&t.getAttribute('href').length<1)return;
    var r=t.getBoundingClientRect(),size=Math.max(r.width,r.height);
    if(!size)return;
    var sp=d.createElement('span');sp.className='ripple-el';
    sp.style.width=sp.style.height=size+'px';
    sp.style.left=(e.clientX-r.left-size/2)+'px';
    sp.style.top=(e.clientY-r.top-size/2)+'px';
    if(getComputedStyle(t).position==='static')t.style.position='relative';
    t.appendChild(sp);
    setTimeout(function(){if(sp.parentNode)sp.parentNode.removeChild(sp);},840);
  },{passive:true});


  /* 6. Лёгкий наклон карточек под курсором + магнитные кнопки */
  if(fine&&!reduced){
    all('.svc,.step,.guar,.city,.rev-card,.about-card,.call-block,.stat').forEach(function(card){
      card.addEventListener('mouseenter',function(){card.style.transitionDuration='.18s';});
      card.addEventListener('mousemove',function(e){
        var r=card.getBoundingClientRect();
        var px=(e.clientX-r.left)/r.width-.5,py=(e.clientY-r.top)/r.height-.5;
        card.style.transform='perspective(900px) translateY(-10px) rotateX('+(-py*4.5).toFixed(2)+'deg) rotateY('+(px*5.5).toFixed(2)+'deg)';
      });
      card.addEventListener('mouseleave',function(){card.style.transform='';card.style.transitionDuration='';});
    });
    all('.btn-solid,.c-action.c-call').forEach(function(btn){
      btn.addEventListener('mousemove',function(e){
        var r=btn.getBoundingClientRect();
        var dx=(e.clientX-r.left-r.width/2)/r.width,dy=(e.clientY-r.top-r.height/2)/r.height;
        btn.style.transform='translate('+(dx*6).toFixed(1)+'px,'+(dy*6-3).toFixed(1)+'px) scale(1.02)';
      });
      btn.addEventListener('mouseleave',function(){btn.style.transform='';});
    });
    /* орбы реагируют на курсор */
    var orbs=all('.orb');
    if(orbs.length){
      var ox=0,oy=0,ox2=0,oy2=0;
      window.addEventListener('mousemove',function(e){ox=(e.clientX/innerWidth-.5);oy=(e.clientY/innerHeight-.5);},{passive:true});
      (function loop(){
        ox2+=(ox-ox2)*.05;oy2+=(oy-oy2)*.05;
        orbs.forEach(function(o,i){o.style.marginLeft=(ox2*(18+i*12)).toFixed(1)+'px';o.style.marginTop=(oy2*(14+i*10)).toFixed(1)+'px';});
        requestAnimationFrame(loop);
      })();
    }
  }

  /* 9. Плавная загрузка изображений без текстовых и декоративных заглушек */
  all('img').forEach(function(im){
    if(im.classList.contains('rev-ava')||im.classList.contains('brand-ava')||im.closest('#lbStage'))return;
    if(!reduced){im.classList.add('img-fade');}
    function ready(){im.classList.remove('img-fade');im.classList.add('img-ready');}
    function failed(){
      var fallback=im.getAttribute('data-fallback');
      if(fallback&&im.src!==fallback){im.removeAttribute('data-fallback');im.src=fallback;return;}
      if(im.classList.contains('rev-ava')||im.closest('.car-slide')){var item=im.closest('.car-slide')||im;item.parentNode&&item.parentNode.removeChild(item);return;}
      im.style.display='none';
    }
    if(im.complete){if(im.naturalWidth>0){ready();}else{failed();}}
    im.addEventListener('load',ready);
    im.addEventListener('error',failed);
  });
  setTimeout(function(){all('img.img-fade').forEach(function(im){im.classList.remove('img-fade');im.classList.add('img-ready');});},4000);

  /* 10. Стрелки карусели: показываем «неактивной» на краях */
  all('.car-track').forEach(function(track){
    var box=track.closest('.carousel');
    if(!box)return;
    var prev=box.querySelector('.car-nav.car-prev'),next=box.querySelector('.car-nav.car-next');
    if(!prev||!next)return;
    function upd(){
      var max=track.scrollWidth-track.clientWidth-2;
      prev.classList.toggle('is-off',track.scrollLeft<=2);
      next.classList.toggle('is-off',track.scrollLeft>=max);
    }
    track.addEventListener('scroll',function(){requestAnimationFrame(upd);},{passive:true});
    window.addEventListener('resize',upd);
    setTimeout(upd,300);setTimeout(upd,1500);
  });

  /* 11. Страховка: если блок в поле зрения, но так и не показался — показываем */
  function forceVisible(){
    all('.rv:not(.in),.reveal:not(.in)').forEach(function(el){
      var r=el.getBoundingClientRect();
      if(r.top<window.innerHeight*0.95&&r.bottom>0){el.classList.add('in');}
    });
  }
  setTimeout(forceVisible,2500);
  window.addEventListener('load',function(){setTimeout(forceVisible,600);});

  /* 7. Искры от клика */
  d.addEventListener('click',function(e){
    if((reduced||!CFG.sparks)&&!FORCE)return;
    for(var i=0;i<7;i++){
      var sp3=d.createElement('span');sp3.className='spark';
      var ang=(Math.PI*2*i)/7+Math.random()*.6,dist=26+Math.random()*34;
      sp3.style.left=(e.clientX-3)+'px';sp3.style.top=(e.clientY-3)+'px';
      sp3.style.setProperty('--dx',(Math.cos(ang)*dist).toFixed(1)+'px');
      sp3.style.setProperty('--dy',(Math.sin(ang)*dist).toFixed(1)+'px');
      sp3.style.animationDelay=(i*0.012).toFixed(3)+'s';
      d.body.appendChild(sp3);
      (function(el){setTimeout(function(){if(el.parentNode)el.parentNode.removeChild(el);},900);})(sp3);
    }
  },{passive:true});

  /* 8. Каскад слайдов карусели при появлении */
  if('IntersectionObserver' in window&&!reduced){
    all('#carTrack,#revTrack').forEach(function(track){
      var kids=Array.prototype.slice.call(track.children);
      var io2=new IntersectionObserver(function(es){
        es.forEach(function(en){
          if(!en.isIntersecting)return;
          kids.forEach(function(k,i){
            var el=k.querySelector('.car-slide')||k;
            el.classList.add('pop');
            el.style.animationDelay=(Math.min(i,9)*70)+'ms';
          });
          io2.unobserve(en.target);
        });
      },{threshold:.15});
      io2.observe(track);
    });
  }
  console.log('%cКухни Островский · сборка 2026-10-07-v10 · анимации включены'+(reduced?' (у вас в системе отключена анимация — принудительно: добавьте ?anim=1 к адресу)':''),'color:#d4af6a');
})();

/* CMS UX: лёгкая предзагрузка ближайших фото + share/copy */
(function(){
  var imgs=Array.prototype.slice.call(document.querySelectorAll('.car-slide img,.rev-photo img'));
  if('requestIdleCallback' in window){requestIdleCallback(function(){imgs.slice(0,4).forEach(function(im){if(im.currentSrc){var x=new Image();x.src=im.currentSrc}})},{timeout:1200})}
  window.ostCopy=function(text){if(!text)return; if(navigator.clipboard){navigator.clipboard.writeText(text).then(function(){if(window.showToast)showToast('Скопировано')}).catch(function(){})}};
  window.ostShare=function(url,title){if(navigator.share){navigator.share({title:title||document.title,url:url}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(url).then(function(){if(window.showToast)showToast('Ссылка скопирована')})}};
})();
</script>
<script>
(function(){
 var form=document.getElementById('projectQuiz');
 if(!form||form.dataset.quizReady==='1')return;
 var steps=Array.prototype.slice.call(form.querySelectorAll('[data-quiz-step]'));
 var index=0;
 var bar=document.getElementById('quizProgressBar');
 var back=document.getElementById('quizBack');
 var next=document.getElementById('quizNext');
 var submit=document.getElementById('quizSubmit');
 var status=document.getElementById('quizStatus');
 if(!steps.length||!back||!next||!submit||!status){if(status){status.textContent='Анкета временно недоступна. Обновите страницу или свяжитесь с нами напрямую.';status.classList.add('is-error');}return;}
 form.dataset.quizReady='1';
 function show(){
   steps.forEach(function(step,i){
     step.hidden=i!==index;
     step.classList.toggle('is-active',i===index);
     step.setAttribute('aria-hidden',String(i!==index));
   });
   if(bar)bar.style.width=((index+1)/steps.length*100)+'%';
   back.disabled=index===0;
   next.hidden=index===steps.length-1;
   submit.hidden=index!==steps.length-1;
   next.innerHTML=(index===0?'Продолжить к деталям':'Продолжить к контактам')+' <span aria-hidden="true">→</span>';
   status.textContent='Этап '+(index+1)+' из '+steps.length+' · '+(index===0?'Город и мебель':index===1?'Параметры проекта':'Контактные данные');status.classList.remove('is-error');
 }
 function announce(message,isError){status.textContent=message;status.classList.toggle('is-error',!!isError);if(isError){window.requestAnimationFrame(function(){status.scrollIntoView({behavior:'smooth',block:'nearest'});});}}
 function valid(){
   var fields=steps[index].querySelectorAll('input[required],select[required],textarea[required]');
   var radioGroups={};
   for(var i=0;i<fields.length;i++){
     var field=fields[i];
     if(field.type==='radio'){
       if(radioGroups[field.name])continue;
       radioGroups[field.name]=true;
       if(!form.querySelector('input[name="'+field.name+'"]:checked')){
         announce('Выберите тип мебели, чтобы продолжить.',true);
         var first=steps[index].querySelector('input[name="'+field.name+'"]');
         if(first)first.focus();
         return false;
       }
       continue;
     }
     if(field.type==='checkbox'&&!field.checked){
       announce('Необходимо подтвердить согласие на обработку персональных данных.',true);
       field.focus();
       return false;
     }
     if(!String(field.value||'').trim()){
       var trigger=field.classList&&field.classList.contains('quiz-select-native')?field.parentNode.querySelector('.quiz-select-trigger'):null;
       (trigger||field).focus();
       announce(field.name==='city'?'Сначала выберите город.':'Заполните обязательные поля, чтобы продолжить.',true);
       return false;
     }
   }
   announce('',false);
   return true;
 }
 function move(delta){
   if(delta>0&&!valid())return;
   index=Math.max(0,Math.min(index+delta,steps.length-1));
   show();
   window.requestAnimationFrame(function(){
     steps[index].scrollIntoView({behavior:'smooth',block:'nearest'});
   });
 }
 next.addEventListener('click',function(e){e.preventDefault();move(1)});
 back.addEventListener('click',function(e){e.preventDefault();move(-1)});
 form.addEventListener('change',function(e){if(e.target&&e.target.matches('input,select,textarea'))status.classList.remove('is-error')});
 form.addEventListener('submit',function(e){
   e.preventDefault();
   if(!valid())return;
   var d=new FormData(form);
   var message=['Расчёт проекта с сайта','Тип мебели: '+(d.get('furniture_type')||'не указан'),'Стиль: '+(d.get('style')||'не указан'),'Размеры: '+(d.get('dimensions')||'не указаны'),'Пожелания: '+(d.get('details')||'не указаны')].join('\n');
   var payload={name:d.get('name'),phone:d.get('phone'),message:message,city:d.get('city'),furniture_type:d.get('furniture_type'),style:d.get('style'),source:'quiz',page:location.pathname,personal_data_consent:d.get('personal_data_consent')==='on',website:d.get('website')||''};
   submit.disabled=true;
   submit.innerHTML='Отправляем…';
   status.textContent='Передаём параметры проекта в мастерскую…';status.classList.remove('is-error');
   fetch('/api/lead',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)})
     .then(function(response){return response.json().then(function(data){if(!response.ok)throw new Error(data.error||'Не удалось отправить данные проекта');return data;});})
     .then(function(){
       form.innerHTML='<div class="quiz-success"><span>✓</span><h3>{{quiz.success_title}}</h3><p>{{quiz.success_text}}</p></div>';
     })
     .catch(function(error){
       status.textContent=error.message||'Не удалось отправить заявку. Попробуйте ещё раз.';status.classList.add('is-error');
       submit.disabled=false;
       submit.innerHTML='Повторить отправку <span aria-hidden="true">↗</span>';
     });
 });
 show();
})();
</script>
<script>
/* Replace CMS-provided contact glyphs with the owner's supplied brand icons. */
(function(){
 var ICONS={
  phone:'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTDQLB5jPDLsFN7lDIyML7pfoLD14VdD3o2uBXcCcLX6g&amp;s=10',
  vk:'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSlC4EWkQLGtNqnUiD-PDPvqf-pTS095tkv37AJGYU8AA&amp;s=10',
  telegram:'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRnYrpwLTmU4XedNUe02vv2k5g0wXHmUPtUGZ6VnBvIng&amp;s=10'
 };
 function setIcon(box,src,kind){
  if(!box||!src)return;
  var old=box.querySelector('svg');
  if(!old)return;
  var img=document.createElement('img');
  img.className='contact-brand-icon contact-'+kind+'-icon';
  img.src=src;img.alt='';img.width=22;img.height=22;img.loading='lazy';img.decoding='async';
  old.replaceWith(img);
 }
 document.querySelectorAll('#contacts .c-line').forEach(function(line){
  var link=line.querySelector('a[href]');
  var href=link?(link.getAttribute('href')||'').toLowerCase():'';
  var label=(line.querySelector('.lab')?.textContent||'').toLowerCase();
  if(href.indexOf('tel:')===0||/телефон|позвон/.test(label))setIcon(line.querySelector('.c-ico'),ICONS.phone,'phone');
  else if(href.indexOf('vk.com')!==-1)setIcon(line.querySelector('.c-ico'),ICONS.vk,'vk');
  else if(href.indexOf('t.me')!==-1||/telegram/.test(label))setIcon(line.querySelector('.c-ico'),ICONS.telegram,'telegram');
 });
 document.querySelectorAll('#contacts .c-action').forEach(function(link){
  var href=(link.getAttribute('href')||'').toLowerCase();
  var kind=href.indexOf('tel:')===0?'phone':href.indexOf('vk.com')!==-1?'vk':href.indexOf('t.me')!==-1?'telegram':'';
  if(kind)setIcon(link,ICONS[kind],kind);
 });
})();
</script>
<script>
/* Accessible branded dropdowns for the project calculator; native select remains the data source. */
(function(){
  var form=document.getElementById('projectQuiz');if(!form)return;
  var selects=form.querySelectorAll('select');
  Array.prototype.forEach.call(selects,function(select){
    if(select.dataset.customized==='1')return;
    select.dataset.customized='1';
    var wrap=document.createElement('div');wrap.className='quiz-select-wrap';
    select.parentNode.insertBefore(wrap,select);wrap.appendChild(select);
    select.classList.add('quiz-select-native');select.setAttribute('aria-hidden','true');select.tabIndex=-1;
    var fieldLabel=wrap.parentNode.querySelector('label');var trigger=document.createElement('button');trigger.type='button';trigger.className='quiz-select-trigger';trigger.setAttribute('aria-haspopup','listbox');trigger.setAttribute('aria-expanded','false');trigger.setAttribute('aria-label',(fieldLabel?fieldLabel.textContent.trim()+': ':'')+'Выберите вариант');
    var label=document.createElement('span');label.textContent=select.options[select.selectedIndex]?.text||'Выберите вариант';
    var arrow=document.createElement('i');arrow.className='select-arrow';arrow.setAttribute('aria-hidden','true');trigger.append(label,arrow);
    var list=document.createElement('div');list.className='quiz-select-options';list.setAttribute('role','listbox');list.tabIndex=-1;trigger.id=select.id?select.id+'Trigger':'quizSelectTrigger';list.setAttribute('aria-labelledby',trigger.id);
    var opts=[];
    Array.prototype.forEach.call(select.options,function(opt,index){
      var b=document.createElement('button');b.type='button';b.className='quiz-select-option';b.setAttribute('role','option');b.setAttribute('aria-selected',String(opt.value===select.value));b.textContent=opt.text;b.disabled=opt.disabled||opt.value==='';
      b.addEventListener('click',function(){select.value=opt.value;select.dispatchEvent(new Event('change',{bubbles:true}));label.textContent=opt.text;trigger.setAttribute('aria-label',(fieldLabel?fieldLabel.textContent.trim()+': ':'')+opt.text);opts.forEach(function(x){x.setAttribute('aria-selected',String(x===b))});close();trigger.focus()});
      list.appendChild(b);opts.push(b);
    });
    wrap.append(trigger,list);
    function close(){wrap.classList.remove('is-open');trigger.setAttribute('aria-expanded','false')}
    function open(){wrap.classList.add('is-open');trigger.setAttribute('aria-expanded','true')}
    trigger.addEventListener('click',function(){wrap.classList.contains('is-open')?close():open()});
    trigger.addEventListener('keydown',function(e){if(e.key==='ArrowDown'||e.key==='Enter'||e.key===' '){e.preventDefault();open();var first=opts.find(function(x){return !x.disabled});if(first)first.focus()}});
    list.addEventListener('keydown',function(e){var enabled=opts.filter(function(x){return !x.disabled}),i=enabled.indexOf(document.activeElement);if(e.key==='Escape'){e.preventDefault();close();trigger.focus()}else if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();i=(i+(e.key==='ArrowDown'?1:-1)+enabled.length)%enabled.length;if(enabled[i])enabled[i].focus()}else if(e.key==='Tab'){close()}});
    select.addEventListener('change',function(){var opt=select.options[select.selectedIndex];label.textContent=opt?opt.text:'Выберите вариант';opts.forEach(function(x,i){x.setAttribute('aria-selected',String(select.options[i]&&select.options[i].value===select.value))})});
    document.addEventListener('click',function(e){if(!wrap.contains(e.target))close()});
  });
})();
</script>

{{{code.body}}}
<script id="ostrovsky-smooth-navigation-2026">
(function(){
 if(window.__ostrovskySmoothNavigation)return;window.__ostrovskySmoothNavigation=true;
 document.addEventListener('click',function(e){
  var a=e.target&&e.target.closest?e.target.closest('a[href^="#"],[data-scroll-target]'):null;
  if(!a)return;
  var raw=a.getAttribute('data-scroll-target')||a.getAttribute('href');
  if(!raw||raw==="#")return;
  var id=raw.charAt(0)==="#"?raw.slice(1):raw;
  var target=document.getElementById(decodeURIComponent(id));
  if(!target)return;
  if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  e.preventDefault();
  try{history.pushState(null,'','#'+encodeURIComponent(id))}catch(_){}
  target.scrollIntoView({behavior:'smooth',block:'start'});
 },{passive:false});
})();
</script>
</body>
</html>
"""
