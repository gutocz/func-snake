# func-snake

Snake no terminal em Python, em estilo funcional.

## Como rodar

```bash
python -m venv .venv
```

Windows:

```bash
.\.venv\Scripts\Activate.ps1
python main.py
```

Linux:

```bash
source .venv/bin/activate
python main.py
```

Não há dependências externas. A UI usa só ANSI + teclado da stdlib (`msvcrt` no Windows, `termios`/`select` no Unix).

## Controles

- `w`: cima
- `a`: esquerda
- `s`: baixo
- `d`: direita
- `q`: sair

Não dá para inverter 180° de uma vez (ex.: indo para a direita, `a` é ignorado).