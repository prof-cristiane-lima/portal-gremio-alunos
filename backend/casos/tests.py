import re
from datetime import timedelta
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core import mail
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .acesso import resumo_codigo
from .models import Caso, Conta, Retorno, Turma, Vinculo


SENHA = "Azaleia!Projeto565-Lab"
DOMINIO = "@aluno.edu.pi.gov.br"


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", EMAIL_HOST="smtp.example.test")
class PortalTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.turma = Turma.objects.create(nome="Turma Alfa")
        cls.aluno = Conta.objects.create_user("alice" + DOMINIO, password=SENHA, turma=cls.turma)
        cls.outro = Conta.objects.create_user("outra-pessoa" + DOMINIO, password=SENHA, turma=cls.turma)
        cls.gremio = Conta.objects.create_user("colega-gremio" + DOMINIO, password=SENHA, turma=cls.turma, gremio=True)
        cls.convidado = Conta.objects.create_user("convite" + DOMINIO, is_active=False, turma=cls.turma)

    def enviar(self, **extras):
        self.client.force_login(self.aluno)
        return self.client.post(reverse("inicio"), {
            "tipo": "sugestao",
            "texto": "Criar mais espaços de leitura.",
            **extras,
        })

    def enviar_cadastro(self, email, codigo):
        return self.client.post(reverse("cadastrar"), {
            "email": email, "codigo": codigo, "senha": SENHA, "confirmar": SENHA,
        })

    def test_convite_individual_ativa_e_so_funciona_uma_vez(self):
        call_command("contas", "convidar", self.convidado.email, stdout=StringIO())
        self.assertEqual(mail.outbox[0].to, [self.convidado.email])
        codigo = re.search(r"Código: (\S+)", mail.outbox[0].body)[1]
        self.convidado.refresh_from_db()
        self.assertEqual(self.convidado.convite_hash, resumo_codigo(codigo))
        self.assertContains(self.enviar_cadastro("externo" + DOMINIO, codigo), "Convite inválido")
        self.assertRedirects(self.enviar_cadastro(self.convidado.email, codigo), reverse("entrar"))
        self.convidado.refresh_from_db()
        self.assertTrue(self.convidado.check_password(SENHA))
        self.assertTrue(self.convidado.is_active)
        self.assertEqual(self.convidado.convite_hash, "")
        self.assertContains(self.enviar_cadastro(self.convidado.email, codigo), "Convite inválido")
        resposta = self.client.post(reverse("entrar"), {"email": self.convidado.email.upper(), "senha": SENHA})
        self.assertRedirects(resposta, reverse("inicio"))

    def test_convite_vencido_e_dominio_de_fora(self):
        self.convidado.convite_hash = resumo_codigo("codigo")
        self.convidado.convite_expira = timezone.now() - timedelta(seconds=1)
        self.convidado.save()
        self.assertContains(self.enviar_cadastro(self.convidado.email, "codigo"), "Convite inválido")
        self.assertContains(self.enviar_cadastro("aluno@example.test", "codigo"), "Use um e-mail")

    def test_bloqueia_conta_ja_autenticada_e_revoga_gremio(self):
        self.client.force_login(self.gremio)
        self.assertEqual(self.client.get(reverse("fila")).status_code, 200)
        call_command("contas", "retirar-gremio", self.gremio.email, stdout=StringIO())
        self.assertEqual(self.client.get(reverse("fila")).status_code, 403)
        call_command("contas", "bloquear", self.gremio.email, stdout=StringIO())
        self.assertEqual(self.client.get(reverse("inicio")).status_code, 302)

    def test_turma_oficial_e_nome_omitido_por_padrao(self):
        resposta = self.enviar(turma="Turma adulterada", nome="Nome oculto")
        caso = Caso.objects.get()
        self.assertRedirects(resposta, reverse("meu_caso", args=[caso.protocolo]))
        self.assertEqual(caso.turma, self.turma.nome)
        self.assertEqual(caso.nome, "")
        self.assertEqual(Vinculo.objects.get(caso=caso).aluno, self.aluno)
        self.client.force_login(self.gremio)
        pagina = self.client.get(reverse("tratar", args=[caso.protocolo]))
        self.assertContains(pagina, "Anônimo para o Grêmio")
        self.assertNotContains(pagina, self.aluno.email)
        self.assertNotContains(pagina, "Nome oculto")

    def test_identificacao_explicita_e_conteudo_escapado(self):
        self.enviar(identificar="1", nome="")
        self.assertFalse(Caso.objects.exists())
        self.enviar(identificar="1", nome="José", texto="<script>alert(1)</script>")
        caso = Caso.objects.get()
        self.assertEqual(caso.nome, "José")
        pagina = self.client.get(reverse("meu_caso", args=[caso.protocolo]))
        self.assertContains(pagina, "&lt;script&gt;")
        self.assertNotContains(pagina, "<script>alert(1)</script>")

    def test_so_autor_acompanha_e_so_gremio_publica(self):
        self.enviar(tipo="reclamacao")
        caso = Caso.objects.get()
        detalhe = reverse("meu_caso", args=[caso.protocolo])
        tratar = reverse("tratar", args=[caso.protocolo])
        dados = {"situacao": "analise", "texto": "Vamos levar a questão à direção."}
        self.client.force_login(self.outro)
        self.assertEqual(self.client.get(detalhe).status_code, 404)
        self.assertNotContains(self.client.get(reverse("minhas")), caso.numero)
        self.assertEqual(self.client.get(reverse("fila")).status_code, 403)
        self.assertEqual(self.client.post(tratar, dados).status_code, 403)
        self.client.force_login(self.gremio)
        self.assertContains(self.client.get(reverse("fila")), caso.numero)
        self.assertRedirects(self.client.post(tratar, dados), tratar)
        self.assertEqual(Retorno.objects.get().enviado_por, self.gremio)
        self.client.force_login(self.aluno)
        self.assertContains(self.client.get(detalhe), dados["texto"])
        self.assertContains(self.client.get(detalhe), "Em análise")

    def test_protecao_csrf_e_proibicao_de_sair_por_get(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.aluno)
        self.assertEqual(cliente.post(reverse("inicio"), {"tipo": "sugestao", "texto": "Mensagem"}).status_code, 403)
        self.assertEqual(cliente.get(reverse("sair")).status_code, 405)
        self.assertFalse(Caso.objects.exists())

    def test_csv_valida_todas_as_linhas_antes_de_importar(self):
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "turma.csv"
            caminho.write_text("email,turma\nnovo" + DOMINIO + ",Turma Beta\na@fora.test,Turma Beta\n", encoding="utf-8")
            with self.assertRaises(CommandError):
                call_command("contas", "importar", str(caminho), stdout=StringIO())
            self.assertFalse(Turma.objects.filter(nome="Turma Beta").exists())
            caminho.write_text("email,turma\nnovo" + DOMINIO + ",Turma Beta\n", encoding="utf-8")
            call_command("contas", "importar", str(caminho), stdout=StringIO())
            call_command("contas", "importar", str(caminho), stdout=StringIO())
            conta = Conta.objects.get(email="novo" + DOMINIO)
            self.assertFalse(conta.is_active)
            self.assertEqual(conta.turma.nome, "Turma Beta")

    @override_settings(PILOTO_LOCAL=True)
    def test_csv_com_perfis_e_convites_individuais_no_piloto(self):
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "piloto.csv"
            caminho.write_text(
                "email,turma,perfil\n"
                f"ana-piloto{DOMINIO},Turma Piloto,gremio\n"
                f"joao-piloto{DOMINIO},Turma Piloto,aluno\n"
                f"{self.aluno.email},Turma Alfa,gremio\n",
                encoding="utf-8",
            )
            call_command("contas", "importar", str(caminho), stdout=StringIO())
            call_command("contas", "convidar-turma", "Turma Piloto", stdout=StringIO())
        self.aluno.refresh_from_db()
        self.assertFalse(self.aluno.gremio)
        perfis = {"ana-piloto" + DOMINIO: True, "joao-piloto" + DOMINIO: False}
        self.assertEqual(len(mail.outbox), 2)
        for mensagem in mail.outbox:
            email, = mensagem.to
            conta = Conta.objects.get(email=email)
            self.assertEqual(conta.gremio, perfis[email])
            self.assertFalse(conta.is_active)
            self.assertIn("computador da professora", mensagem.body)
        self.assertNotEqual(
            Conta.objects.get(email="ana-piloto" + DOMINIO).convite_hash,
            Conta.objects.get(email="joao-piloto" + DOMINIO).convite_hash,
        )

    def test_limita_tentativas_login(self):
        for _ in range(8):
            resposta = self.client.post(reverse("entrar"), {"email": self.aluno.email, "senha": "incorreta"})
            self.assertEqual(resposta.status_code, 200)
        resposta = self.client.post(reverse("entrar"), {"email": self.aluno.email, "senha": "incorreta"})
        self.assertEqual(resposta.status_code, 429)
