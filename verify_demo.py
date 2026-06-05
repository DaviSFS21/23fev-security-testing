"""Teste funcional rapido das 3 vulnerabilidades nos modos vuln e seguro.

Usa o test client do Django (nao precisa subir servidor).
Rode com:  python verify_demo.py
"""
import os
import django
from django.test import Client

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "notesportal.settings")
django.setup()

from django.conf import settings  # noqa: E402


def banner(txt):
    print("\n" + "=" * 60 + f"\n{txt}\n" + "=" * 60)


def test_sqli(c):
    # Bypass de login: usuario malicioso, senha qualquer
    r = c.post("/login", {"username": "' OR '1'='1' -- ", "password": "x"},
               follow=False)
    return r.status_code == 302  # 302 = redirect p/ /notes => login efetuado


def test_xss(c):
    payload = "<script>alert(1)</script>"
    c.post("/notes", {"title": "x", "body": payload})
    html = c.get("/notes").content.decode()
    return payload in html  # True = script foi refletido sem escape


def test_path_traversal(c):
    r = c.get("/download", {"file": "../../notesportal/settings.py"})
    return r.status_code == 200 and b"SECRET_KEY" in r.content


def run():
    c = Client()
    mode = "SEGURO" if settings.SECURE_MODE else "VULNERAVEL"
    banner(f"MODO: {mode}  (SECURE_MODE={int(settings.SECURE_MODE)})")
    for name, fn in [("SQL Injection (login bypass)", test_sqli),
                     ("XSS (script refletido)", test_xss),
                     ("Path Traversal (vazou settings.py)", test_path_traversal)]:
        exploitavel = fn(c)
        status = "EXPLORAVEL" if exploitavel else "BLOQUEADO"
        print(f"  [{status:>10}] {name}")


if __name__ == "__main__":
    run()
