from django.contrib import admin

from .models import Account, Document, Note

admin.site.register(Account)
admin.site.register(Note)
admin.site.register(Document)
