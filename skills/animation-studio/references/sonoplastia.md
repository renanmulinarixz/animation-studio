# Som que acompanha a ação

Ao decupar, veja a cena em silêncio. Marque o instante em que algo ganha velocidade, encosta, muda de material ou sai de quadro. Monte uma lista de pistas com ação visível, tempo, fonte autorizada, posição, distância, entrada, saída e conflito com a fala. Se uma cena pede silêncio, preserve-o. Em uma entrevista, conserve o ambiente real e não invente acontecimentos.

| Ação | O que se ouve | Teste |
| --- | --- | --- |
| O metrô arranca | O motor elétrico sobe e os pares de rodas ganham ritmo. | A primeira aceleração coincide com o vagão. |
| A câmera sobe para a avenida | O som dos trilhos perde agudos e recua. | Dá para perceber a distância de olhos fechados. |
| Uma pedra encaixa e o molde desce | Um contato seco de pedra, uma pausa e a madeira cedendo. | Os dois materiais soam diferentes. |
| Uma roda de skate passa numa junta | Rolamento contínuo, dois contatos curtos e saída lateral. | A velocidade explica o intervalo entre os contatos. |
| Uma ferramenta aparece na tela | Um clique curto no encaixe, quando ele ajuda a notar a mudança. | Não competir com o nome falado nem marcar todo corte. |

## Montar uma pista independente

Use captações próprias, efeitos autorizados ou sons originais gerados para o projeto. Guarde as fontes e as permissões. Consulte a [ficha de exemplo](../assets/efeitos.json). Substitua os nomes pelos arquivos reais ao lado do JSON. Cada evento recorta a fonte a partir de `recorte` e a insere em `inicio` até `fim`, em segundos. Escolha uma fonte que cubra o intervalo. Ajuste ganho relativo em `db`, balanço `pan` de −1 a 1, corte de agudos em `filtro_hz`, fades em `entrada` e `saida`. A distância muda o volume e o espectro. Para variar a distância, divida o movimento em trechos com sobreposição curta.

```sh
python scripts/efeitos.py trabalho/efeitos.json --saida trabalho/ambiente.wav
```

Requer FFmpeg no caminho, na variável FFMPEG ou em `--ffmpeg`. Produz uma pista estéreo de 48 kHz, sem alterar o original. Alinhe ao [mapa de falas](vozes.md). Reduza os efeitos sob consoantes e deixe o detalhe aparecer na pausa. Não suba o volume de tudo. Verifique a mistura em mono, o pico depois da compressão e a versão com e sem efeitos no mesmo volume de voz. Um som deve orientar o olhar ou explicar o espaço. Retire-o se apenas chamar atenção para si.

## Leituras de produção

A [Adobe](https://www.adobe.com/creativecloud/video/discover/foley-sound-effects.html) apresenta a organização por pistas e ações. A [Sound On Sound](https://www.soundonsound.com/techniques/sound-design-visual-media) mostra como dosar detalhes de movimento. As gravações de [transporte urbano](https://www.asoundeffect.com/sound-library/trams-skytrain-subway-schwebebahn/) exemplificam pontos de escuta distintos dentro e fora do veículo. Essas referências orientam a análise. Nenhum arquivo dessas bibliotecas acompanha a ferramenta.
