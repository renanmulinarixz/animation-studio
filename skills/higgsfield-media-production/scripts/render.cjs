#!/usr/bin/env node
/* Desenhe o quadro pelo tempo absoluto. Use apenas cenas e bibliotecas confiáveis. */
'use strict'
const fs = require('node:fs')
const path = require('node:path')
const {createRequire} = require('node:module')
const {spawn} = require('node:child_process')
const {once} = require('node:events')
const local = createRequire(path.resolve('package.json'))

async function main() {
  const [file, output, option] = process.argv.slice(2)
  if (!file || !output || option && option !== '--prova')
    throw Error('node render.cjs filme.json pasta-nova [--prova]')
  const meta = JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''))
  const {largura:w, altura:h, fps, quadros:n, cena, bibliotecas=[]} = meta
  if (![w,h,fps,n].every(v=>Number.isInteger(v)&&v>0) || w%2 || h%2 || !cena)
    throw Error('Use dimensões pares, fps e quadros inteiros positivos e o arquivo de cena.')
  const read = rel=>path.resolve(path.dirname(file), rel)
  const dir = path.resolve(output)
  fs.mkdirSync(dir,{recursive:true})
  const target = path.join(dir,'cena.mp4')
  if (fs.existsSync(target)) throw Error('Use uma nova versão para preservar a exportação.')
  const {chromium} = require(process.env.PLAYWRIGHT_PATH || local.resolve('playwright'))
  const browser = await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined})
  try {
    const page = await browser.newPage()
    let problem
    page.on('pageerror',e=>{problem=e})
    await page.setContent('<canvas width="'+w+'" height="'+h+'"></canvas>')
    for (const script of [...bibliotecas,cena]) {
      await page.addScriptTag({path:read(script)})
      if (problem) throw problem
    }
    await page.evaluate(async config=>{
      if (typeof window.desenhar!=='function') throw Error('Falta window.desenhar(ctx, instante, estado)')
      const canvas = document.querySelector('canvas')
      const ctx = canvas.getContext('2d',{alpha:false})
      await window.preparar?.(config)
      await document.fonts.ready
      window.amostra = async (k,type)=>{
        ctx.save()
        ctx.fillStyle = '#000'
        ctx.fillRect(0,0,canvas.width,canvas.height)
        await window.desenhar(ctx,k/config.fps,{...config,k,u:k/Math.max(1,config.quadros-1)})
        ctx.restore()
        return canvas.toDataURL('image/'+type,.97).split(',')[1]
      }
    },meta)
    const grab = async(k,type)=>{
      if (problem) throw problem
      const bytes = await page.evaluate(([k,type])=>amostra(k,type),[k,type])
      if (problem) throw problem
      return Buffer.from(bytes,'base64')
    }
    if (option==='--prova') {
      const keys = meta.provas || [0,Math.floor(n/2),n-1]
      for (const k of new Set(keys)) {
        if (!Number.isInteger(k) || k<0 || k>=n) throw Error('Quadro fora do intervalo')
        fs.writeFileSync(path.join(dir,'prova-'+k+'.png'),await grab(k,'png'),{flag:'wx'})
      }
      return
    }
    const temp = path.join(dir,'render-'+process.pid+'.mp4')
    const ff = spawn(process.env.FFMPEG || 'ffmpeg',['-nostdin','-n','-v','error',
      '-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0',
      '-an','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p',
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
      '-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','veryfast',
      '-movflags','+faststart',temp], {windowsHide:true,stdio:['pipe','ignore','inherit']})
    const exit = new Promise(resolve=>{
      ff.on('error',e=>{problem=e})
      ff.on('close',resolve)
    })
    ff.stdin.on('error',e=>{problem=e})
    try {
      for (let k=0;k<n;k++) {
        const jpg=await grab(k,'jpeg')
        if (!ff.stdin.write(jpg)) await once(ff.stdin,'drain')
      }
    } finally {
      ff.stdin.end()
      const code=await exit
      if(problem)throw problem
      if(code!==0)throw Error('FFmpeg encerrou com código '+code)
    }
    fs.renameSync(temp,target)
    console.log(target,n+' quadros')
  } finally {await browser.close()}
}
main().catch(e=>{console.error(e.message);process.exitCode=1})
