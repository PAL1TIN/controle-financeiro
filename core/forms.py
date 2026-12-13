from decimal import Decimal

from django import forms
from django.utils import timezone

from . import services
from .models import Lancamento, vencimento_padrao


class LancamentoForm(forms.Form):
    tipo = forms.ChoiceField(choices=Lancamento.TIPOS, initial=Lancamento.SAIDA)
    valor = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
        localize=True,  # aceita vírgula: 12,50
        widget=forms.TextInput(
            attrs={"inputmode": "decimal", "placeholder": "0,00", "autofocus": True}
        ),
    )
    fornecedor = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"list": "lista-fornecedores", "autocomplete": "off"}),
    )
    categoria = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"list": "lista-categorias", "autocomplete": "off"}),
    )
    data = forms.DateField(
        initial=timezone.localdate,
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )
    observacao = forms.CharField(max_length=200, required=False)

    def clean(self):
        dados = super().clean()
        tipo, valor = dados.get("tipo"), dados.get("valor")
        if tipo == Lancamento.SAIDA and valor is not None and valor > services.saldo_conta():
            raise forms.ValidationError("Saldo insuficiente na conta corrente para esta saída.")
        return dados

    def salvar(self):
        d = self.cleaned_data
        return Lancamento.objects.create(
            data=d["data"],
            tipo=d["tipo"],
            valor=d["valor"],
            fornecedor=services.obter_ou_criar_fornecedor(d["fornecedor"]),
            categoria=services.obter_ou_criar_categoria(d["categoria"]),
            observacao=d["observacao"],
        )


def _campo_valor(**extra):
    return forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        localize=True,
        widget=forms.TextInput(attrs={"inputmode": "decimal", "placeholder": "0,00"}),
        **extra,
    )


class MovimentoPorquinhoForm(forms.Form):
    tipo = forms.ChoiceField(
        choices=[
            ("A", "Aplicar (conta → porquinho)"),
            ("R", "Resgatar (porquinho → conta)"),
        ]
    )
    valor = _campo_valor(min_value=Decimal("0.01"))
    data = forms.DateField(
        initial=timezone.localdate,
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )


class AtualizarLiquidoForm(forms.Form):
    novo_saldo = _campo_valor(min_value=Decimal("0"), label="Saldo líquido atual")


# ---------- cartão ----------

def _vencimento_inicial():
    """Dia 10 do mês seguinte ao mês atual (o mês da fatura que aparece preenchido)."""
    return vencimento_padrao(timezone.localdate().replace(day=1))


class FaturaForm(forms.Form):
    mes = forms.DateField(
        label="Mês da fatura",
        input_formats=["%Y-%m"],
        initial=lambda: timezone.localdate().strftime("%Y-%m"),
        widget=forms.DateInput(attrs={"type": "month"}, format="%Y-%m"),
    )
    valor = _campo_valor(min_value=Decimal("0"), label="Valor da fatura")
    vencimento = forms.DateField(
        label="Vencimento",
        required=False,  # em branco = dia 10 do mês seguinte
        initial=_vencimento_inicial,
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )


class FaturaEdicaoForm(forms.Form):
    valor = _campo_valor(min_value=Decimal("0"), label="Valor da fatura")
    vencimento = forms.DateField(
        label="Vencimento",
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )
