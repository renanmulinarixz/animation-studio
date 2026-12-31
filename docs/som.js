(() => {
 const player=document.querySelector('#ear')
 const buttons=[...document.querySelectorAll('[data-take]')]
 const reduced=matchMedia('(prefers-reduced-motion: reduce)')
 const mark=()=>buttons.forEach(b=>b.setAttribute('aria-pressed',String(player.getAttribute('src')===b.dataset.take+'.mp3')))
 const draw=()=>{
  const t=reduced.matches?1.5:player.currentTime
  const rise=Math.min(1,Math.max(0,(t-1.59)/1.17))
  document.querySelector('#perspective').setAttribute('transform','translate(0 '+(-54+54*rise*rise*(3-2*rise))+')')
  document.querySelector('#train').setAttribute('transform','translate('+(37+t*119)+' 0)')
  document.querySelector('#traffic').setAttribute('transform','translate('+(505-t*71)+' 0)')
 }
 let frame=0
 function tick(){draw();if(!player.paused&&!reduced.matches)frame=requestAnimationFrame(tick)}
 player.onplay=()=>{document.querySelector('#filmDialog video')?.pause();mark();cancelAnimationFrame(frame);tick()}
 player.onpause=()=>cancelAnimationFrame(frame)
 player.onseeked=draw
 player.onended=()=>{cancelAnimationFrame(frame);draw()}
 document.querySelector('#demo').addEventListener('click',()=>player.pause())
 for(const button of buttons)button.onclick=async()=>{
  const next=button.dataset.take+'.mp3'
  if(player.getAttribute('src')!==next)player.src=next
  player.currentTime=0
  mark()
  try{await player.play()}catch(err){if(err.name!=='AbortError')notice('Use o controle de áudio para ouvir a cena.')}
 }
 document.querySelector('#trySound').onclick=()=>document.querySelector('#soundPrompt').click()
 mark();draw()
})()
