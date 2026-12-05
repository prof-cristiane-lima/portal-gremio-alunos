from django.conf import settings


def portal(request):
    return {
        "modo_local": settings.DEBUG,
        "piloto_local": settings.PILOTO_LOCAL,
        "contato_privacidade": settings.CONTATO_PRIVACIDADE,
    }
