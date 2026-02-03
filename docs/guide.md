# Guia Rápido — Compilador Portugol → C

Este repositório implementa um mini-compilador que traduz um subconjunto de Portugol para C.

Arquivos principais
- `src/lexer.py`: Analisador léxico (tokenização).
- `src/parser.py`: Parser descendente recursivo que produz AST.
- `src/semantic.py`: Verificações semânticas e tabela básica de símbolos.
- `src/generator.py`: Geração de código C.
- `main.py`: CLI simples para compilar `.ptg` → `.c`.

Visão geral das etapas
- Léxico: converte texto em tokens (`(token, lexema)`). Detecta erros léxicos básicos.
- Sintaxe: valida estrutura e produz AST (declarações, atribuições, `if/while`, funções/procedimentos, chamadas).
- Semântica: verifica declaração prévia, compatibilidade de tipos e assinaturas de funções.
- Geração: mapeia tipos e gera C compilável com `gcc`/`clang` na maioria dos casos.

Como usar localmente
1. Instale dependências de desenvolvimento (opcional):

```bash
python -m pip install -U pip
pip install -r requirements.txt  # se existir; ou: pip install pytest
```

2. Compilar um arquivo Portugol para C:

```bash
python main.py exemplos/meu_programa.ptg --out saida.c
```

3. (Opcional) Compilar o C gerado:

```bash
gcc saida.c -o saida && ./saida
```

Uso no Google Colab
- Coloque o repositório no ambiente (clone do GitHub ou upload).
- Adicione o root do repositório ao `sys.path` ou instale com `pip install -e .`.
- Execute as células que importam `src.lexer`, `src.parser`, `src.generator` e passe uma string com o código Portugol.

Testes
- A suíte de testes usa `pytest` e está organizada em `tests/{lexer,parser,semantic,generator}`. Rode `pytest -q`.

Decisões e limitações atuais
- `cadeia` é mapeado para `char[100]` globalmente; retornos de `cadeia` usam construção simples — atenção a segurança/limites.
- Expressões suportam `+`/`-` e operadores relacionais básicos; multiplicação/divisão e operadores lógicos podem ser expandidos.
- Escopo de funções usa cópia simples do dicionário de símbolos (implementação básica).

Onde está a proposta e o progresso
- Especificação do projeto: [docs/proposta.md](docs/proposta.md)
- Registro de progresso: [progresso.md](progresso.md)

Contribuições
- Siga o fluxo TDD: adicionar testes (happy + sad) em `tests/` e implementar em `src/`.
- Execute `pytest` antes de submeter PR/commit.

---
Arquivo resultado desta consolidação: este `docs/README.md` substitui pequenos documentos internos quando possível.
