const filter=document.querySelector('[data-filter]');
if(filter){
 const input=filter.querySelector('#post-search'),cards=[...filter.querySelectorAll('[data-post]')],buttons=[...filter.querySelectorAll('[data-tag]')],count=filter.querySelector('[data-count]'),empty=filter.querySelector('[data-empty]');let selected='';
 const apply=()=>{const q=input.value.trim().toLocaleLowerCase();let n=0;for(const card of cards){const tags=JSON.parse(card.dataset.tags);const show=(!q||card.dataset.search.toLocaleLowerCase().includes(q))&&(!selected||tags.includes(selected));card.hidden=!show;if(show)n++;}buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.tag===selected)));count.textContent=`显示 ${n} / ${cards.length} 篇帖子`;empty.hidden=n!==0;};
 input.addEventListener('input',apply);buttons.forEach(b=>b.addEventListener('click',()=>{selected=b.dataset.tag;apply();}));filter.querySelectorAll('[data-reset]').forEach(b=>b.addEventListener('click',()=>{input.value='';selected='';apply();input.focus();}));
}
