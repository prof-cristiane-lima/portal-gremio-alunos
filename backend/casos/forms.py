from django import forms
from django.conf import settings
from django.contrib.auth import authenticate, password_validation
from django.core.exceptions import ValidationError

from .models import Caso, Conta


def email_institucional(email):
    email = email.strip().lower()
    if email.partition("@")[2] != settings.DOMINIO_ALUNO:
        raise ValidationError("Use um e-mail @aluno.edu.pi.gov.br.")
    return email


class EmailInstitucional(forms.EmailField):
    def clean(self, value):
        return email_institucional(super().clean(value))


class EntrarForm(forms.Form):
    email = EmailInstitucional(label="E-mail institucional", widget=forms.EmailInput(attrs={"autocomplete": "username"}))
    senha = forms.CharField(label="Senha", strip=False, max_length=128,
                            widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))

    def autenticar(self, request):
        return authenticate(request, email=self.cleaned_data["email"], password=self.cleaned_data["senha"])


class CadastroForm(forms.Form):
    email = EmailInstitucional(label="E-mail institucional", widget=forms.EmailInput(attrs={"autocomplete": "username"}))
    codigo = forms.CharField(label="Código do convite", max_length=64,
                             widget=forms.TextInput(attrs={"autocomplete": "off", "spellcheck": "false"}))
    senha = forms.CharField(label="Crie uma senha", strip=False, max_length=128,
                            help_text="Use pelo menos 12 caracteres. Crie uma senha só para este portal.",
                            widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))
    confirmar = forms.CharField(label="Repita a senha", strip=False, max_length=128,
                                widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))

    def clean(self):
        dados = super().clean()
        senha = dados.get("senha")
        if senha:
            try:
                password_validation.validate_password(senha, Conta(email=dados.get("email", "")))
            except ValidationError as erro:
                self.add_error("senha", erro)
        if senha and dados.get("confirmar") and senha != dados["confirmar"]:
            self.add_error("confirmar", "As senhas precisam ser iguais.")
        return dados


class CasoForm(forms.ModelForm):
    nome = forms.CharField(label="Seu nome", required=False, max_length=80)

    class Meta:
        model = Caso
        fields = ["tipo", "texto", "nome"]
        labels = {"tipo": "Tipo de mensagem", "texto": "Sua mensagem"}
        widgets = {"texto": forms.Textarea(attrs={"rows": 6, "maxlength": 1200})}

    def clean(self):
        dados = super().clean()
        if self.data.get("identificar") == "1":
            if not dados.get("nome"):
                self.add_error("nome", "Informe seu nome ou mantenha o envio anônimo.")
        else:
            dados["nome"] = ""
        return dados


class RetornoForm(forms.Form):
    situacao = forms.ChoiceField(label="Situação", choices=Caso.Situacao.choices)
    texto = forms.CharField(label="Resposta ao aluno", max_length=1200, required=False,
                            widget=forms.Textarea(attrs={"rows": 4, "maxlength": 1200}))
