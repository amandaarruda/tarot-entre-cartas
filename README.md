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
