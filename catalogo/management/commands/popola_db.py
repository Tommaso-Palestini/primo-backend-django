from datetime import date

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from catalogo.models import Autore, Copia, Genere, Libro, Prestito

AUTORI = [
    ("Alighieri", "Dante", "Italiana"),
    ("De Cervantes", "Miguel", "Spagnola"),
    ("Dostoevskij", "Fëdor", "Russa"),
    ("Levi", "Primo", "Italiana"),
    ("Shakespeare", "William", "Inglese"),
]

GENERI = ["Poesia", "Romanzo", "Teatro", "Memorialistica", "Racconti"]

# (titolo, cognome autore, isbn, anno, generi, codici copie)
LIBRI = [
    ("La Divina Commedia", "Alighieri", "9788804123456", 1321,
     ["Poesia"], ["INV-001", "INV-002", "INV-003"]),
    ("Vita Nuova", "Alighieri", "9788804123463", 1294,
     ["Poesia"], ["INV-004"]),
    ("Don Chisciotte della Mancia", "De Cervantes", "9788817234567", 1605,
     ["Romanzo"], ["INV-005", "INV-006"]),
    ("Novelle esemplari", "De Cervantes", "9788817234574", 1613,
     ["Racconti"], ["INV-007"]),
    ("Delitto e castigo", "Dostoevskij", "9788806345678", 1866,
     ["Romanzo"], ["INV-008", "INV-009"]),
    ("I fratelli Karamazov", "Dostoevskij", "9788806345685", 1880,
     ["Romanzo"], ["INV-010"]),
    ("L'idiota", "Dostoevskij", "9788806345692", 1869,
     ["Romanzo"], ["INV-011", "INV-012"]),
    ("Se questo è un uomo", "Levi", "9788806456789", 1947,
     ["Memorialistica"], ["INV-013", "INV-014", "INV-015"]),
    ("La tregua", "Levi", "9788806456796", 1963,
     ["Memorialistica"], ["INV-016"]),
    ("Il sistema periodico", "Levi", "9788806456802", 1975,
     ["Racconti"], ["INV-017"]),
    ("Amleto", "Shakespeare", "9788811567890", 1603,
     ["Teatro"], ["INV-018", "INV-019"]),
    ("Macbeth", "Shakespeare", "9788811567906", 1623,
     ["Teatro"], ["INV-020"]),
    ("Romeo e Giulietta", "Shakespeare", "9788811567913", 1597,
     ["Teatro"], ["INV-021", "INV-022"]),
]

# (codice copia, data prestito, data restituzione)
PRESTITI = [
    ("INV-001", date(2026, 7, 25), None),
    ("INV-008", date(2026, 5, 20), None),
    ("INV-013", date(2026, 6, 1), date(2026, 6, 15)),
]


class Command(BaseCommand):
    help = "Popola il database con dati di esempio per la biblioteca"

    @transaction.atomic
    def handle(self, *args, **options):
        utente = get_user_model().objects.filter(is_superuser=True).first()
        if utente is None:
            self.stdout.write(
                self.style.ERROR(
                    "Nessun superuser trovato: esegui prima createsuperuser."
                )
            )
            return

        autori = {}
        for cognome, nome, nazionalita in AUTORI:
            autore, _ = Autore.objects.get_or_create(
                cognome=cognome,
                nome=nome,
                defaults={"nazionalita": nazionalita},
            )
            autori[cognome] = autore

        generi = {}
        for nome in GENERI:
            genere, _ = Genere.objects.get_or_create(nome=nome)
            generi[nome] = genere

        for titolo, cognome, isbn, anno, nomi_generi, codici in LIBRI:
            libro, _ = Libro.objects.get_or_create(
                isbn=isbn,
                defaults={
                    "titolo": titolo,
                    "autore": autori[cognome],
                    "anno_pubblicazione": anno,
                },
            )
            libro.generi.set([generi[n] for n in nomi_generi])

            for codice in codici:
                Copia.objects.get_or_create(
                    codice_inventario=codice,
                    defaults={"libro": libro},
                )

        # una copia fuori servizio, per testare la disponibilità
        Copia.objects.filter(codice_inventario="INV-020").update(
            stato=Copia.Stato.MANUTENZIONE
        )

        for codice, data_prestito, data_restituzione in PRESTITI:
            copia = Copia.objects.get(codice_inventario=codice)
            if Prestito.objects.filter(copia=copia).exists():
                continue
            Prestito.objects.create(
                copia=copia,
                utente=utente,
                data_prestito=data_prestito,
                data_restituzione=data_restituzione,
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Popolamento completato: {Autore.objects.count()} autori, "
                f"{Libro.objects.count()} libri, {Copia.objects.count()} copie, "
                f"{Prestito.objects.count()} prestiti."
            )
        )