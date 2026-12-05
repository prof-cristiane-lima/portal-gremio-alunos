from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from casos.models import Conta, Turma


class Command(BaseCommand):
    help = "Cria duas contas fictícias para a feira, somente no modo local."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Use o banco local para a demonstração.")
        turma, _ = Turma.objects.get_or_create(nome="1º ano · Desenvolvimento de Sistemas")
        senha = "FeiraVoz!2026-Laboratorio"
        for perfil in ("aluno", "gremio"):
            email = f"demonstracao.voz.{perfil}@{settings.DOMINIO_ALUNO}"
            conta, nova = Conta.objects.get_or_create(email=email, defaults={
                "turma": turma, "gremio": perfil == "gremio",
            })
            if nova:
                conta.set_password(senha)
                conta.save(update_fields=["password"])
            self.stdout.write(f"{perfil.title()} | {email}")
        self.stdout.write(f"Senha das novas contas: {senha}")
