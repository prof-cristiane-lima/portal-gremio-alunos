from django.urls import path
from django.views.generic import TemplateView

from casos import views


urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("entrar/", views.entrar, name="entrar"),
    path("primeiro-acesso/", views.cadastrar, name="cadastrar"),
    path("sair/", views.sair, name="sair"),
    path("meus-protocolos/", views.minhas, name="minhas"),
    path("meus-protocolos/<uuid:protocolo>/", views.meu_caso, name="meu_caso"),
    path("gremio/", views.fila, name="fila"),
    path("gremio/<uuid:protocolo>/", views.tratar, name="tratar"),
    path("privacidade/", TemplateView.as_view(template_name="privacidade.html"), name="privacidade"),
]
