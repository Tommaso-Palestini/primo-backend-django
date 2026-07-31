# Biblioteca — Backend Django

Backend per la gestione di una piccola biblioteca, sviluppato come project work del modulo
**UF12 — Sviluppo Backend: Python**.

L'applicazione permette di gestire il catalogo (autori, generi, libri), l'inventario fisico
(le singole copie presenti sugli scaffali) e i prestiti agli utenti, con il calcolo automatico
delle scadenze e il rilevamento dei ritardi.

Il progetto espone:

- un **pannello di amministrazione** Django personalizzato per la gestione quotidiana;
- una **API REST** realizzata con Django REST Framework (serializers, viewsets, router);
- un'**autenticazione token-based** per le operazioni di scrittura;
- alcune **pagine server-side** (catalogo, scheda libro, prestiti attivi) rese con template Django.

---

## Indice

- [Requisiti](#requisiti)
- [Installazione](#installazione)
- [Dati di esempio](#dati-di-esempio)
- [Struttura del progetto](#struttura-del-progetto)
- [Modello dei dati](#modello-dei-dati)
- [Autenticazione](#autenticazione)
- [API REST](#api-rest)
- [Pagine server-side](#pagine-server-side)
- [Pannello di amministrazione](#pannello-di-amministrazione)
- [Sviluppi futuri](#sviluppi-futuri)
- [Riferimenti](#riferimenti)

---

## Requisiti

- Python 3.12 o superiore
- pip
- Git

Il database predefinito è **SQLite**, incluso in Python: non serve installare né configurare
alcun server di database.

Le dipendenze Python sono elencate in `requirements.txt`:

- `Django` — framework web
- `djangorestframework` — API REST

---

## Installazione

I comandi seguenti sono per Linux e macOS. Le differenze per Windows sono indicate dove servono.

### 1. Clonare il repository

```bash
git clone git@github.com:Tommaso-Palestini/primo-backend-django.git
cd primo-backend-django
```

### 2. Creare e attivare l'ambiente virtuale

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Su Windows: `python -m venv .venv` seguito da `.venv\Scripts\activate`.

Il prompt del terminale deve ora iniziare con `(.venv)`. Se così non è, l'ambiente non è attivo
e i passi successivi installerebbero i pacchetti a livello di sistema.

### 3. Installare le dipendenze

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Creare il database

```bash
python manage.py migrate
```

Il comando crea il file `db.sqlite3` e tutte le tabelle, incluse quelle di autenticazione e
dei token.

### 5. Creare l'utente amministratore

```bash
python manage.py createsuperuser
```

Vengono richiesti username, email (facoltativa) e password. Queste credenziali servono sia per
accedere al pannello di amministrazione, sia per ottenere il token dell'API.

### 6. Popolare il database con i dati di esempio

```bash
python manage.py popola_db
```

Vedi la sezione [Dati di esempio](#dati-di-esempio) per il dettaglio di cosa viene inserito.

> Il comando va eseguito **dopo** `createsuperuser`, perché i prestiti di esempio vengono
> intestati al primo superuser presente nel database.

### 7. Avviare il server di sviluppo

```bash
python manage.py runserver
```

L'applicazione è raggiungibile su `http://127.0.0.1:8000/`.

| Indirizzo | Contenuto |
| --- | --- |
| `http://127.0.0.1:8000/` | Catalogo (pagina server-side) |
| `http://127.0.0.1:8000/prestiti/` | Prestiti attivi (pagina server-side) |
| `http://127.0.0.1:8000/admin/` | Pannello di amministrazione |
| `http://127.0.0.1:8000/api/` | API REST navigabile |

---

## Dati di esempio

Il comando `popola_db` è un *management command* personalizzato
(`catalogo/management/commands/popola_db.py`) che inserisce un set di dati coerente per provare
subito l'applicazione:

- **5 autori** — Dante Alighieri, Miguel de Cervantes, Fëdor Dostoevskij, Primo Levi,
  William Shakespeare
- **5 generi** — Poesia, Romanzo, Teatro, Memorialistica, Racconti
- **13 libri** con ISBN, anno di pubblicazione e generi associati
- **22 copie** fisiche, con codice di inventario progressivo (`INV-001` … `INV-022`)
- **3 prestiti** che coprono i casi rilevanti:
  - un prestito in corso e nei termini;
  - un prestito **scaduto**, per verificare il calcolo del ritardo;
  - un prestito **già restituito**, che rende la copia nuovamente disponibile

Una copia (`INV-020`, unica copia del *Macbeth*) viene impostata in stato *manutenzione*, così da
verificare che il libro risulti correttamente **non disponibile** pur avendo una copia a catalogo.

Il comando è **idempotente**: usa `get_or_create`, quindi può essere eseguito più volte senza
duplicare i dati. È inoltre avvolto in una transazione atomica.

> Gli ISBN sono verosimili nel formato ma **inventati**: si tratta di dati di test.

---

## Struttura del progetto

```
.
├── config/                 # configurazione del progetto Django
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── catalogo/               # applicazione principale
│   ├── models.py           # Autore, Genere, Libro, Copia, Prestito
│   ├── admin.py            # configurazione del pannello di amministrazione
│   ├── serializers.py      # serializers DRF
│   ├── views.py            # viste server-side + viewsets DRF
│   ├── urls.py             # rotte SSR e router dell'API
│   ├── migrations/
│   ├── management/
│   │   └── commands/
│   │       └── popola_db.py
│   └── templates/
│       └── catalogo/
│           ├── base.html
│           ├── libro_list.html
│           ├── libro_detail.html
│           └── prestito_list.html
├── manage.py
├── requirements.txt
└── README.md
```

Il database `db.sqlite3` e la cartella `.venv/` **non** sono versionati: vengono ricreati in
locale seguendo le istruzioni di installazione.

---

## Modello dei dati

```mermaid
erDiagram
    AUTORE ||--o{ LIBRO : scrive
    GENERE }o--o{ LIBRO : classifica
    LIBRO ||--o{ COPIA : "ha copie"
    COPIA ||--o{ PRESTITO : "è oggetto di"
    USER ||--o{ PRESTITO : "riceve"

    AUTORE {
        int id PK
        string nome
        string cognome
        string nazionalita
    }
    GENERE {
        int id PK
        string nome UK
    }
    LIBRO {
        int id PK
        string titolo
        int autore_id FK
        string isbn UK
        int anno_pubblicazione
        text descrizione
    }
    COPIA {
        int id PK
        int libro_id FK
        string codice_inventario UK
        string stato
    }
    PRESTITO {
        int id PK
        int copia_id FK
        int utente_id FK
        date data_prestito
        date data_scadenza
        date data_restituzione
    }
```

### La distinzione tra `Libro` e `Copia`

È la scelta di modellazione centrale del progetto. Un **`Libro`** è l'opera intellettuale
(titolo, autore, ISBN); una **`Copia`** è l'oggetto fisico presente in biblioteca, identificato
da un codice di inventario.

La biblioteca può possedere più copie della stessa opera, e un prestito riguarda sempre una
copia specifica, non il libro in astratto. Senza questa separazione non sarebbe possibile
gestire correttamente la disponibilità.

### Relazioni

| Relazione | Tipo | Comportamento alla cancellazione |
| --- | --- | --- |
| `Libro` → `Autore` | ForeignKey (molti a uno) | `PROTECT` — non si può eliminare un autore con libri a catalogo |
| `Libro` ↔ `Genere` | ManyToMany | — |
| `Copia` → `Libro` | ForeignKey (molti a uno) | `CASCADE` — eliminando il libro spariscono le sue copie |
| `Prestito` → `Copia` | ForeignKey (molti a uno) | `PROTECT` — lo storico dei prestiti non va perso |
| `Prestito` → `User` | ForeignKey (molti a uno) | `PROTECT` — idem |

La differenziazione di `on_delete` è deliberata: `CASCADE` solo dove l'entità figlia non ha
significato senza la padre, `PROTECT` ovunque la cancellazione comporterebbe perdita di dati
storici.

### Logica di dominio

La logica di business risiede nei modelli, non nelle viste, così da essere disponibile in modo
uniforme all'API, al pannello di amministrazione e ai template.

| Modello | Attributo / metodo | Descrizione |
| --- | --- | --- |
| `Libro` | `copie_totali()` | numero di copie possedute |
| `Libro` | `copie_disponibili()` | copie effettivamente prestabili |
| `Libro` | `disponibile` | `True` se almeno una copia è disponibile |
| `Copia` | `in_prestito` | `True` se esiste un prestito non ancora chiuso |
| `Copia` | `disponibile` | `True` se in buono stato **e** non in prestito |
| `Prestito` | `attivo` | `True` finché manca la data di restituzione |
| `Prestito` | `in_ritardo` | `True` se attivo e oltre la scadenza |
| `Prestito` | `giorni_ritardo` | giorni di ritardo accumulati |

Il metodo `save()` di `Prestito` calcola automaticamente la data di scadenza a **30 giorni**
dalla data di prestito, se non specificata. La durata è definita dalla costante
`Prestito.DURATA_GIORNI`.

---

## Autenticazione

L'API usa l'autenticazione **token-based** di Django REST Framework
(`rest_framework.authtoken`), affiancata all'autenticazione di sessione per comodità durante lo
sviluppo tramite l'interfaccia navigabile.

La policy di accesso predefinita è `IsAuthenticatedOrReadOnly`:

- le operazioni di **lettura** (`GET`) sono libere — il catalogo è pubblico;
- le operazioni di **scrittura** (`POST`, `PUT`, `PATCH`, `DELETE`) richiedono un token valido.

### Ottenere un token

Via API, con le credenziali del proprio utente:

```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
  -d "username=<USERNAME>&password=<PASSWORD>"
```

Risposta:

```json
{"token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"}
```

In alternativa, da riga di comando:

```bash
python manage.py drf_create_token <USERNAME>
```

### Usare il token

Il token va inviato nell'header `Authorization`, preceduto dalla parola chiave `Token`:

```bash
curl -X POST http://127.0.0.1:8000/api/generi/ \
  -H "Authorization: Token <IL_TUO_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"nome": "Avventura"}'
```

Senza token, la stessa richiesta restituisce `401 Unauthorized`.

---

## API REST

Realizzata con Django REST Framework: `ModelSerializer` per la serializzazione,
`ModelViewSet` per le viste e `DefaultRouter` per la generazione automatica delle rotte.

Radice dell'API: `http://127.0.0.1:8000/api/` — accessibile da browser grazie all'interfaccia
navigabile di DRF.

### Endpoint

| Metodo | Endpoint | Descrizione | Auth |
| --- | --- | --- | --- |
| `GET` | `/api/autori/` | Elenco autori | no |
| `POST` | `/api/autori/` | Crea autore | sì |
| `GET` | `/api/autori/{id}/` | Dettaglio autore | no |
| `PUT` `PATCH` | `/api/autori/{id}/` | Modifica autore | sì |
| `DELETE` | `/api/autori/{id}/` | Elimina autore | sì |
| `GET` | `/api/generi/` | Elenco generi | no |
| `GET` | `/api/libri/` | Elenco libri | no |
| `GET` | `/api/libri/{id}/` | Dettaglio libro, con l'elenco delle copie | no |
| `GET` | `/api/libri/disponibili/` | Solo i libri con almeno una copia disponibile | no |
| `GET` | `/api/copie/` | Elenco copie | no |
| `GET` | `/api/prestiti/` | Elenco prestiti | no |
| `POST` | `/api/prestiti/` | Registra un prestito | sì |
| `GET` | `/api/prestiti/attivi/` | Solo i prestiti non ancora restituiti | no |
| `POST` | `/api/prestiti/{id}/restituisci/` | Registra la restituzione | sì |

Le rotte CRUD standard (`list`, `create`, `retrieve`, `update`, `destroy`) sono generate dal
router; `disponibili`, `attivi` e `restituisci` sono azioni personalizzate definite con il
decoratore `@action`.

### Ricerca, ordinamento e paginazione

Tutti gli elenchi supportano:

- **ricerca** — `?search=<termine>`, sui campi rilevanti di ciascuna risorsa
- **ordinamento** — `?ordering=<campo>`, con `-` davanti per l'ordine discendente
- **paginazione** — `?page=<n>`, 20 elementi per pagina

Esempi:

```bash
curl "http://127.0.0.1:8000/api/libri/?search=dostoevskij"
curl "http://127.0.0.1:8000/api/libri/?ordering=-anno_pubblicazione"
curl "http://127.0.0.1:8000/api/libri/?search=levi&ordering=titolo"
```

### Esempio di risposta

`GET /api/libri/5/`

```json
{
  "id": 5,
  "titolo": "Delitto e castigo",
  "isbn": "9788806345678",
  "anno_pubblicazione": 1866,
  "descrizione": "",
  "autore": 3,
  "autore_dettaglio": {
    "id": 3,
    "nome": "Fëdor",
    "cognome": "Dostoevskij",
    "nazionalita": "Russa",
    "nome_completo": "Dostoevskij Fëdor",
    "numero_libri": 3
  },
  "generi": [2],
  "generi_dettaglio": [{"id": 2, "nome": "Romanzo"}],
  "copie_totali": 2,
  "copie_disponibili": 1,
  "disponibile": true,
  "copie": [
    {
      "id": 8,
      "libro": 5,
      "libro_titolo": "Delitto e castigo",
      "codice_inventario": "INV-008",
      "stato": "BUONO",
      "stato_display": "Buono stato",
      "disponibile": false
    },
    {
      "id": 9,
      "libro": 5,
      "libro_titolo": "Delitto e castigo",
      "codice_inventario": "INV-009",
      "stato": "BUONO",
      "stato_display": "Buono stato",
      "disponibile": true
    }
  ]
}
```

### Regole applicate dall'API

- alla creazione di un prestito, il serializer verifica che la copia sia **effettivamente
  disponibile**: in caso contrario risponde `400 Bad Request` con il messaggio di errore;
- il prestito viene sempre intestato all'**utente autenticato**, non a un utente arbitrario
  indicato nella richiesta;
- la data di scadenza è calcolata dal server e non è modificabile dal client;
- `restituisci` su un prestito già chiuso risponde `400 Bad Request`.

---

## Pagine server-side

Oltre all'API, il progetto include alcune pagine rese lato server con il template engine di
Django, come previsto (facoltativamente) dalle specifiche.

| Rotta | Pagina |
| --- | --- |
| `/` | Catalogo, con ricerca testuale e filtro per genere |
| `/libri/<id>/` | Scheda del libro con l'elenco delle copie e il relativo stato |
| `/prestiti/` | Prestiti attivi, con evidenziazione di quelli in ritardo |

I template usano l'ereditarietà (`base.html` + `{% block %}`) e la risoluzione dinamica degli URL
tramite `{% url %}`, evitando percorsi scritti a mano. L'impaginazione si appoggia a Bootstrap 5
via CDN.

Le query delle viste usano `select_related` e `prefetch_related` per evitare il problema
**N+1**: senza, il rendering del catalogo genererebbe una query per ciascun libro.

---

## Pannello di amministrazione

Raggiungibile su `/admin/`, con le credenziali del superuser. Tutti i modelli sono registrati e
la configurazione è personalizzata:

- **colonne calcolate** in elenco — numero di libri per autore, copie totali e disponibili per
  libro, indicatore di ritardo per i prestiti; sono chiamate ai metodi dei modelli, non
  ricalcoli duplicati;
- **filtri laterali** per genere, anno di pubblicazione, stato delle copie e date dei prestiti;
- **ricerca** su titolo, ISBN, cognome dell'autore e codice di inventario;
- **inline** delle copie nella pagina del libro, per gestire l'inventario senza cambiare sezione;
- **autocomplete** sulle chiavi esterne, al posto dei menu a tendina;
- **navigazione per data** sui prestiti;
- indicatori **booleani grafici** al posto di `True` / `False`.

L'interfaccia è in italiano (`LANGUAGE_CODE = "it-it"`, `TIME_ZONE = "Europe/Rome"`).

---

## Sviluppi futuri

Funzionalità non incluse nella consegna, ma naturali per un'evoluzione del progetto:

- **Prenotazioni** — coda di attesa sui libri con tutte le copie in prestito, con notifica alla
  restituzione.
- **Rinnovo del prestito** — endpoint per estendere la scadenza, con un limite al numero di
  rinnovi consentiti e blocco in presenza di prenotazioni.
- **Limite di prestiti per utente** — validazione che impedisca di superare un numero massimo di
  prestiti attivi contemporanei.
- **Gestione delle sanzioni** — calcolo di una penale proporzionale ai giorni di ritardo e
  sospensione temporanea dell'utente.
- **Profilo utente esteso** — modello collegato a `User` con tessera, recapiti e storico, sfruttando
  `django-localflavor` per i campi italiani (CAP, provincia, codice fiscale).
- **Notifiche via email** — promemoria automatico in prossimità della scadenza, tramite task
  pianificati.
- **Permessi differenziati** — separazione dei ruoli bibliotecario e utente, con permessi granulari
  al posto dell'attuale `IsAuthenticatedOrReadOnly`.
- **Arricchimento del catalogo da servizi esterni** — recupero di copertine e metadati tramite le
  API di Open Library o Google Books a partire dall'ISBN.
- **Ottimizzazione della disponibilità** — attualmente `copie_disponibili` è calcolata in Python;
  su cataloghi ampi andrebbe riscritta come annotazione SQL (`Count` con `filter`) per ridurre il
  carico sul database.
- **Test automatici** — copertura dei modelli (calcolo scadenze e ritardi) e degli endpoint
  dell'API.
- **Passaggio a PostgreSQL** e containerizzazione con Docker per l'ambiente di produzione.
- **Documentazione OpenAPI** generata automaticamente con `drf-spectacular`.

---

## Riferimenti

### Django

- [Documentazione ufficiale Django](https://docs.djangoproject.com/en/6.0/)
- [Tutorial ufficiale, parti 1–4](https://docs.djangoproject.com/en/6.0/intro/tutorial01/) — modelli, admin, viste, template e form
- [Riferimento dei campi dei modelli](https://docs.djangoproject.com/en/6.0/ref/models/fields/)
- [Come effettuare query](https://docs.djangoproject.com/en/6.0/topics/db/queries/) — utile per capire `select_related` e `prefetch_related`
- [Management command personalizzati](https://docs.djangoproject.com/en/6.0/howto/custom-management-commands/)
- [Database supportati](https://docs.djangoproject.com/en/6.0/ref/databases/)

### Django REST Framework

- [Documentazione ufficiale DRF](https://www.django-rest-framework.org/)
- [Serializers](https://www.django-rest-framework.org/api-guide/serializers/)
- [ViewSets](https://www.django-rest-framework.org/api-guide/viewsets/)
- [Routers](https://www.django-rest-framework.org/api-guide/routers/)
- [Autenticazione](https://www.django-rest-framework.org/api-guide/authentication/#tokenauthentication)
- [Permessi](https://www.django-rest-framework.org/api-guide/permissions/)

### API REST e HTTP

- [Cos'è una API REST](https://mannhowie.com/rest-api)
- [Specifica OpenAPI](https://www.openapis.org/)
- [Codici di stato HTTP — MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)
- [Header HTTP — MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers)

### Ambiente Python

- [Ambienti virtuali — guida di Sebastián Ramírez](https://fastapi.tiangolo.com/virtual-environments/)
- [Python Package Index](https://pypi.org/)
- [Generatore di .gitignore](https://www.toptal.com/developers/gitignore)

### Strumenti utili

- [Django Packages](https://djangopackages.org/) — catalogo delle librerie di terze parti
- [Django Debug Toolbar](https://github.com/django-commons/django-debug-toolbar)
- [django-localflavor](https://django-localflavor.readthedocs.io/en/latest/) — campi specifici per paese
- [Bootstrap 5](https://getbootstrap.com/)

---

## Note

Progetto sviluppato a scopo didattico. La configurazione è pensata per l'ambiente di sviluppo:
prima di un eventuale utilizzo reale sarebbe necessario impostare `DEBUG = False`, spostare la
`SECRET_KEY` in una variabile d'ambiente, configurare `ALLOWED_HOSTS` e passare a un database
adeguato alla produzione.
