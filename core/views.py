from django.contrib import messages
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from . import services
from django.views.decorators.http import require_POST

from .forms import AtualizarLiquidoForm, FaturaForm, LancamentoForm, MovimentoPorquinhoForm
from .models import Categoria, Fatura, Fornecedor, Lancamento, MovimentoPorquinho


def inicio(request):
    contexto = {
        "saldo_conta": services.saldo_conta(),
        "saldo_porquinho": services.saldo_porquinho(),
        "faturas_abertas": services.total_faturas_abertas(),
        "saldo_projetado": services.saldo_projetado(),
    }
    return render(request, "core/inicio.html", contexto)


def lancar(request):
    if request.method == "POST":
        form = LancamentoForm(request.POST)
        if form.is_valid():
            form.salvar()
            messages.success(request, "Lançamento salvo!")
            return redirect("inicio")
    else:
        form = LancamentoForm()
    contexto = {
        "form": form,
        "fornecedores": Fornecedor.objects.all(),
        "categorias": Categoria.objects.all(),
    }
    return render(request, "core/lancar.html", contexto)


def lancamentos(request):
    mes_valor = request.GET.get("mes") or timezone.localdate().strftime("%Y-%m")
    ano, mes = map(int, mes_valor.split("-"))
    itens = Lancamento.objects.filter(data__year=ano, data__month=mes).select_related(
        "fornecedor", "categoria"
    )
    total = lambda tipo: itens.filter(tipo=tipo).aggregate(t=Sum("valor"))["t"] or 0
    contexto = {
        "itens": itens,
        "mes_valor": mes_valor,
        "entradas": total(Lancamento.ENTRADA),
        "saidas": total(Lancamento.SAIDA),
    }
    return render(request, "core/lancamentos.html", contexto)

def porquinho(request):
    contexto = {
        "saldo": services.saldo_porquinho(),
        "movimentos": MovimentoPorquinho.objects.all()[:30],
        "form_mov": MovimentoPorquinhoForm(),
        "form_liquido": AtualizarLiquidoForm(),
    }
    return render(request, "core/porquinho.html", contexto)


@require_POST
def porquinho_movimento(request):
    form = MovimentoPorquinhoForm(request.POST)
    if form.is_valid():
        d = form.cleaned_data
        try:
            services.registrar_movimento(d["tipo"], d["valor"], d["data"])
            messages.success(request, "Movimento registrado!")
        except ValueError as erro:
            messages.error(request, str(erro))
    else:
        messages.error(request, "Confira os campos do formulário.")
    return redirect("porquinho")


@require_POST
def porquinho_liquido(request):
    form = AtualizarLiquidoForm(request.POST)
    if form.is_valid():
        services.atualizar_liquido_porquinho(form.cleaned_data["novo_saldo"])
        messages.success(request, "Valor líquido atualizado!")
    else:
        messages.error(request, "Confira o valor informado.")
    return redirect("porquinho")


def cartao(request):
    contexto = {
        "total_abertas": services.total_faturas_abertas(),
        "faturas": Fatura.objects.all()[:12],
        "form": FaturaForm(),
    }
    return render(request, "core/cartao.html", contexto)


@require_POST
def cartao_fatura(request):
    form = FaturaForm(request.POST)
    if form.is_valid():
        try:
            services.definir_fatura(form.cleaned_data["mes"], form.cleaned_data["valor"])
            messages.success(request, "Fatura salva!")
        except ValueError as erro:
            messages.error(request, str(erro))
    else:
        messages.error(request, "Confira os campos do formulário.")
    return redirect("cartao")


@require_POST
def cartao_pagar(request, fatura_id):
    try:
        services.pagar_fatura(fatura_id)
        messages.success(request, "Fatura paga! O valor saiu da conta corrente.")
    except ValueError as erro:
        messages.error(request, str(erro))
    return redirect("cartao")