from django.db import models


class Account(models.Model):
    """Conta de usuario do portal.

    NOTA DIDATICA: a senha e guardada em texto puro de proposito, para
    simplificar a demonstracao de bypass de login via SQL Injection.
    Em uma aplicacao real, use sempre hashing (ex: django.contrib.auth).
    """

    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=128)
    is_admin = models.BooleanField(default=False)

    def __str__(self):
        return self.username


class Note(models.Model):
    """Nota/comentario publicado no mural.

    O campo `body` e renderizado SEM escape no modo vulneravel (XSS).
    """

    author = models.CharField(max_length=50)
    title = models.CharField(max_length=120)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Document(models.Model):
    """Documento disponivel para download.

    O arquivo fisico fica em media/protected/. O download por nome de arquivo
    e vulneravel a Path Traversal no modo vulneravel.
    """

    title = models.CharField(max_length=120)
    filename = models.CharField(max_length=255)

    def __str__(self):
        return self.title
