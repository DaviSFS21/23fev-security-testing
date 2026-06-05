# Ferramentas de Identificação de Vulnerabilidades

Cada vulnerabilidade é detectada por uma ferramenta especializada, depois
corrigida (`SECURE_MODE=1`) e **revalidada** com a mesma ferramenta.

Pré-requisito: a aplicação rodando em **modo vulnerável**:

```bash
SECURE_MODE=0 python manage.py runserver 8000
```

Base URL usada nos exemplos: `http://127.0.0.1:8000`

---

## 1. SQL Injection — `sqlmap`

`sqlmap` automatiza a detecção e exploração de injeção SQL. Aqui ele ataca o
parâmetro `username` do endpoint de login.

**Instalação:** `pip install sqlmap` ou `apt install sqlmap`

### Detecção / exploração (modo vulnerável)

```bash
# Confirma a injeção no parametro username
sqlmap -u "http://127.0.0.1:8000/login" \
       --data="username=admin&password=x" \
       -p username --batch

# Lista as tabelas do banco
sqlmap -u "http://127.0.0.1:8000/login" \
       --data="username=admin&password=x" \
       -p username --batch --tables

# Faz o dump da tabela de contas (usuarios e senhas)
sqlmap -u "http://127.0.0.1:8000/login" \
       --data="username=admin&password=x" \
       -p username --batch --dump -T core_account
```

Resultado esperado: sqlmap reporta `username` como injetável (técnica
boolean-based / UNION) e consegue extrair `username`/`password`.

### Correção aplicada
No arquivo `core/views.py`, `_authenticate_secure()` usa o ORM do Django, que
**parametriza** a query (driver trata a entrada como dado, não como SQL).

### Validação (modo seguro)
```bash
# Reinicie com SECURE_MODE=1 e rode o mesmo comando
sqlmap -u "http://127.0.0.1:8000/login" \
       --data="username=admin&password=x" \
       -p username --batch
```
Esperado: `parameter 'username' does not seem to be injectable`.

---

## 2. Cross-Site Scripting (XSS) — `Dalfox`

`Dalfox` é um scanner de XSS rápido escrito em Go. Ataca o parâmetro `body` do
mural de notas.

**Instalação:** `go install github.com/hahwul/dalfox/v2@latest`

### Detecção (modo vulnerável)

```bash
# Testa o parametro body via POST
dalfox url "http://127.0.0.1:8000/notes" \
       --data "title=x&body=FUZZ" \
       --method POST \
       --skip-bav

# Alternativa: enviar o payload e inspecionar /notes manualmente
dalfox url "http://127.0.0.1:8000/notes" -d "body=<script>alert(1)</script>"
```

Resultado esperado: Dalfox reporta `[POC]` confirmando que o payload
`<script>` é refletido sem sanitização (XSS armazenado).

### Correção aplicada
Em `core/views.py`, no modo seguro o `notes_view` aplica `escape()` na entrada,
e o template renderiza `{{ note.body }}` (auto-escape do Django) em vez de
`{{ note.body|safe }}`.

### Validação (modo seguro)
Repita o scan com `SECURE_MODE=1`. Esperado: nenhum POC — o payload aparece
como texto `&lt;script&gt;...` e não executa.

---

## 3. Path Traversal — `ffuf`

`ffuf` é um fuzzer web. Aqui ele fuzza o parâmetro `file` do download com uma
wordlist de payloads de traversal, filtrando pelas respostas que vazam arquivos.

**Instalação:** `go install github.com/ffuf/ffuf/v2@latest`

### Detecção (modo vulnerável)

```bash
# Usa a wordlist incluida em docs/wordlists/traversal.txt
ffuf -u "http://127.0.0.1:8000/download?file=FUZZ" \
     -w docs/wordlists/traversal.txt \
     -mc 200 -fs 0

# Confirmar o vazamento manualmente
curl "http://127.0.0.1:8000/download?file=../../notesportal/settings.py"
```

Resultado esperado: payloads como `../../notesportal/settings.py` retornam
`200` com tamanho anômalo (conteúdo do arquivo, incluindo a `SECRET_KEY`).

### Correção aplicada
Em `core/views.py`, `_resolve_path_secure()` aplica `os.path.basename()`,
resolve o caminho com `os.path.realpath()` e confirma com `os.path.commonpath()`
que o resultado permanece dentro de `media/protected/`.

### Validação (modo seguro)
Repita o `ffuf` com `SECURE_MODE=1`. Esperado: todos os payloads de traversal
retornam `404`; apenas nomes de arquivo legítimos (`relatorio.txt`) funcionam.

---

## Resumo

| # | Vulnerabilidade | OWASP Top 10 (2021) | Ferramenta | Correção |
|---|-----------------|---------------------|-----------|----------|
| 1 | SQL Injection   | A03 – Injection            | sqlmap | Query parametrizada (ORM) |
| 2 | XSS (stored)    | A03 – Injection            | Dalfox | `escape()` + auto-escape do template |
| 3 | Path Traversal  | A01 – Broken Access Control | ffuf   | `basename` + validação de caminho |
