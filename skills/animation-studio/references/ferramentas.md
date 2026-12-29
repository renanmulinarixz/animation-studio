# Ferramentas locais

Execute os exemplos a partir da raiz do clone. Defina `S` como o caminho da pasta da skill. Para uma instalação independente, substitua esse caminho pelo diretório instalado. O painel e os scripts abaixo são opcionais. A conversa de briefing também funciona sem eles.

## Referência e prova

Para localizar mudanças de plano ou comparar ações em tempos diferentes, consulte [amostragem e comparação de vídeos](referencia.md). Os relatórios funcionam offline.

## Planejamento

Abra `Estudio.html` na raiz do repositório. A pasta da skill contém o [modelo do painel](../assets/painel.in) e o catálogo para reproduzir a página em qualquer projeto. Python 3.11 ou superior é suficiente para o planejamento.

```sh
S=skills/animation-studio
python "$S/scripts/estudio.py" --buscar papel
python "$S/scripts/estudio.py" --painel --saida meu-estudio.html
python "$S/scripts/estudio.py" --ficha "$S/assets/exemplo/briefing.json" --saida planejamento.md
```

No PowerShell a primeira linha é `$S='skills/animation-studio'`. No restante, `$S` funciona dentro das aspas duplas nos dois ambientes. Os arquivos de saída devem ser novos.

Preencha a ficha na aba Pedido ou use o JSON do exemplo. No catálogo, uma escolha é acrescentada ao campo de estilo. É possível descrever uma referência nova. Na aba de equipe, escolha a rota, revise as próximas perguntas e baixe o JSON. O navegador mantém os campos só durante a sessão. Se quiser retomar, reabra o arquivo exportado. Nenhuma entrada é enviada a um servidor pelo painel.

A rota opcional aceita `planejamento`, `filmagem`, `edicao`, `animacao`, `hibrido`, `geracao` ou `som`. A lista de funções é uma hipótese de produção. O dot de recursos precisa confirmar a disponibilidade real. Contexto, custos e autorizações continuam sob responsabilidade da direção.

## Render em código

Use Node.js 20+, Playwright e um navegador Chromium compatível, com FFmpeg no PATH. Em um projeto sem essas dependências, instale-as em uma pasta de trabalho. As variáveis opcionais `PLAYWRIGHT_PATH`, `CHROMIUM_PATH` e `FFMPEG` apontam respectivamente para um módulo instalado e os dois executáveis.

```sh
npm install --no-save playwright
npx playwright install chromium
node "$S/scripts/render.cjs" "$S/assets/exemplo/filme.json" trabalho/v01 --prova
node "$S/scripts/render.cjs" "$S/assets/exemplo/filme.json" trabalho/v01
```

O exemplo UMBRA é uma vinheta geométrica original de 6 segundos, sem áudio. A ficha [filme.json](../assets/exemplo/filme.json) define largura, altura, taxa, quadros, amostras e o arquivo de cena. Altere as dimensões, duração e composição para o projeto. Use dimensões pares e FPS inteiro. Os índices de quadro começam em zero. O render escreve `cena.mp4` e preserva exportações existentes.

O motor chama `window.desenhar(ctx, segundos, estado)`. O estado inclui a ficha, `k` (quadro local) e `u` (fração de 0 a 1). A função opcional `window.preparar(config)` inicializa recursos. Declare arquivos JavaScript locais de confiança em `bibliotecas` para usar motores adicionais. Para renderizar uma cena 3D, desenhe em outro canvas WebGL e componha o resultado no contexto fornecido. Calcule tudo pelo tempo absoluto. Evite aleatoriedade sem semente e dependência do quadro anterior. O renderer executa código do projeto. Revise scripts de terceiros antes de usar.

## Cortes e áudio

O montador recebe um JSON e vídeos locais. Requer Python 3.11+ e FFmpeg com libx264 e AAC. Copie a ficha [corte.json](../assets/exemplo/corte.json) para a pasta do MP4, de modo que `arquivo` corresponda ao caminho relativo à ficha.

```sh
python -c "from shutil import copyfile; copyfile('skills/animation-studio/assets/exemplo/corte.json', 'trabalho/v01/corte.json')"
python "$S/scripts/montar.py" trabalho/v01/corte.json trabalho/v01/final.mp4
```

Cada plano recebe `arquivo`, `inicio` em segundos e `quadros` na taxa final. O montador converte o vídeo, conserva a proporção e completa as áreas laterais com preto. Refaça o enquadramento antes da exportação quando houver necessidade de preencher a tela. Se o clipe não contiver os quadros pedidos, a montagem para.

| Valor de som | Comportamento |
| --- | --- |
| silencio | Exporta sem faixa sonora |
| direto | Exige áudio em cada clipe, une os trechos e preenche pequenas sobras de imagem com silêncio. Confira voz e sincronismo no resultado. |
| mixagem | Exige também a chave `mixagem` com o arquivo completo, já sincronizado. Recusa diferenças acima da tolerância de um quadro ou 25 ms, o maior dos dois. |

O montador realiza cortes secos e exporta MP4 H.264. Ele não gera voz, música, legendas, transições ou cenas de IA. Para manter áudio multicanal, taxa fracionária ou um codec profissional, use um editor compatível. O script decodifica o resultado, verifica dimensões, FPS, codec, número de quadros e presença da faixa pedida. A conferência humana de conteúdo e som segue necessária.
