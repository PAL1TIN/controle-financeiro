from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from .models import (
    Categoria,
    Fatura,
    Fornecedor,
    Lancamento,
    MovimentoPorquinho,
    vencimento_padrao,
)

ZERO = Decimal("0.00")


def _soma(queryset):
    """Soma o campo valor; devolve 0 se não houver registros."""
    return queryset.aggregate(total=Sum("valor"))["total"] or ZERO


def _obter_ou_criar(modelo, nome):
    """Acha pelo nome (ignorando maiúsculas) ou cria. É o 'digitou uma vez, criou'."""
    nome = " ".join(nome.split())  # tira espaços sobrando
    existente = modelo.objects.filter(nome__iexact=nome).first()
    return existente or modelo.objects.create(nome=nome)


def obter_ou_criar_fornecedor(nome):
    return _obter_ou_criar(Fornecedor, nome)


def obter_ou_criar_categoria(nome):
    return _obter_ou_criar(Categoria, nome)


# ---------- saldos ----------

def saldo_conta():
    M = MovimentoPorquinho
    entradas = _soma(Lancamento.objects.filter(tipo=Lancamento.ENTRADA))
    saidas = _soma(Lancamento.objects.filter(tipo=Lancamento.SAIDA))
    aplicado = _soma(M.objects.filter(tipo=M.APLICACAO))
    resgatado = _soma(M.objects.filter(tipo=M.RESGATE))
    return entradas - saidas - aplicado + resgatado


def saldo_porquinho():
    M = MovimentoPorquinho
    entra = _soma(M.objects.filter(tipo__in=[M.APLICACAO, M.RENDIMENTO, M.SALDO_INICIAL]))
    sai = _soma(M.objects.filter(tipo=M.RESGATE))
    return entra - sai


def total_faturas_abertas():
    return _soma(Fatura.objects.filter(paga=False))


def saldo_projetado():
    return saldo_conta() - total_faturas_abertas()


# ---------- porquinho ----------

@transaction.atomic
def atualizar_liquido_porquinho(novo_saldo, data=None):
    """Registra a diferença como rendimento; o novo saldo passa a ser o informado."""
    novo_saldo = Decimal(str(novo_saldo))
    diferenca = novo_saldo - saldo_porquinho()
    if diferenca == 0:
        return None
    return MovimentoPorquinho.objects.create(
        data=data or timezone.localdate(),
        tipo=MovimentoPorquinho.RENDIMENTO,
        valor=diferenca,  # pode ser negativo (imposto)
    )


def registrar_movimento(tipo, valor, data=None):
    """Aplicação (conta → porquinho) ou resgate (porquinho → conta), com validação."""
    M = MovimentoPorquinho
    valor = Decimal(str(valor))
    if valor <= 0:
        raise ValueError("O valor deve ser maior que zero.")
    if tipo == M.RESGATE and valor > saldo_porquinho():
        raise ValueError("Valor maior que o saldo do porquinho.")
    if tipo == M.APLICACAO and valor > saldo_conta():
        raise ValueError("Saldo insuficiente na conta corrente.")
    return M.objects.create(data=data or timezone.localdate(), tipo=tipo, valor=valor)


# ---------- cartão ----------

def proxima_fatura_aberta():
    """A fatura em aberto que vence primeiro (ou None se não houver)."""
    abertas = list(Fatura.objects.filter(paga=False))
    if not abertas:
        return None
    return min(abertas, key=lambda f: f.vencimento_efetivo)


def definir_fatura(mes, valor, vencimento=None):
    """Cria a fatura do mês ou atualiza o valor se ela ainda estiver aberta."""
    mes = mes.replace(day=1)  # guardamos sempre o dia 1
    hoje = timezone.localdate()
    fatura, criada = Fatura.objects.get_or_create(
        mes=mes,
        defaults={
            "valor": valor,
            "vencimento": vencimento or vencimento_padrao(mes),
            "atualizada_em": hoje,
        },
    )
    if criada:
        return fatura
    if fatura.paga:
        raise ValueError("Esta fatura já foi paga e não pode ser alterada.")
    fatura.valor = valor
    if vencimento:
        fatura.vencimento = vencimento
    elif not fatura.vencimento:
        fatura.vencimento = vencimento_padrao(mes)
    fatura.atualizada_em = hoje
    fatura.save()
    return fatura


def atualizar_fatura(fatura_id, valor, vencimento):
    """Edita valor e vencimento de uma fatura em aberto."""
    fatura = Fatura.objects.get(pk=fatura_id)
    if fatura.paga:
        raise ValueError("Esta fatura já foi paga e não pode ser alterada.")
    fatura.valor = valor
    fatura.vencimento = vencimento
    fatura.atualizada_em = timezone.localdate()
    fatura.save()
    return fatura


@transaction.atomic
def pagar_fatura(fatura_id, data=None):
    """Cria uma saída na conta corrente e marca a fatura como paga."""
    fatura = Fatura.objects.get(pk=fatura_id)
    if fatura.paga:
        raise ValueError("Esta fatura já foi paga.")
    if fatura.valor <= 0:
        raise ValueError("A fatura está com valor zerado.")
    if fatura.valor > saldo_conta():
        raise ValueError("Saldo insuficiente na conta corrente para pagar esta fatura.")

    data = data or timezone.localdate()
    Lancamento.objects.create(
        data=data,
        tipo=Lancamento.SAIDA,
        valor=fatura.valor,
        fornecedor=obter_ou_criar_fornecedor("Cartão de crédito"),
        categoria=obter_ou_criar_categoria("Cartão de crédito"),
        observacao=f"Fatura {fatura.mes:%m/%Y}",
    )
    fatura.paga = True
    fatura.data_pagamento = data
    fatura.save()
    return fatura
