// real_content_extract.js - paste into the page (javascript_tool) once; SPA routes keep it. SKILL.md § 6.
// __ex(rootSel|null, [[selector, stepNumber], ...], y0?, y1?, [[anchorName, selector], ...]) returns JSON:
// {an, vh, W, H, url, items, marks}. E-mail addresses are masked as …@…; closed <details> and hidden
// elements are skipped; SVG rect, circle, short lines and text are kept, curves are not.
window.__ex=(function(rootSel, marks, y0, y1, anchors){
const root=rootSel?document.querySelector(rootSel):document.body; const doc=root.ownerDocument; const win=doc.defaultView;
const BOXT=new Set(['SECTION','ARTICLE','DETAILS','HEADER','FORM','TABLE','PRE','TEXTAREA','INPUT','SELECT','BUTTON','IFRAME','IMG','NAV','ASIDE','TR']);
const TXT=new Set(['A','BUTTON','SUMMARY','LABEL','TD','TH','LI','OPTION']);
const mail=s=>s.replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g,'…@…');
const vis=(el,cs)=>cs.display!=='none'&&cs.visibility!=='hidden'&&+cs.opacity>0.05;
const blockish=cs=>cs.display!=='inline'&&cs.display!=='contents';
function inl(n){let s='';for(const c of n.childNodes){if(c.nodeType===3)s+=c.nodeValue;else if(c.nodeType===1){const cs=win.getComputedStyle(c);if(!vis(c,cs))continue;if(c.tagName==='BR'){s+=' ';continue;}if(blockish(cs)&&!TXT.has(c.tagName))continue;if(blockish(cs))continue;s+=inl(c);}}return s;}
const col=c=>{const m=c.match(/[\d.]+/g);if(!m)return null;if(m.length>3&&+m[3]<0.05)return null;return '#'+m.slice(0,3).map(v=>(+v|0).toString(16).padStart(2,'0')).join('');};
const out=[]; const sx=win.scrollX, sy=win.scrollY;
for(const el of root.querySelectorAll('*')){
 const cs=win.getComputedStyle(el); if(!vis(el,cs))continue;
 if(el instanceof SVGElement){ if(el.closest('details:not([open])')||(el.checkVisibility&&!el.checkVisibility()))continue; const r=el.getBoundingClientRect(); if(r.width<1||r.height<1)continue; const x=Math.round(r.left+sx),y=Math.round(r.top+sy),w=Math.round(r.width),h=Math.round(r.height); if(y1!=null&&(y+h<y0||y>y1))continue;
  if(el.tagName==='text'){const t=el.textContent.replace(/\s+/g,' ').trim(); if(t) out.push(['t',x,y,w+4,h,Math.round(parseFloat(cs.fontSize))||11,(+cs.fontWeight>=600)?1:0,col(cs.fill)||'#1f2937',h,mail(t),'start',0]);}
  else if(el.tagName==='rect'||el.tagName==='circle'){const f=cs.fill&&cs.fill!=='none'?col(cs.fill):null, st=cs.stroke&&cs.stroke!=='none'?col(cs.stroke):null; if(f||st) out.push(['b',x,y,w,h,f||'',st||'',el.tagName==='circle'?Math.round(w/2):Math.round(parseFloat(el.getAttribute('rx'))||0),'SVGR',0]);}
  else if(el.tagName==='line'||el.tagName==='path'||el.tagName==='polyline'){const st=cs.stroke&&cs.stroke!=='none'?col(cs.stroke):null; if(st&&(w<3||h<3)) out.push(['b',x,y,Math.max(w,1),Math.max(h,1),st,'',0,'SVGL',0]);}
  continue; }
 { const cd=el.closest('details:not([open])'); if(cd&&cd!==el&&!(el.closest('summary')&&el.closest('summary').parentElement===cd))continue; if(el.checkVisibility&&!el.checkVisibility())continue; }
 const r=el.getBoundingClientRect(); if(r.width<2||r.height<2)continue;
 let fx=0; for(let e=el;e&&e!==doc.body;e=e.parentElement){if(win.getComputedStyle(e).position==='fixed'){fx=1;break;}}
 const x=Math.round(r.left+sx), y=Math.round(r.top+sy), w=Math.round(r.width), h=Math.round(r.height);
 if(y1!=null&&(y+h<y0||y>y1))continue;
 const bg=col(cs.backgroundColor), bw=parseFloat(cs.borderTopWidth)||parseFloat(cs.borderLeftWidth)||parseFloat(cs.borderBottomWidth)||0, bc=bw?col(cs.borderTopColor)||col(cs.borderBottomColor):null;
 if(bg||bc||BOXT.has(el.tagName)) out.push(['b',x,y,w,h,bg||'',bc||'',Math.round(parseFloat(cs.borderTopLeftRadius)||0),el.tagName,fx]);
 let t=''; if(blockish(cs)||TXT.has(el.tagName)) t=inl(el).replace(/\s+/g,' ').trim();
 if(!t&&(el.tagName==='TEXTAREA'||el.tagName==='INPUT')) t=el.value||(el.placeholder?'\u0001'+el.placeholder:'');
 if(t){const fs=Math.round(parseFloat(cs.fontSize)), fw=(+cs.fontWeight>=600)?1:0, c=col(cs.color)||'#1f2937', lh=parseFloat(cs.lineHeight)||fs*1.35;
  const pl=parseFloat(cs.paddingLeft)||0, pt=parseFloat(cs.paddingTop)||0;
  out.push(['t',x+Math.round(pl),y+Math.round(pt),w-Math.round(pl+(parseFloat(cs.paddingRight)||0)),h-Math.round(pt),fs,fw,c,Math.round(lh),mail(t).slice(0,1500),cs.textAlign,fx]);}
}
const mk=[]; for(const [sel,n] of (marks||[])){const e=doc.querySelector(sel); if(e){const r=e.getBoundingClientRect(); if(r.width>0) mk.push([n,Math.round(r.left+sx),Math.round(r.top+sy),Math.round(r.width),Math.round(r.height)]);}}
const an={}; for(const [nm,sel] of (anchors||[])){const e=doc.querySelector(sel); if(e){const r=e.getBoundingClientRect(); an[nm]=[Math.round(r.top+sy),Math.round(r.bottom+sy)];}}
return JSON.stringify({an,vh:win.innerHeight,W:doc.documentElement.scrollWidth,H:doc.documentElement.scrollHeight,url:location.pathname,items:out,marks:mk});
});