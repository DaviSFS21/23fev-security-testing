"""Popula o banco com dados de demonstracao.

Uso:  python manage.py seed
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from core.models import Account, Document, Note


class Command(BaseCommand):
    help = "Cria contas, notas e documentos de exemplo para a demonstracao."

    def handle(self, *args, **options):
        Account.objects.all().delete()
        Note.objects.all().delete()
        Document.objects.all().delete()

        Account.objects.create(username="alice", password="senha123", is_admin=False)
        Account.objects.create(username="bob", password="qwerty", is_admin=False)
        Account.objects.create(username="admin", password="admin@2024", is_admin=True)
        self.stdout.write(self.style.SUCCESS("3 contas criadas."))

        Note.objects.create(
            author="alice",
            title="Bem-vindo",
            body="Primeiro recado do mural. Sejam bem-vindos!",
        )
        Note.objects.create(
            author="bob",
            title="Reuniao",
            body="Reuniao do grupo sexta-feira as 14h.",
        )
        self.stdout.write(self.style.SUCCESS("2 notas criadas."))

        # Garante o diretorio protegido e arquivos de exemplo.
        protected = Path(settings.PROTECTED_FILES_DIR)
        protected.mkdir(parents=True, exist_ok=True)
        (protected / "relatorio.txt").write_text(
            "Relatorio publico de exemplo.\n", encoding="utf-8"
        )
        (protected / "manual.txt").write_text(
            "Manual do usuario de exemplo.\n", encoding="utf-8"
        )
        Document.objects.create(title="Relatorio", filename="relatorio.txt")
        Document.objects.create(title="Manual", filename="manual.txt")
        self.stdout.write(self.style.SUCCESS("2 documentos criados."))

        self.stdout.write(self.style.SUCCESS("Seed concluido com sucesso."))
