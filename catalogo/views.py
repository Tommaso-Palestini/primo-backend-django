from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render

from .models import Genere, Libro, Prestito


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
    context = {
        "libro": libro,
        "copie": libro.copie.all(),
    }
    return render(request, "catalogo/libro_detail.html", context)


def prestito_list(request):
    prestiti = (
        Prestito.objects.filter(data_restituzione__isnull=True)
        .select_related("copia__libro", "utente")
    )
    context = {"prestiti": prestiti}
    return render(request, "catalogo/prestito_list.html", context)


# ---------------------------------------------------------------- API REST

def serializza_libro(libro):
    """Trasforma un Libro in un dizionario serializzabile in JSON."""
    return {
        "id": libro.id,
        "titolo": libro.titolo,
        "isbn": libro.isbn,
        "anno_pubblicazione": libro.anno_pubblicazione,
        "autore": {
            "id": libro.autore.id,
            "nome": libro.autore.nome,
            "cognome": libro.autore.cognome,
        },
        "generi": [g.nome for g in libro.generi.all()],
        "copie_totali": libro.copie_totali(),
        "copie_disponibili": libro.copie_disponibili(),
        "disponibile": libro.disponibile,
    }


def api_libri(request):
    """GET /api/libri/ — elenco dei libri, con filtri opzionali."""
    if request.method != "GET":
        return JsonResponse(
            {"errore": "Metodo non consentito"}, status=405
        )

    libri = Libro.objects.select_related("autore").prefetch_related(
        "generi", "copie__prestiti"
    )

    query = request.GET.get("q", "").strip()
    if query:
        libri = libri.filter(
            Q(titolo__icontains=query) | Q(autore__cognome__icontains=query)
        )

    if request.GET.get("disponibili") == "true":
        libri = [libro for libro in libri if libro.disponibile]

    dati = [serializza_libro(libro) for libro in libri]
    return JsonResponse({"count": len(dati), "results": dati})


def api_libro_detail(request, pk):
    """GET /api/libri/<pk>/ — dettaglio di un singolo libro."""
    if request.method != "GET":
        return JsonResponse(
            {"errore": "Metodo non consentito"}, status=405
        )

    try:
        libro = Libro.objects.select_related("autore").prefetch_related(
            "generi", "copie__prestiti"
        ).get(pk=pk)
    except Libro.DoesNotExist:
        return JsonResponse(
            {"errore": f"Libro con id {pk} non trovato"}, status=404
        )

    dati = serializza_libro(libro)
    dati["copie"] = [
        {
            "codice_inventario": copia.codice_inventario,
            "stato": copia.get_stato_display(),
            "disponibile": copia.disponibile,
        }
        for copia in libro.copie.all()
    ]
    return JsonResponse(dati)


def api_prestiti_attivi(request):
    """GET /api/prestiti/ — prestiti non ancora restituiti."""
    if request.method != "GET":
        return JsonResponse(
            {"errore": "Metodo non consentito"}, status=405
        )

    prestiti = Prestito.objects.filter(
        data_restituzione__isnull=True
    ).select_related("copia__libro", "utente")

    dati = [
        {
            "id": p.id,
            "copia": p.copia.codice_inventario,
            "libro": p.copia.libro.titolo,
            "utente": p.utente.username,
            "data_prestito": p.data_prestito.isoformat(),
            "data_scadenza": p.data_scadenza.isoformat(),
            "in_ritardo": p.in_ritardo,
            "giorni_ritardo": p.giorni_ritardo,
        }
        for p in prestiti
    ]
    return JsonResponse({"count": len(dati), "results": dati})