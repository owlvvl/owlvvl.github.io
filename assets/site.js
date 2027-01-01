/* OWLVVL shared scripts — extracted 2027-01-01. Features enabled per page via data-features.
   Runs its DOM work on DOMContentLoaded so the tag can sit in <head> or at the end of <body>. */
(function(){
var cs=document.currentScript||document.querySelector('script[src$="/assets/site.js"]');
var f=((cs&&cs.dataset&&cs.dataset.features)||'').split(' ');
function init(){
if(f.indexOf('ga')>-1){ window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","G-3476M00YE2");document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(!a||typeof gtag!=="function")return;var h=a.getAttribute("href")||"";var p={link_url:h,link_text:(a.textContent||"").trim().slice(0,80),page_path:location.pathname};if(h.indexOf("wa.me/")>-1){gtag("event","whatsapp_click",p);gtag("event","generate_lead",p)}else if(a.classList.contains("btn")){gtag("event","cta_click",p)}else if(/^https?:/.test(h)&&h.indexOf(location.host)===-1){gtag("event","outbound_click",p)}}) }
if(f.indexOf('burger')>-1){ (function(){var b=document.querySelector('.burger'),n=document.querySelector('.nav nav');if(!b||!n)return;b.addEventListener('click',function(){var o=n.classList.toggle('open');b.textContent=o?'✕':'☰';b.setAttribute('aria-expanded',o)});n.addEventListener('click',function(e){if(e.target.tagName==='A'){n.classList.remove('open');b.textContent='☰';b.setAttribute('aria-expanded','false')}})})(); }
if(f.indexOf('close')>-1){ (function(){function close(){var n=document.querySelector('header nav.open,header .links.open'),b=document.querySelector('.burger');if(n)n.classList.remove('open');if(b){b.textContent='☰';b.setAttribute('aria-expanded','false')}}document.addEventListener('click',function(e){if(!e.target.closest('header nav,header .links,.burger'))close()});document.addEventListener('keydown',function(e){if(e.key==='Escape')close()})})(); }
if(f.indexOf('yr')>-1){ document.querySelectorAll(".yr").forEach(function(e){e.textContent=new Date().getFullYear()}) }
}
if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',init)}else{init()}
})();
