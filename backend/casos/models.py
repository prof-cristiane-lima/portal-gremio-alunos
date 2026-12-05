import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class Turma(models.Model):
    nome = models.CharField(max_length=80, unique=True)
    ativa = models.BooleanField(default=True)

    def __str__(self):
        return self.nome


class GerenciadorDeContas(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **campos):
        if not email:
            raise ValueError("Informe um e-mail.")
        conta = self.model(email=email.strip().lower(), **campos)
        conta.set_password(password)
        conta.save(using=self._db)
        return conta

    def create_superuser(self, email, password, **campos):
        return self.create_user(email, password, is_staff=True, is_superuser=True, **campos)


class Conta(AbstractUser):
    username = None
    email = models.EmailField("E-mail institucional", unique=True)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = GerenciadorDeContas()

    turma = models.ForeignKey(Turma, on_delete=models.PROTECT, null=True, blank=True)
    gremio = models.BooleanField(default=False)
    bloqueada = models.BooleanField(default=False)
    convite_hash = models.CharField(max_length=64, blank=True)
    convite_expira = models.DateTimeField(null=True, blank=True)


class Caso(models.Model):
    class Tipo(models.TextChoices):
        SUGESTAO = "sugestao", "Sugestão"
        RECLAMACAO = "reclamacao", "Reclamação"

    class Situacao(models.TextChoices):
        RECEBIDO = "recebido", "Recebido"
        ANALISE = "analise", "Em análise"
        CONCLUIDO = "concluido", "Concluído"

    protocolo = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    tipo = models.CharField(max_length=12, choices=Tipo.choices)
    turma = models.CharField(max_length=80)
    nome = models.CharField(max_length=80, blank=True)
    texto = models.TextField(max_length=1200)
    criado = models.DateTimeField(auto_now_add=True)
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.RECEBIDO)

    @property
    def numero(self):
        return f"VA-{self.pk:06d}"


class Vinculo(models.Model):
    # Esta tabela não é consultada pelas páginas do Grêmio.
    caso = models.OneToOneField(Caso, related_name="vinculo", on_delete=models.CASCADE)
    aluno = models.ForeignKey(Conta, on_delete=models.PROTECT)


class Retorno(models.Model):
    caso = models.ForeignKey(Caso, related_name="retornos", on_delete=models.CASCADE)
    enviado_por = models.ForeignKey(Conta, on_delete=models.PROTECT)
    texto = models.TextField(max_length=1200, blank=True)
    criado = models.DateTimeField(auto_now_add=True)
    situacao = models.CharField(max_length=10, choices=Caso.Situacao.choices)

    class Meta:
        ordering = ["criado", "pk"]


class Tentativas(models.Model):
    chave = models.CharField(max_length=64)
    janela = models.DateTimeField(db_index=True)
    total = models.PositiveSmallIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["chave", "janela"], name="tentativas_por_janela")]
