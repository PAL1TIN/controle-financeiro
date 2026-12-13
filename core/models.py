from datetime import date

from django.db import models
from django.utils import timezone

DIA_VENCIMENTO_PADRAO = 10


def vencimento_padrao(mes):
    """Dia 10 do mês seguinte ao mês da fatura."""
    if mes.month == 12:
        return date(mes.year + 1, 1, DIA_VENCIMENTO_PADRAO)
    return date(mes.year, mes.month + 1, DIA_VENCIMENTO_PADRAO)


class Fornecedor(models.Model):
    nome = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nome


class Categoria(models.Model):
    nome = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nome


class Lancamento(models.Model):
    ENTRADA = "E"
    SAIDA = "S"
    TIPOS = [(ENTRADA, "Entrada"), (SAIDA, "Saída")]

    data = models.DateField()
    tipo = models.CharField(max_length=1, choices=TIPOS)
    valor = models.DecimalField(max_digits=12, decimal_places=2)
    fornecedor = models.ForeignKey(Fornecedor, on_delete=models.PROTECT)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT)
    observacao = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-data", "-id"]


class MovimentoPorquinho(models.Model):
    APLICACAO = "A"
    RESGATE = "R"
    RENDIMENTO = "L"
    SALDO_INICIAL = "I"
    TIPOS = [
        (APLICACAO, "Aplicação"),
        (RESGATE, "Resgate"),
        (RENDIMENTO, "Rendimento"),
        (SALDO_INICIAL, "Saldo inicial"),
    ]

    data = models.DateField()
    tipo = models.CharField(max_length=1, choices=TIPOS)
    valor = models.DecimalField(max_digits=12, decimal_places=2)  # rendimento pode ser negativo

    class Meta:
        ordering = ["-data", "-id"]


class Fatura(models.Model):
    mes = models.DateField(unique=True)  # sempre o dia 1 do mês
    valor = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paga = models.BooleanField(default=False)
    data_pagamento = models.DateField(null=True, blank=True)
    vencimento = models.DateField(null=True, blank=True)
    atualizada_em = models.DateField(null=True, blank=True)  # última vez que o valor foi mexido

    class Meta:
        ordering = ["-mes"]

    @property
    def vencimento_efetivo(self):
        """Vencimento salvo ou, em faturas antigas sem data, o padrão (dia 10 do mês seguinte)."""
        return self.vencimento or vencimento_padrao(self.mes)

    @property
    def dias_para_vencer(self):
        return (self.vencimento_efetivo - timezone.localdate()).days

    @property
    def atrasada(self):
        return not self.paga and self.dias_para_vencer < 0

    @property
    def texto_vencimento(self):
        d = self.dias_para_vencer
        if d > 1:
            return f"vence em {d} dias"
        if d == 1:
            return "vence amanhã"
        if d == 0:
            return "vence hoje"
        return f"venceu há {-d} dia" + ("" if d == -1 else "s")
