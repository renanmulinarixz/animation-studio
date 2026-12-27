'use strict'
const el=s=>document.querySelector(s)
const team=[
 ['direcao','Direção','Lê o pedido, identifica as decisões em aberto e escolhe os agentes para o filme.'],
 ['recursos','Recursos','Confere quais ferramentas estão disponíveis, quais precisam de acesso e quando haverá custo.'],
 ['pesquisa','Pesquisa','Confere as fontes e separa as referências que ajudam a contar a história.'],
 ['roteiro','Roteiro','Transforma a ideia em falas e planos com duração, enquadramento e ação.'],
 ['arte','Arte e câmera','Define o desenho dos personagens, a luz e os movimentos de câmera.'],
 ['geracao','Geração','Prepara as imagens e tomadas a partir da direção de arte e verifica a continuidade entre planos.'],
 ['animacao','Animação','Anima as ações, compõe as camadas e ajusta o ritmo dos movimentos.'],
 ['som','Som','Escolhe vozes, dirige a interpretação e equilibra diálogos, trilha e efeitos.'],
 ['montagem','Montagem','Combina os planos, sincroniza o som e as legendas e exporta o filme no formato escolhido.'],
 ['qualidade','Qualidade','Revê o arquivo final e aponta falhas de imagem, fala ou continuidade antes da entrega.']
]
team.forEach(([id,name,text],i)=>{
 const row=document.createElement('details')
 row.open=i===0
 row.innerHTML='<summary>'+name+'<code>dot_'+id+'</code></summary><p>'+text+'</p><a href="https://github.com/renanmulinarixz/animation-studio/blob/main/.codex/agents/dot_'+id+'.toml">Ler instruções de '+name.toLocaleLowerCase('pt-BR')+' <svg><use href="#up"/></svg></a>'
 el('#roles').appendChild(row)
})
const rail=el('#rail')
let active
function choose(item,button){
 active=item
 for(const b of rail.children)b.setAttribute('aria-pressed',String(b===button))
 el('#chosen').textContent=item.nome
 el('#when').textContent=item.quando+'. '+item.movimento.replace(/[.]$/,'')+'.'
}
const first=['glossy','pixel','mapa','puppets','battle','voxel']
const list=first.map(id=>estilos.find(x=>x.id===id)).concat(estilos.filter(x=>!first.includes(x.id)))
for(const item of list){
 const btn=document.createElement('button')
 btn.className='tile'
 btn.innerHTML=miniature(item.id)
 btn.querySelector('svg').setAttribute('aria-hidden','true')
 btn.append(document.createTextNode(item.nome))
 btn.onclick=()=>choose(item,btn)
 rail.append(btn)
}
choose(list[0],rail.children[0])
function ends(){el('#back').disabled=rail.scrollLeft<4;el('#forward').disabled=rail.scrollLeft+rail.clientWidth>=rail.scrollWidth-4}
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
function scrollByItems(d){const width=rail.children[1].offsetLeft-rail.children[0].offsetLeft
 rail.scrollBy({left:d*Math.max(1,Math.round(rail.clientWidth/width))*width,behavior:reduced.matches?'instant':'smooth'})}
el('#back').onclick=()=>scrollByItems(-1)
el('#forward').onclick=()=>scrollByItems(1)
rail.onscroll=ends
new ResizeObserver(ends).observe(rail)
ends()
el('#try').onclick=()=>{
 const box=el('#prompt')
 box.value='$animation-studio Crie um vídeo de 20 segundos no estilo '+active.nome+'. Use como tema [descreva sua ideia]. '+active.movimento.replace(/[.]$/,'')+'. Mostre o roteiro antes de animar.'
 const index=box.value.indexOf('[')
 box.focus({preventScroll:true});box.setSelectionRange(index,box.value.lastIndexOf(']')+1)
 box.scrollIntoView({block:'center'})
}
let timer
function notice(message){
 el('#notice').textContent=message
 clearTimeout(timer);timer=setTimeout(()=>el('#notice').textContent='',3000)
}
for(const button of document.querySelectorAll('[data-copy]')){
 button.onclick=async()=>{
  const source=el('#'+button.dataset.copy),text=source.value??source.textContent
  if(!text.trim())return notice('Escreva seu pedido antes de copiar.')
  try{await navigator.clipboard.writeText(text);notice('Copiado. Agora é só colar no '+(button.dataset.copy==='install'?'terminal.':'Codex.'))}
  catch{
   if(source.select){source.focus();source.select()}
   else{const r=document.createRange();r.selectNodeContents(source);getSelection().removeAllRanges();getSelection().addRange(r)}
   let ok=false;try{ok=document.execCommand('copy')}catch{}
   notice(ok?'Copiado.':'Texto selecionado. Use a opção Copiar do seu dispositivo.')
  }
 }
}
const film=el('dialog'),canvas=el('canvas'),ctx=canvas.getContext('2d')
let request
function play(){
 cancelAnimationFrame(request)
 const start=performance.now()
 function frame(timestamp){
  const t=Math.max(0,Math.min(6,(timestamp-start)/1000))
  ctx.save()
  window.desenhar(ctx,t,{largura:canvas.width,altura:canvas.height,u:t/6})
  ctx.restore()
  if(t<6)request=requestAnimationFrame(frame)
 }
 request=requestAnimationFrame(frame)
}
el('#demo').onclick=()=>{film.showModal();play()}
el('#again').onclick=play
el('#close').onclick=()=>film.close()
film.onclose=()=>cancelAnimationFrame(request)
