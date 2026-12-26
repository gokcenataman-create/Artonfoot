// Visitor counter: GoatCounter, no cookies. Also counts which main buttons are used.
(()=>{const s=document.createElement('script');s.async=true;s.dataset.goatcounter='https://artonfoot.goatcounter.com/count';s.src='https://gc.zgo.at/count.js';document.head.append(s);
const N={make:'Route made',save:'Route saved',send:'Route shared',copy:'Route sent as a note',cal:'Route added to calendar',pdf:'Route PDF',me:'Followed Gökçen’s route',add:'Opened Suggest a show',ready:'Opened the ready walk',holgo:'Changed to 16 January'};
addEventListener('click',e=>{if(!e.isTrusted||!e.target.closest)return;const b=e.target.closest('button[id],a[href]');if(!b)return;
const t=N[b.id]||(b.href&&/google\.[a-z.]+\/maps\/dir/.test(b.href)?'Google Maps directions':'');
if(t)try{window.goatcounter?.count?.({path:'click: '+t,title:t,event:true})}catch{}},true);
const n=document.getElementById('nocount');if(n){const off=()=>{try{return localStorage.getItem('skipgc')==='t'}catch{return false}},d=()=>{n.textContent=off()?'Count my visits':'Don’t count my visits'};
n.onclick=()=>{try{off()?localStorage.removeItem('skipgc'):localStorage.setItem('skipgc','t')}catch{}d()};d()}})();
