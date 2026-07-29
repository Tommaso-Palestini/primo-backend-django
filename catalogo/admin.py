from django.contrib import admin

from .models import Autore, Copia, Genere, Libro, Prestito


class CopiaInline(admin.TabularInline):
    model = Copia
    extra = 1


@admin.register(Autore)
class AutoreAdmin(admin.ModelAdmin):
    list_display = ["cognome", "nome", "nazionalita", "numero_libri"]
    search_fields = ["cognome", "nome"]
    list_filter = ["nazionalita"]

    @admin.display(description="Libri in catalogo")
    def numero_libri(self, obj):
        return obj.libri.count()


@admin.register(Genere)
class GenereAdmin(admin.ModelAdmin):
    list_display = ["nome"]
    search_fields = ["nome"]


@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = [
        "titolo",
        "autore",
        "anno_pubblicazione",
        "totali",
        "disponibili",
    ]
    list_filter = ["generi", "anno_pubblicazione"]
    search_fields = ["titolo", "isbn", "autore__cognome"]
    filter_horizontal = ["generi"]
    autocomplete_fields = ["autore"]
    inlines = [CopiaInline]

    @admin.display(description="Copie totali")
    def totali(self, obj):
        return obj.copie_totali()

    @admin.display(description="Disponibili")
    def disponibili(self, obj):
        return obj.copie_disponibili()


@admin.register(Copia)
class CopiaAdmin(admin.ModelAdmin):
    list_display = ["codice_inventario", "libro", "stato", "is_disponibile"]
    list_filter = ["stato"]
    search_fields = ["codice_inventario", "libro__titolo"]
    autocomplete_fields = ["libro"]

    @admin.display(boolean=True, description="Disponibile")
    def is_disponibile(self, obj):
        return obj.disponibile


@admin.register(Prestito)
class PrestitoAdmin(admin.ModelAdmin):
    list_display = [
        "copia",
        "utente",
        "data_prestito",
        "data_scadenza",
        "data_restituzione",
        "is_in_ritardo",
    ]
    list_filter = ["data_prestito", "data_restituzione"]
    search_fields = ["copia__codice_inventario", "utente__username"]
    autocomplete_fields = ["copia", "utente"]
    date_hierarchy = "data_prestito"

    @admin.display(boolean=True, description="In ritardo")
    def is_in_ritardo(self, obj):
        return obj.in_ritardo