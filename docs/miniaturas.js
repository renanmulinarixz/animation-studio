// Ilustrações conceituais, feitas em vetores. Os renders reais dependem do projeto.
function miniature(id){
  const cream='#fff0ce', coral='#fc6948', teal='#32ceb6', ink='#102d35', gold='#ffca5c', white='#fff', blue='#648cff'
  const box=(x,y,w,h,c,r=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+c+'"/>'
  const dot=(x,y,r,c)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'
  const path=(p,c='none',s='none',w=1)=>'<path d="'+p+'" fill="'+c+'" stroke="'+s+'" stroke-width="'+w+'"/>'
  const line=(p,c,w=3)=>path(p,'none',c,w)
  const group=(s,t)=>'<g transform="'+t+'">'+s+'</g>'
  const txt=(s,x,y,size,c)=>'<text x="'+x+'" y="'+y+'" font-family="Arial,sans-serif" font-weight="900" font-size="'+size+'" fill="'+c+'">'+s+'</text>'
  const rep=(n,f)=>Array.from({length:n},(_,k)=>f(k)).join('')
  const face=(x,y,r,hair,skin)=>dot(x,y-5,r+3,hair)+box(x-r,y-7,r*2,r+10,skin,r*.45)+dot(x-r*.4,y+3,2,ink)+dot(x+r*.4,y+3,2,ink)+line('M'+(x-4)+' '+(y+10)+'q4 5 9 -1',ink,2)
  const block=(x,y)=>group(path('M0 0L21 -11 42 0 21 11Z',cream)+path('M0 0L21 11V34L0 23Z',teal)+path('M21 11L42 0V23L21 34Z',blue),'translate('+x+' '+y+')')
  const gear=(x,y,r,c)=>group(rep(9,k=>group(box(-7,-49,14,21,c,2),'rotate('+40*k+')'))+dot(0,0,39,c)+dot(0,0,22,ink)+dot(0,0,12,coral),'translate('+x+' '+y+') scale('+r+')')
  const limbs='M156 44l-20 20 -22 -6 M156 44l23 9 15 -16 M156 44l14 33 -24 28 M170 77l33 -3 12 14'
  const ridge='M0 107L80 29 113 74 160 46 221 95 249 63 320 107V128H0Z'
  const bottle=box(143,29,34,21,gold,3)+box(130,47,60,70,cream,13)+box(131,69,58,31,ink)+txt('A',151,93,24,cream)
  const play=path('M154 46L184 63 154 80Z',coral)
  let background=ink,body=''
  switch(id){
    case 'lowpoly':background='#76c8c3';body=dot(236,35,24,cream)+path(ridge,'#418689')+path('M80 29L55 125 136 125Z M160 46L130 125 211 125Z','#124157')+path('M0 105L172 87 320 108V128H0Z','#DDA757');break
    case 'puppets':background=gold;body=box(116,72,92,77,coral,20)+face(160,46,33,ink,cream)+line('M193 87l35 15 23 -49',ink,14)+dot(228,102,9,cream)+dot(251,53,12,teal);break
    case 'battle':body=gear(132,60,1.1,'#dddcca')+gear(208,83,.68,teal)+line('M188 30l12 -17M195 39l23 -7',gold,5);break
    case 'stick':background=cream;body=dot(149,27,14,ink)+line(limbs,ink,7)+line('M87 35h30M63 48h42M202 107h43',coral,4);break
    case 'flat':body=rep(9,k=>'<g opacity=".13">'+line('M20 95H95L142 44H221L260 83H309',teal,31-k*3)+'</g>')+dot(141,43,13,cream)+dot(222,44,13,coral);break
    case 'pixel':background='#30235B';body=box(0,76,320,52,'#635790')+rep(18,j=>box(18*j,89+9*(j%2),18,40,'#227480'))+rep(9,j=>box(j*35,99+6*(j%2),35,9,teal))+box(142,28,36,9,gold)+box(133,37,54,18,gold)+box(142,55,36,18,cream)+box(133,73,54,18,coral)+box(169,55,6,6,ink)+box(141,91,15,10,ink)+box(169,91,15,10,ink);break
    case 'mapa':background='#B0D0A9';body=rep(10,j=>line('M-10 '+j*17+'q65 -58 156 -23t193 -14','#729B85',2))+line('M42 134Q144 89 137 53T280 -8','#4D9DBB',26)+line('M0 23L115 68 220 68 350 104',cream,15)+line('M0 23L115 68 220 68 350 104',coral,6)+dot(220,68,11,ink)+dot(220,68,5,cream);break
    case 'glossy':background='#140D3B';body=rep(54,j=>dot(j*73%320,j*91%127,1,cream))+dot(165,62,48,blue)+dot(176,69,40,'#6339AF')+group(line('M85 62A80 16 0 0 0 245 62',teal,8),'rotate(-24 165 62)')+dot(124,27,5,white);break
    case 'sketch':background=cream;body=rep(10,k=>box(0,k*14,320,1,'#d9ded3'))+path('M140 19H182L178 54 215 110H100L144 52Z',white,ink,4)+path('M137 74L184 69 204 104H111Z',teal)+dot(159,53,6,coral)+dot(183,89,7,cream)+line('M209 38l10 -18M218 50l18 -8',coral);break
    case 'voxel':body=block(117,80)+block(161,80)+block(139,92)+block(117,56)+block(161,56)+block(139,68)+block(139,42)+block(139,16);break
    case 'misto':background='#4EB4A9';body=path(ridge,ink)+block(200,76)+block(242,54)+box(99,69,60,62,coral,22)+face(128,50,25,ink,cream)+line('M145 86L183 64',cream,10);break
    case 'cel':background=gold;body=path('M91 74L116 21 183 13 230 49 198 109 123 112Z',cream,ink,6)+path('M183 13L230 49 198 109 123 112 150 63Z',coral,ink,5)+path('M150 63L230 49 198 109Z',ink);break
    case 'maquete':background='#AED4CE';body=path('M46 87L155 51 270 82 155 122Z','#65895B')+block(132,50)+block(173,59)+path('M126 49l27 -26 29 27 -27 9Z',coral)+dot(99,64,18,teal)+box(96,74,7,18,ink);break
    case 'papel':background='#ffe9ab';body=dot(120,38,29,coral)+rep(4,n=>path('M0 '+(54+19*n)+'Q75 '+(-14+n*24)+' 160 '+(64+15*n)+'T320 '+(53+19*n)+'V130H0Z',['#a3cabc','#4ca2a4','#27626A',ink][n],'#f6dfb5',2));break
    case 'argila':background='#ffac82';body=dot(160,84,48,'#D94D34')+dot(155,74,47,coral)+dot(118,72,15,coral)+dot(189,72,19,coral)+dot(137,55,20,white)+dot(175,51,20,white)+dot(142,55,9,ink)+dot(179,51,9,ink)+line('M140 86q18 15 34 -2',ink,6);break
    case 'objetos':background='#DFDDCB';body=rep(4,n=>group(box(-15,-15,35,35,[coral,gold,teal,ink][n],5)+dot(0,0,5,white),'translate('+(82+52*n)+','+(90-Math.sin(n)*50)+') rotate('+n*28+')'));break
    case 'rotoscopia':background='#27244F';body=rep(4,n=>group(line(limbs,[blue,teal,coral,cream][n],7)+dot(149,27,14,[blue,teal,coral,cream][n]),'translate('+(n-2)*25+' 0)'));break
    case 'tinta':background='#F6EACC';body=rep(20,n=>'<g opacity=".19">'+dot(110+n*5,60+Math.sin(n*145)*12,31+n%7,n>8?teal:coral)+'</g>')+line('M149 123Q167 64 219 33 M181 65L177 31 M164 83L126 47',ink,2);break
    case 'colagem':background=cream;body=group(box(70,20,125,84,ink)+dot(136,59,32,cream),'rotate(-12 140 60)')+group(box(150,55,90,42,coral)+txt('Aa',165,90,43,cream),'rotate(13 180 78)');break
    case 'tipo':background=coral;body=txt('T',40,107,120,cream)+txt('i',125,91,79,ink)+txt('P',157,105,105,gold)+txt('o',226,103,75,cream);break
    case 'dados':body=rep(6,n=>box(52+n*38,95-n*13,23,18+n*13,n===5?gold:teal,4))+line('M38 114H291',cream,2);break
    case 'produto':background='#B34035';body=dot(160,64,100,coral)+dot(160,59,77,'#f37f4c')+box(52,113,212,25,ink,9)+bottle;break
    case 'documental':background='#879B91';body=box(36,17,95,94,'#F3BF7C')+box(80,14,5,101,ink)+box(153,71,106,76,ink,39)+face(202,49,29,'#423330','#C98654')+box(32,90,118,28,cream)+box(44,102,73,4,ink);break
    case 'ficcao':background='#14152D';body=dot(205,63,56,coral)+path(ridge,'#333C58')+dot(127,40,18,ink)+path('M84 111Q108 5 159 75L176 120Z',ink)+box(0,0,320,17,'#020C18')+box(0,111,320,18,'#020C18');break
    case 'ugc':background='#dbbcb1';body=box(110,0,100,130,ink,16)+box(115,5,90,118,cream,10)+box(127,69,68,54,teal,19)+face(159,51,22,ink,'#e39d65')+dot(160,106,9,coral);break
    case 'tutorial':body=box(67,12,190,103,cream,10)+box(81,35,45,65,'#95BAAD',4)+box(144,40,93,8,ink,4)+box(144,56,67,7,ink,3)+box(144,75,57,18,coral,6)+path('M180 82L184 109 193 101 206 96Z',ink);break
    case 'archivo':case 'arquivo':background='#A39079';body=group(box(94,9,133,111,cream)+box(104,18,113,77,'#6B756E')+dot(162,43,16,'#D8C09A')+path('M104 88L146 45 174 75 191 51 217 84V96H104Z','#2F4944'),'rotate(-9 160 63)');break
    default:background='#371C45';body=rep(29,n=>{let a=9+Math.abs(Math.sin(n*.31)*Math.cos(n*2))*44;return box(22+n*10,64-a,6,a*2,n<14?coral:teal,3)})
  }
  return '<svg viewBox="0 0 320 128" role="img" aria-label="Ilustração conceitual" style="width:100%;border-radius:10px">'+box(0,0,320,128,background)+body+'</svg>'
}
