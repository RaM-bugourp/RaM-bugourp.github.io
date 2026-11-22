(() => {
 const script=document.currentScript,base=script?.dataset.base||'/';
 const groups=new Set(['website','technical','creative','templates']);
 const hashes=new Set(['#catalog','#contact','#brief','#share','#samples','#showcases','#process','#transparency']);
 const routeLegacy=()=>{
  const group=new URLSearchParams(location.search).get('group');
  if(groups.has(group)||hashes.has(location.hash)){
   const destination=new URL(base+'studio/index.html'+location.search+location.hash,location.origin);
   location.replace(destination.href);
  }
 };
 routeLegacy();
 window.addEventListener('hashchange',routeLegacy);
})();
