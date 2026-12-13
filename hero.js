// Home hero: endless reel of real projects (the track is duplicated once for a seamless loop).
(()=>{
  const track=document.querySelector('.lx-track');
  if(!track||track.dataset.looped)return;
  track.dataset.looped='1';
  [...track.children].forEach(card=>{const copy=card.cloneNode(true);copy.setAttribute('aria-hidden','true');track.append(copy);});
})();
