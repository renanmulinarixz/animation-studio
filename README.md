![Higgsfield Video Studio](docs/estudio.svg)

# Higgsfield Video Studio

**Um estúdio de produção audiovisual que começa ouvindo o pedido.** A direção identifica o que já está decidido, pergunta o que falta e escolhe as pessoas, técnicas e ferramentas necessárias ao filme.

[Skill principal](skills/higgsfield-media-production/SKILL.md) · [Abrir o diretório de agentes](.codex/agents) · [Catálogo de estilos](skills/higgsfield-media-production/assets/estilos.csv) · [Guia técnico](skills/higgsfield-media-production/references/ferramentas.md)

## Comece com uma conversa

> Use $higgsfield-media-production. Quero lançar um produto com um vídeo. Tenho a embalagem e uma ideia para o som. Antes de produzir, descubra comigo o que falta e sugira duas direções.

O produtor pergunta pelo produto, pelo público, pelo destino e pelo efeito desejado. Se o usuário já respondeu a essas perguntas, o estúdio aproveita o contexto. Se ele pedir só uma proposta, a equipe entrega a proposta. Se pedir o filme, a equipe segue até a exportação, dentro dos recursos autorizados.

**Prefere uma ficha visual?** Baixe o [painel offline](https://raw.githubusercontent.com/renanmulinarixz/higgsfield-media-production/main/Estudio.html) ou abra [Estudio.html](Estudio.html) na cópia local do repositório. O GitHub exibe o código do arquivo. Salve o HTML no computador para usar os controles. Nele você pesquisa estilos, combina referências, experimenta uma composição de equipe e exporta o briefing em JSON para o assistente.

## Quem faz o quê

| Etapa | Responsáveis | Saída |
| --- | --- | --- |
| 01 · Entrevista | [Direção](.codex/agents/dot_direcao.toml) | Intenção, materiais, decisões e perguntas em aberto |
| 02 · Descoberta | [Recursos](.codex/agents/dot_recursos.toml) e [pesquisa](.codex/agents/dot_pesquisa.toml) | Agentes disponíveis, modelos, referências e limites |
| 03 · Concepção | [Roteiro](.codex/agents/dot_roteiro.toml) e [arte](.codex/agents/dot_arte.toml) | Decupagem, linguagem visual e prova do trecho crítico |
| 04 · Produção | [Geração](.codex/agents/dot_geracao.toml), [animação](.codex/agents/dot_animacao.toml) e [som](.codex/agents/dot_som.toml) | Tomadas, cenas editáveis, voz ou trilha conforme o pedido |
| 05 · Finalização | [Montagem](.codex/agents/dot_montagem.toml) e [qualidade](.codex/agents/dot_qualidade.toml) | Versões finais e revisão com evidências |

Use apenas as funções que fizerem sentido. Cada dot é um perfil de agente. Em um ambiente sem delegação, o mesmo assistente pode seguir o [guia de responsabilidades](skills/higgsfield-media-production/references/equipe.md) em sequência.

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

Para cada opção, o [catálogo](skills/higgsfield-media-production/assets/estilos.csv) descreve aplicação, aparência, movimento e um teste visual. Quando a referência estiver fora da lista, siga o [método de pesquisa de estilos](skills/higgsfield-media-production/references/estilos.md) e construa uma ficha própria.

## Instalação

1. Copie a pasta [higgsfield-media-production](skills/higgsfield-media-production) inteira para o diretório de skills do assistente. No Codex, uma opção por projeto é `.agents/skills/`.
2. Para perfis de agentes no Codex, copie os TOML de [`.codex/agents/`](.codex/agents) para a pasta equivalente do projeto. Preserve configurações locais que já existirem. O assistente também pode assumir os papéis diretamente.
3. Chame `$higgsfield-media-production` em uma conversa. Use o painel se preferir entregar suas respostas em arquivo.

O nome de instalação foi preservado para facilitar a atualização. O painel roda offline. O uso de Higgsfield depende de ferramentas, conta e autorização do projeto. O dot de recursos confere condições e custos antes de solicitar gerações. Nenhuma chave ou mídia privada acompanha a distribuição.

## Teste o estúdio

O [exemplo UMBRA](skills/higgsfield-media-production/assets/exemplo) inclui uma ficha, uma cena original e uma montagem. Para experimentar a parte de planejamento, use Python 3.11 ou superior.

```sh
python skills/higgsfield-media-production/scripts/estudio.py --buscar papel
python skills/higgsfield-media-production/scripts/estudio.py --ficha skills/higgsfield-media-production/assets/exemplo/briefing.json
```

O [guia técnico](skills/higgsfield-media-production/references/ferramentas.md) explica como renderizar com Node.js e Playwright e montar vídeos com FFmpeg. Uma cena gerada por código, uma tomada de câmera ou um clipe vindo de um serviço conectado podem alimentar a mesma montagem. Para gerar material novo por IA, o assistente deve executar o fluxo de [descoberta e geração](skills/higgsfield-media-production/references/recursos.md).

Com Python e FFmpeg instalados, rode a suíte de testes local.

```sh
python tests/test_studio.py -v
```

[Entrevista](skills/higgsfield-media-production/references/briefing.md) · [Casos de atendimento](skills/higgsfield-media-production/references/casos.md) · [Produção e aceite](skills/higgsfield-media-production/references/producao.md) · [Fontes](skills/higgsfield-media-production/references/fontes.md) · [Licença MIT](LICENSE)
