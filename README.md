<p align="center">
  <a href="https://renanmulinarixz.github.io/animation-studio/"><img src="docs/pip-animado.svg" alt="Pip, a claquete do Animation Studio. Abrir o site." width="168"></a>
</p>

# Animation Studio

[**Abrir o site**](https://renanmulinarixz.github.io/animation-studio/) · [Instalar](https://renanmulinarixz.github.io/animation-studio/#instalar) · [Conhecer os 10 agentes](https://renanmulinarixz.github.io/animation-studio/#equipe) · [Código do plugin](plugin.json) · [YouTube](https://www.youtube.com/@AnimationStudioPip)

**Um estúdio de animação e vídeo que começa ouvindo o pedido.** A direção identifica o que já está decidido, pergunta o que falta e escolhe as pessoas, técnicas e ferramentas necessárias ao filme.

[Skill principal](skills/animation-studio/SKILL.md) · [Abrir o diretório de agentes](.codex/agents) · [Catálogo de estilos](skills/animation-studio/assets/estilos.csv) · [Guia técnico](skills/animation-studio/references/ferramentas.md)

## Comece com uma conversa

> Use $animation-studio. Quero lançar um produto com um vídeo. Tenho a embalagem e uma ideia para o som. Antes de produzir, descubra comigo o que falta e sugira duas direções.

O produtor pergunta pelo produto, pelo público, pelo destino e pelo efeito desejado. Se o usuário já respondeu a essas perguntas, o estúdio aproveita o contexto. Se ele pedir só uma proposta, a equipe entrega a proposta. Se pedir o filme, a equipe segue até a exportação, dentro dos recursos autorizados.

**Prefere uma ficha visual?** Baixe o [painel offline](https://raw.githubusercontent.com/renanmulinarixz/animation-studio/main/Estudio.html) ou abra [Estudio.html](Estudio.html) na cópia local do repositório. O GitHub exibe o código do arquivo. Salve o HTML no computador para usar os controles. Nele você pesquisa estilos, combina referências, experimenta uma composição de equipe e exporta o briefing em JSON para o assistente.

## Parta de um vídeo de referência

[**Assista ao exemplo de 34 segundos**](https://renanmulinarixz.github.io/animation-studio/arco.mp4) · [Ver os capítulos e adaptar o pedido](https://renanmulinarixz.github.io/animation-studio/)

Quem segura um arco de pedra durante a obra? Aos 16 segundos a câmera mostra a peça amarela e o vão que ela vai ocupar. Aos 22 segundos o plano se abre para acompanhar a retirada do molde de madeira. Experimente usar essa mudança de enquadramento para explicar outro assunto.

> Use $animation-studio. Do vídeo docs/arco.mp4, aproveite só a câmera. Quero explicar como uma grua cresce em um vídeo vertical de 20 segundos. Mostre o encaixe da nova peça e depois a torre mais alta. Compare a prova com os dois momentos da referência.

Você pode indicar um trecho de um arquivo local ou um link acessível. No [painel offline](Estudio.html), o campo opcional **O que aproveitar de cada referência?** separa as escolhas de câmera, ritmo ou som do restante do material. A [orientação por referência](skills/animation-studio/references/referencia.md) explica como transformar observações em planos originais e verificar o resultado. Para inspecionar os quadros do exemplo, rode na raiz do repositório com Python 3.11+ e FFmpeg.

```sh
python skills/animation-studio/scripts/referencia.py analisar docs/arco.mp4 trabalho/arco --duracao 34
```

Abra `trabalho/arco/index.html`. A galeria indica mudanças visuais para revisão. Volte ao vídeo para distinguir um corte de um movimento ou um clarão. A demonstração tem narração sintética com [Pocket TTS da Kyutai](https://huggingface.co/kyutai/pocket-tts-without-voice-cloning) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), voz processada e mixagem própria.

## Ouça a cena antes de animar

> $animation-studio Quero mostrar por que a ponte gira. Comece pelo barco chegando. Sugira duas vozes brasileiras e uma fala de teste por papel. Marque o instante da buzina, o giro da ponte e o ruído da água. Baixe os efeitos quando a dupla falar.

O roteiro recomenda uma interpretação para cada papel. O Animation Studio preserva as vozes aprovadas da série, permite testar outra opção por descrição e reaproveita cada tomada aceita na montagem. Se a ação contar a história sozinha, peça uma cena sem fala.

[Ouvir a demonstração](https://renanmulinarixz.github.io/animation-studio/#som) · [Direção de voz](skills/animation-studio/references/vozes.md) · [Efeitos por ação](skills/animation-studio/references/sonoplastia.md)

Para ver a ordem de escolha sem instalar um modelo, rode na raiz do projeto com Python 3.11 ou mais recente.

```sh
python skills/animation-studio/scripts/vozes.py planejar skills/animation-studio/assets/dialogo.json
```

A síntese opcional usa VoxCPM2 instalado localmente. O modelo não vem no pacote. O estúdio gera WAV por fala, uma pista de diálogo e um mapa de tempos. A pista de efeitos usa FFmpeg e arquivos de áudio do seu projeto.

## Quem faz o quê

| Etapa | Responsáveis | Saída |
| --- | --- | --- |
| 01 · Entrevista | [Direção](.codex/agents/dot_direcao.toml) | Intenção, materiais, decisões e perguntas em aberto |
| 02 · Descoberta | [Recursos](.codex/agents/dot_recursos.toml) e [pesquisa](.codex/agents/dot_pesquisa.toml) | Agentes disponíveis, modelos, referências e limites |
| 03 · Concepção | [Roteiro](.codex/agents/dot_roteiro.toml) e [arte](.codex/agents/dot_arte.toml) | Decupagem, vozes sugeridas por papel, efeitos por ação e prova do trecho crítico |
| 04 · Produção | [Geração](.codex/agents/dot_geracao.toml), [animação](.codex/agents/dot_animacao.toml) e [som](.codex/agents/dot_som.toml) | Tomadas, cenas editáveis, voz ou trilha conforme o pedido |
| 05 · Finalização | [Montagem](.codex/agents/dot_montagem.toml) e [qualidade](.codex/agents/dot_qualidade.toml) | Versões finais e revisão com evidências |

Use apenas as funções que fizerem sentido. Cada dot é um perfil de agente. Em um ambiente sem delegação, o mesmo assistente pode seguir o [guia de responsabilidades](skills/animation-studio/references/equipe.md) em sequência.

## Uma equipe diferente para cada filme

| Pedido | Primeira decisão | Prova |
| --- | --- | --- |
| Documentário de 12 minutos | Quais depoimentos e autorizações já existem? | Um trecho com som direto e planos de apoio |
| Anúncio vertical de 15 segundos | Qual produto, promessa e texto de marca devem ser fiéis? | Um plano de uso com embalagem legível |
| Clipe de recortes em papel | Que música está autorizada e quais viradas guiam a montagem? | Uma frase musical com movimento e luz coerentes |
| Tutorial de software | Qual é o estado inicial e a tarefa que o público vai repetir? | Uma reprodução do fluxo com dados de teste |
| Explicação em maquete 3D | Qual é a pergunta e onde está a evidência? | A câmera revela a causa em um ângulo legível |

## 28 linguagens para começar

**Desenho e animação** · Toon Puppets, Stick Figures, Flat Glow, Sketchbook, aquarela, tipografia cinética e infografia.

**Espaço e volume** · 3D Low-Poly, Battle 3D, 3D Map, Glossy Space, voxel, cel shading e maquete.

**Técnicas híbridas e quadro a quadro** · HD-2D Pixel, personagens 2D em mundo 3D, recorte, argila, objetos, rotoscopia, colagem e arquivo narrado.

**Filmagem, captura e edição** · produto, documentário, ficção, relato em primeira pessoa, captura de tela e clipe ritmado.

Para cada opção, o [catálogo](skills/animation-studio/assets/estilos.csv) descreve aplicação, aparência, movimento e um teste visual. Quando a referência estiver fora da lista, siga o [método de pesquisa de estilos](skills/animation-studio/references/estilos.md) e construa uma ficha própria.

## Instalação

Para instalar com a CLI Skills, abra o terminal na pasta do projeto e selecione o Codex quando solicitado.

```sh
npx skills add renanmulinarixz/animation-studio
```

Para instalar manualmente, siga estes passos.

1. Copie a pasta [animation-studio](skills/animation-studio) inteira para o diretório de skills do assistente. No Codex, uma opção por projeto é `.agents/skills/`.
2. Para perfis de agentes no Codex, copie os TOML de [`.codex/agents/`](.codex/agents) para a pasta equivalente do projeto. Preserve configurações locais que já existirem. O assistente também pode assumir os papéis diretamente.
3. Chame `$animation-studio` em uma conversa. Use o painel se preferir entregar suas respostas em arquivo.

Se você instalou uma versão anterior, substitua a pasta da skill e atualize os perfis de agentes. O painel funciona offline. As integrações de geração são opcionais. O dot de recursos confere condições e custos antes de solicitar gerações. Nenhuma chave ou mídia privada acompanha a distribuição.

## Teste o estúdio

O [exercício de renderização](skills/animation-studio/assets/exemplo) inclui uma ficha, uma cena original e uma montagem. Para experimentar a parte de planejamento, use Python 3.11 ou superior.

```sh
python skills/animation-studio/scripts/estudio.py --buscar papel
python skills/animation-studio/scripts/estudio.py --ficha skills/animation-studio/assets/exemplo/briefing.json
```

O [guia técnico](skills/animation-studio/references/ferramentas.md) explica como renderizar com Node.js e Playwright e montar vídeos com FFmpeg. Uma cena gerada por código, uma tomada de câmera ou um clipe vindo de um serviço conectado podem alimentar a mesma montagem. Para gerar material novo por IA, o assistente deve executar o fluxo de [descoberta e geração](skills/animation-studio/references/recursos.md).

Com Python e FFmpeg instalados, rode a suíte de testes local.

```sh
python -m unittest discover -s tests -v
```

[Entrevista](skills/animation-studio/references/briefing.md) · [Casos de atendimento](skills/animation-studio/references/casos.md) · [Produção e aceite](skills/animation-studio/references/producao.md) · [Fontes](skills/animation-studio/references/fontes.md) · [Licença MIT](LICENSE)
