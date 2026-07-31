from rest_framework import serializers

from .models import Autore, Copia, Genere, Libro, Prestito


class GenereSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genere
        fields = ["id", "nome"]


class AutoreSerializer(serializers.ModelSerializer):
    nome_completo = serializers.CharField(source="__str__", read_only=True)
    numero_libri = serializers.SerializerMethodField()

    class Meta:
        model = Autore
        fields = [
            "id", "nome", "cognome", "nazionalita",
            "nome_completo", "numero_libri",
        ]

    def get_numero_libri(self, obj):
        return obj.libri.count()


class CopiaSerializer(serializers.ModelSerializer):
    libro_titolo = serializers.CharField(source="libro.titolo", read_only=True)
    stato_display = serializers.CharField(
        source="get_stato_display", read_only=True
    )
    disponibile = serializers.BooleanField(read_only=True)

    class Meta:
        model = Copia
        fields = [
            "id", "libro", "libro_titolo", "codice_inventario",
            "stato", "stato_display", "disponibile",
        ]


class LibroSerializer(serializers.ModelSerializer):
    autore_dettaglio = AutoreSerializer(source="autore", read_only=True)
    generi_dettaglio = GenereSerializer(source="generi", many=True, read_only=True)
    copie_totali = serializers.SerializerMethodField()
    copie_disponibili = serializers.SerializerMethodField()
    disponibile = serializers.BooleanField(read_only=True)

    class Meta:
        model = Libro
        fields = [
            "id", "titolo", "isbn", "anno_pubblicazione", "descrizione",
            "autore", "autore_dettaglio", "generi", "generi_dettaglio",
            "copie_totali", "copie_disponibili", "disponibile",
        ]

    def get_copie_totali(self, obj):
        return obj.copie_totali()

    def get_copie_disponibili(self, obj):
        return obj.copie_disponibili()


class LibroDetailSerializer(LibroSerializer):
    copie = CopiaSerializer(many=True, read_only=True)

    class Meta(LibroSerializer.Meta):
        fields = LibroSerializer.Meta.fields + ["copie"]


class PrestitoSerializer(serializers.ModelSerializer):
    copia_codice = serializers.CharField(
        source="copia.codice_inventario", read_only=True
    )
    libro_titolo = serializers.CharField(
        source="copia.libro.titolo", read_only=True
    )
    utente_username = serializers.CharField(
        source="utente.username", read_only=True
    )
    attivo = serializers.BooleanField(read_only=True)
    in_ritardo = serializers.BooleanField(read_only=True)
    giorni_ritardo = serializers.IntegerField(read_only=True)

    class Meta:
        model = Prestito
        fields = [
            "id", "copia", "copia_codice", "libro_titolo",
            "utente", "utente_username",
            "data_prestito", "data_scadenza", "data_restituzione",
            "attivo", "in_ritardo", "giorni_ritardo",
        ]
        read_only_fields = ["data_scadenza", "utente"]

    def validate_copia(self, copia):
        if self.instance is None and not copia.disponibile:
            raise serializers.ValidationError(
                f"La copia {copia.codice_inventario} non è disponibile."
            )
        return copia