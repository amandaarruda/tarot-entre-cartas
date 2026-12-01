# Entre cartas
Um site local de tarot com tiragem manual de três cartas e conversa de aprofundamento com Qwen3 4B Instruct via Ollama.

## Como abrir
1. Abra o Ollama e confirme `qwen3:4b-instruct` em `ollama list`.
2. No Terminal, entre na pasta do projeto e rode `python3 server.py`.
3. Acesse http://127.0.0.1:8765.
4. Embaralhe o baralho, escolha três cartas, veja a interpretação inicial sem enviar uma pergunta. Depois, pergunte sobre algum ponto da leitura.
5. Pare o servidor com Ctrl+C.

O servidor se vincula somente a `127.0.0.1`. As inferências são processadas pelo Ollama local. O histórico é guardado no `localStorage` do navegador e pode ser exportado em JSON. O modelo recebe a tiragem e, no aprofundamento, as perguntas e respostas anteriores.

O GitHub Pages é um espelho estático e não executa o Ollama. Para usar a experiência completa, execute `server.py` localmente.

## Versão completa
78 cartas em PNG, 22 maiores e 56 menores. Leitura de cartas normais, sem reversões. O baralho é embaralhado por Fisher–Yates e a ordem de seleção define as três posições. A interface apresenta leques sobrepostos, animação de revelação e conversa com a mesma tiragem.

O servidor fornece ao modelo uma base de símbolos e significados específica das cartas e o método descrito em `reading-guide.txt`. Limites: 1.800 tokens na leitura inicial e 1.300 no aprofundamento; contexto de 8.192 tokens. Latência aumenta com a extensão da leitura. Os registros locais de inferência ficam em `local-evidence.jsonl`, ignorados pelo Git. O botão Salvar leitura exporta o histórico do navegador.

## Modos de tiragem
- Leitura livre: 3 cartas, sem posições temáticas fixas.
- Uma carta: foco aberto para contemplação.
- Ferradura: 7 cartas em arco, variante de Corrine Kenner, lidas em grupos 1–3, 4–5 e 6–7.
- Cruz Celta: 10 cartas, variante de Joan Bunning sem significador adicional, com centro cruzado e coluna lateral. A carta horizontal não é uma inversão. Grupos 1–2, 3–5, 4–6, 7–8 e 9–10.

A disposição é escolhida antes das cartas e mantida no aprofundamento. Não há rótulos temáticos sob as imagens. Clique numa carta para ampliar, inclusive na Cruz Celta. `spreads.json` reúne posições, método e fontes por modo. Limites máximos de saída: 1.000 (uma carta), 1.800 (livre), 2.800 (Ferradura), 3.600 (Cruz Celta); conversa 1.300. Contexto 12.288 tokens.
