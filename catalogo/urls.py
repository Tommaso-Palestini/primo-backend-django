from django.urls import path

from . import views

app_name = "catalogo"

urlpatterns = [
    # viste SSR
    path("", views.libro_list, name="libro_list"),
    path("libri/<int:pk>/", views.libro_detail, name="libro_detail"),
    path("prestiti/", views.prestito_list, name="prestito_list"),

    # API REST
    path("api/libri/", views.api_libri, name="api_libri"),
    path("api/libri/<int:pk>/", views.api_libro_detail, name="api_libro_detail"),
    path("api/prestiti/", views.api_prestiti_attivi, name="api_prestiti_attivi"),
]