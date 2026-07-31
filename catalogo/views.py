from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Autore, Copia, Genere, Libro, Prestito
from .serializers import (
    AutoreSerializer,
    CopiaSerializer,
    GenereSerializer,
    LibroDetailSerializer,
    LibroSerializer,
    PrestitoSerializer,
)


# ---------------------------------------------------------------- viste SSR

def libro_list(request):
    libri = Libro.objects.select_related("autore").prefetch_related(
        "generi", "copie__prestiti"
    )

    query = request.GET.get("q", "").strip()
    if query:
        libri = libri.filter(
            Q(titolo__icontains=query)
            | Q(autore__cognome__icontains=query)
            | Q(isbn__icontains=query)
        )

    genere_id = request.GET.get("genere", "")
    if genere_id:
        libri = libri.filter(generi__id=genere_id)

    context = {
        "libri": libri,
        "generi": Genere.objects.all(),
        "query": query,
        "genere_id": genere_id,
    }
    return render(request, "catalogo/libro_list.html", context)


def libro_detail(request, pk):
    libro = get_object_or_404(
        Libro.objects.select_related("autore").prefetch_related("generi"),
        pk=pk,
    )
    return render(
        request,
        "catalogo/libro_detail.html",
        {"libro": libro, "copie": libro.copie.all()},
    )


def prestito_list(request):
    prestiti = Prestito.objects.filter(
        data_restituzione__isnull=True
    ).select_related("copia__libro", "utente")
    return render(request, "catalogo/prestito_list.html", {"prestiti": prestiti})


# ------------------------------------------------------------ API REST (DRF)

class AutoreViewSet(viewsets.ModelViewSet):
    queryset = Autore.objects.prefetch_related("libri")
    serializer_class = AutoreSerializer
    search_fields = ["nome", "cognome", "nazionalita"]
    ordering_fields = ["cognome", "nome"]


class GenereViewSet(viewsets.ModelViewSet):
    queryset = Genere.objects.all()
    serializer_class = GenereSerializer
    search_fields = ["nome"]


class LibroViewSet(viewsets.ModelViewSet):
    queryset = Libro.objects.select_related("autore").prefetch_related(
        "generi", "copie__prestiti"
    )
    serializer_class = LibroSerializer
    search_fields = ["titolo", "isbn", "autore__cognome"]
    ordering_fields = ["titolo", "anno_pubblicazione"]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return LibroDetailSerializer
        return LibroSerializer

    @action(detail=False, methods=["get"])
    def disponibili(self, request):
        libri = [libro for libro in self.get_queryset() if libro.disponibile]
        serializer = self.get_serializer(libri, many=True)
        return Response(serializer.data)


class CopiaViewSet(viewsets.ModelViewSet):
    queryset = Copia.objects.select_related("libro").prefetch_related("prestiti")
    serializer_class = CopiaSerializer
    search_fields = ["codice_inventario", "libro__titolo"]


class PrestitoViewSet(viewsets.ModelViewSet):
    queryset = Prestito.objects.select_related("copia__libro", "utente")
    serializer_class = PrestitoSerializer
    search_fields = ["copia__codice_inventario", "utente__username"]

    def perform_create(self, serializer):
        serializer.save(utente=self.request.user)

    @action(detail=False, methods=["get"])
    def attivi(self, request):
        prestiti = self.get_queryset().filter(data_restituzione__isnull=True)
        serializer = self.get_serializer(prestiti, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def restituisci(self, request, pk=None):
        prestito = self.get_object()
        if not prestito.attivo:
            return Response(
                {"errore": "Questo prestito è già stato restituito."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        prestito.data_restituzione = timezone.localdate()
        prestito.save()
        return Response(self.get_serializer(prestito).data)