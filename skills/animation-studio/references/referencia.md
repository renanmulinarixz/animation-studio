# Produzir a partir de um vídeo de referência

Use quando o pedido liga o resultado a um vídeo concreto, inclusive um trabalho anterior do próprio cliente. A pergunta central é **qual escolha desse filme precisa funcionar também no novo?** A lógica vem do [REA](https://github.com/morluto/rea). Investigamos uma questão específica, registramos o que foi observado e testamos a solução no destino. Nenhuma instalação do REA é necessária.

## 1. Defina o que aproveitar

- Leia a intenção antes de listar detalhes. Se a pessoa quer só o movimento da câmera, preserve o restante do projeto. Um arquivo enviado para virar matéria-prima de edição pode não ser uma referência de estilo.
- Para “igual a esse” com consequências opostas, pergunte algo concreto. “Você quer a surpresa da história, o jeito de filmar ou os dois?” Se houve delegação, indique sua interpretação e siga. Priorize o briefing, as falas aprovadas e a identidade do projeto.
- Com várias fontes, identifique a função de cada uma. De A pode vir o ritmo, de B a luz e de C o que evitar. Se A corta no meio de uma explicação que precisa ficar inteira, preserve a explicação e mude a imagem durante a fala.
- Se o pedido se limita a estudar, entregue a análise e suas implicações. Para roteiro, pare no roteiro. Para produção, leve as escolhas até a prova, o ajuste e a exportação combinada.

## 2. Registre só o que consegue sustentar

Anote versão, trecho, origem e acesso real. Use o player ou uma ferramenta de análise disponível. Para arquivo local, o [extrator de quadros](#ferramenta-local) é opcional. Veja o trecho em movimento, com e sem som quando houver áudio. Verifique os instantes antes e depois da mudança. Examine também um momento onde a mesma regra poderia valer e não vale.

| Material disponível | O que sustenta | O que fica em aberto |
| --- | --- | --- |
| Vídeo com som | Ordem das ações, cortes, mudança de alvo, relação com fala e som | Lente exata, software, intenção do autor, causa de retenção |
| Vídeo mudo ou sequência de quadros | O que aparece nos momentos vistos | Fala, trilha e movimentos entre amostras |
| Imagem única | Enquadramento, elementos, luz aparente | Tempo, deslocamento, som |
| Transcrição ou relato | Palavras ou intenção relatada, tempos se fornecidos | Câmera, atuação e corte real |
| Link indisponível | Somente o que a pessoa descreveu | O conteúdo do link |

Se faltar uma evidência decisiva, peça o trecho ou arquivo e avance no restante. Registre uma hipótese como hipótese. Uma mudança de tamanho pode vir de corte, zoom, movimento do objeto ou deslocamento da câmera. Só atribua a causa que for demonstrável.

## 3. Transforme observações em decisões de produção

Use esta ficha curta por escolha relevante. Pode ser uma linha na decupagem existente. Não exija um relatório extra do cliente.

| Campo | Exemplo de aplicação |
| --- | --- |
| Fonte e instante | A, arco de pedra, 16,17 s e 21,50 s |
| Observação | A peça amarela e o vão ocupam o centro em detalhe. Depois vemos o arco inteiro e o suporte de madeira. |
| Hipótese | A aproximação permite entender o encaixe. O plano aberto permite acompanhar a retirada do suporte. |
| Regra transferível | Quando uma peça vai entrar, mostre peça e destino juntos. Abra o plano quando a ação alterar o conjunto. |
| Novo pedido | Mostrar como uma grua cresce em 12 s, com outra maquete, sem narrador. |
| Decupagem proposta | 0–3 s, torre e vão. 3–7 s, peça nova entrando de lado, com ambos os pontos de contato visíveis. 7–12 s, abrir para revelar a torre mais alta. |
| Teste | Em silêncio, dá para apontar de onde a peça vem, onde encaixa e o que mudou? |

Use a duração da nova ação para marcar entradas. Ajuste a composição ao novo formato. Em diálogo, teste a mudança para quem fala ou para o objeto citado. Mantenha o conjunto se o importante for a reação dos dois. Em pedidos de ritmo, compare intervalos entre acontecimentos, pausas e duração de leitura. Evite escalar todos os tempos pela mesma razão.

A direção passa para roteiro, arte, animação, som e montagem apenas as regras pertinentes, com o trecho de origem, a liberdade de mudança e o teste de cada uma. Crie conteúdo próprio. Referenciar uma obra não concede licença para extrair personagens, falas, trilha ou imagens. Use materiais do usuário conforme o escopo autorizado. Mantenha clipes e amostras de terceiros fora da distribuição.

## 4. Faça a prova e confronte o resultado

Teste primeiro a passagem que pode invalidar o filme. Alinhe pela **mesma função da ação** em cada versão, mesmo com tempos diferentes. Confira a imagem no tamanho de exibição e ouça a fala sem cortes. Para cada regra importante, devolva o instante na prova e um resultado verificável.

- **Atende** quando é possível ver ou ouvir o efeito pedido. Identifique a evidência.
- **Ajustar** quando algo falha. Se a peça tapa o destino antes do encaixe, desloque a câmera para o outro lado e reveja a entrada e a saída do plano.
- **Divergência intencional** para uma diferença exigida pelo briefing. Diga qual decisão motivou a mudança.
- **Sem evidência** quando uma comparação não pôde ser feita. Indique o que falta.

Corrija a menor parte afetada e repita o teste também no arquivo final. Encerre quando as escolhas prioritárias funcionarem ou houver um limite real de acesso, escopo ou custo. Relate pendências. Evite dar um percentual geral de semelhança ou prometer o mesmo desempenho de audiência.

## Ferramenta local

Use Python 3.11+ e FFmpeg recente no PATH ou na variável `FFMPEG`. Na raiz do repositório, o exemplo usa o [script](../scripts/referencia.py) e o vídeo de demonstração do site. Numa instalação avulsa, substitua os caminhos pelo script instalado e pelos vídeos locais do projeto.

```sh
python skills/animation-studio/scripts/referencia.py analisar docs/arco.mp4 trabalho/arco --inicio 0 --duracao 34 --passo 2
python skills/animation-studio/scripts/referencia.py comparar docs/arco.mp4 prova.mp4 trabalho/comparacao --par 16.16 3.5 --par 21.5 7.0 --janela 0.4
```

- **Analisar** gera amostras nos primeiros 60 s por padrão. Há mais quadros no primeiro segundo do trecho. `--limiar` controla a sensibilidade à variação de imagem, de acima de zero até 1, padrão 0,28. Diminua-o para obter mais candidatos. Flashes, legendas e movimento também podem passar desse valor. Confira o corte real no vídeo. Para filmes longos, escolha janelas relevantes e use uma nova pasta para cada uma.
- Para distinguir corte de aproximação na entrada da pedra, repita a análise em outra pasta com `--inicio 16 --duracao 0.4 --passo 0.04`. No exemplo de 24 quadros por segundo, a passagem do conjunto ao detalhe ocorre de um quadro para o seguinte.
- **Comparar** recebe os dois arquivos e os pares de tempos absolutos em segundos, primeiro referência, depois prova. Substitua os valores de exemplo por eventos que você localizou. A janela precisa caber dos dois lados nos dois arquivos. Uma janela menor que o intervalo entre quadros pode repetir a mesma imagem.
- Abra `index.html` na nova pasta ou leia `mapa.json` e as imagens JPG. Os tempos correspondem aos quadros amostrados. O script não envia arquivos, não escuta o áudio e não julga semelhança. Use os originais para decidir sobre movimento, som e legibilidade.
