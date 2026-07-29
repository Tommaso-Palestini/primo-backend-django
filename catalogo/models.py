from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class Autore(models.Model):
    nome = models.CharField(max_length=100)
    cognome = models.CharField(max_length=100)
    nazionalita = models.CharField(max_length=60, blank=True)

    class Meta:
        verbose_name = "Autore"
        verbose_name_plural = "Autori"
        ordering = ["cognome", "nome"]

    def __str__(self):
        return f"{self.cognome} {self.nome}"


class Genere(models.Model):
    nome = models.CharField(max_length=60, unique=True)

    class Meta:
        verbose_name = "Genere"
        verbose_name_plural = "Generi"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Libro(models.Model):
    titolo = models.CharField(max_length=200)
    autore = models.ForeignKey(
        Autore,
        on_delete=models.PROTECT,
        related_name="libri",
    )
    generi = models.ManyToManyField(Genere, related_name="libri", blank=True)
    isbn = models.CharField("ISBN", max_length=13, unique=True)
    anno_pubblicazione = models.PositiveIntegerField()
    descrizione = models.TextField(blank=True)

    class Meta:
        verbose_name = "Libro"
        verbose_name_plural = "Libri"
        ordering = ["titolo"]

    def __str__(self):
        return f"{self.titolo} ({self.anno_pubblicazione})"

    def copie_totali(self):
        return self.copie.count()

    def copie_disponibili(self):
        return sum(1 for copia in self.copie.all() if copia.disponibile)

    @property
    def disponibile(self):
        return self.copie_disponibili() > 0


class Copia(models.Model):
    class Stato(models.TextChoices):
        BUONO = "BUONO", "Buono stato"
        MANUTENZIONE = "MANUT", "In manutenzione"
        SMARRITA = "SMARR", "Smarrita"

    libro = models.ForeignKey(
        Libro,
        on_delete=models.CASCADE,
        related_name="copie",
    )
    codice_inventario = models.CharField(max_length=20, unique=True)
    stato = models.CharField(
        max_length=10,
        choices=Stato.choices,
        default=Stato.BUONO,
    )

    class Meta:
        verbose_name = "Copia"
        verbose_name_plural = "Copie"
        ordering = ["codice_inventario"]

    def __str__(self):
        return f"{self.codice_inventario} - {self.libro.titolo}"

    @property
    def in_prestito(self):
        return self.prestiti.filter(data_restituzione__isnull=True).exists()

    @property
    def disponibile(self):
        return self.stato == self.Stato.BUONO and not self.in_prestito


class Prestito(models.Model):
    DURATA_GIORNI = 30

    copia = models.ForeignKey(
        Copia,
        on_delete=models.PROTECT,
        related_name="prestiti",
    )
    utente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="prestiti",
    )
    data_prestito = models.DateField(default=timezone.localdate)
    data_scadenza = models.DateField(blank=True)
    data_restituzione = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "Prestito"
        verbose_name_plural = "Prestiti"
        ordering = ["-data_prestito"]

    def __str__(self):
        stato = "restituito" if self.data_restituzione else "in corso"
        return f"{self.copia.codice_inventario} → {self.utente} ({stato})"

    def save(self, *args, **kwargs):
        if not self.data_scadenza:
            self.data_scadenza = self.data_prestito + timedelta(
                days=self.DURATA_GIORNI
            )
        super().save(*args, **kwargs)

    @property
    def attivo(self):
        return self.data_restituzione is None

    @property
    def in_ritardo(self):
        return self.attivo and timezone.localdate() > self.data_scadenza

    @property
    def giorni_ritardo(self):
        if not self.in_ritardo:
            return 0
        return (timezone.localdate() - self.data_scadenza).days