# Portal de Notas — Demonstração de Security Testing (SF21)

Aplicação **Django** intencionalmente vulnerável, criada para o trabalho de
**Non Functional Testing: Security Testing** (Grupo 23 de fevereiro).

Ela reúne, num **mesmo contexto** (um portal de notas com login, mural e
download de documentos), três vulnerabilidades clássicas e demonstra, para cada
uma: como **explorar** com uma ferramenta, como **corrigir** e como **revalidar**.

| # | Vulnerabilidade | OWASP Top 10 (2021) | CWE | CVE real de referência | Ferramenta | Endpoint |
|---|-----------------|---------------------|-----|------------------------|-----------|----------|
| 1 | SQL Injection   | A03 – Injection             | CWE-89 | CVE-2014-3704 (Drupalgeddon) | **sqlmap** | `POST /login` |
| 2 | XSS (stored)    | A03 – Injection             | CWE-79 | CVE-2020-11022 (jQuery)       | **Dalfox** | `POST /notes` |
| 3 | Path Traversal  | A01 – Broken Access Control | CWE-22 | CVE-2021-41773 (Apache 2.4.49) | **ffuf**   | `GET /download?file=` |

> Os CVEs acima são exemplos reais e conhecidos de cada classe de
> vulnerabilidade (confirme/ajuste com a equipe de introdução e histórico).

> ⚠️ **Aviso:** esta aplicação contém falhas de segurança **propositais**. Use
> apenas em ambiente local/isolado. Nunca exponha na internet nem use em produção.

---

## O toggle vulnerável ↔ seguro

A mesma URL alterna entre o código vulnerável e o corrigido por uma variável de
ambiente — ideal para mostrar o **antes e depois** na apresentação:

| `SECURE_MODE` | Comportamento |
|---------------|---------------|
| `0` (padrão)  | 🔴 Vulnerável — SQLi, XSS e Path Traversal ativos |
| `1`           | 🟢 Seguro — correções aplicadas |

---

## Pré-requisitos

- Python 3.10+
- pip / venv

## Build e execução (venv)

### Linux / macOS
```bash
cd sf21-security-testing

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env          # SECURE_MODE=0 (vulnerável) por padrão

python manage.py migrate
python manage.py seed         # cria contas, notas e documentos de exemplo

python manage.py runserver 8000
```

### Windows (PowerShell)
```powershell
cd sf21-security-testing

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

copy .env.example .env

python manage.py migrate
python manage.py seed

python manage.py runserver 8000
```

Acesse **http://127.0.0.1:8000**.

Credenciais de teste: `alice / senha123` · `admin / admin@2024`

### Alternar para o modo seguro
Edite o `.env` (`SECURE_MODE=1`) **ou** rode com a variável inline:

```bash
# Linux/macOS
SECURE_MODE=1 python manage.py runserver 8000
```
```powershell
# Windows PowerShell
$env:SECURE_MODE=1; python manage.py runserver 8000
```

---

## Verificação rápida (sem ferramentas externas)

O script `verify_demo.py` testa as 3 vulnerabilidades nos dois modos usando o
test client do Django:

```bash
SECURE_MODE=0 python verify_demo.py   # tudo EXPLORAVEL
SECURE_MODE=1 python verify_demo.py   # tudo BLOQUEADO
```

---

## Demonstração com as ferramentas

Passo a passo completo de **sqlmap**, **Dalfox** e **ffuf** (exploração →
correção → validação) em **[docs/ferramentas.md](docs/ferramentas.md)**.

Resumo dos ataques (modo vulnerável):

```bash
# 1. SQL Injection — bypass de login (campo username)
#    payload:  ' OR '1'='1' --
sqlmap -u "http://127.0.0.1:8000/login" --data="username=admin&password=x" -p username --batch --dump -T core_account

# 2. XSS — payload armazenado no mural
#    payload:  <script>alert(document.cookie)</script>
dalfox url "http://127.0.0.1:8000/notes" --data "title=x&body=FUZZ" --method POST

# 3. Path Traversal — leitura de arquivo fora do diretório
curl "http://127.0.0.1:8000/download?file=../../notesportal/settings.py"
ffuf -u "http://127.0.0.1:8000/download?file=FUZZ" -w docs/wordlists/traversal.txt -mc 200 -fs 0
```

---

## Onde está cada vulnerabilidade no código

Tudo concentrado em **`core/views.py`**, com a versão vulnerável e a segura lado a lado:

- `_authenticate_vulnerable` / `_authenticate_secure` → **SQL Injection**
- `notes_view` (com/sem `escape`) + `templates/core/notes.html` (`|safe`) → **XSS**
- `_resolve_path_vulnerable` / `_resolve_path_secure` → **Path Traversal**

---

## Diagramas / ilustração lúdica

Fluxogramas de arquitetura e do fluxo ataque→correção→validação de cada
vulnerabilidade em **[docs/diagramas.md](docs/diagramas.md)**.

```mermaid
flowchart TD
    A[1. Escolher vulnerabilidade] --> B[2. Detectar com ferramenta<br/>sqlmap / Dalfox / ffuf]
    B --> C{Vulneravel?}
    C -->|Sim| D[3. Corrigir codigo<br/>SECURE_MODE=1]
    D --> F[4. Revalidar]
    F --> G{Ainda explora?}
    G -->|Nao| H[Correcao validada]
    G -->|Sim| D
```

---

## Estrutura do projeto

```
sf21-security-testing/
├── manage.py
├── requirements.txt
├── .env.example
├── verify_demo.py
├── notesportal/            # configuração do projeto (settings com SECURE_MODE)
├── core/                   # app principal
│   ├── views.py            # <- as 3 vulnerabilidades (vuln + seguro)
│   ├── models.py           # Account, Note, Document
│   ├── templates/core/     # base, login, notes (XSS), documents
│   └── management/commands/seed.py
├── media/protected/        # arquivos do download (alvo do Path Traversal)
└── docs/
    ├── ferramentas.md      # comandos sqlmap / Dalfox / ffuf
    ├── diagramas.md        # fluxogramas (Mermaid)
    └── wordlists/traversal.txt
```

## Referências

- OWASP Top 10 (2021) — https://owasp.org/Top10/
- CVE Program — https://www.cve.org/
- sqlmap — https://sqlmap.org/
- Dalfox — https://github.com/hahwul/dalfox
- ffuf — https://github.com/ffuf/ffuf
- Django security docs — https://docs.djangoproject.com/en/5.0/topics/security/
