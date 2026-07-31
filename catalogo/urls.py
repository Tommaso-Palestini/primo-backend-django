from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from . import views

app_name = "catalogo"

router = DefaultRouter()
router.register("autori", views.AutoreViewSet)
router.register("generi", views.GenereViewSet)
router.register("libri", views.LibroViewSet)
router.register("copie", views.CopiaViewSet)
router.register("prestiti", views.PrestitoViewSet)

urlpatterns = [
    # viste SSR
    path("", views.libro_list, name="libro_list"),
    path("libri/<int:pk>/", views.libro_detail, name="libro_detail"),
    path("prestiti/", views.prestito_list, name="prestito_list"),

    # API REST
    path("api/", include(router.urls)),
    path("api/auth/token/", obtain_auth_token, name="api_token"),
]