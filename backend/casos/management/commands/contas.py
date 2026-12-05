import csv
import secrets
import smtplib
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from casos.acesso import resumo_codigo
from casos.forms import EmailInstitucional
from casos.models import Conta, Tentativas, Turma


class Command(BaseCommand):
    help = "Administra a lista autorizada, os convites e as permissões do portal."

    def add_arguments(self, parser):
        acoes = parser.add_subparsers(dest="acao", required=True)
        importar = acoes.add_parser("importar", help="Adiciona alunos de um CSV com as colunas email,turma e perfil opcional.")
        importar.add_argument("arquivo", type=Path)
        convites = acoes.add_parser("convidar-turma", help="Convida contas pendentes da turma.")
        convites.add_argument("turma")
        convites.add_argument("--reenviar", action="store_true", help="Substitui também convites ainda válidos.")
        for acao in ["convidar", "gremio", "retirar-gremio", "bloquear", "desbloquear", "trocar-turma"]:
            comando = acoes.add_parser(acao)
            comando.add_argument("email")
            if acao == "trocar-turma":
                comando.add_argument("turma")
        acoes.add_parser("limpar-tentativas", help="Apaga os contadores de acesso com mais de um dia.")

    def handle(self, *args, **opcoes):
        acao = opcoes["acao"]
        if acao == "importar":
            self.importar(opcoes["arquivo"])
        elif acao == "convidar-turma":
            self.enviar_turma(opcoes["turma"], opcoes["reenviar"])
        elif acao == "limpar-tentativas":
            total, _ = Tentativas.objects.filter(janela__lt=timezone.now() - timedelta(days=1)).delete()
            self.stdout.write(f"{total} contadores removidos.")
        else:
            self.alterar_conta(acao, opcoes["email"], opcoes.get("turma"))

    def importar(self, arquivo):
        linhas = {}
        try:
            with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
                leitor = csv.DictReader(entrada)
                if leitor.fieldnames not in (["email", "turma"], ["email", "turma", "perfil"]):
                    raise CommandError("A primeira linha deve ser email,turma ou email,turma,perfil.")
                for numero, linha in enumerate(leitor, start=2):
                    turma = (linha["turma"] or "").strip()
                    if not turma or len(turma) > 80 or None in linha:
                        raise CommandError(f"Linha {numero} tem turma ausente ou formato inválido.")
                    try:
                        email = EmailInstitucional().clean(linha["email"])
                    except ValidationError as erro:
                        raise CommandError(f"Linha {numero} tem e-mail inválido.") from erro
                    perfil = (linha.get("perfil") or "aluno").strip().lower()
                    if perfil not in {"aluno", "gremio"}:
                        raise CommandError(f"Linha {numero} tem perfil inválido. Use aluno ou gremio.")
                    cadastro = (turma, perfil == "gremio")
                    if email in linhas and linhas[email] != cadastro:
                        raise CommandError(f"Linha {numero} repete um e-mail com dados diferentes.")
                    linhas[email] = cadastro
        except (OSError, UnicodeError, csv.Error) as erro:
            raise CommandError("Não foi possível ler o CSV. Salve-o em UTF-8 e confira o caminho.") from erro

        adicionadas = 0
        divergentes = 0
        with transaction.atomic():
            for email, (nome, gremio) in linhas.items():
                existente = Conta.objects.filter(email=email).select_related("turma").first()
                if existente:
                    divergentes += int(not existente.turma or existente.turma.nome != nome)
                    continue
                turma, _ = Turma.objects.get_or_create(nome=nome)
                _, nova = Conta.objects.get_or_create(email=email, defaults={
                    "turma": turma, "is_active": False, "password": "!", "gremio": gremio,
                })
                adicionadas += int(nova)
        self.stdout.write(f"{adicionadas} contas incluídas. {divergentes} com outra turma; use trocar-turma.")

    def enviar_turma(self, turma, reenviar):
        if not Turma.objects.filter(nome=turma, ativa=True).exists():
            raise CommandError("Turma ativa não encontrada.")
        contas = Conta.objects.filter(turma__nome=turma, is_active=False, bloqueada=False)
        if not reenviar:
            contas = contas.exclude(convite_expira__gt=timezone.now())
        enviados = falhas = 0
        for pk in contas.values_list("pk", flat=True):
            try:
                enviados += int(self.enviar(pk, so_pendente=True, reenviar=reenviar))
            except (OSError, smtplib.SMTPException, CommandError):
                falhas += 1
        self.stdout.write(f"{enviados} convites enviados. {falhas} falhas.")
        if falhas:
            raise CommandError("Confira o SMTP e repita o comando para as contas pendentes.")

    @transaction.atomic
    def enviar(self, pk, so_pendente=False, reenviar=True):
        if not settings.DEBUG and not (settings.EMAIL_HOST and settings.DEFAULT_FROM_EMAIL):
            raise CommandError("Configure VOZ_SMTP_HOST e VOZ_REMETENTE.")
        conta = Conta.objects.select_for_update().get(pk=pk)
        if conta.bloqueada or not conta.turma_id or not conta.turma.ativa:
            return False
        if so_pendente and conta.is_active:
            return False
        if not reenviar and conta.convite_expira and conta.convite_expira > timezone.now():
            return False

        codigo = secrets.token_urlsafe(24)
        assunto = "Voz do Aluno · Código para criar ou trocar sua senha"
        corpo = (
            "O CETI Profª Júlia Nunes Alves autorizou seu acesso ao portal Voz do Aluno.\n\n"
            f"Abra {settings.URL_PORTAL}/primeiro-acesso/ e informe seu e-mail institucional.\n"
            f"Código: {codigo}\n\n"
            "O código é de uso único e vence em 48 horas. Guarde-o só para você. "
            "A senha é criada no portal. Se tiver dúvidas, procure o responsável na escola."
        )
        if settings.PILOTO_LOCAL:
            corpo += "\n\nNeste teste, abra o endereço no computador da professora, onde o portal está rodando."
        if send_mail(assunto, corpo, settings.DEFAULT_FROM_EMAIL, [conta.email]) != 1:
            raise CommandError("O convite não foi aceito pelo serviço de e-mail.")
        conta.convite_hash = resumo_codigo(codigo)
        conta.convite_expira = timezone.now() + timedelta(hours=48)
        conta.save(update_fields=["convite_hash", "convite_expira"])
        return True

    def alterar_conta(self, acao, email, turma):
        try:
            email = EmailInstitucional().clean(email)
            conta = Conta.objects.get(email=email)
        except (ValidationError, Conta.DoesNotExist) as erro:
            raise CommandError("Conta autorizada não encontrada.") from erro

        if acao == "convidar":
            try:
                if not self.enviar(conta.pk):
                    raise CommandError("A conta precisa estar liberada e em uma turma ativa.")
            except (OSError, smtplib.SMTPException) as erro:
                raise CommandError("Falha no envio. Confira a configuração de e-mail.") from erro
            self.stdout.write("Convite enviado.")
            return

        alteracoes = {
            "gremio": {"gremio": True},
            "retirar-gremio": {"gremio": False},
            "bloquear": {"bloqueada": True, "is_active": False, "gremio": False, "password": "!",
                         "convite_hash": "", "convite_expira": None},
            "desbloquear": {"bloqueada": False},
        }
        if acao == "trocar-turma":
            destino = Turma.objects.filter(nome=turma, ativa=True).first()
            if not destino:
                raise CommandError("Turma ativa não encontrada. Cadastre a turma na importação primeiro.")
            Conta.objects.filter(pk=conta.pk).update(turma=destino)
        else:
            Conta.objects.filter(pk=conta.pk).update(**alteracoes[acao])
        self.stdout.write("Conta atualizada.")
