"""
Views do Portal de Notas.

Cada funcionalidade tem DUAS implementacoes: uma vulneravel e uma segura.
A escolha e feita em tempo de execucao pela flag settings.SECURE_MODE
(controlada pela variavel de ambiente SECURE_MODE).

Vulnerabilidades demonstradas (OWASP Top 10 2021):
  - A03:2021 - Injection .......... SQL Injection no login
  - A03:2021 - Injection .......... Cross-Site Scripting (XSS) no mural
  - A01:2021 - Broken Access Ctrl . Path Traversal no download de documentos
"""
import os

from django.conf import settings
from django.db import connection
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.utils.html import escape

from .models import Account, Document, Note


def index(request):
    user = request.session.get("username")
    return render(request, "core/index.html", {"user": user})


# =============================================================================
# 1) SQL INJECTION  ->  ferramenta de deteccao: sqlmap
#    Endpoint: POST /login  (campos: username, password)
# =============================================================================
def login_view(request):
    if request.method != "POST":
        return render(request, "core/login.html")

    username = request.POST.get("username", "")
    password = request.POST.get("password", "")

    if settings.SECURE_MODE:
        account = _authenticate_secure(username, password)
    else:
        account = _authenticate_vulnerable(username, password)

    if account:
        request.session["username"] = account["username"]
        request.session["is_admin"] = account["is_admin"]
        return redirect("notes")

    return render(
        request,
        "core/login.html",
        {"error": "Usuario ou senha invalidos."},
    )


def _authenticate_vulnerable(username, password):
    """VULNERAVEL: concatena a entrada do usuario direto na query SQL.

    Exemplo de bypass (payload no campo username):
        ' OR '1'='1' --
    A query resultante autentica sem senha valida.
    """
    query = (
        "SELECT id, username, is_admin FROM core_account "
        "WHERE username = '%s' AND password = '%s'" % (username, password)
    )
    with connection.cursor() as cursor:
        cursor.execute(query)  # noqa: S608  (injecao intencional)
        row = cursor.fetchone()
    if row:
        return {"id": row[0], "username": row[1], "is_admin": bool(row[2])}
    return None


def _authenticate_secure(username, password):
    """SEGURO: usa o ORM do Django, que parametriza a query.

    Alternativa equivalente com cursor:
        cursor.execute(
            "SELECT ... WHERE username = %s AND password = %s",
            [username, password],
        )
    O driver trata os parametros como dados, nunca como codigo SQL.
    """
    account = (
        Account.objects.filter(username=username, password=password)
        .values("id", "username", "is_admin")
        .first()
    )
    return account


# =============================================================================
# 2) CROSS-SITE SCRIPTING (XSS)  ->  ferramenta de deteccao: Dalfox
#    Endpoint: GET/POST /notes  (campo: body)
# =============================================================================
def notes_view(request):
    if request.method == "POST":
        author = request.session.get("username", "anonimo")
        title = request.POST.get("title", "(sem titulo)")
        body = request.POST.get("body", "")

        if settings.SECURE_MODE:
            # SEGURO: sanitiza/neutraliza HTML na entrada. O template tambem
            # escapa por padrao, entao o conteudo nunca e interpretado como HTML.
            body = escape(body)

        Note.objects.create(author=author, title=title, body=body)
        return redirect("notes")

    notes = Note.objects.all()
    return render(request, "core/notes.html", {"notes": notes})


# =============================================================================
# 3) PATH TRAVERSAL  ->  ferramenta de deteccao: ffuf
#    Endpoint: GET /download?file=<nome>
# =============================================================================
def download_view(request):
    filename = request.GET.get("file", "")
    if not filename:
        return HttpResponseBadRequest("Parametro 'file' obrigatorio.")

    base_dir = str(settings.PROTECTED_FILES_DIR)

    if settings.SECURE_MODE:
        full_path = _resolve_path_secure(base_dir, filename)
    else:
        full_path = _resolve_path_vulnerable(base_dir, filename)

    if full_path is None or not os.path.isfile(full_path):
        raise Http404("Arquivo nao encontrado.")

    with open(full_path, "rb") as fh:
        data = fh.read()
    response = HttpResponse(data, content_type="application/octet-stream")
    response["Content-Disposition"] = (
        f'attachment; filename="{os.path.basename(full_path)}"'
    )
    return response


def _resolve_path_vulnerable(base_dir, filename):
    """VULNERAVEL: junta o nome recebido sem validar.

    Exemplo de ataque:
        /download?file=../../notesportal/settings.py
        /download?file=../../../../etc/passwd
    os.path.join respeita o '..', permitindo escapar do diretorio base.
    """
    return os.path.join(base_dir, filename)


def _resolve_path_secure(base_dir, filename):
    """SEGURO: normaliza o caminho e garante que ele continua dentro do base_dir.

    Estrategia de defesa em profundidade:
      1. remove qualquer componente de diretorio (basename);
      2. resolve o caminho absoluto;
      3. confirma que o resultado esta contido no diretorio permitido.
    """
    safe_name = os.path.basename(filename)  # descarta '..' e barras
    candidate = os.path.realpath(os.path.join(base_dir, safe_name))
    base_real = os.path.realpath(base_dir)
    if os.path.commonpath([candidate, base_real]) != base_real:
        return None
    return candidate


def documents_view(request):
    documents = Document.objects.all()
    return render(request, "core/documents.html", {"documents": documents})


def logout_view(request):
    request.session.flush()
    return redirect("index")
