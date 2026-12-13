from django.contrib import admin

from .models import Categoria, Fatura, Fornecedor, Lancamento, MovimentoPorquinho


@admin.register(Fornecedor)
class FornecedorAdmin(admin.ModelAdmin):
    search_fields = ["nome"]


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    search_fields = ["nome"]


@admin.register(Lancamento)
class LancamentoAdmin(admin.ModelAdmin):
    list_display = ["data", "tipo", "valor", "fornecedor", "categoria"]
    list_filter = ["tipo", "categoria"]


@admin.register(MovimentoPorquinho)
class MovimentoPorquinhoAdmin(admin.ModelAdmin):
    list_display = ["data", "tipo", "valor"]


@admin.register(Fatura)
class FaturaAdmin(admin.ModelAdmin):
    list_display = ["mes", "valor", "vencimento", "paga", "data_pagamento"]
