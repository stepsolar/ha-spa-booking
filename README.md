<p align="center"><img src="docs/anteprime/logo.png" width="128" alt="Spa Booking"></p>

<h1 align="center">Spa Booking</h1>

<p align="center"><b>La spa dell'hotel in Home Assistant</b>: agenda, prenotazioni, operatori,
clienti, voucher, WhatsApp e Telegram, modulo per il sito e shop online, in una sola card.</p>

<p align="center">Versione <b>3.1.0</b> · <a href="docs/GUIDA.md"><b>Guida completa con le immagini</b></a></p>

![Agenda](docs/anteprime/v3/v3-01-agenda.png)

## Cosa fa

| | |
|---|---|
| ![Scheda appuntamento](docs/anteprime/v3/v3-04-dettaglio.png) | **Agenda** in tre viste (Timeline per operatrice e categoria, Elenco, Mese), settimana con il riempimento dei giorni, pillole per in sala, da confermare e da incassare, stampa della giornata. **Scheda dell'appuntamento** con entrata e uscita (anche di gruppo), conto e incassi, conferma, promemoria, acconto, recensione e storico modifiche. |
| ![Nuovo appuntamento](docs/anteprime/v3/v3-05-nuovo.png) | **Nuovo appuntamento a passi** per una o più persone, ognuna con i suoi trattamenti, orari, operatrice e accessori; pacchetti dello shop, voucher, partner e sconti. Controlli su operatrici occupate, pause, chiusure, regole delle categorie e **categorie che non si accavallano**. Un solo codice per prenotazione di gruppo. |
| ![Richieste](docs/anteprime/v3/v3-07-lista.png) | **Richieste** dal sito e dal banco: conferma in un tocco con la scelta dell'operatrice, proposta di un'altra data con trattamenti alternativi, conferma di ricezione su WhatsApp. |
| ![WhatsApp](docs/anteprime/v3/v3-13-whatsapp.png) | **WhatsApp integrato** (si collega da solo al numero dell'hotel) e **bot Telegram integrato**: offerte agli operatori con SI/NO e passaggio automatico alla successiva libera, conferme, promemoria, acconti, annullamenti, recensioni, report; tutte le chat dentro la card. |
| ![Voucher](docs/anteprime/v3/v3-12-voucher.png) | **Voucher regalo e gift card** firmati con il PIN, usati come pagamento con credito residuo; **voucher dallo shop WooCommerce** importati da soli e riscattati sul sito all'entrata. |
| ![Scheda cliente](docs/anteprime/v3/v3-10-scheda-cliente.png) | **Clienti** riconosciuti dal telefono, **punti fedeltà** e voucher fedeltà automatici o a mano, **partner** con link personale, sconto ai loro ospiti, punti e premi, campagne email. |
| ![Promo](docs/anteprime/v3/v3-19-promo.png) | **Promo WhatsApp** da modelli pronti (Natale, San Valentino, Black Friday…), programmate o ricorrenti, anche con un pacchetto dello shop. |
| ![Impostazioni](docs/anteprime/v3/v3-21-impostazioni.png) | **Ruoli** (Massaggiatrice, Reception, Manager, Amministratore) controllati anche dal server, utenti creati dalla card e **tablet della reception con PIN**; IVA e dati di fatturazione; email con Google o SMTP; backup automatico su Google Drive; aggiornamenti dalla card. |

Il **modulo per il sito** (italiano, inglese, tedesco) propone solo gli
orari liberi, i pacchetti dello shop e lo sconto partner, e si aggiorna da
solo con Spa Booking.

| | | |
|---|---|---|
| ![Modulo del sito](docs/anteprime/30-sito-f1-quando.png) | ![Telefono](docs/anteprime/v3/v3-22-telefono-agenda.png) | ![Tema scuro](docs/anteprime/v3/v3-24-scuro.png) |

## Installazione

### HACS (consigliato)
1. HACS → Integrazioni → tre puntini → *Repository personalizzati* →
   `https://github.com/stepsolar/ha-spa-booking`, categoria *Integration*.
2. Installa **Spa Booking** e riavvia Home Assistant.
3. Impostazioni → Dispositivi e servizi → Aggiungi integrazione → *Spa Booking*.

### Manuale
Copia `custom_components/spa_booking/` in `/config/custom_components/` e
riavvia. La card e il modulo del sito sono inclusi nella cartella
`frontend/`: non serve copiare altro.

La card di gestione viene caricata automaticamente in ogni dashboard; è
disponibile anche come pagina a sé su `/spa_booking`.

## WhatsApp e Telegram

**WhatsApp** — Configurazione › Notifiche › Collegamenti › **Collega
WhatsApp**, poi dal telefono dell'hotel: WhatsApp › Dispositivi collegati ›
Collega un dispositivo e inquadra il QR (oppure *Ottieni codice* con il
numero). Non è un canale ufficiale di WhatsApp: il telefono deve restare con
WhatsApp installato e connettersi almeno ogni 14 giorni. Funziona su
processori Intel/AMD a 64 bit (mini PC, NUC, macchine virtuali).

**WhatsApp di Gestione Hotel** (3.25) — se il numero dell'hotel è già
collegato in Gestione Hotel, in Configurazione › WhatsApp scegli *WhatsApp
di Gestione Hotel*, scrivi l'indirizzo di Gestione Hotel (sullo stesso
server: `http://127.0.0.1:8000`) e incolla la chiave creata in Gestione
Hotel › Comunicazioni › Collega WhatsApp › Spa Booking.

**Telegram** — su Telegram crea un bot con **@BotFather** (`/newbot`),
incolla il token in Collegamenti e premi **Salva e collega**. Ogni operatore
scrive `/start` al bot e riceve il codice della sua chat da inserire nella
sua scheda. Non serve l'integrazione Telegram di Home Assistant (se usa lo
stesso bot, va rimossa).

## Modulo per il sito web

Nella card: Configurazione › Impostazioni › Sito web. Attiva il sito, poi
premi **Copia codice per il sito** e incolla il codice in un blocco «HTML
personalizzato» di WordPress. Il codice ha già il token ed è di due righe:

```html
<div id="spa-booking"></div>
<script src="https://IL-TUO-HOME-ASSISTANT/api/spa_booking/public/form.js" data-token="..." async></script>
```

Il modulo arriva da Home Assistant: quando aggiorni Spa Booking il sito
mostra subito la nuova versione e WordPress non si tocca più. Il modulo è a
4 passi:
1. data, persone e voucher;
2. trattamenti e orari per persona;
3. dati dell'ospite;
4. riepilogo.

È in italiano, inglese e tedesco: la lingua si sceglie da sola dal browser
dell'ospite, oppure con i pulsanti IT, EN e DE. Facoltativi sul tag
`<script>`:
- `data-lang` fissa la lingua;
- `data-accent` imposta il colore;
- `data-target` indica il riquadro dove mettere il modulo.

Prezzi, colore e indirizzo pubblico si impostano nella stessa sezione. Il
«Codice completo (vecchio)» resta disponibile per i siti che non possono
caricare uno script da un altro indirizzo.

## Sviluppo

```bash
pip install homeassistant pytest ruff
ruff check --select F,E9,B,ASYNC custom_components tests
python -m pytest tests
node tests/frontend/form_test.js custom_components/spa_booking/frontend/spa-booking-form.txt
node tests/frontend/card_request_test.js custom_components/spa_booking/frontend/spa-booking-card.js
node tests/frontend/card_spa_test.js custom_components/spa_booking/frontend/spa-booking-card.js
node tests/frontend/card_whatsapp_test.js custom_components/spa_booking/frontend/spa-booking-card.js
node tests/frontend/card_login_test.js custom_components/spa_booking/frontend/spa-booking-card.js
cd bridge && go test ./...   # programma WhatsApp integrato (Go 1.26+)
```

La CI (`.github/workflows/ci.yml`) esegue lint, test, controllo della card,
hassfest e validazione HACS a ogni push e pull request. Lavora su un branch e
apri una pull request: `main` resta sempre installabile.

## Changelog

- **v3.41.0** — (serve il riavvio di Home Assistant)
  - **Invia annullamento** sugli appuntamenti annullati, nel dettaglio e
    nella lista «Annullati». Si apre un popup come quello dell'annullamento:
    avvisare l'ospite (sì/no), avvisare le massaggiatrici (sì/no), tutta la
    prenotazione o solo questo appuntamento, e il motivo. L'appuntamento
    ricorda quando è partito, e il pulsante diventa «Reinvia annullamento».

- **v3.40.0** — (basta ricaricare la pagina)
  - **Richieste in Agenda**: accanto a Timeline · Elenco · Mese c'è il
    pulsante **Richieste**, con il numero delle richieste da confermare. Apre
    Nuovo › Lista richieste.

- **v3.39.1** — (serve il riavvio di Home Assistant)
  - **Conferma dei massaggi di un gruppo**: in Modifica gruppo, «copia dalla
    prima persona» copiava anche l'identificativo dell'appuntamento. Così
    tutte le persone venivano salvate con lo stesso codice interno, e la
    «Conferma» della reception e le risposte delle massaggiatrici su WhatsApp
    finivano sull'appuntamento di un'altra persona («Non c'è una offerta in
    attesa di conferma»). Ora ogni persona tiene il suo appuntamento, e al
    riavvio gli appuntamenti con il codice doppio ne ricevono uno nuovo (nello
    storico: «Corretta · Identificativo»).

- **v3.39.0** — (basta ricaricare la pagina)
  - **PDF dell'abbonamento**: **Anteprima PDF** nel riepilogo del nuovo
    abbonamento, e **PDF** in ogni abbonamento, da vedere, scaricare o inviare.
    Il PDF ha titolari, validità, trattamenti con ingressi usati e rimasti, e
    condizioni. Alla creazione (con «Invialo subito») e con **Invia**, su
    WhatsApp arriva il messaggio e anche il PDF, a ogni titolare che ha un
    telefono.

- **v3.38.0** — (serve il riavvio di Home Assistant)
  - **Riepilogo del nuovo abbonamento**: a destra del modulo ci sono il totale
    di ogni trattamento (ingressi × listino, × 2 per la coppia), il totale a
    listino e il **prezzo consigliato per 1 anno e per 2 anni**, con il
    risparmio. Il pulsante **Usa** scrive il prezzo. Se scrivi tu un prezzo,
    il riepilogo mostra lo sconto reale. Gli sconti consigliati (20% e 10%) si
    cambiano in Notifiche › Abbonamento venduto.

- **v3.37.0** — (serve il riavvio di Home Assistant)
  - **Annullare un massaggio già iniziato o fatto**: compare un avviso
    («Attenzione: il massaggio … è già iniziato / è già stato fatto»), con tre
    scelte: avvisare l'ospite (di partenza no), avvisare le massaggiatrici
    (di partenza no) e **conteggiarlo alle massaggiatrici** come massaggio
    fatto (di partenza sì). Un massaggio conteggiato resta nel resoconto
    mensile anche se poi elimini l'appuntamento. Solo per i massaggi, non per
    l'ingresso Spa.
  - Anche per gli altri annullamenti ora si può scegliere se avvisare le
    massaggiatrici (prima partiva sempre il messaggio).

- **v3.36.2** — (basta ricaricare la pagina)
  - **Nuovo abbonamento: il PIN**: se mancava un dato (nome, telefono,
    trattamento), «Crea abbonamento» lo diceva solo in cima alla pagina, fuori
    vista, e il PIN non veniva chiesto. Ora il dato mancante compare accanto al
    pulsante, e una volta completato «Crea abbonamento» chiede il PIN.

- **v3.36.1** — (basta ricaricare la pagina)
  - **Agenzie e abbonamenti ora compaiono**: venivano salvati, ma la card non
    li leggeva quando caricava i dati, quindi le liste restavano vuote.
    Quelli già inseriti ricompaiono subito, senza doverli inserire di nuovo.

- **v3.36.0** — (serve il riavvio di Home Assistant)
  - **Agenzie** (Clienti › Agenzie): ogni agenzia ha logo, contatti, partita
    IVA e **commissione %**. **Scarica il modello** (CSV per Excel) e
    **Importa file** caricano una lista di agenzie senza doppioni.
    **Commissioni del mese** mostra, per ogni agenzia e in totale,
    appuntamenti, valore e commissione da riconoscere.
  - L'agenzia si sceglie in Nuovo › Cliente, oppure nel dettaglio
    dell'appuntamento, e vale per tutta la prenotazione. In **agenda**
    l'appuntamento mostra il **logo dell'agenzia** (o le sue iniziali) e il
    nome; il logo compare anche in Uscite, Prossimi arrivi e sul telefono.

- **v3.35.0** — (serve il riavvio di Home Assistant)
  - **Agenda a tutta larghezza sugli schermi grandi**: solo l'Agenda occupa
    tutta la larghezza. Le ore sono più larghe e si leggono i nomi interi.
    La striscia dei giorni mantiene la misura dei riquadri e ne mostra di più
    (da 9 a 14 giorni, secondo lo schermo). La colonna Uscite / Prossimi
    arrivi passa a 380 pixel. Si spegne in Configurazione › Agenda sugli
    schermi grandi. Sotto i 1400 pixel e sul telefono non cambia niente.

- **v3.34.1** — (basta ricaricare la pagina)
  - **Scheda Nuovo di nuovo visibile**: con la 3.34.0 la scheda Nuovo (e le
    altre schede con i sotto-menu a barra) restava vuota. Lo stile della barra
    degli ingressi degli abbonamenti usava lo stesso nome dei sotto-menu e li
    schiacciava a 6 pixel di altezza. Ora la barra ha un nome suo.

- **v3.34.0** — (serve il riavvio di Home Assistant)
  - **Abbonamenti**: voucher personali, non cedibili, con un numero di
    ingressi per uno o più trattamenti (es. 10 ingressi Spa + 5 massaggi),
    validi 1 o 2 anni o fino a una data, anche **di coppia** (due nomi, un
    ingresso per tutte e due). Si vendono da Voucher › Nuovo abbonamento,
    firmati con il PIN, e il titolare li riceve su WhatsApp.
  - Nel dettaglio di un appuntamento del titolare, **Usa ABB-…** lo fa pagare
    dall'abbonamento. L'ingresso si scala a **Registra entrata**, e il cliente
    riceve su WhatsApp quanti ne restano. Un appuntamento annullato non
    consuma niente. **Assente senza avviso** scala l'ingresso a chi non è
    venuto senza avvisare.
  - Nell'abbonamento: *Usa un ingresso* per chi arriva senza prenotazione, lo
    storico degli ingressi con *Annulla ingresso*, e un promemoria prima della
    scadenza se restano ingressi. I messaggi si modificano in Notifiche ›
    Abbonamenti.

- **v3.33.0** — (serve il riavvio di Home Assistant)
  - **Invia IBAN da ogni appuntamento** (solo reception): nel dettaglio di un
    appuntamento non saldato, il pulsante **Invia IBAN** manda al cliente su
    WhatsApp gli estremi per il bonifico. Parte con il **saldo** di tutta la
    prenotazione; si può scegliere l'acconto o un altro importo e correggere
    il testo prima dell'invio. La causale è pronta (nome, codice, giorno).
    L'appuntamento ricorda quando è partito e quanto. Il testo si modifica in
    Notifiche › Estremi bancari, con il campo facoltativo BIC/SWIFT.

- **v3.32.4** — (serve il riavvio di Home Assistant)
  - **Richiesta dallo shop all'ora libera più vicina**: se il cliente ha
    scritto un orario (es. «28 dicembre 18.00») ma a quell'ora non c'è posto,
    la richiesta che si crea da sola parte dall'ora libera più vicina di
    quello stesso giorno, anche se è prima. Controlla operatrici e posti
    come fa il sito. La nota dice che ora aveva scritto il cliente. Se quel
    giorno non c'è nessuna ora libera, la richiesta parte dall'apertura con
    «orario da definire», come prima.

- **v3.32.3** — (serve il riavvio di Home Assistant)
  - **Data d'arrivo scritta a parole**: nello shop il campo «Data d'arrivo» è
    libero e alcuni clienti scrivono «28 dicembre 18.00» invece di
    «28/12/2026». Spa Booking lo leggeva solo nel secondo modo, quindi il
    voucher restava senza data. Ora capisce anche il mese a parole, il giorno
    senza l'anno (il primo dopo l'ordine) e l'orario. Il voucher mostra
    «Data d'arrivo: 28/12/2026 ore 18:00», e la richiesta parte da
    quell'orario. Se non riesce a leggere la data, mostra il testo così come
    l'ha scritto il cliente. I voucher già arrivati si aggiornano alla
    prossima lettura dello shop.

- **v3.32.2** — (serve il riavvio di Home Assistant)
  - **Vocali che si ascoltano sul telefono**: prima arrivavano con il tasto
    play ma il telefono diceva «Questo audio non è disponibile a causa di un
    problema del file». Ora la registrazione è convertita come i vocali di
    WhatsApp (un canale a 16 kHz) e parte con la durata e le barre del
    vocale, che i telefoni richiedono. Programma WhatsApp integrato
    ricompilato.

- **v3.32.1** — (serve il riavvio di Home Assistant)
  - **Programma WhatsApp integrato aggiornato** (compilato da GitHub dai
    sorgenti di `bridge/`): i **vocali** arrivano come messaggi vocali di
    WhatsApp, con il tasto play, invece che come file «vocale.ogg», e
    **Elimina per tutti** funziona anche con WhatsApp integrato.

- **v3.32.0** — (serve il riavvio di Home Assistant)
  - **WhatsApp: incolla un'immagine** con Ctrl+V (uno screenshot del desktop,
    un'immagine copiata) nella casella del messaggio: diventa l'allegato.
  - **WhatsApp: messaggi vocali**: il tasto 🎤 registra con il microfono e
    invia un vocale (fino a 5 minuti). Con WAHA e con Gestione Hotel (0.89)
    arriva come vocale; la registrazione del browser è convertita in ogg/opus
    con ffmpeg. Con WhatsApp integrato arriva come file audio finché il suo
    programma non è ricompilato (nuovo comando `/send/voice`). I vocali si
    ascoltano nella chat con «Ascolta».

- **v3.31.2** — (serve il riavvio di Home Assistant)
  - **Aggiornamento più leggero**: il pacchetto che HACS scarica contiene solo
    l'integrazione (circa 9 MB invece di quasi 50): la guida con le sue
    immagini, i test, i sorgenti del programma WhatsApp e il plugin WordPress
    restano su GitHub. Con una linea lenta il download non si ferma più al 50%
    per tempo scaduto.

- **v3.31.1** — (serve il riavvio di Home Assistant)
  - **Voucher fedeltà**: i tasti hanno il loro nome (*Invia*, *Riscatta*,
    *Elimina*) e il nuovo **Invia** manda subito il voucher al cliente su
    WhatsApp (o per email). Un voucher segnato «riscattato» per errore si
    rimette valido con **Annulla riscatto** (non un codice newsletter già usato
    anche sullo shop).

- **v3.31.0** — (serve il riavvio di Home Assistant; plugin WordPress **1.9.0**)
  - **Promemoria delle richieste da confermare** (Notifiche › Reception): ai
    numeri di «WhatsApp avvisi dal sito» arriva un WhatsApp con il riepilogo
    della richiesta (codice, nome, telefono, giorno, persone, trattamenti,
    totale, note) e **entro quando rispondere**. Si scelgono il primo invio
    (minuti dopo l'arrivo), la ripetizione (ore), la scadenza (ore prima del
    giorno e dell'ora chiesti) e l'ultimo avviso; il testo è modificabile, con
    anteprima e prova. Dalle 8 alle 22; si ferma alla conferma. In Lista
    richieste: «Ricordata N volte».
  - **Data d'arrivo dallo shop**: il plugin 1.9.0 passa la *Data d'arrivo*
    scelta nell'ordine; compare nel voucher e, se c'è, Spa Booking crea da
    solo una **richiesta** per quel giorno con i dati di chi ha acquistato, i
    trattamenti del prodotto e il codice del voucher (etichetta «Shop
    online», orario da definire).

- **v3.30.0** — (serve il riavvio di Home Assistant)
  - **Lo shop lo legge un solo Spa Booking**: con due Spa Booking collegati
    (3.27) i voucher del sito, le persone del sito e le gift card li legge solo
    quello che manda i messaggi automatici; l'altro li riceve con il
    collegamento. Prima li leggevano tutti e due: ogni acquisto diventava due
    voucher con lo stesso codice, quattro schede cliente e punti e WhatsApp
    dati due volte. Da soli (per esempio quando resterà solo Gestione Hotel)
    lo shop lo legge sempre.
  - **Doppioni uniti da soli**: alla lettura dello shop, per ogni codice resta
    un voucher (quello già usato in una prenotazione, se c'è); le schede
    cliente doppie della stessa persona si uniscono, le prenotazioni passano
    alla scheda che resta e i punti dati due volte vanno via. Non succede
    finché l'altro Spa Booking ha una versione più vecchia della 3.30.
  - **Clienti senza telefono**: dal sito spesso arriva solo l'email; ora lo
    stesso nome con la stessa email è la stessa scheda.
  - **Prezzo dei voucher del sito**: applicato in una prenotazione, il voucher
    costa quanto pagato dal cliente, diviso fra i trattamenti in proporzione al
    listino (come i pacchetti); se il prodotto è un pacchetto, i suoi accessori
    risultano inclusi. I prezzi restano modificabili.

- **v3.29.0** — (serve il riavvio di Home Assistant)
  - **Due note su ogni prenotazione**: **Note per l'operatrice**, che le
    arrivano su WhatsApp con l'appuntamento (nuovo, assegnato, modificato,
    massaggi del giorno), e **Note reception (riservate)**, che non vengono
    mai inviate e che le operatrici collegate alla card non vedono. Ci sono in
    Nuovo appuntamento, Nuova richiesta, Modifica e nel dettaglio. Le note
    che c'erano diventano note reception; le «Note cliente» continuano ad
    arrivare all'operatrice. Se cambia solo la sua nota, l'operatrice riceve
    «Appuntamento modificato» con la nota nuova.
  - **Elimina per tutti** un messaggio WhatsApp inviato per errore: nella
    scheda WhatsApp e nelle chat delle schede, il cestino accanto ai messaggi
    inviati da Spa Booking (entro circa 2 giorni, il limite di WhatsApp). Al
    destinatario resta «Questo messaggio è stato eliminato»; in Spa Booking
    il messaggio resta barrato con chi l'ha eliminato e quando. Vale per i
    messaggi inviati da questa versione in poi, con WAHA e con il WhatsApp di
    Gestione Hotel (dalla 0.89). Con WhatsApp integrato serve il programma
    ricompilato da `bridge/` (comando `/revoke`): finché in `bin/` c'è quello
    di prima, Spa Booking risponde «il programma WhatsApp integrato va
    aggiornato».

- **v3.28.0** — (serve il riavvio di Home Assistant)
  - **Assistente IA**: `crea_prenotazione` accetta il **prezzo concordato**
    di ogni voce (`prezzo`, il listino resta) e `ospite_hotel` per segnare
    l'ospite dell'hotel. Nuovo strumento **`modifica_prenotazione`**
    (permesso *Spostare e annullare*): cambia data e ora, prezzo concordato,
    note e ospite dell'hotel di un appuntamento, con gli stessi controlli
    della reception; i campi non scritti restano come sono e di base non
    avvisa l'ospite. Serve a Gestione Hotel per i servizi spa prenotati con
    la camera (prezzi e sconti, modifiche).
- **v3.27.0** — (serve il riavvio di Home Assistant)
  - **Due Spa Booking collegati**: in Configurazione › Impostazioni ›
    **Collegamento** si collegano due Spa Booking su server diversi (Home
    Assistant e lo Spa Booking di Gestione Hotel, o due qualsiasi). Da una
    parte si crea la **chiave**, dall'altra si scrivono indirizzo e chiave e
    si sceglie la prima volta *Unisci i dati*, *Copia da qui all'altro* o
    *Copia dall'altro a qui*. Poi ognuno manda all'altro ogni modifica:
    appuntamenti e richieste (nuovi, spostati, annullati, pagati), clienti e
    punti, voucher, chiusure, listino, pacchetti, operatrici, partner e le
    impostazioni comuni. Restano di ognuno utenti e menu, chiavi e password e
    i collegamenti WhatsApp, email, Google, Telegram e shop.
  - Basta che uno dei due raggiunga l'altro: lo chiama ogni 15 secondi e
    subito dopo ogni modifica; un server spento recupera tutto al ritorno.
    Se tutti e due cambiano la stessa cosa vince l'ultima modifica.
  - **Messaggi automatici** (promemoria, recensioni, voucher fedeltà, promo,
    massaggi del giorno, report) da **un solo** Spa Booking, scelto nel
    collegamento: l'ospite non li riceve due volte.
  - Due prenotazioni della stessa operatrice alla stessa ora, una per parte,
    restano tutte e due e diventano un **conflitto** (nel Collegamento e nel
    dettaglio dell'appuntamento) da segnare *Risolto*.

- **v3.26.0** — (serve il riavvio di Home Assistant)
  - **Massaggi del giorno alle operatrici**: in Notifiche › Operatrici, ogni
    operatrice riceve all'ora scelta l'elenco dei suoi massaggi (il giorno
    stesso o la sera prima), con nome dell'ospite, collega del massaggio di
    coppia e note; testo modificabile, esclusione per operatrice, «Invia
    adesso a tutte» e prova con dati veri.
- **v3.25.0** — (serve il riavvio di Home Assistant)
  - **WhatsApp di Gestione Hotel**: in Configurazione › WhatsApp si sceglie
    tra il collegamento proprio di Spa Booking e il numero già collegato in
    **Gestione Hotel** (dalla 0.27.0). Basta l'indirizzo di Gestione Hotel e
    la chiave creata là (Comunicazioni › Collega WhatsApp › Spa Booking):
    conferme, promemoria, offerte e risposte partono dal numero dell'hotel,
    le risposte degli ospiti e degli operatori arrivano a Spa Booking e
    restano visibili anche nella chat di Gestione Hotel. Spa Booking chiama
    solo Gestione Hotel, mai il contrario; il numero si collega e si
    scollega in Gestione Hotel. La chiave non torna mai alla scheda.
- **v3.24.2** — (serve il riavvio di Home Assistant)
  - **Accessori pagati una volta per persona**: in una prenotazione con più
    trattamenti per persona l'accessorio si contava su ogni trattamento
    (PZ95Q: 360 € nella scheda, 330 € in modifica). Ora si paga una volta,
    sul primo trattamento: scheda, incassi, messaggi e modifica danno lo
    stesso totale.
  - **Pacchetti per una persona creati qui** nel menu dei pacchetti
    (reception e modulo web), con gli interruttori Modulo web e Reception.
- **v3.24.1** — (serve il riavvio di Home Assistant)
  - **Controlli della CI di nuovo verdi**: il campo «Giorni prenotabili» di
    `add_category` / `update_category` usa il selettore a scelta multipla
    di Home Assistant (Hassfest); il repository ha la licenza **Apache 2.0**
    (HACS); i test seguono la versione attuale di Home Assistant.
- **v3.24.0** — (serve il riavvio di Home Assistant)
  - **Pacchetti rifatti**: in Configurazione › Pacchetti si creano i
    pacchetti (nome, persone, trattamenti per persona, accessori inclusi,
    valore, nota, attivo/spento) accanto a quelli dello shop, e si usano
    ovunque: Nuovo appuntamento, Nuova richiesta, voucher, modulo del sito,
    messaggi. Due nuove schede, **Categorie** e **Tag**, con colore: ogni
    pacchetto ha una categoria e i tag che servono; la lista si filtra per
    categoria, tag e nome. Ai pacchetti dello shop si assegnano categoria e
    tag dalla matita.
  - **Categorie dei trattamenti dentro Trattamenti**: non più una voce del
    menu di Configurazione, ma una sotto-scheda «Trattamenti | Categorie».
  - **Impostazioni › Menu**: l'ordine delle schede di Configurazione si
    decide trascinandole (o con le frecce); «Ripristina» torna all'ordine
    iniziale.
  - **Accessori nella conferma all'ospite**: ogni appuntamento elenca gli
    accessori scelti (con il prezzo); nuovo segnaposto `{accessori}`.
  - **Riepilogo mensile per operatrice**: in Modifica operatore
    l'interruttore «Invia il riepilogo mensile automatico».
  - **Shop online**: la chiave del plugin non si vede più (solo le ultime 4
    cifre); «Copia» la copia intera.
  - **Sicurezza**: limite di richieste sui link pubblici (cancellazione
    iscrizione, locandina dei partner, avviso dello shop).
- **v3.23.3** — (serve il riavvio di Home Assistant)
  - **Assistente IA: incassi negli appuntamenti**: `agenda_giorno`,
    `cerca_cliente` e gli altri strumenti che restituiscono un appuntamento
    ora riportano anche gli incassi registrati (metodo, importo, giorno), il
    totale, l'incassato e quanto resta da incassare. Serve a chi emette la
    ricevuta fiscale fuori da Spa Booking (Gestione Hotel) per usare il
    pagamento reale.
- **v3.23.2** — (serve il riavvio di Home Assistant)
  - **Spa Booking Web: icone mancanti**: 30 icone aggiunte nelle ultime
    versioni (occhio dei menu, lucchetti, Crea clienti, Assegna punti, letti
    degli accessori, Home Assistant…) comparivano come tasti vuoti. Un test
    ora controlla che ogni icona della card abbia il suo disegno.
- **v3.23.1** — (serve il riavvio di Home Assistant)
  - **Crea clienti** sui voucher creati prima, se acquirente o destinatario
    non sono tra i clienti; modificando un voucher vengono registrati da soli.
  - **Clienti del sito**: chi ha acquistato nello shop ha la sua scheda
    cliente e i punti fedeltà di tutti gli acquisti, anche passati; ⋮ › Apri
    la scheda cliente crea la scheda quando manca.
- **v3.23.0** — (serve il riavvio di Home Assistant)
  - **Voucher: clienti e punti fedeltà**: dopo aver creato un voucher, un
    popup registra acquirente e destinatario tra i clienti, dà all'acquirente
    i punti dell'acquisto e gli manda il WhatsApp di conferma (senza codice).
    Il destinatario non riceve punti. «Non ora» lascia i punti da dare con
    «Assegna punti». I voucher comprati sul sito danno i punti in automatico.
  - I punti di un voucher venduto a prezzo (pacchetto o shop) valgono quanto
    pagato.
  - Accessi: le impostazioni dei partner appartengono alla scheda Promo.
- **v3.22.0**
  - **Blocca giorni dall'agenda**: due tocchi sullo stesso giorno (striscia
    dei giorni o vista Mese) aprono un popup per bloccare quel giorno o fino
    a una data, con i giorni della settimana da lasciare aperti (es. il
    sabato), tutta la spa / una categoria / un'operatrice, orario e
    motivazione. Il giorno chiuso si legge «chiuso» nella striscia.
- **v3.21.1**
  - **Menu sul telefono**: il tasto ☰ apre il menu di Spa Booking (le icone
    fisse in alto spariscono); dentro Home Assistant l'ultima voce apre il
    menu di Home Assistant, in Spa Booking Web non c'è. Sul computer non
    cambia niente.
- **v3.21.0** — (serve il riavvio di Home Assistant)
  - **Menu visibili per utente**: in Configurazione › Accessi, nella scheda
    di ogni utente, tutti i menu e le schede di Configurazione con un
    occhio per accenderli o spegnerli. Si parte dal ruolo; una scheda di
    Configurazione accesa si può anche usare (il server lo controlla).
    Accessi e Intelligenza artificiale restano agli amministratori.
- **v3.20.7** — (serve il riavvio di Home Assistant)
  - **Accessori e pacchetti**: sono inclusi solo gli accessori abbinati al
    pacchetto in Configurazione › Pacchetti; tutti gli altri si pagano al
    loro prezzo, anche quando il pacchetto non ha accessori abbinati (prima
    in quel caso risultavano tutti inclusi).
- **v3.20.6** — (serve il riavvio di Home Assistant)
  - **Modifica voucher**: il PIN di un amministratore si chiede prima di
    aprire la modifica e di nuovo al salvataggio.
  - **Accessori del pacchetto inclusi**: in nuovo appuntamento e nuova
    richiesta non si sommano più; nei Totali e nel riepilogo compare
    «incluso». Un accessorio aggiunto in più si paga.
  - **Messaggi all'ospite con i pacchetti**: nome e prezzo del pacchetto,
    trattamenti e accessori inclusi per persona, «Totale pacchetti»; niente
    sconto per singolo trattamento.
- **v3.20.5** — (serve il riavvio di Home Assistant)
  - **Ingresso spa interrotto da un massaggio**: nuova spunta della
    categoria *Si può interrompere per un trattamento* (da mettere su
    «Ingresso spa condiviso»). Ingresso 16:00–18:00 e massaggio alle 17:00
    della stessa persona non vengono più bloccati; a ogni salvataggio Spa
    Booking propone di allungare l'ingresso del tempo del massaggio (fino
    alle 19:00). In agenda: «Interrotto 17:00–18:00 per …». Due trattamenti
    con operatrice nello stesso orario restano bloccati.
- **v3.20.4** — (serve il riavvio di Home Assistant)
  - **Pacchetti nel nuovo voucher**: un menu a tendina (con ricerca oltre
    otto pacchetti) al posto della griglia di pulsanti.
  - **Modifica di un voucher** (amministratore): stessi tre passi, il codice
    e la scadenza restano; persone, trattamenti e pacchetto solo finché non è
    stato usato. Si salva con il **PIN di un amministratore** e la modifica
    resta nella storia del voucher (servizio `update_voucher`).
- **v3.20.3** — (serve il riavvio di Home Assistant)
  - **Nuovo voucher di un pacchetto**: nel passo *Persone e trattamenti* si
    sceglie il pacchetto e il voucher si compila da solo (persone,
    trattamenti, accessori), senza scegliere persona per persona. Il voucher
    tiene il nome del pacchetto e il suo prezzo come valore
    (`create_voucher` con `package_key`).
- **v3.20.2** — (serve il riavvio di Home Assistant)
  - **Nuova richiesta**: il voucher si cerca per codice o nome come in Nuovo
    appuntamento (prima solo un codice da scrivere); un codice esterno si usa
    con *Usa il codice*.
  - Scegliendo un voucher, **nome, cognome e telefono** si riempiono con
    quelli del voucher (se vuoti); in un gruppo anche le altre persone.
  - **Modifica di una prenotazione**: mostra il voucher già usato, il conto
    con gli incassi veri (il totale da saldare tiene conto del voucher) e un
    incasso registrato si salva subito (prima si perdeva). Un voucher scelto
    in modifica paga la prenotazione al salvataggio
    (`update_booking_batch` con `voucher_code`, mai due volte).
  - **Scheda dell'appuntamento**: si può aprire al centro, più grande (scelta
    ricordata); un gruppo si apre sempre come gruppo.
  - **Conto**: un solo pulsante *Registra incasso* al posto di Contante /
    Carta / Bonifico / Altro importo.
- **v3.20.1** — (serve il riavvio di Home Assistant)
  - Il **promemoria** all'ospite dice anche *Cosa portare*: costume da bagno,
    cuffia e ciabattine antiscivolo (obbligatorie); ciabattine e cuffia
    acquistabili in loco a € 3,00 ciascuna. Il testo base precedente, se
    salvato tale e quale, si aggiorna da solo; un testo modificato resta.
- **v3.20.0** — (serve il riavvio di Home Assistant)
  - **Intelligenza artificiale** (Impostazioni): un assistente IA — per
    esempio sul computer del centralino — entra in Spa Booking con una chiave
    e lavora come la reception: info e orari, **listino** con prezzi e
    pacchetti, **disponibilità** (anche per più persone insieme), voucher,
    ricerca ospiti e agenda, **richieste**, **prenotazioni** (anche
    pacchetti), **spostamenti** e **annullamenti** con avviso all'ospite.
  - Due ingressi con gli stessi strumenti: server **MCP**
    (`/api/spa_booking/ai/mcp`, per Claude, ChatGPT, n8n, LangChain…) e JSON
    semplice (`/api/spa_booking/ai/tools`, `/api/spa_booking/ai/call`).
  - Permessi a interruttore, istruzioni per l'assistente, chiave salvata solo
    come hash (mostrata una volta), «inserito da» col nome dell'assistente,
    prova di uno strumento e registro delle ultime chiamate. Guida per chi
    configura l'IA: [docs/IA.md](docs/IA.md).
- **v3.19.0** — (serve il riavvio di Home Assistant)
  - Nuova scheda **Configurazione › Contabilità**, con la sottoscheda
    **Incassi**: tutti gli incassi delle prenotazioni filtrabili per giorno,
    mese, anno o periodo e per tipo (carta, contante, bonifico, gift card,
    voucher), con ricerca, totale e totale per tipo, elenco giorno per giorno.
  - **Scarica PDF** (A4 orizzontale, riepilogo e tabella su più pagine) e
    **Scarica Excel** (.xlsx con i fogli *Incassi* e *Riepilogo*), creati
    dalla card senza librerie esterne.
- **v3.18.1** — (serve il riavvio di Home Assistant)
  - **Incassi delle prenotazioni di gruppo**: corretto il messaggio
    all'ospite che, con l'incasso registrato su una sola persona, mostrava un
    «da saldare» sbagliato (80 € versati su due persone da 40 € → «da saldare
    40 €»): ora il residuo è calcolato sul gruppo intero.
  - Un incasso su un gruppo si divide tra le persone in base a quanto deve
    ciascuna (servizio `add_payment` con `appointment_ids`), anche quello
    inserito alla creazione della prenotazione. Nel conto è una sola riga;
    togliendola sparisce da tutti.
  - Toccando il metodo di pagamento di un gruppo si apre la finestra con
    **Per chi**: *Tutto il gruppo* oppure *Scegli le persone*.
- **v3.18.0** — (serve il riavvio di Home Assistant; plugin WordPress 1.8.0)
  - **Gift card di Spa Booking sullo shop**: ogni gift card venduta in Spa
    Booking (solo credito, attiva, non scaduta) diventa un codice sconto
    WooCommerce con lo stesso codice, valido per **un solo acquisto**, del
    valore del credito rimasto e con la stessa scadenza. Opzione *Gift card
    utilizzabili sullo shop* in Shop online (attiva di base).
  - Usata in un ordine pagato → riscattata in Spa Booking (*Usata sullo
    shop*, numero dell'ordine e sconto); ordine annullato o rimborsato → il
    credito torna. Usata in spa, scaduta o eliminata → tolta dallo shop.
  - Plugin **Spa Booking Connector 1.8.0**: endpoint `/gift-cards` e
    registrazione dell'ordine che usa la gift card.
  - Nell'elenco dei voucher: *Anche sullo shop* / *Usata sullo shop*.
- **v3.17.2** — (serve il riavvio di Home Assistant)
  - **Proposta di un altro giorno**: nuovo testo che non dice il motivo
    («per motivi organizzativi…») e spiega che **NO annulla l'appuntamento**.
    Il testo base della 3.17.0, se salvato così com'era, viene sostituito da
    solo; un testo modificato a mano resta.
  - Risposta **NO**: l'appuntamento viene annullato e l'ospite riceve il
    messaggio di annullamento; la reception riceve l'esito. Nel popup arrivano
    **Ha rifiutato** (annulla) e **Ritira** (al posto di «Annulla»: ritira solo
    la proposta).
  - **Accessori**: nuove icone *Camera* e *Lettino*; opzione **Visibile sul
    modulo web** (spenta = non compare sul sito, resta nella card).
  - Corretto: l'aliquota IVA di un accessorio si perdeva al salvataggio
    successivo (riordino o modifica di un altro accessorio).
- **v3.17.1** — (serve il riavvio di Home Assistant)
  - Le impostazioni dei pochi ingressi passano da Impostazioni › *Pochi
    ingressi* a una sottoscheda di Notifiche, **Ingressi SPA** (riquadro
    *Minimo ingressi alla SPA*); si salvano con la barra di Notifiche.
- **v3.17.0** — (serve il riavvio di Home Assistant)
  - **Pochi ingressi: un altro giorno all'ospite**. Le impostazioni sono in
    una scheda nuova, Impostazioni › *Pochi ingressi* (dalla 3.17.1 in
    Notifiche › *Ingressi SPA*). Si sceglie cosa fare: solo l'avviso, *proposta all'ospite* (la
    invia la reception dalla campanella, di base), proposta che parte da sola
    o *spostamento automatico* (attivabile, spento di base).
  - L'avviso indica il giorno consigliato: entro N giorni prima/dopo quello
    che con loro arriva al minimo, poi il più vicino.
  - Popup del giorno (campanella o giorni in rosso): prenotazioni, giorni
    vicini, **Proponi agli ospiti** e **Sposta subito**; per una proposta in
    attesa **Ha accettato** e **Annulla**.
  - L'ospite risponde **SÌ** → la prenotazione si sposta (intera, con gli
    stessi controlli di una modifica) e riceve «prenotazione modificata»;
    **NO** → resta. La reception riceve l'esito. Disattivabile.
  - Nuovo messaggio modificabile *Proposta di un altro giorno* (Notifiche ›
    Messaggi agli ospiti) e servizio `spa_booking.low_spa`.
- **v3.16.0** — (serve il riavvio di Home Assistant)
  - **Prenotazione modificata**: dopo aver salvato una prenotazione spostata
    (giorno, ora o trattamento) la card propone di inviare all'ospite «la Sua
    prenotazione è stata modificata ed è confermata», non la conferma
    normale; nuovo testo modificabile in Notifiche › Messaggi agli ospiti ›
    *Modifica della prenotazione*. Il pulsante dell'appuntamento diventa
    «Invia modifica» finché l'ospite non è avvisato.
  - **Pochi ingressi alla SPA** (Notifiche › Report): se in un giorno entrano
    meno persone del minimo (di base meno di 3), 24 ore prima del primo arrivo
    la reception riceve un WhatsApp (numeri «avvisi dal sito») e una notifica
    in Home Assistant con l'elenco delle prenotazioni.
- **v3.15.1** — (serve il riavvio di Home Assistant)
  - Notifiche › Operatrici: il riquadro «Offerte alle massaggiatrici» non
    c'è più in fondo; il tempo per rispondere e i passi della proposta sono in
    «Proposta di turno», le ore del promemoria in «Promemoria di risposta».
  - Bot Telegram: un rallentamento della rete (fino a 3 tentativi di fila)
    non segna più il bot come «Non raggiungibile»; lo stato nella card si
    aggiorna ogni 30 secondi; gli errori dicono cosa fare (altro programma
    sullo stesso bot, token non valido, troppe richieste).
- **v3.15.0** — (serve il riavvio di Home Assistant)
  - **Notifiche › Operatrici**: l'elenco dei messaggi che ricevono le
    operatrici — proposta di turno, appuntamento spostato, promemoria di
    risposta, nuovo, assegnato, modificato, non più assegnato, annullato —
    ognuno con testo modificabile, segnaposto, anteprima, «Ripristina testo
    base» e «Prova su WhatsApp». I testi base sono quelli di prima.
- **v3.14.0** — (serve il riavvio di Home Assistant)
  - **Prenotazione modificata**: se cambiano giorno, ora o trattamento e
    l'operatrice resta la stessa, lei riceve «APPUNTAMENTO MODIFICATO -
    confermi il nuovo orario?» con la riga «Prima: …», invece di un
    «NUOVO APPUNTAMENTO» che sembrava un turno in più.
  - Un trattamento tolto da una prenotazione avvisa la sua operatrice
    («Appuntamento annullato»); prima spariva senza messaggio.
- **v3.13.0** — (serve il riavvio di Home Assistant e il plugin WordPress
  **1.7.0**)
  - **Scadenza dei voucher del sito**: «Scadenza» su un voucher venduto sul
    sito salva la nuova data anche in WordPress (Buoni PDF), come «Estendi la
    data di scadenza», anche per un voucher già scaduto; nell'ordine resta una
    nota. Prima la data cambiava solo in Spa Booking e la sincronizzazione
    successiva rimetteva quella vecchia.
  - I voucher del sito già scaduti (non usati) entrano in Spa Booking come
    *scaduti*, così si possono prorogare.
  - Plugin 1.7.0: la scadenza letta è quella del singolo codice in Buoni PDF
    (quella che un'estensione cambia), poi quella dell'ordine.
- **v3.12.0** — (serve il riavvio di Home Assistant)
  - **Sottomenu sul telefono**: in Configurazione › Impostazioni › Generale
    si sceglie, per Nuovo appuntamento, Spa e Configurazione, come appare il
    menu interno sugli schermi stretti: *Verticale* (come prima), *Pillole*
    (riga scorrevole con icona e nome) o *Barra* (tutte le voci a tutta
    larghezza). Sul computer non cambia nulla.
- **v3.11.0** — (serve il riavvio di Home Assistant)
  - **Risposte dal telefono**: i messaggi scritti dal cellulare (o da
    WhatsApp Web) sul numero della SPA compaiono anche nelle chat di Spa
    Booking, con «Dal telefono», foto e file compresi; la chat risulta letta.
    Prima venivano scartati, perché il programma li riconosceva come
    «inviati da noi».
  - WhatsApp integrato: il programma (`bin/spa-wa-bridge-linux-amd64`) è
    ricompilato e riporta a chi è andato un messaggio partito dal telefono.
  - Con un server WAHA: aggiungere l'evento `message.any` al webhook della
    sessione (se ne usano solo i messaggi partiti dal telefono).
- **v3.10.1** — (serve il riavvio di Home Assistant)
  - Shop online e Partner si aprono molto più in fretta. Erano lente perché
    disegnavano migliaia di elementi (le icone costano tempo a Home
    Assistant): nello shop ogni prodotto mostrava i pulsanti di tutti i
    trattamenti, nei partner ogni riga aveva i pulsanti sia per il telefono
    sia per il computer, 100 righe alla volta.
  - Shop: ogni prodotto è una riga con il riassunto di cosa include e
    **Abbina / Modifica**; si apre un prodotto alla volta.
  - Partner: 40 alla volta (*Mostra altri 100*, *Mostra tutti*) e solo i
    pulsanti dello schermo in uso.
- **v3.10.0** — (serve il riavvio di Home Assistant)
  - **Avvisi**: la campanella in alto conta e apre l'elenco di tutti i nuovi
    avvisi — richieste dal sito non aperte e chat WhatsApp con messaggi non
    letti — con filtro, «Segna tutto come letto» e apertura diretta della
    richiesta o della chat.
  - Chat nelle schede (prenotazione, cliente, operatrice): pulsante d'invio
    tondo e verde WhatsApp, bordo verde del riquadro.
- **v3.9.0** — (serve il riavvio di Home Assistant e il plugin WordPress
  **1.6.0**)
  - Shop online: per ogni variante si vede se è **attiva** o
    **disattivata** (in WooCommerce: «Abilitata»), con la sua disponibilità;
    nella lista c'è il filtro «Varianti disattivate».
  - Nella scheda del prodotto ogni variante ha l'interruttore **Attiva**,
    oltre ai prezzi: al salvataggio la variante si accende o si spegne
    anche sul sito.
  - Stile shop: nella scheda del sito non compaiono più i riquadri delle
    varianti disattivate (es. «Relax 30'» del Massaggio Relax You&Me).
- **v3.8.1** — (solo il plugin WordPress **1.5.1**; Home Assistant non va
  riavviato)
  - Stile shop, scheda prodotto: i campi del voucher (Dedicato a, email,
    dedica, data d'arrivo) ora sono uno sotto l'altro, tutti larghi uguali,
    con l'etichetta sopra e la spiegazione sotto; prima, su due colonne,
    restavano disallineati.
- **v3.8.0** — (solo il plugin WordPress **1.5.0**:
  `wordpress/spa-booking-connector.zip`; Home Assistant non va riavviato)
  - **Stile shop**: shop, categorie e schede prodotto del sito nello stile
    del tema (bianco, Rubik, salmone, linee sottili). Si accende e si spegne
    in WooCommerce › Spa Booking; spento, le pagine tornano come prima.
  - Shop: titolo e sottotitolo, categorie in alto come linguette (scelte e
    rinominabili), griglia a 3 colonne (2 sul telefono), tipo del prodotto,
    riga breve facoltativa, prezzi «da 80,00 €», pulsante «Scegli» a filo.
  - Scheda prodotto: percorso, tipo, punti «in breve» e nota sotto il
    prezzo, acquisto in passi numerati (1. formula a riquadri con il prezzo,
    2. acconto o intero con l'importo, 3. dati del voucher), il pulsante
    mostra quanto si paga, rassicurazioni sotto; linguette sottolineate.
    I moduli di WooCommerce, acconti e Buoni PDF restano gli stessi.
- **v3.7.1** — (serve il riavvio di Home Assistant e il plugin WordPress
  **1.4.1**)
  - Shop online › Ordini: aprire un ordine dava l'errore «'str' object has
    no attribute 'get'». Il plugin 1.4.0 mandava gli articoli solo come
    nomi; ora (1.4.1) li manda completi, e Spa Booking mostra l'ordine
    anche con il plugin vecchio.
- **v3.7.0** — (serve il riavvio di Home Assistant e il plugin WordPress
  **1.4.0**: `wordpress/spa-booking-connector.zip`)
  - Prodotti dello shop: **stato** (Pubblicato, Bozza, In revisione,
    Privato) e **disponibilità** (Esaurito, Su ordinazione) su ogni prodotto,
    con i filtri; nella scheda si cambiano stato e disponibilità (o i pezzi
    in magazzino). La lista comprende anche bozze e prodotti in revisione.
  - Shop online › **Ordini**: tutti gli ordini del sito, per stato, con
    ricerca per numero, nome o email e pagine da 30. La **scheda
    dell'ordine** mostra cliente, articoli con i codici voucher (e se sono
    già in Spa Booking), sconti, pagamento, note; si cambia lo stato
    (non i rimborsi, che restano su WordPress) e si aggiunge una nota,
    anche visibile al cliente.
- **v3.6.0** — (serve il riavvio di Home Assistant e il plugin WordPress
  **1.3.0**: `wordpress/spa-booking-connector.zip`)
  - Configurazione › Shop online: ogni prodotto mostra le sue **categorie**
    del sito e la lista si filtra per categoria (anche dalla ricerca).
  - Toccando il nome si apre la **scheda del prodotto**: nome, categorie,
    prezzo e prezzo in offerta (per ogni variante, se ce ne sono),
    descrizione breve e descrizione. **Salva sul sito** cambia il prodotto
    su WordPress e rilegge la lista; *Vedi sul sito* e *Apri in WordPress*.
- **v3.5.0** — (serve il riavvio di Home Assistant)
  - **Chat WhatsApp nelle schede**: nella scheda dell'appuntamento (Cliente
    e Operatrice), del cliente e dell'operatrice si leggono tutti i messaggi
    inviati e ricevuti, anche quelli automatici, e si risponde da lì. Un
    **pallino verde** in agenda segnala un messaggio nuovo del cliente
    finché qualcuno non apre la chat.
  - **Foto e file**: con 📎 si invia un'immagine (ridotta a 1600 px) o
    qualsiasi file fino a 12 MB; foto, documenti, video e vocali ricevuti
    restano nella chat (le foto si aprono grandi, i file si scaricano).
    Serve WhatsApp integrato (programma aggiornato) o WAHA.
  - Impostazioni › Generale › **Chat WhatsApp**: mostrare o nascondere la
    scheda WhatsApp nel menu in alto e la chat nelle schede.
- **v3.4.0** — (serve il riavvio di Home Assistant)
  - Configurazione › Categorie › **Capienza**: per ogni categoria
    «Massimo N persone insieme nello stesso orario» (contando tutti i suoi
    trattamenti) e **ingressi scaglionati** «massimo N persone ogni 5, 10,
    15… minuti», con una fascia oraria facoltativa in cui valgono.
  - Senza la spunta «La reception può forzare» il limite è rigido (es.
    Massaggi: 3 insieme): l'orario pieno mostra subito il popup e non si
    salva. Con la spunta (es. Spa: 16 insieme, 6 ingressi ogni 15 minuti) la
    reception può fare entrare un gruppo intero con **Prenota comunque**.
  - Il modulo del sito non offre mai gli orari pieni.
- **v3.3.0** — (serve il riavvio di Home Assistant e il plugin WordPress
  **1.2.0**: `wordpress/spa-booking-connector.zip`)
  - Clienti › **Sito**: le persone del sito in un'unica lista (iscritti
    alla newsletter, clienti dello shop, chi ha prenotato dal modulo del
    sito), una scheda per persona con da dove arriva, il suo codice sconto
    e se può ricevere offerte. Si aggiorna da solo ogni ora o con
    «Aggiorna dal sito».
  - **Campagne email ai clienti del sito** per gruppi (newsletter,
    acquisti, prenotazioni dal sito con consenso, codice sconto ancora
    valido) o a una sola persona, con anteprima, prova e invio in
    sottofondo; ogni email ha il link per cancellarsi. Segnaposto
    {nome}, {cognome}, {codice_sconto}, {sconto}, {scadenza_sconto},
    {link_prenota}.
  - **Codici sconto della newsletter** (Coupon Box dello shop) in Voucher ›
    **Newsletter**, con sconto, spesa minima e scadenza. Usati in spa (o in
    una prenotazione) risultano usati anche sullo shop, e viceversa.
  - **Modulo del sito**: nel campo voucher vale anche il codice della
    newsletter (sconto nel totale indicativo, dalla spesa minima); la
    prenotazione confermata nasce con il prezzo scontato. Nuova spunta
    facoltativa «Voglio ricevere offerte e novità».
- **v3.2.1** — (serve il riavvio di Home Assistant)
  - Modulo del sito: la sezione **Pacchetti** si può nascondere con
    «Mostra la sezione Pacchetti» (Configurazione › Impostazioni › Modulo
    sul sito). Spenta, il modulo non mostra i pacchetti e non li accetta
    nelle richieste; i trattamenti restano prenotabili.
- **v3.2.0** — (serve il riavvio di Home Assistant)
  - Clienti › Partner sul **telefono**: ogni partner è una riga compatta
    con nome, codice, città e punti, il tasto **Invia email** e **⋮** per le
    altre azioni (scheda, Chiama, WhatsApp, Locandina A5, Copia il link,
    Modifica, Elimina). Importa, Modello e Svuota lista sono nel menu **⋯**.
  - **Invia email** a un singolo partner (anche dal computer e dalla sua
    scheda): la **locandina A5** per i suoi ospiti oppure una delle
    campagne partner, inviata solo a lui.
  - **Locandina A5**: «Spa Sciacca», cosa offre la spa, i prezzi, lo sconto
    del partner e il **codice QR** che porta gli ospiti alla pagina di
    prenotazione con il codice del partner già inserito. Nell'email la
    locandina è un'immagine che, toccata, apre la pagina da **stampare o
    salvare in PDF**. Nessun logo né nome dell'hotel.
  - Configurazione › Promo › Programma partner › **5. La locandina**: titolo,
    testi, voci con icona (fino a 10), prezzi (fino a 4), testo dell'email,
    **Anteprima locandina** e **Invia prova**.
- **v3.1.3** — (basta ricaricare la pagina)
  - Agenda: la striscia dei giorni restava sulla prima settimana (quattro
    settimane prima) quando la card si ridisegnava subito dopo l'apertura;
    ora si apre sempre sulla settimana del giorno mostrato.
- **v3.1.2** — (serve il riavvio di Home Assistant)
  - Pagina `/spa_booking`: tornano **tutte le icone** (ne mancavano 119 delle
    più recenti, tra cui il pulsante calendario, il menu Stampa, i fogli e
    l'Elenco): l'elenco delle icone ora comprende ogni icona usata dalla
    card. Tre icone che non esistono in Material Design Icons sono state
    sostituite.
  - Agenda: la striscia dei giorni si apre sulla settimana del giorno
    mostrato anche nella pagina `/spa_booking` (partiva quattro settimane
    prima).
  - Preparazione per **Spa Booking Web** (la versione cloud): lì la card
    nasconde la scheda Spa (senza dispositivi di Home Assistant) e mostra
    «Esci» accanto al nome.
- **v3.1.1** — (basta ricaricare la pagina)
  - Agenda: la striscia dei giorni **scorre in orizzontale** una settimana
    alla volta (dito, rotellina del mouse o frecce ai lati) e mostra le 4
    settimane prima e le 12 dopo, con il mese sul lunedì e sul primo del
    mese. Resta dove l'hai lasciata mentre la card si aggiorna.
- **v3.1.0** — (basta ricaricare la pagina)
  - **Nuova vista Elenco** in agenda, in tre modi: *Per orario* (righe in
    ordine di ora con la linea dell'ora attuale, stato, da incassare e
    pulsanti), *Per operatrice* (una colonna ciascuna con le ore libere) e
    *Per prenotazione* (una scheda per codice con persone, trattamenti,
    conto e pulsante del momento). La scelta resta ricordata.
  - **Stampa con menu**: *Foglio della reception* (con caselle Entrata e
    Uscita, note e totali), *Per operatrice* (il programma di ognuna con la
    casella «Fatto») e *Planning orizzontale* (grafico delle ore ed elenco
    completo), tutti con logo e numeri del giorno.
- **v3.0.2** — (basta ricaricare la pagina)
  - Agenda: accanto alla data c'è il pulsante **calendario** per scegliere il
    giorno da visualizzare; anche un tocco sulla data apre il calendario
    (prima il selettore c'era ma era invisibile e su Chrome non si apriva).
- **v3.0.1** — (serve il riavvio di Home Assistant)
  - **Risposte delle operatrici** su WhatsApp: l'offerta restava «in
    attesa di conferma» anche dopo la risposta. Cause corrette:
    - le offerte di una prenotazione **ancora in attesa** (non confermata
      all'ospite) non venivano mai abbinate alla risposta;
    - «Conferma», «Confermato/a», «Perfetto» (e le reazioni 👌) non erano
      riconosciuti, solo «Confermo», «Sì», «Ok»;
    - una risposta con «oggi», «domani», «mese»… dentro (es. «Confermo, oggi
      ci sono») veniva presa per una richiesta di elenco e la conferma si
      perdeva: ora l'elenco parte solo se il messaggio è la sola parola;
    - una sola risposta conferma tutti i trattamenti della stessa
      prenotazione proposti a quell'operatrice (prima solo il primo).
  - **Conferma di gruppo**: «Conferma» su una prenotazione di più persone o
    trattamenti apre un popup — tutto il gruppo, una persona o singoli
    trattamenti — e poi chiede se inviare all'ospite la conferma su
    WhatsApp, che riporta solo quanto confermato (`send_guest_summary` con
    `only: true`).
- **v3.0.0** — (serve il riavvio di Home Assistant)
  - **Nuovo logo** di Spa Booking (pietre zen con la foglia, sull'acqua,
    dentro l'anello dorato del tempo) nella testata, nel tablet con PIN e
    come icona dell'integrazione.
  - **Nuova schermata di caricamento**: il logo si compone con
    un'animazione (pietre che si posano, foglia che spunta, anello che gira),
    sia nella card sia nella pagina `/spa_booking`, chiara e scura.
  - Popup **Fascia oraria già occupata**: dice solo quali categorie non
    possono accavallarsi, senza cliente, trattamento, orario e codice
    dell'appuntamento che occupa la fascia.
  - **Guida completa 3.0** (`docs/GUIDA.md`) riorganizzata per schede, con
    tutte le funzioni e nuove immagini; README con le immagini di Spa
    Booking.
- **v2.9.1** — (serve il riavvio di Home Assistant)
  - **Categorie che non si accavallano** (es. spa privata e spa condivisa):
    appena scegli una fascia oraria già occupata dall'altra categoria (ora,
    giorno, trattamento o pacchetto) compare il popup «Fascia oraria già
    occupata»; il salvataggio è sempre rifiutato con lo stesso popup, in
    Nuovo appuntamento, Modifica gruppo e Modifica appuntamento.
  - Questa regola non si può più forzare con «Prenota comunque» (prima il
    pulsante la scavalcava): vale anche lato server.
- **v2.9.0** — (serve il riavvio di Home Assistant)
  - **Entrata e uscita di gruppo**: su una prenotazione di più persone si
    apre un popup per far entrare (o uscire) tutto il gruppo o solo le
    persone spuntate.
  - Un gruppo che esce riceve **un solo voucher fedeltà**; «Invia
    recensione» vale per tutta la prenotazione (un messaggio per numero).
  - **Add-on WAHA rimosso**: WhatsApp è sempre quello integrato.
  - **Telegram integrato**: basta il token del bot (da @BotFather) in
    Notifiche › Collegamenti; Spa Booking invia offerte con i pulsanti,
    promemoria e report e riceve le risposte da solo, senza l'integrazione
    Telegram di Home Assistant. Con /start l'operatore riceve il codice della
    sua chat, che compare anche nella card da copiare.
  - **Ordinamento a trascinamento** con la maniglia ⋮⋮, fluido anche col
    dito: pacchetti (Configurazione › Pacchetti) e categorie/trattamenti
    (Configurazione › Trattamenti › matita, categorie richiudibili).
  - In agenda i trattamenti senza operatore stanno sotto il **nome della
    loro categoria** (es. «Ingresso Spa») invece di «Senza operatore».
- **v2.8.13** — **I pulsanti WhatsApp aprono la chat di Spa Booking** (basta
  ricaricare la pagina). Il pulsante WhatsApp di clienti, partner, operatori,
  appuntamenti e contatti apre la scheda WhatsApp della card sulla chat di
  quel numero, anche se non ci sono ancora messaggi: si scrive e il messaggio
  parte dal numero dell'hotel e resta nello storico. L'icona «Apri in
  WhatsApp» nella chat porta comunque a WhatsApp Web o all'app del telefono.
  Chi non vede la scheda WhatsApp continua ad aprire WhatsApp Web.
- **v2.8.12** — **Modulo del sito più compatto e ordine personalizzato**
  (serve il riavvio di Home Assistant). Nel modulo del sito pacchetti e
  trattamenti non sono più box: un menu «Scegli un pacchetto…» e, per ogni
  persona, i trattamenti scelti con i loro orari e un menu «Aggiungi un
  trattamento…» diviso per categoria. L'**ordine dei trattamenti** è quello
  di Configurazione › Trattamenti (matita: trascina categorie e trattamenti),
  ora usato anche dal sito e da tutti i menu; l'**ordine dei pacchetti** si
  decide con le frecce in Configurazione › Pacchetti e vale per il sito e per
  Nuovo appuntamento e richiesta.
- **v2.8.11** — **Voucher fedeltà a mano e scheda Pacchetti** (serve il
  riavvio di Home Assistant). Nella scheda di ogni cliente e di ogni partner,
  «Invia voucher fedeltà» crea e invia subito un voucher fedeltà (sconto,
  validità e spesa minima modificabili; WhatsApp, o email se manca il numero)
  anche senza una prenotazione. Nuova scheda Configurazione › **Pacchetti**,
  sotto Trattamenti: i pacchetti dello shop abbinati, con persone, trattamenti,
  accessori e prezzo; ognuno si può nascondere dal **modulo web** e dal menu
  di **Nuovo appuntamento e richiesta**.
- **v2.8.10** — Correzioni (serve il riavvio di Home Assistant). I
  **pacchetti** in Nuovo appuntamento, Nuova richiesta e Modifica gruppo sono
  ora una riga sola: un menu «Scegli un pacchetto dello shop…» e i pacchetti
  scelti come etichette. Togliendo un pacchetto (✕) si tolgono anche le sue
  persone: il numero di persone e il riepilogo tornano giusti. Una persona
  **scollegata** da una prenotazione ora compare in agenda come prenotazione a
  sé (prima restava nascosta sotto la riga del gruppo, perché aveva stesso
  cliente, orario e trattamento).
- **v2.8.9** — **Pacchetti dello shop nelle prenotazioni** (serve il riavvio
  di Home Assistant). Con 2 o più persone, in Nuovo appuntamento, Nuova
  richiesta e Modifica gruppo compare «Pacchetti dello shop»: i prodotti dello
  shop abbinati ai trattamenti (Shop online › Abbinamenti). Un tocco assegna
  il pacchetto alle prossime persone, con i suoi trattamenti uno dopo l'altro
  e i suoi accessori; con due coppie si sceglie due volte, anche due pacchetti
  diversi. Il prezzo è quello dello shop, ripartito sui trattamenti, e gli
  accessori del pacchetto sono inclusi. Anche il **modulo del sito** offre i
  pacchetti all'ospite (prezzo del pacchetto nel totale) e la richiesta li
  porta con sé fino alla conferma. In Modifica gruppo **Scollega** è nel box di
  ogni persona e **Aggiungi una prenotazione già inserita** è nel passo 1; il
  riquadro con l'elenco delle persone non compare più nel modulo.
- **v2.8.8** — **Un codice per prenotazione di gruppo** (serve il riavvio di
  Home Assistant). Le nuove prenotazioni con più persone o più trattamenti
  hanno **un solo codice**, anche le persone aggiunte dopo. «Modifica» su un
  appuntamento di gruppo apre la modifica del gruppo. Nella scheda (e in
  Modifica gruppo) il riquadro «Prenotazione CODICE» elenca le persone con i
  loro trattamenti: **Scollega** toglie una persona dal gruppo e le dà un
  codice suo (stesso cliente, incassi con lei); **Aggiungi** unisce al gruppo
  un'altra prenotazione digitandone il codice. Il gruppo è definito dal
  codice: due prenotazioni separate dello stesso cliente nello stesso giorno
  non si uniscono più da sole.
- **v2.8.7** — **Annullamento con messaggio all'ospite e sconto nella
  conferma** (serve il riavvio di Home Assistant). «Annulla appuntamento» apre
  un popup: per una prenotazione di più persone chiede se annullare solo
  quella o **tutto il gruppo**, e se **inviare all'ospite il messaggio di
  annullamento** su WhatsApp (testo in Notifiche › Annullamento, un solo
  messaggio per il gruppo). La conferma all'ospite mostra lo **sconto**:
  prezzo pieno barrato accanto a quello scontato e la riga «🎁 Sconto partner
  10%: −16,00 €» (`{sconto}`, che sparisce se non c'è sconto).
- **v2.8.6** — **Programma partner** (serve il riavvio di Home Assistant).
  Nuova scheda Promo › Programma partner: link del modulo, **sconto agli
  ospiti** che prenotano col link di un partner (generale o per partner), punti
  sull'importo scontato e **premio** (es. 300 punti = buono da 30 €) con il
  suo messaggio. Il modulo del sito mostra all'ospite lo sconto e il totale
  scontato (il codice partner resta nascosto); l'appuntamento nasce col prezzo
  scontato e mostra «Sconto partner». La **scheda partner** si apre: link da
  copiare, punti con barra verso il premio, **«Genera voucher e invia»** (gift
  card inviata su WhatsApp o per email, punti tolti), premi e rettifiche,
  prenotazioni dei suoi ospiti con importo e punti.
- **v2.8.5** — **Pacchetto dello shop nelle promo** (serve il riavvio di Home
  Assistant). Nella Campagna promo, nuovo passo «Pacchetto in promozione»: si
  sceglie un prodotto dello shop online (letto con «Prova collegamento») e,
  volendo, un prezzo in promo. Nel testo: `{pacchetto}`, `{prezzo_pacchetto}`
  (quello in promo se indicato), `{prezzo_listino}` e `{link_pacchetto}` (la
  pagina per acquistarlo); scegliendo il pacchetto il blocco si aggiunge da
  solo al testo. Plugin WordPress **1.1.0**: invia anche pagina e immagine dei
  prodotti (con l'1.0.0 il link funziona lo stesso).
- **v2.8.4** — **Tutti i messaggi WhatsApp nella scheda WhatsApp** (serve il
  riavvio di Home Assistant). Ogni messaggio che Spa Booking invia (conferme,
  promemoria, richieste d'acconto, richieste e avvisi agli operatori, report,
  promo, risposte scritte dalla card) e ogni messaggio ricevuto, anche dagli
  operatori, resta nella conversazione: una chat per numero, con chi l'ha
  mandato («Automatico» per gli invii programmati). Filtri Tutte / Ospiti /
  Operatori e ricerca per nome o numero.
- **v2.8.3** — **Conferma richiesta modificabile e operatori sempre avvisati**
  (serve il riavvio di Home Assistant). «Conferma» su una richiesta (dal banco
  o dal sito) ora la apre in Nuovo appuntamento già compilata: si possono
  cambiare giorno, orari, trattamenti e persone e scegliere chi fa ogni
  massaggio (Automatica, massaggiatrice, massaggiatore o per nome); salvando
  diventa appuntamento e la richiesta risulta confermata. Corretti tre bug:
  la conferma di una richiesta creava i massaggi **senza operatore** e senza
  avvisare nessuno; cambiando operatore in Modifica la scelta poteva essere
  **ignorata** (restava quella di prima); e il nuovo operatore **non riceveva
  la richiesta**. Ora il nuovo operatore riceve la richiesta da accettare e
  quello di prima è avvisato che l'appuntamento non è più suo.
- **v2.8.2** — **Conferma WhatsApp di gruppo completa** (serve il riavvio di
  Home Assistant). «Invia conferma» su un appuntamento di una coppia o di un
  gruppo manda un solo messaggio con tutte le persone prenotate insieme: ogni
  trattamento con il suo prezzo, il totale complessivo e il saldo da pagare.
  Prima partiva solo l'appuntamento cliccato (es. 80 € invece di 160 €).
- **v2.8.1** — **Voucher e gift card come pagamento, nuovo «Conto»** (serve
  il riavvio di Home Assistant). Prenotando con un voucher, Spa Booking
  registra da solo gli incassi: i trattamenti del voucher come «Voucher», poi
  la gift card come «Gift card» fino al suo valore; il resto è il saldo da
  incassare. Una gift card più grande del conto lascia il **credito residuo**
  sul voucher per la volta dopo; annullando l'appuntamento il voucher torna
  disponibile. Il voucher non deve più coincidere esattamente: persone o
  trattamenti in più si pagano a parte, una gift card vale per qualsiasi
  trattamento. Nuovo riquadro Conto (Totale · Pagato · Da saldare, barra,
  incassi con icona e codice voucher, «Incassa il saldo» con un tocco in
  Contante/Carta/Bonifico, «Altro importo» con i metodi a pulsanti e «Tutto
  il saldo»/«Metà») in nuova prenotazione, modifica e scheda appuntamento.
- **v2.8.0** — **Backup automatico su Google Drive** (serve il riavvio di
  Home Assistant): in Impostazioni › Dati e backup, «Collega Google Drive»
  (stesso progetto Google dell'email, permesso `drive.file`: Spa Booking vede
  solo i file che crea). Ogni giorno all'ora scelta (03:30 di default) il
  backup completo va nella cartella «Spa Booking backup»; si tengono gli
  ultimi 3, il più vecchio viene cancellato; un secondo backup nello stesso
  giorno sostituisce quello del giorno. «Fai il backup ora», elenco dei
  backup su Drive e «Ripristina». Servizi `gdrive_backup`, `gdrive_list`,
  `gdrive_restore`.
- **v2.7.3** — **Corretto: i partner non comparivano.** La card non
  caricava partner, punti dei partner e punti fedeltà dei clienti (erano
  salvati, ma la lista restava vuota dopo ogni aggiornamento della pagina):
  ora si vedono. Partner: filtro per città, lista a pagine (100 alla volta),
  tasto «Svuota lista» con conferma. Campagne partner: «Solo alcune città»,
  con il numero di destinatari aggiornato (serve il riavvio di Home
  Assistant).
- **v2.7.2** — Shop online: nell'abbinamento il campo **gift card (valore
  in €)**: nessuna, valore fisso o «prezzo pagato» (per le gift card a
  importo libero). Il credito va sul voucher (prima persona) e si aggiorna
  anche sui voucher già ricevuti non usati (serve il riavvio di Home
  Assistant).
- **v2.7.1** — Shop online: nell'abbinamento dei prodotti anche gli
  **accessori inclusi** (per persona) e una nota «altro incluso» per ciò che
  non è in Spa Booking; tasti rapidi «Nuovo trattamento» / «Nuovo accessorio»
  senza perdere l'abbinamento in corso. L'abbinamento si può rifare quando si
  vuole: al salvataggio i voucher dal sito non ancora usati si aggiornano
  subito (serve il riavvio di Home Assistant).
- **v2.7.0** — **Shop online (WooCommerce · Buoni PDF)** (serve il riavvio di
  Home Assistant e il plugin `wordpress/spa-booking-connector.zip` sul sito):
  i voucher venduti sul sito arrivano da soli in Spa Booking (ogni 15 minuti e
  subito alla notifica dell'ordine pagato), con acquirente, destinatario,
  dedica, valore e scadenza; al primo collegamento si importano quelli degli
  ultimi 6 mesi non ancora usati. Nuova scheda Configurazione › Shop online:
  collegamento (chiave, indirizzo di notifica, prova, sincronizza) e
  abbinamento di ogni prodotto/variante del sito a uno o più trattamenti, con
  il numero di persone. All'arrivo del cliente (Entrata) il voucher risulta
  riscattato anche sul sito; un voucher usato o rimborsato sul sito si
  aggiorna anche qui. Servizi `wp_sync`, `wp_test`, `wp_new_secret`,
  `wp_redeem`.
- **v2.6.1** — Importa partner più affidabile: niente finestra di conferma
  del browser (in alcuni browser e nell'app non compariva e l'import non
  partiva), anteprima del file con il tasto «Importa N partner», invio a
  blocchi di 150 con avanzamento, lettura anche dei CSV salvati da Excel su
  Windows, messaggio chiaro se serve riavviare Home Assistant.
- **v2.6.0** — **Partner: importa file e newsletter** (serve il riavvio di
  Home Assistant): in Clienti › Partner il tasto «Importa file» carica un CSV
  (Nome struttura, Tipo, Nome, Cognome o Titolare, Città, Telefono, WhatsApp,
  Email) senza creare doppioni a parità di email; «Modello» scarica il file
  d'esempio. Nuovi campi città, tipo di struttura, WhatsApp e «Iscritto a
  email e promo» (attivo di default). Ogni campagna partner ha in fondo il
  link per cancellarsi: chi si cancella non riceve più nulla, nemmeno dopo un
  nuovo import. Filtri Iscritti, Disiscritti, Senza email.
- **v2.5.5** — **Nuova vista Mese** dell'agenda (basta ricaricare la pagina):
  intestazione come la giornata (Timeline / Elenco / Mese), pillole del mese,
  primi appuntamenti dentro ogni giorno coi colori delle categorie, barretta
  di riempimento, giorni chiusi tratteggiati; a lato il giorno scelto con il
  carico degli operatori, gli appuntamenti e «Apri la giornata». Sul telefono
  pallini colorati e il giorno sotto il calendario.
- **v2.5.4** — Agenda (basta ricaricare la pagina): il dettaglio aperto a
  destra si chiude anche passando alla vista Mese (prima ricompariva come
  popup).
- **v2.5.3** — Agenda (basta ricaricare la pagina): il dettaglio aperto a
  destra si chiude quando si cambia scheda (prima ricompariva come popup in
  Configurazione o nelle altre schede); la timeline mostra solo gli operatori
  con almeno un appuntamento nel giorno.
- **v2.5.2** — **Dati fatturazione e nuova Modifica appuntamento** (serve il
  riavvio di Home Assistant): nuova scheda Configurazione › Impostazioni ›
  Dati fatturazione con l'aliquota IVA predefinita (spostata da Generale),
  ragione sociale, partita IVA, codice fiscale, SDI, sede, contatti e nota
  della ricevuta. Aliquota IVA anche per gli accessori («Predefinita» o
  22/10/5/4/0%). Modifica appuntamento ridisegnata come Nuovo appuntamento
  (passi, riepilogo a lato, barra sul telefono) e chiusa senza salvare quando
  si cambia scheda.
- **v2.5.1** — **IVA sulle tariffe** (serve il riavvio di Home Assistant):
  aliquota predefinita in Configurazione › Impostazioni › Generale (22%) e
  aliquota per trattamento (22, 10, 5, 4, 0% esente) in Configurazione ›
  Trattamenti, con imponibile e IVA calcolati (prezzi IVA inclusa). Ogni
  appuntamento conserva l'aliquota del momento in cui è stato prenotato. «di
  cui IVA» nel riepilogo di Nuovo appuntamento e nel dettaglio.

- **v2.5.0** — **Campagne partner e punti ai partner** (serve il riavvio di
  Home Assistant; aggiornate anche il modulo del sito, che si aggiorna da solo):
  - Promo › **Campagne partner**: campagne email ai partner per vendere la spa
    ai loro ospiti. Testo pronto con il **link di prenotazione personale**
    (`{link_prenotazione}` = pagina del sito + `?partner=CODICE`), codice e
    punti; anteprima email, **data e ora di inizio invio** (o a mano),
    **invio di prova**, invio una sola volta a tutti i partner attivi con
    email.
  - Il modulo del sito legge `?partner=CODICE` (e lo ricorda 30 giorni): la
    richiesta e gli appuntamenti che ne nascono portano il partner.
  - **Punti ai partner**: punti per euro prenotato (impostabili), calcolati
    sugli appuntamenti non annullati: se un appuntamento si annulla, i suoi
    punti spariscono. Saldo, prenotazioni portate, email ricevute, link da
    copiare e rettifica punti in Clienti › Partner.
  - Partner scelto a mano in Nuovo appuntamento / Nuova richiesta (passo
    Cliente) e modificabile nel dettaglio dell'appuntamento.
  - Servizi `send_partner_campaign`, `partner_points_adjust`,
    `set_appointment_partner`.

- **v2.4.2** — **Accedi con Google** per le email (serve il riavvio di Home
  Assistant): Spa Booking si collega da solo a Gmail (OAuth, senza
  l'integrazione Google di Home Assistant e senza password), chiedendo solo il
  permesso di inviare email (`gmail.send`, non legge la posta). Le email
  partono con la Gmail API. Mittente scelto fra l'account e gli indirizzi
  «Invia messaggi come» di Gmail. Guida passo passo per le chiavi Google (una
  volta), indirizzo di ritorno da copiare, «Cambia account» e «Scollega» (revoca
  il permesso). Resta disponibile l'accesso con password (SMTP).

- **v2.4.1** — Configurazione › **Email** (serve il riavvio di Home Assistant):
  la casella da cui inviare le email. Provider pronti (Gmail, Outlook /
  Microsoft 365, Aruba, Libero) o «Altro» con server, porta e sicurezza;
  utente e password (mai rimandata alla card: si vede solo che è salvata);
  nome mittente, indirizzo e «rispondi a»; «Invia email di prova» con errori
  spiegati (es. Gmail senza password per le app). Nuovi servizi `send_email` e
  `test_email`.

- **v2.4.0** — Dettaglio a lato, punti fedeltà e partner (serve il riavvio di
  Home Assistant):
  - **Dettaglio appuntamento**: su computer non è più un popup, si apre a
    destra dell'Agenda (Timeline ed Elenco, anche per i gruppi con «Singolo /
    Gruppo»). Nuova grafica: testata colorata per stato, orario grande, riquadri
    con operatrice, ospite, codice, accessori, totale e da incassare, un grande
    pulsante per l'azione del momento (Conferma, Entrata, Uscita) e pulsanti
    tondi (Modifica, Chiama, WhatsApp, Recensione). Sul telefono sale dal basso.
  - **Punti fedeltà** (Configurazione › Promo › Punti fedeltà): punti per euro
    impostabili, calcolati sugli incassi delle prenotazioni (non su quelli
    pagati con voucher o gift card) e sui voucher acquistati; un appuntamento
    annullato perde i suoi punti. Alla soglia il cliente riceve un buono in euro
    su WhatsApp (automatico o dalla scheda cliente), i punti si scalano.
    Saldo, barra verso il premio, rettifiche e storico nella scheda cliente;
    classifica in Promo. Servizi `loyalty_reward` e `loyalty_adjust`.
  - **Partner** (Clienti › Partner): elenco con codice PRT-XXXX, aggiunta,
    modifica ed eliminazione a mano. Servizi `save_partner` e `delete_partner`.
    La registrazione dal sito arriverà più avanti.

- **v2.3.12** — Agenda rinnovata (cambia solo la card):
  - In alto il giorno per esteso («Sabato 14 novembre, fra 3 giorni») con le
    frecce, «Oggi» e le viste **Timeline**, **Elenco** e **Mese**.
  - **Striscia della settimana**: ogni giorno con il numero di appuntamenti e
    una barretta di quanto è pieno; un tocco lo apre.
  - I numeri del giorno sono pillole che filtrano: in sala ora, da confermare,
    da incassare.
  - **Timeline**: una riga per operatrice (le libere si vedono subito) e una per
    i trattamenti senza operatrice; i blocchi sono colorati per stato
    (confermato, in attesa, in sala, concluso), con la pausa tratteggiata e la
    linea rossa dell'ora attuale. Tocchi un blocco e si apre la scheda con
    tutte le azioni. A lato: uscite, prossimi arrivi con «Entrata», da
    confermare.
  - **Sul telefono** un elenco per fasce (mattina, pomeriggio, sera): una
    scheda per appuntamento con un solo pulsante (Conferma, Entrata o Uscita) e
    «⋯» per il resto.
  - **Elenco** è la vista di prima, per operatrice.

- **v2.3.11** — Nuova richiesta come Nuovo appuntamento (cambia solo la card):
  - Quattro passi: **Quando e quante persone** (con il codice voucher a
    richiesta), **Trattamenti**, **Cliente** (con ospite e preferenza
    massaggiatrice o massaggiatore), **Note**.
  - Riepilogo sempre visibile con «Salva richiesta» (sul telefono, barra in
    basso).
  - «Una scheda cliente per ogni persona» ora è spenta di default: si spunta
    solo quando serve (due persone con lo stesso nome).

- **v2.3.10** — Nuovo appuntamento riorganizzato (cambia solo la card):
  - Cinque passi numerati: **Quando e quante persone** (Oggi, Domani o Altro
    giorno, persone, voucher a richiesta), **Trattamenti**, **Cliente**,
    **Prezzo e pagamento**, **Stato e note**.
  - **Chi lo fa** a pulsanti: Automatica, Massaggiatrice, Massaggiatore e i
    nomi, con il pallino verde (libera a quell'ora) o arancione (già
    impegnata).
  - **Riepilogo** sempre visibile a destra: cliente, giorno, ogni trattamento
    con orario, operatrice, accessori e prezzo, totale, incassato, da
    incassare, stato e il pulsante «Crea». Sul telefono diventa una barra in
    basso con totale e «Crea».
  - L'ordine dei blocchi è fisso: la matita per spostarli non c'è più.

- **v2.3.9** — Promo salvate e modelli a tema:
  - **Le tue promo**: ogni campagna resta in un elenco, con stato
    (Programmata, Ogni giorno, Inviata, Scaduta, Bozza), data e ora di inizio
    dell'invio automatico, codice e scadenza. Si apre, si modifica e si elimina.
  - **Crea da un modello**: 17 temi sul benessere in spa (Natale, Nuovo anno,
    Inverno, San Valentino, Carnevale, Festa della donna, Festa del papà,
    Primavera, Pasqua, Festa della mamma, Estate, Rientro d'autunno, Black
    Friday, Weekend relax, Compleanno, Buono regalo, Ci manchi). Ognuno porta
    testo, codice con l'anno, giorno di invio e scadenza per la prossima
    ricorrenza (Pasqua, Carnevale e Black Friday calcolati sul calendario).
    Cambiando tema nella promo il testo si aggiorna.
  - Ogni promo ha il suo invio automatico: **un giorno preciso** o **ogni
    giorno** da un giorno, con l'ora di inizio; più promo possono essere
    programmate insieme e ognuna parte una volta sola al giorno.
  - La promo singola delle versioni precedenti diventa la prima dell'elenco.
  - Servizio `send_promo`: nuovo campo `promo_id`.

- **v2.3.8** — Promo e Impostazioni riorganizzate (cambia solo la card, le
  impostazioni salvate restano le stesse):
  - **Promo** con due sotto-schede, **Campagna promo** e **Voucher fedeltà**,
    e i numeri in alto (iscritti, promo inviate, voucher inviati, riscattati).
  - La campagna è in tre passi: **il messaggio** (con anteprima WhatsApp e
    segnaposto da toccare), **a chi** e **quando** (Adesso, Un giorno preciso,
    Ogni giorno), con una frase che dice quanto dura l'invio. Pausa e invii
    massimi sono in «Opzioni avanzate».
  - Il voucher fedeltà mostra la regola riassunta in una frase e l'editor del
    messaggio con anteprima.
  - **Impostazioni** con tre sotto-schede: **Generale** (aspetto, titolo,
    versione), **Sito web** (in quattro passi: attivo, orari con frase
    riassuntiva, avvisi alla reception con «Prova avviso», modulo con codice
    da copiare) e **Dati e backup** (CSV clienti, backup JSON).
  - Una sola barra «Salva» per pagina, che compare solo se cambi qualcosa.

- **v2.3.7**:
  - **Correzione salvataggio Notifiche.** «Salva» dava l'errore «not a valid
    option at 'appointment_reminder_message'». Il servizio `update_settings`
    non accettava le impostazioni del promemoria appuntamento (testo, invio
    automatico, ore), quindi neanche prima si potevano salvare. Ora le accetta,
    e un test controlla che ogni impostazione salvata dalla scheda Notifiche
    sia accettata.

- **v2.3.6** — Notifiche riorganizzate:
  - Quattro sotto-schede: **Messaggi agli ospiti**, **Operatrici**, **Report**
    e **Collegamenti**.
  - I messaggi agli ospiti sono in ordine di percorso (richiesta, proposta di
    un'altra data, acconto, conferma, promemoria, recensione), ognuno con
    «Automatico» o «Manuale» e quando parte.
  - Editor con anteprima in stile WhatsApp che si aggiorna mentre scrivi,
    segnaposto da toccare per inserirli, «Ripristina testo base».
  - Un solo numero di prova per tutti i messaggi.
  - Un'unica barra «Salva», che compare solo quando ci sono modifiche.
  - Su telefono elenco e messaggio sono due schermate.

- **v2.3.5**:
  - **Correzioni voucher.** Dopo la firma con il PIN compariva per un attimo
    la pagina d'errore della card, ed eliminando un voucher appena creato
    usciva «Failed to execute 'appendChild'». La causa era la stessa: il
    riquadro «Voucher creato» per un voucher non (ancora) presente.
  - **Chat WhatsApp conservate.** Le conversazioni della scheda WhatsApp
    (messaggi ricevuti e risposte, con chi ha risposto) restano salvate dopo
    un riavvio. Si eliminano solo a mano: la chat aperta (cestino) o «Elimina
    tutte» (Manager e Amministratore).
  - **Messaggi più curati.** Nuovi testi per conferma (riepilogo), richiesta
    ricevuta, promemoria e richiesta d'acconto. I testi base si aggiornano da
    soli, quelli personalizzati restano come sono.
  - **Un solo messaggio per più persone.** Conferma e promemoria di una
    prenotazione per due o più persone ora partono come un unico messaggio con
    un appuntamento per riga («Persona 1», «Persona 2»).
  - **Acconto.** Nel dettaglio di un appuntamento in attesa compaiono la data
    della richiesta e il pulsante «Reinvia richiesta».
  - **Offerte alle massaggiatrici verificate** con test sull'intero giro:
    proposta in ordine di priorità, rifiuto che passa alla successiva,
    promemoria e scadenza. Novità: se nessuna accetta, la reception riceve un
    WhatsApp (sui numeri degli avvisi) e una notifica in Home Assistant.
  - **Nuova grafica** per Trattamenti (schede per categoria con durata, prezzo
    e operatrici), Accessori (schede e popup con icone pronte da scegliere,
    icone predefinite più adatte) e Operatori (avatar, interruttore Attiva,
    trattamenti, contatti e azioni).

- **v2.3.4**:
  - **Preferenza per ogni persona nel modulo del sito.** «Per il massaggio
    preferisci…» compare nel riquadro di ciascuna persona che ha scelto un
    massaggio, quindi in una coppia una può chiedere la massaggiatrice e
    l'altra il massaggiatore. Il riepilogo lo mostra persona per persona. La
    richiesta lo riporta accanto a «Persona 1/2» e ogni appuntamento confermato
    lo eredita.

- **v2.3.3** — Massaggi:
  - **Correzione «Automatica».** Nel modulo Nuovo, con la massaggiatrice su
    «Automatica», un massaggio veniva rifiutato con «Seleziona un operatore»:
    la card non inviava nessuna candidata. Ora invia tutte quelle abili e il
    server le propone in ordine di priorità (numero più basso prima, saltando
    chi è disattivata, chiusa o ha rifiutato quella fascia).
  - **Genere dell'operatore** (Donna / Uomo) nella sua scheda.
  - **Preferenza dell'ospite** «Massaggiatrice / Massaggiatore /
    Indifferente»: nel modulo del sito (IT/EN/DE, solo se il massaggio scelto
    lo fanno sia donne sia uomini), nella Nuova richiesta e in Nuovo
    («Automatica: massaggiatrice / massaggiatore»). Passa dalla richiesta
    all'appuntamento confermato e compare come «Preferisce …».
  - **Assegnazione automatica con preferenza**: si propone solo a chi è del
    genere chiesto, in ordine di priorità. Se nessuno è libero, la reception
    riceve un avviso invece di un'assegnazione forzata. Un'operatrice scelta a
    mano dalla reception non viene mai cambiata.

- **v2.3.2** — Clienti:
  - **Promo e fedeltà nella scheda cliente**: promo inviate (con l'ultima),
    codici fedeltà inviati, codici riscattati (con la percentuale) e richieste
    del cliente. Da questa versione ogni promo inviata viene contata sul
    cliente.
  - **Clienti dalle richieste**: ogni richiesta, dal sito o dal banco, salva
    già la scheda del cliente (per telefono, senza doppioni); ora la scheda si
    apre dalla richiesta con «Scheda cliente».

- **v2.3.1** — WhatsApp:
  - **Conferma e promemoria dall'appuntamento.** Nel dettaglio
    dell'appuntamento le righe «Conferma WhatsApp» e «Promemoria» mostrano se
    e quando sono stati inviati, con i pulsanti «Invia conferma» / «Reinvia
    conferma» e «Invia promemoria» / «Reinvia promemoria». Prima il pulsante
    del riepilogo non compariva mai (cercava il telefono nel posto sbagliato);
    lo stesso valeva per la richiesta d'acconto e per la domanda «Inviare il
    riepilogo?» dopo la conferma.
  - **Promemoria manuali.** Con i promemoria in modalità manuale, «Invia
    promemoria ora» in Notifiche non inviava nulla: ora invia quelli in
    scadenza.
  - **Avviso richieste dal sito a più numeri** (reception, manager…), con
    «Aggiungi numero» e «Prova avviso».
  - Lo storico modifiche registra anche gli invii di conferma e promemoria.

- **v2.3.0** — Firme e storico:
  - **Voucher firmati con il PIN.** «Crea voucher» chiede il PIN di 4 cifre:
    il voucher resta firmato con il nome di chi l'ha inserito, da qualunque
    dispositivo. Il campo libero «Creato da» non c'è più. Ogni PIN deve essere
    diverso: due persone non possono usare lo stesso.
  - **Chi ha inserito.** Ogni prenotazione e ogni richiesta registra chi l'ha
    inserita (persona collegata, PIN del tablet, oppure «Sito web»). È visibile
    nel dettaglio dell'appuntamento e sulla scheda della richiesta.
  - **Storico modifiche, solo per l'amministratore.** Ogni appuntamento tiene
    l'elenco delle modifiche: quando, chi, cosa è cambiato (orario,
    operatrice, trattamento, stato, prezzo, incassi, entrata e uscita, note…).
    Comprende anche le risposte delle operatrici su WhatsApp. Gli altri ruoli
    non lo ricevono nemmeno dal server.

- **v2.2.4**:
  - **Chiusure con giorni esclusi.** In Fasce bloccate, per una chiusura di
    più giorni si possono escludere alcuni giorni della settimana, che restano
    aperti: ad esempio «chiuso tutto novembre esclusi i sabati». Vale per la
    spa intera, una categoria o un'operatrice, a giornata intera o con orario.
    Agenda, calendario, prenotazioni e modulo del sito ne tengono conto, e
    l'elenco mostra «esclusi i sabati».
  - Servizio `add_closure`: nuovo campo `skip_weekdays` (0 = lunedì … 6 =
    domenica). Le chiusure esistenti non cambiano.

- **v2.2.3**:
  - **Campo Telefono sul telefono.** Nelle schede strette, ad esempio Nuovo
    appuntamento, Nuovo cliente o Voucher, il numero restava schiacciato in un
    quadratino tra il prefisso e il campo Email, e si finiva per scriverlo
    nel campo sbagliato. Ora Telefono occupa tutta la riga, con il prefisso e
    il numero affiancati. Se lo spazio non basta, il numero va a capo sotto il
    prefisso, a larghezza piena. Stessa protezione nel modulo del sito.

- **v2.2.2**:
  - **Trattamenti alternativi in «Proponi data».** Oltre alla prima data
    disponibile si possono proporre uno o più trattamenti alternativi, ognuno
    con prezzo (preso dal listino, modificabile), giorno (di base quello
    chiesto dall'ospite) e orario facoltativo. Compaiono nel messaggio
    WhatsApp, ad esempio «Spa privata 2 ore, sabato 14 novembre, al prezzo di
    € 160», e sulla richiesta come «Alternativa: …».
  - In Notifiche › Proposta di un'altra data: nuovo segnaposto
    `{alternativa}`, più l'introduzione e la riga di ogni alternativa. Il testo
    di base della 2.2.1 si aggiorna da solo; uno personalizzato riceve le
    alternative prima di «Ci risponda…».
  - Servizio `propose_request_date`: nuovo campo `alternatives`.

- **v2.2.1**:
  - **«Proponi data» nella Lista richieste.** Quando la data chiesta è piena,
    si sceglie la prima data disponibile (e, se vuoi, l'orario). Il messaggio
    WhatsApp è già pronto, si può modificare e poi si invia; la richiesta
    mostra «Proposta: …».
  - Il testo si cambia in Notifiche › Proposta di un'altra data. Nuovo
    servizio `propose_request_date`.
  - **Utenti e ruoli sul telefono.** Corretto l'impaginazione che metteva
    tutto in colonne strette. Ogni utente è un riquadro con il ruolo sotto, e
    «Cosa può fare ogni ruolo» diventa un elenco per ruolo.

- **v2.2.0**: versione stabile che raccoglie le beta 2.2.0b1–b4.
  - WhatsApp integrato in Spa Booking, senza add-on (beta).
  - Login personale con ruoli Massaggiatrice, Reception, Manager e
    Amministratore, e PIN per il tablet della reception.
  - Prefisso internazionale su ogni telefono.
  - Voucher con «Creato da», biglietti e invio su WhatsApp.
  - Modulo del sito a passi in tre lingue, caricato da Home Assistant.
  - Avviso con «Prenota comunque» per le regole delle categorie.
  - Aggiornamenti installabili dalla card.
  - Nuovo stile di tutte le schede.
  - [Guida con le anteprime](docs/GUIDA.md).

- **v2.2.0b4** (beta):
  - **Aggiornamenti dalla card.** Quando HACS ha una nuova versione,
    l'Amministratore la vede in alto e la installa con un tocco. Dopo
    l'installazione la card dice cosa serve:
    - se è cambiata solo la card o il modulo del sito, basta ricaricare la
      pagina;
    - se è cambiato il programma, c'è il pulsante «Riavvia ora».

    Nuovi servizi: `update_status`, `install_update` e
    `restart_home_assistant`.
  - **Nuovo stile di altre schede:**
    - Lista richieste a riquadri, con i numeri in alto;
    - scheda del cliente con profilo e numeri;
    - nuova scheda cliente;
    - categorie a riquadri colorati;
    - modifica e creazione di categorie, trattamenti e operatrici in un unico
      riquadro, con i giorni come pulsanti e le fasce orarie su una riga;
    - titolo e spiegazione in ogni sotto-scheda di Configurazione.
  - Il pulsante dice «Salva categoria» e «Salva trattamento», non più
    «category» e «treatment».

- **v2.2.0b3** (beta):
  - **Modulo del sito.**
    - Su WordPress bastano due righe: il modulo arriva da Home Assistant e si
      aggiorna da solo.
    - È diviso in 4 passi, con i trattamenti a schede e gli orari come
      pulsanti.
    - È in italiano, inglese e tedesco.
    - Si possono mostrare prezzi e totale indicativo, e scegliere il colore.
  - **Regole delle categorie.** Quando una prenotazione è fuori dai giorni o
    dalle fasce di una categoria, oppure si sovrappone a una categoria
    esclusa, la card mostra un avviso con «Prenota comunque» oppure «Annulla
    e modifica». Vale anche in modifica. Forzare è permesso alla reception in
    su; chiusure e operatrice già occupata restano bloccanti.

- **v2.2.0b2** (beta):
  - **Login e ruoli.** Ognuno entra con il proprio utente, nei ruoli
    Massaggiatrice, Reception, Manager e Amministratore. Una massaggiatrice
    prenota e modifica solo i suoi appuntamenti e non vede incassi né totali.
    I permessi sono controllati anche dal server.
  - **Utenti dalla card.** In Configurazione › Accessi si creano gli utenti,
    si cambia la password e si disattiva chi non lavora più qui.
  - **Tablet della reception.** Con un utente condiviso, ognuno entra con il
    suo PIN di 4 cifre. Il tablet esce da solo dopo qualche minuto e si
    blocca dopo 5 PIN sbagliati.
  - **Prefisso internazionale.** Accanto a ogni telefono (anche nel modulo
    WordPress) c'è il prefisso, +39 di serie. I numeri salvati prima si
    aprono come +39.
  - **Voucher.**
    - Nuovo campo obbligatorio «Creato da»: è il nome di chi è collegato e
      si può anche cercare.
    - Nuova scheda con il riepilogo, i filtri e i voucher a forma di
      biglietto.
    - Creazione guidata in 3 passi.
    - Pulsante «Invia» su WhatsApp.
    - La creazione è permessa da Reception in su.
  - **Nuovo stile di tutte le schede.**
    - Agenda con il riepilogo del giorno e le fasce Mattina, Pomeriggio e
      Sera.
    - Calendario colorato in base a quanto è pieno ogni giorno.
    - WhatsApp diviso in conversazioni.
    - Configurazione con il menu a lato.
    - Clienti con le iniziali.
  - Corretta una regola di stile non chiusa che annullava lo stile della
    lista WhatsApp.

- **v2.2.0b1** (beta): WhatsApp integrato in Spa Booking, alternativa
  all'add-on WAHA: collegamento con QR code o codice dalla card, invio di
  testi e immagini con ritmo umano (pausa tra i messaggi, "sta scrivendo"),
  controllo che il numero sia su WhatsApp, ricezione di messaggi e reazioni,
  riavvio automatico, sessione nei backup di Home Assistant.
- **v2.1.2**: nuovo stile della scheda Spa. Riquadri divisi in sezioni (Luci,
  Clima, Servizi e sensori) con riepilogo, colore secondo il tipo (luci ambra,
  servizi verde acqua, clima arancio/azzurro), termostato con temperatura
  grande e solo − e +, sensori con il valore in evidenza, una sola barra di
  luminosità per luce, entità mancanti mostrate come "Non disponibile" invece
  di bloccare la scheda. Le sezioni si spengono dal pulsante "Sezioni" in
  modalità modifica.
- **v2.1.1**: nella scheda Richiesta, con 2 o più persone compare un box per
  persona (trattamenti, orari e accessori di ciascuna, "Copia dalla 1ª"); alla
  conferma ogni trattamento viene prenotato solo per la sua persona. "Modifica"
  su una richiesta ora la aggiorna invece di crearne una nuova. "Crea
  richiesta" e "Salva cliente" dai messaggi WhatsApp non aggiungono più "39"
  ai numeri stranieri.
- **v2.1.0**: pianificatore interno (niente più package YAML), card e modulo
  dentro l'integrazione (compatibile HACS), permessi applicati lato server e
  segreti nascosti ai non amministratori, limite di richieste sull'API del
  sito, pausa dell'operatrice in entrambi i sensi, offerta alla prima
  operatrice libera, disponibilità del sito allineata alle regole della
  reception, report mensile completo fino all'ultimo giorno, rollback corretto
  della modifica di gruppo, invii WhatsApp fuori dal lock dei dati, avvisi di
  scadenza voucher funzionanti, test e CI.
- **v2.0.16**: ripristinata la card di gestione (sovrascritta per errore dal
  modulo del sito) e riscritto il modulo WordPress; verifica voucher dal sito
  di nuovo funzionante; "non confermo"/"non va bene" letti come rifiuto;
  numeri TIM 390-393/397, fissi e stranieri convertiti correttamente.
- **v2.0.15**: voucher precompilato dal sito tramite `/public/treatments`.
- **v2.0.14**: ampia zona di tocco in agenda per aprire il dettaglio.
- **v2.0.13**: avviso di sovrapposizione in modifica, storico cliente
  cliccabile, modifica gruppo senza errore di tupla.
- **v2.0.12**: annulla modifica gruppo torna all'agenda; icone MDI autonome.
- **v2.0.10**: servizio `get_dashboard_config`, aggiornamento in tempo reale.
- **v2.0.8–2.0.9**: tipo di riquadro nella scheda Spa, salvato correttamente.
- **v2.0.5–2.0.7**: raggruppamento per cliente e giornata, stato delle offerte
  conservato in modifica, check-in dall'agenda.
- **v2.0.0–2.0.4**: backup JSON completo, editor di gruppo multi-riga.

## Licenza e autore

Rilasciato con licenza [Apache 2.0](LICENSE).

Autore: stepsolar. Segnalazioni e proposte:
`https://github.com/stepsolar/ha-spa-booking/issues`.
