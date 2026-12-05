from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from .acesso import aluno_habilitado, limitar, resumo_codigo, somente_gremio
from .forms import CadastroForm, CasoForm, EntrarForm, RetornoForm
from .models import Caso, Conta, Retorno, Vinculo


def dentro_do_limite(request, rota, email):
    if not settings.PRODUCAO and not limitar(f"{rota}-local", request.META.get("REMOTE_ADDR", ""), 40):
        return False
    return limitar(rota, email, 8)


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def entrar(request):
    if request.user.is_authenticated:
        return redirect("inicio")
    form = EntrarForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        if not dentro_do_limite(request, "login", form.cleaned_data["email"]):
            form.add_error(None, "Muitas tentativas. Aguarde alguns minutos e tente novamente.")
            return render(request, "entrar.html", {"form": form}, status=429)
        conta = form.autenticar(request)
        if conta and aluno_habilitado(conta):
            login(request, conta)
            return redirect("inicio")
        form.add_error(None, "E-mail ou senha inválidos, ou conta sem acesso.")
    return render(request, "entrar.html", {"form": form})


@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def cadastrar(request):
    if request.user.is_authenticated:
        return redirect("inicio")
    form = CadastroForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        dados = form.cleaned_data
        if not dentro_do_limite(request, "cadastro", dados["email"]):
            form.add_error(None, "Muitas tentativas. Aguarde alguns minutos e tente novamente.")
            return render(request, "cadastro.html", {"form": form}, status=429)
        with transaction.atomic():
            conta = Conta.objects.select_for_update().filter(email=dados["email"], bloqueada=False).first()
            if (
                conta and conta.turma_id and conta.turma.ativa
                and conta.convite_expira and conta.convite_expira > timezone.now()
                and constant_time_compare(conta.convite_hash, resumo_codigo(dados["codigo"]))
            ):
                senha_anterior = conta.password
                conta.set_password(dados["senha"])
                ativadas = Conta.objects.filter(
                    pk=conta.pk, convite_hash=conta.convite_hash, password=senha_anterior, bloqueada=False,
                ).update(password=conta.password, is_active=True, convite_hash="", convite_expira=None)
                if ativadas:
                    messages.success(request, "Senha cadastrada. Entre com seu e-mail institucional.")
                    return redirect("entrar")
        form.add_error(None, "Convite inválido ou vencido. Procure o responsável pelo portal na escola.")
    return render(request, "cadastro.html", {"form": form})


@require_POST
def sair(request):
    logout(request)
    return redirect("entrar")


@never_cache
@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def inicio(request):
    if not aluno_habilitado(request.user):
        raise PermissionDenied
    form = CasoForm(request.POST if request.method == "POST" else None, initial={"tipo": Caso.Tipo.SUGESTAO})
    if form.is_valid():
        with transaction.atomic():
            caso = form.save(commit=False)
            caso.turma = request.user.turma.nome
            caso.save()
            Vinculo.objects.create(caso=caso, aluno=request.user)
        messages.success(request, f"Mensagem enviada. Seu protocolo é {caso.numero}.")
        return redirect("meu_caso", protocolo=caso.protocolo)
    return render(request, "inicio.html", {"form": form})


@never_cache
@login_required
@require_safe
def minhas(request):
    if not aluno_habilitado(request.user):
        raise PermissionDenied
    casos = Caso.objects.filter(vinculo__aluno=request.user).order_by("-criado", "-pk")
    pagina = Paginator(casos, 20).get_page(request.GET.get("pagina"))
    return render(request, "lista.html", {"pagina": pagina})


@never_cache
@login_required
@require_safe
def meu_caso(request, protocolo):
    if not aluno_habilitado(request.user):
        raise PermissionDenied
    caso = get_object_or_404(Caso, protocolo=protocolo, vinculo__aluno=request.user)
    return render(request, "caso.html", {"caso": caso})


@never_cache
@somente_gremio
@require_safe
def fila(request):
    casos = Caso.objects.order_by("criado", "pk")
    situacao = request.GET.get("situacao", "")
    if situacao in Caso.Situacao.values:
        casos = casos.filter(situacao=situacao)
    pagina = Paginator(casos, 20).get_page(request.GET.get("pagina"))
    return render(request, "lista.html", {
        "pagina": pagina, "fila": True, "situacao": situacao, "opcoes": Caso.Situacao.choices,
    })


@never_cache
@somente_gremio
@require_http_methods(["GET", "HEAD", "POST"])
def tratar(request, protocolo):
    caso = get_object_or_404(Caso, protocolo=protocolo)
    form = RetornoForm(request.POST if request.method == "POST" else None, initial={"situacao": caso.situacao})
    if form.is_valid():
        dados = form.cleaned_data
        with transaction.atomic():
            caso = get_object_or_404(Caso.objects.select_for_update(), protocolo=protocolo)
            if dados["texto"] or dados["situacao"] != caso.situacao:
                Retorno.objects.create(caso=caso, enviado_por=request.user, **dados)
                caso.situacao = dados["situacao"]
                caso.save(update_fields=["situacao"])
                messages.success(request, "Andamento publicado para o aluno.")
                return redirect("tratar", protocolo=protocolo)
        form.add_error(None, "Escreva uma resposta ou altere a situação.")
    return render(request, "caso.html", {"caso": caso, "fila": True, "form": form})
