from django.db import models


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

    class Meta:
        ordering = ["-mes"]