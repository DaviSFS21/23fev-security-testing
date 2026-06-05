# Diagramas e Fluxogramas — Portal de Notas (SF21)

> Ilustração lúdica do exemplo prático. Os diagramas usam **Mermaid** e são
> renderizados automaticamente no GitHub.

## 1. Arquitetura da aplicação

Onde mora cada vulnerabilidade dentro do Portal de Notas.

```mermaid
flowchart LR
    U[Usuario / Atacante] -->|HTTP| W[Django - notesportal]

    subgraph App[App core]
        L["/login<br/>autenticacao"]
        N["/notes<br/>mural de notas"]
        D["/download?file=<br/>documentos"]
    end

    W --> L
    W --> N
    W --> D

    L -->|query SQL| DB[(SQLite<br/>core_account)]
    N -->|render template| DB2[(SQLite<br/>core_note)]
    D -->|open arquivo| FS[/media/protected//]

    L -.A03 Injection.-> V1{{SQL Injection}}
    N -.A03 Injection.-> V2{{XSS}}
    D -.A01 Broken Access.-> V3{{Path Traversal}}

    classDef vuln fill:#ffd5d5,stroke:#8b0000,color:#8b0000;
    class V1,V2,V3 vuln;
```

## 2. Fluxo geral do teste de segurança (ciclo do trabalho)

```mermaid
flowchart TD
    A[1. Escolher vulnerabilidade] --> B[2. Rodar ferramenta de deteccao<br/>sqlmap / Dalfox / ffuf]
    B --> C{Vulneravel?}
    C -->|Sim| D[3. Aplicar correcao no codigo<br/>SECURE_MODE=1]
    C -->|Nao| E[Documentar resultado]
    D --> F[4. Revalidar com a mesma ferramenta]
    F --> G{Ainda explora?}
    G -->|Nao| H[Correcao validada]
    G -->|Sim| D
```

## 3. SQL Injection — login (ferramenta: sqlmap)

```mermaid
sequenceDiagram
    participant A as Atacante
    participant S as sqlmap
    participant V as Django /login
    participant DB as SQLite

    Note over A,DB: MODO VULNERAVEL (SECURE_MODE=0)
    A->>S: sqlmap -u .../login --data "username=*&password=x"
    S->>V: username = ' OR '1'='1' --
    V->>DB: SELECT ... WHERE username='' OR '1'='1' --' AND password='x'
    DB-->>V: retorna 1a conta (login sem senha)
    V-->>S: 302 -> /notes (autenticado)
    S-->>A: Parametro INJETAVEL confirmado + dump do banco

    Note over A,DB: MODO SEGURO (SECURE_MODE=1)
    A->>V: mesmo payload
    V->>DB: SELECT ... WHERE username=%s AND password=%s (parametrizado)
    DB-->>V: nenhuma linha
    V-->>A: "Usuario ou senha invalidos"
```

## 4. Cross-Site Scripting — mural (ferramenta: Dalfox)

```mermaid
sequenceDiagram
    participant A as Atacante
    participant DX as Dalfox
    participant V as Django /notes
    participant Vit as Vitima (outro usuario)

    Note over A,Vit: MODO VULNERAVEL
    A->>DX: dalfox url .../notes --data "body=..."
    DX->>V: body = <script>alert(document.cookie)</script>
    V->>V: salva e renderiza com |safe (sem escape)
    V-->>Vit: HTML com <script> ativo
    Vit-->>A: script executa no navegador da vitima (roubo de cookie)

    Note over A,Vit: MODO SEGURO
    A->>V: mesmo payload
    V->>V: escape() na entrada + auto-escape no template
    V-->>Vit: &lt;script&gt;... exibido como TEXTO (inofensivo)
```

## 5. Path Traversal — download (ferramenta: ffuf)

```mermaid
sequenceDiagram
    participant A as Atacante
    participant F as ffuf
    participant V as Django /download
    participant FS as Sistema de arquivos

    Note over A,FS: MODO VULNERAVEL
    A->>F: ffuf -u ".../download?file=FUZZ" -w traversal.txt
    F->>V: file = ../../notesportal/settings.py
    V->>FS: open(base + "../../notesportal/settings.py")
    FS-->>V: conteudo do settings.py (SECRET_KEY!)
    V-->>F: 200 OK (tamanho anomalo)
    F-->>A: payload de traversal identificado

    Note over A,FS: MODO SEGURO
    A->>V: mesmo payload
    V->>V: basename() + realpath() dentro do diretorio permitido
    V-->>A: 404 Not Found
```
