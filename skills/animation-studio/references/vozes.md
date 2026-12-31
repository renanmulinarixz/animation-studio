# Da fala no papel à tomada aprovada

## Na entrega do roteiro

Pergunte o que a fala acrescenta à imagem. Um olhar pode bastar. Para cada fala nova, recomende o papel, idioma e variante, idade em cena, intenção, frase curta de teste e motivo da escolha. Se o pedido for apenas de roteiro, encerre com essa proposta. Respeite cenas silenciosas, diálogos travados e escolhas explícitas da série.

> Lia, jovem adulta, português brasileiro, surpresa contida. “Se tirar a madeira, o arco cai?” A pergunta traduz o risco que vemos na imagem. Para Beto, proponha uma resposta calma e curta. Teste a diferença entre os dois com a tela apagada.

### Ordem de escolha

1. **Preservar.** Se o áudio já foi aprovado para essa fala, marque a entrada e a saída. Não sintetize de novo.
2. **Manter continuidade.** Para texto novo, procure o [elenco autorizado](elenco.md). Uma referência limpa com transcrição permite continuar a interpretação. Uma amostra sem transcrição orienta o timbre. Confira idioma e atuação durante a escuta.
3. **Criar.** Para um papel novo, descreva idioma, ritmo, registro, emoção e contexto. Compare as opções com a mesma frase. Não deduza permissão para reproduzir uma voz a partir de um link de referência. Se a fonte for uma referência de vídeo, aproveite cadência, pausas e contraste entre falas.
4. **Rever.** Se faltar permissão, qualidade ou recurso local, indique o que falta. Use interpretação autorizada ou entregue o roteiro marcado. Não substitua uma voz aprovada sem avisar.

A ordem classifica alternativas disponíveis. A escuta decide se a opção serve para a cena. Se faltar um recurso ou houver restrição de privacidade, não migre a gravação para a nuvem.

## Ferramenta local

A partir da pasta `skills/animation-studio`, use Python 3.11 ou mais recente. O planejamento usa só a biblioteca padrão.

```sh
python scripts/vozes.py planejar assets/dialogo.json
```

Para sintetizar, prepare um ambiente isolado com PyTorch adequado ao computador, NumPy e `voxcpm==2.0.3`. Use uma cópia local completa e confiável dos [pesos do VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) e verifique a licença aplicável. O modelo e suas bibliotecas são externos à skill. O caminho abaixo pressupõe os pesos em `modelos/VoxCPM2`. A síntese em CPU pode demorar. Use `--dispositivo cuda` ou `--dispositivo mps` apenas se o ambiente oferecer suporte.

```sh
python scripts/vozes.py prova assets/dialogo.json --modelo modelos/VoxCPM2 --saida trabalho/prova-01
```

Ouça `dialogo.wav`. A prova inclui a primeira fala de cada papel, em ordem de entrada. Confira dicção, intenção, distância do microfone, fim das palavras e contraste em mono. Se houver um processo de aprovação, respeite-o. Com a prova aceita, use a mesma ficha e os mesmos pesos.

```sh
python scripts/vozes.py lote assets/dialogo.json --modelo modelos/VoxCPM2 --aprovada trabalho/prova-01 --saida trabalho/lote-01
```

O lote conserva os WAV da prova e sintetiza o restante. Alterar roteiro, referência, pesos, dispositivo ou bytes de uma tomada exige nova conferência. Cada saída usa uma pasta nova. Em `mapa.json`, início e fim são medidos em segundos, antes da pausa. Ajuste a animação e as legendas depois de editar respirações e silêncios.

### Ficha privada

Copie o [diálogo de exemplo](../assets/dialogo.json) para o trabalho. Cada fala tem um `id` único, `papel`, `texto` e uma pausa opcional em milissegundos. Mantenha as instruções de atuação fora do texto. Para uma voz por descrição, escreva o idioma também em `direcao`. Para usar uma referência, grave em uma **ficha privada** a origem e os termos de uso. No papel correspondente, use os campos abaixo.

```json
{
  "idioma": "pt-BR",
  "amostra": "estudio/voz-autorizada.wav",
  "autorizada": true,
  "transcricao": "A transcrição exata do trecho autorizado.",
  "semente": 42,
  "passos": 10
}
```

O caminho é relativo à ficha. Omitir `transcricao` seleciona apenas o timbre. Nunca marque autorização por suposição. Use WAV PCM de voz isolada, entre 1 e 30 segundos. Para falas travadas, indique `preservar` como verdadeiro no planejamento e deixe-as fora da síntese. Guarde fichas, modelos, WAV e mapas do projeto fora da distribuição. Depois, monte os [efeitos da cena](sonoplastia.md).
