# Entre cartas

Uma experiência interativa de tarot com as 78 cartas Rider–Waite–Smith. Você escolhe as cartas antes de receber uma interpretação aberta e pode continuar a conversa sobre a mesma tiragem. As respostas são geradas por uma LLM local via [Ollama](https://ollama.com/).

## Rodar no seu computador

### 1. Instale os programas necessários

- [Ollama](https://ollama.com/download)
- Python 3.9 ou mais recente
- Git

O projeto usa somente a biblioteca padrão do Python; não precisa instalar pacotes Python nem dependências JavaScript.

### 2. Clone o repositório

```bash
git clone https://github.com/amandaarruda/tarot-entre-cartas.git
cd tarot-entre-cartas
```

### 3. Inicie o app

No macOS ou Linux, rode:

```bash
./run.sh
```

Na primeira execução, o script inicia o serviço local do Ollama se ele ainda não estiver ativo e baixa o modelo padrão `qwen3:4b-instruct` se necessário. O download do modelo é feito uma vez. Depois, abra [http://127.0.0.1:8765](http://127.0.0.1:8765). Mantenha o terminal aberto enquanto usa o app; `Ctrl+C` encerra o servidor do app.

No Windows, abra o Ollama e deixe-o ativo. No PowerShell, entre na pasta clonada, baixe o modelo e inicie o servidor:

```powershell
ollama pull qwen3:4b-instruct
py -3 server.py
```

Depois, abra [http://127.0.0.1:8765](http://127.0.0.1:8765).

## Escolher outra LLM local

O padrão é Qwen3 4B Instruct. Você pode escolher qualquer modelo instalado no Ollama, conforme o espaço e a memória disponíveis no computador.

No macOS ou Linux:

```bash
ollama pull llama3.2:3b
OLLAMA_MODEL=llama3.2:3b ./run.sh
```

No PowerShell:

```powershell
ollama pull llama3.2:3b
$env:OLLAMA_MODEL="llama3.2:3b"
py -3 server.py
```

O servidor aceita `OLLAMA_HOST` para um endereço Ollama compatível diferente do padrão `http://127.0.0.1:11434` e `PORT` para alterar a porta do app, que por padrão é `8765`.

## Modos de tiragem

- Uma carta: um foco aberto para contemplação.
- Leitura livre: três cartas sem temas ou posições fixas.
- Ferradura: sete cartas em arco, com leitura em grupos.
- Cruz Celta: dez cartas, com centro cruzado e coluna lateral.

O método e as posições de cada modo estão descritos em `spreads.json`. As perguntas de aprofundamento continuam a tiragem sorteada, sem retirar cartas novas. A base simbólica e as referências usadas pelo modelo estão em `reading-guide.txt`.

## Privacidade e funcionamento

O app e as inferências rodam na máquina local. O servidor escuta em `127.0.0.1`; as perguntas e cartas são enviadas ao serviço Ollama configurado pelo próprio usuário. Não há chave de API nem conta paga. O histórico da interface fica no armazenamento local do navegador. O servidor também cria `local-evidence.jsonl` com tempos, tokens, prompts e respostas; esse arquivo é ignorado pelo Git porque pode conter suas perguntas e leituras.

O GitHub Pages oferece apenas uma prévia estática para conhecer a interface. Para sortear cartas com interpretações e fazer perguntas, clone este repositório e rode o servidor local.

## Estrutura

- `index.html`, `style.css`, `app.js`: interface
- `cards.json` e `cards/`: dados e imagens das 78 cartas
- `spreads.json`: métodos das tiragens
- `reading-guide.txt`: guia simbólico enviado à LLM
- `server.py`: servidor local e integração com Ollama
- `run.sh`: inicialização rápida no macOS e Linux
