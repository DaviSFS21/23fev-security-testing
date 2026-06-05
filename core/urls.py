from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("notes", views.notes_view, name="notes"),
    path("documents", views.documents_view, name="documents"),
    path("download", views.download_view, name="download"),
]
