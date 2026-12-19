// Vinheta gráfica original. Um disco escuro atravessa a luz e descobre o título.
window.desenhar = (c,t,{largura:w,altura:h,u})=>{
  const tau = Math.PI*2
  const ease = v => .5-.5*Math.cos(Math.PI*Math.min(1,Math.max(0,v)))
  const circle = (x,y,r,fill,stroke,line=1)=>{
    c.beginPath()
    c.arc(x,y,r,0,tau)
    if(fill){c.fillStyle=fill;c.fill()}
    if(stroke){c.strokeStyle=stroke;c.lineWidth=line;c.stroke()}
  }
  const dark='#0d242b', light='#e6ff89'
  c.fillStyle=dark
  c.fillRect(0,0,w,h)
  c.translate(w/2,h/2)
  const r=Math.min(w*.26,h*.24)
  const x=r*3.45*(1-2*ease(u))
  const glow=1-Math.min(1,Math.abs(x)/(2*r))
  const halo=c.createRadialGradient(0,0,r*.7,0,0,r*2.1)
  halo.addColorStop(0,'rgba(209,255,93,'+(.27+.43*glow)+')')
  halo.addColorStop(1,'rgba(162,255,110,0)')
  circle(0,0,r*2.1,halo)
  for(let i=0;i<90;i++){
    const a=i*tau/90+u*.4
    const m=r*(1.15+.12*Math.cos(i*.35+4*t))
    const end=m+r*(.13+.15*Math.sin(i*.35+4*t)+.25*glow)
    c.beginPath()
    c.moveTo(m*Math.cos(a),m*Math.sin(a))
    c.lineTo(end*Math.cos(a),end*Math.sin(a))
    c.strokeStyle=i%5?'#5A9180':'#e3fb99'
    c.lineWidth=i%5?1.4:3
    c.stroke()
  }
  circle(0,0,r,light)
  circle(x,0,r*.945,dark,'#365752',1.5)
  c.textAlign='center'
  c.textBaseline='middle'
  c.font='900 '+r*.30+'px Arial'
  c.globalAlpha=ease((u-.25)*5)*(1-ease((u-.55)*5))
  c.fillStyle='#fff7df'
  c.fillText('UMBRA',0,0)
  c.globalAlpha=1
  c.fillStyle=light
  c.fillRect(-w*.39,h*.425,w*.78*u,2)
}
