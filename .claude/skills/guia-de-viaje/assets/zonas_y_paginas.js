// numerar páginas
document.querySelectorAll('.page').forEach((p,i)=>{const s=p.querySelector('.foot span:last-child'); if(s) s.textContent=i+1;});
// agregar (ARG)/(BRA)/(ESP) a cada hora según la zona de la sección
const RX=/(~?\b\d{1,2}:\d{2}\b)(?!\s*\(|\s*[–-]\s*\d)/g;
document.querySelectorAll('[data-tz]').forEach(root=>{
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
  const nodes=[]; while(w.nextNode()) nodes.push(w.currentNode);
  nodes.forEach(n=>{
    const el=n.parentElement;
    if(el.closest('.notz,.foot,script,.z')) return;
    if(el.closest('[data-tz]')!==root) return;
    if(!RX.test(n.nodeValue)) return; RX.lastIndex=0;
    const tz=root.dataset.tz;
    const span=document.createElement('span');
    span.innerHTML=n.nodeValue.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(RX,`$1<span class="z">(${tz})</span>`);
    n.replaceWith(...span.childNodes);
  });
});
