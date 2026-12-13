from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_not_required
from django.urls import path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("lancar/", views.lancar, name="lancar"),
    path("lancamentos/", views.lancamentos, name="lancamentos"),
    path("porquinho/", views.porquinho, name="porquinho"),
    path("porquinho/movimento/", views.porquinho_movimento, name="porquinho_movimento"),
    path("porquinho/liquido/", views.porquinho_liquido, name="porquinho_liquido"),
    path("cartao/", views.cartao, name="cartao"),
    path("cartao/fatura/", views.cartao_fatura, name="cartao_fatura"),
    path("cartao/<int:fatura_id>/editar/", views.cartao_editar, name="cartao_editar"),
    path("cartao/<int:fatura_id>/pagar/", views.cartao_pagar, name="cartao_pagar"),
    path(
        "entrar/",
        login_not_required(auth_views.LoginView.as_view(template_name="core/login.html")),
        name="login",
    ),
    path("sair/", auth_views.LogoutView.as_view(), name="logout"),
    path(
        "manifest.webmanifest",
        login_not_required(
            TemplateView.as_view(
                template_name="core/manifest.webmanifest",
                content_type="application/manifest+json",
            )
        ),
        name="manifest",
    ),
    path(
        "sw.js",
        login_not_required(
            TemplateView.as_view(template_name="core/sw.js", content_type="application/javascript")
        ),
        name="sw",
    ),
]
