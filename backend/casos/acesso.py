import hashlib
from functools import wraps

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import F
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .models import Tentativas


def resumo_codigo(codigo):
    return hashlib.sha256(codigo.encode("utf-8")).hexdigest()


def aluno_habilitado(conta):
    return bool(
        conta.is_active and not conta.bloqueada
        and conta.email.partition("@")[2] == settings.DOMINIO_ALUNO
        and conta.turma_id and conta.turma.ativa
    )


def somente_gremio(view):
    @login_required
    @wraps(view)
    def verificar(request, *args, **kwargs):
        if not aluno_habilitado(request.user) or not request.user.gremio:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return verificar


def limitar(escopo, valor, maximo):
    agora = timezone.now()
    janela = agora.replace(minute=agora.minute // 10 * 10, second=0, microsecond=0)
    chave = salted_hmac("portal-tentativas", f"{escopo}:{valor}", algorithm="sha256").hexdigest()
    contador, _ = Tentativas.objects.get_or_create(chave=chave, janela=janela)
    return bool(Tentativas.objects.filter(pk=contador.pk, total__lt=maximo).update(total=F("total") + 1))
