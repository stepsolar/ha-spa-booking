<p align="center"><img src="anteprime/logo.png" width="120" alt="Spa Booking"></p>

# Spa Booking 3.20 — la guida completa

Questa guida spiega **tutto quello che fa Spa Booking**, scheda per scheda:
dalla prenotazione al banco al modulo del sito, dai messaggi WhatsApp ai
voucher, dalla fedeltà dei clienti al programma partner. Le immagini sono
fatte con dati di prova.

Spa Booking è un'integrazione di Home Assistant: si apre come pagina a sé
(`/spa_booking`) oppure come card in qualsiasi dashboard. Il tema chiaro o
scuro segue Home Assistant, oppure la scelta fatta in Impostazioni › Generale.

![Avvio di Spa Booking](anteprime/v3/v3-00-avvio.png)

## Indice

1. [Accesso, ruoli e tablet della reception](#1-accesso-ruoli-e-tablet-della-reception)
2. [Agenda](#2-agenda)
3. [Scheda dell'appuntamento](#3-scheda-dellappuntamento)
4. [Nuovo appuntamento](#4-nuovo-appuntamento)
5. [Richieste](#5-richieste)
6. [Modifica e prenotazioni di gruppo](#6-modifica-e-prenotazioni-di-gruppo)
7. [Spa](#7-spa)
8. [Clienti](#8-clienti)
9. [Partner](#9-partner)
10. [Voucher](#10-voucher)
11. [WhatsApp e Telegram](#11-whatsapp-e-telegram)
12. [Configurazione](#12-configurazione)
13. [Modulo del sito](#13-modulo-del-sito)
14. [Shop online (WooCommerce)](#14-shop-online-woocommerce)
15. [Aggiornamenti](#15-aggiornamenti)
16. [Telefono, tablet e tema scuro](#16-telefono-tablet-e-tema-scuro)

---

## 1. Accesso, ruoli e tablet della reception

Ognuno entra in Home Assistant con **il proprio nome utente e la propria
password**; in alto a destra c'è sempre chi è collegato e il suo ruolo. Il
ruolo decide cosa si vede e cosa si può fare, e lo stesso controllo è fatto
dal server: un pulsante nascosto non basta per fare un'operazione non
permessa.

| | Massaggiatrice | Reception | Manager | Amministratore |
|---|---|---|---|---|
| Agenda e calendario | ✓ | ✓ | ✓ | ✓ |
| Prenotare e modificare | solo i suoi | ✓ | ✓ | ✓ |
| Incassi | — | ✓ | ✓ | ✓ |
| Creare voucher | — | ✓ | ✓ | ✓ |
| Estendere o eliminare voucher | — | — | ✓ | ✓ |
| Scheda Spa | ✓ | ✓ | ✓ | ✓ |
| Report e totali | — | — | ✓ | ✓ |
| Configurazione e utenti | — | — | — | ✓ |

**Tablet della reception con PIN.** Il tablet al banco resta collegato con
un utente *condiviso*: chi lo usa tocca il proprio nome e inserisce il suo
**PIN di 4 cifre**. Da quel momento prenotazioni, incassi e voucher portano
il suo nome. *Cambia utente* lascia il tablet al collega; dopo qualche minuto
senza tocchi il tablet torna da solo alla scelta della persona. Cinque PIN
sbagliati di fila bloccano il tablet per un minuto.

**Cosa vede una massaggiatrice.** Tutta l'agenda del giorno, ma modifica
solo i propri appuntamenti; non vede incassi e totali; quando prenota,
l'operatrice è già impostata su di lei.

| | |
|---|---|
| ![Tablet con PIN](anteprime/22-tablet-pin.png) | ![Vista massaggiatrice](anteprime/23-massaggiatrice.png) |

Utenti, ruoli e PIN si gestiscono in [Configurazione › Accessi](#accessi).

**Menu sul telefono** (3.21.1). Sul telefono le icone fisse in alto non ci
sono più: il tasto **☰** apre il menu di Spa Booking (Agenda, Nuovo, Spa,
Clienti, Voucher, WhatsApp, Configurazione: solo quelli che l'utente può
vedere), con chi è collegato in cima. Dentro Home Assistant l'ultima voce,
**Menu di Home Assistant**, apre il menu di Home Assistant per cambiare
scheda; in Spa Booking Web questa voce non c'è. Sul computer tutto resta
com'era: le schede in alto e il ☰ che apre il menu di Home Assistant.

![Menu sul telefono: chiuso, in Home Assistant, in Spa Booking Web](anteprime/154-menu-telefono.png)

---

## 2. Agenda

L'agenda ha tre viste: **Timeline**, **Elenco** e **Mese**.

![Agenda, vista Timeline](anteprime/v3/v3-01-agenda.png)

- **In alto**: il giorno per esteso, le frecce, il pulsante **calendario**
  (anche un tocco sulla data apre il calendario), *Oggi*, le tre viste,
  **Stampa** (vedi sotto) e **Nuovo**.
- **La striscia dei giorni**: sette riquadri alla volta con il numero di
  appuntamenti e una barretta di quanto è pieno il giorno. Scorre in
  orizzontale una settimana alla volta (col dito, con la rotellina del mouse
  o con le frecce ai lati) per vedere le 4 settimane prima e le 12 dopo; il
  lunedì e il primo del mese mostrano il mese. Tocca un giorno per aprirlo.
- **Le pillole**: appuntamenti, *in sala ora*, *da confermare*, *da
  incassare*. Toccane una per vedere solo quelli. Accanto, i filtri per
  categoria e per ospite (hotel o esterno).
- **Timeline**: una riga per operatrice; i trattamenti senza operatrice
  (Ingresso Spa, Spa privata…) hanno una riga per **categoria**, con il suo
  nome e colore. Colori: blu confermato, arancione in attesa, verde in sala,
  grigio concluso; il tratteggio è la pausa dopo il trattamento, la linea
  rossa è l'ora attuale. A lato: uscite del momento, prossimi arrivi con
  *Entrata* e quelli da confermare.
- **Elenco**, in tre modi scelti nella sua barra (la scelta resta
  ricordata su quel dispositivo):
  - **Per orario**: una riga per appuntamento in ordine di ora, divisa in
    mattina, pomeriggio e sera, con la linea rossa dell'ora attuale. Ogni
    riga ha ora di inizio e fine, il colore della categoria, ospite, persone,
    codice, trattamento e accessori, operatrice, stato, quanto c'è da
    incassare e i pulsanti Entrata/Uscita/Conferma, WhatsApp e Modifica.
  - **Per operatrice**: una colonna per ogni operatrice e per le categorie
    senza operatrice (Ingresso Spa, Spa privata…), con le **ore libere** tra
    un appuntamento e l'altro.
  - **Per prenotazione**: una scheda per codice con telefono, tutte le
    persone e i trattamenti con i prezzi, totale, da saldare e il pulsante
    del momento.

  In fondo, richiudibili, gli *Usciti* e gli *Annullati*.

![Elenco per orario](anteprime/v3/v3-02-elenco.png)

| | |
|---|---|
| ![Elenco per operatrice](anteprime/80-elenco-operatrice.png) | ![Elenco per prenotazione](anteprime/81-elenco-prenotazione.png) |

**Stampa.** Il tasto apre un piccolo menu con tre fogli, che si aprono in
una nuova scheda pronti da stampare o salvare in PDF (seguono i filtri di
categoria e ospite; importi solo per Manager e Amministratore):

- **Foglio della reception**: logo, data, chi ha stampato, i numeri del
  giorno (prenotazioni, persone, trattamenti, totale, da incassare), poi una
  riga per prenotazione con codice, telefono, trattamenti di ogni persona,
  note, stato, da incassare e le caselle **Entrata** e **Uscita** (già
  spuntate se registrate). In fondo lo spazio per le note e i totali di
  contanti, carta e bonifico.
- **Per operatrice**: il programma di ognuna (e delle categorie senza
  operatrice) con orari, ospiti, accessori, note e la casella «Fatto».
- **Planning orizzontale**: foglio orizzontale con il grafico delle ore per
  operatrice e categoria, e sotto l'elenco completo con i telefoni.

| | |
|---|---|
| ![Menu Stampa](anteprime/82-menu-stampa.png) | ![Foglio della reception](anteprime/83-stampa-reception.png) |
| ![Per operatrice](anteprime/84-stampa-operatrici.png) | ![Planning orizzontale](anteprime/85-stampa-planning.png) |

![Mese](anteprime/v3/v3-03-mese.png)

**Mese.** Ogni giorno mostra i primi appuntamenti (ora e nome, col colore
della categoria; in arancione quelli da confermare), «+N altri» e una
barretta di riempimento. I giorni chiusi sono tratteggiati con «Chiuso». In
alto le pillole del mese: appuntamenti, incasso, da confermare, giorno più
pieno, giorni chiusi. Tocca un giorno per vedere a lato carico e
appuntamenti; *Apri la giornata* (o il doppio clic) passa alla timeline.

---

### Richieste dall'Agenda (3.40)

Accanto a *Timeline · Elenco · Mese* c'è il pulsante **Richieste**. Il numero
arancione dice quante richieste sono ancora **da confermare**. Toccandolo si
apre Nuovo › Lista richieste. Lo vede solo chi può aprire la Lista richieste.

![Richieste in agenda](anteprime/188-agenda-richieste.png)

### Schermi grandi (3.35)

Su uno schermo grande, oltre 1400 pixel, l'Agenda usa **tutta la larghezza**.
Le ore sono più larghe, quindi negli appuntamenti si leggono nome e
trattamento interi. La striscia dei giorni mostra **più giorni**, da 9 a 14
secondo lo schermo, con riquadri della stessa misura. La colonna **Uscite /
Prossimi arrivi** è più larga. Le altre schede restano al centro. L'opzione è
in Configurazione › **Agenda sugli schermi grandi** («Agenda a tutta
larghezza», accesa di partenza).

![Agenda a tutta larghezza](anteprime/181-agenda-larga.png)

## 3. Scheda dell'appuntamento

Tocca un appuntamento: su computer la scheda si apre a destra senza coprire
la giornata, sul telefono sale dal basso. Il pulsante con le due frecce in
alto (3.20.2) la mostra **al centro, più grande**; quello col riquadro la
riporta a lato. La scelta resta per le volte successive.

| | |
|---|---|
| ![Scheda al centro, gruppo](anteprime/140-dettaglio-al-centro.png) | ![Scheda a lato](anteprime/141-dettaglio-a-lato.png) |

![Scheda dell'appuntamento](anteprime/v3/v3-04-dettaglio.png)

- **Testata** colorata con lo stato, nome, trattamento e orario; una
  prenotazione di gruppo si apre sempre come **Gruppo** (dalla 3.20.2 non si
  sceglie più), con il conto del gruppo e i suoi appuntamenti.
- **Riquadri**: operatrice, ospite, codice, accessori, totale, da incassare,
  partner e sconto, pacchetto dello shop.
- **Il pulsante del momento**: *Conferma*, *Registra entrata* o *Registra
  uscita*. Su una prenotazione di più persone Entrata e Uscita aprono un
  popup: **Tutto il gruppo** oppure solo le persone spuntate.
- **Pulsanti tondi**: Modifica, Chiama, WhatsApp (apre la chat interna di
  Spa Booking), Recensione.
- **Conferma e promemoria WhatsApp**: «non inviata» o la data dell'invio,
  con *Invia* / *Reinvia*. In attesa: **Richiedi acconto**.
- **Bonifico · Invia IBAN** (3.33, solo reception): in ogni appuntamento non
  ancora saldato. Apre una finestra già pronta con il **saldo** di tutta la
  prenotazione (le persone dello stesso gruppo sono un solo messaggio). Con un
  tocco si passa all'**Acconto** o ad **Altro importo**. Il messaggio contiene
  importo, intestatario, IBAN, BIC (se impostato) e la **causale**: nome,
  codice e giorno. Si può correggere prima di premere **Invia**. Poi la riga
  mostra quando è partito e l'importo, per esempio «inviati 26/12 11:40 · 50,00 €
  (saldo)», e il pulsante diventa *Reinvia IBAN*. Il testo si cambia in
  Configurazione › Notifiche › **Estremi bancari**; intestatario e IBAN sono
  quelli della Richiesta acconto.
- **Inserito da** e, per l'Amministratore, lo **storico modifiche** (chi ha
  cambiato cosa e quando).

![Entrata di gruppo](anteprime/75-entrata-gruppo.png)

![Invia IBAN: saldo, acconto o altro importo](anteprime/178-invia-iban.png)

**Confermare una prenotazione di gruppo.** *Conferma* su una prenotazione
in attesa di più persone o trattamenti apre un popup: **Tutto il gruppo**,
**Una persona** (scegli quale) o **Singoli trattamenti** (spunta quali).
Subito dopo Spa Booking chiede se inviare la conferma all'ospite su WhatsApp:
il messaggio riporta **solo** quello che hai appena confermato.

| | |
|---|---|
| ![Conferma di gruppo](anteprime/78-conferma-gruppo.png) | ![Invia la conferma](anteprime/79-conferma-invia.png) |

### Conto e incassi

Ogni prenotazione ha il riquadro **Conto**: Totale, Pagato, Da saldare e gli
incassi uno per uno. Sotto c'è un solo pulsante, **Registra incasso**
(3.20.2): apre la finestra con il saldo già scritto, dove si sceglie come
(contante, carta, bonifico, gift card…), l'importo e, per un gruppo, per chi.

**Prenotazioni di gruppo** (3.18.1): un incasso vale per il gruppo. Nella
finestra con **Per chi**: *Tutto il gruppo* (di base)
oppure *Scegli le persone*, con quanto deve ciascuna. L'importo si divide tra
le persone in base a quanto deve ognuna (80 € per due persone da 40 € = 40 €
a testa); nel conto resta un'unica riga, «diviso su 2 persone», e togliendola
sparisce da tutte. Gli incassi inseriti mentre si crea la prenotazione si
dividono allo stesso modo. Il messaggio all'ospite calcola versato e da
saldare sul gruppo intero.

![Incasso di un gruppo](anteprime/135-incasso-gruppo.png)

**Modificare una prenotazione** (3.20.2): il voucher che la prenotazione ha
usato resta indicato («già usato su questa prenotazione») e il conto mostra
gli incassi veri, voucher compreso, quindi il totale da saldare è giusto. Un
incasso registrato mentre si modifica si salva subito. Un voucher scelto
mentre si modifica paga la prenotazione al salvataggio, come in una nuova.

**Voucher in Nuovo appuntamento e Nuova richiesta** (3.20.2): il voucher si
cerca per codice o nome anche nella richiesta (un codice che non è in Spa
Booking, per esempio del sito, si usa con *Usa il codice*). Scelto il
voucher, **nome, cognome e telefono** dell'ospite si riempiono da soli con
quelli del voucher, se sono ancora vuoti; in un gruppo anche le altre
persone prendono il loro nome.

Con un **voucher** gli incassi si registrano da soli: i trattamenti compresi
risultano pagati, la **gift card** paga il resto fino al suo valore e
l'eventuale credito residuo resta sul voucher. Se annulli, il voucher torna
disponibile.

| | |
|---|---|
| ![Conto](anteprime/63-conto-incassi.png) | ![Voucher nel conto](anteprime/64-conto-voucher.png) |

I prezzi sono **IVA inclusa**: ogni appuntamento conserva l'aliquota del
giorno in cui è stato prenotato e la scheda mostra imponibile e IVA.

### Uscita, voucher fedeltà e recensione

All'uscita il cliente può ricevere in automatico un **voucher fedeltà** (uno
solo per tutto il gruppo) e, dopo qualche ora, la **richiesta di
recensione**. Il pulsante *Recensione* la manda subito: vale per tutta la
prenotazione, un solo messaggio per numero.

### Annullare

*Annulla appuntamento* apre un popup che chiede, per un gruppo, se annullare
**solo questo** o **tutto il gruppo**, e se **avvisare l'ospite** su
WhatsApp (con il motivo, se lo scrivi).

![Annulla](anteprime/70-annulla.png)

Il popup chiede anche se **avvisare le massaggiatrici**. Se il **massaggio è
già iniziato o fatto** (3.37), cioè l'ora è passata o l'entrata è registrata,
compare un **avviso** e la domanda in più **«Conteggiarlo alle massaggiatrici
come massaggio fatto?»**. Le risposte già scelte sono: ospite *no* (era
presente), massaggiatrici *no* (lo sanno già), conteggio *sì*. Un massaggio
conteggiato resta nel **resoconto mensile** della massaggiatrice anche se poi
elimini l'appuntamento annullato: la conferma dell'eliminazione lo ricorda.
L'avviso vale solo per i massaggi, non per l'ingresso Spa.

![Annullare un massaggio già iniziato](anteprime/185-annulla-massaggio-iniziato.png)

**Invia annullamento** (3.41). Su un appuntamento annullato, nel dettaglio e
nella lista «Annullati», c'è **Invia annullamento**. Apre un popup simile,
con queste domande:

- *Avvisare l'ospite?*
- *Avvisare le massaggiatrici?*
- se nella prenotazione ci sono altri annullati, *Tutta la prenotazione* o
  *Solo questo*.

Il motivo si può correggere. Le risposte già scelte sono *sì* e *sì*. Dopo
l'invio l'appuntamento ricorda che cosa è partito e quando, e il pulsante
diventa **Reinvia annullamento**.

![Invia annullamento](anteprime/189-invia-annullamento.png)

---

## 4. Nuovo appuntamento

Nuovo › **Appuntamento** si compila in cinque passi, con il **riepilogo** a
destra (sul telefono una barra in basso con il totale).

![Nuovo appuntamento](anteprime/v3/v3-05-nuovo.png)

1. **Quando e quante persone**: Oggi, Domani o «Altro giorno…», persone con
   − e +, *Uguale per tutti* per copiare la persona 1. *Ha un voucher?*
   cerca il codice e compila trattamenti e destinatario.
   Con 2 o più persone compaiono i **Pacchetti dello shop**: scegline uno e
   va alle prossime persone, con trattamenti uno dopo l'altro, accessori e
   prezzo del pacchetto. La ✕ sull'etichetta toglie pacchetto e persone.
   Gli **accessori del pacchetto sono inclusi** (3.20.6): nei Totali e nel
   riepilogo compaiono con «incluso» e non si sommano, anche se hanno un
   prezzo. Sono inclusi **solo gli accessori abbinati al pacchetto** in
   Configurazione › Pacchetti: ogni altro accessorio si paga al suo prezzo,
   anche se il pacchetto non ne ha di abbinati (3.20.7). Vale anche per la
   nuova richiesta.
2. **Trattamenti**: per ogni persona trattamento, ora e **Chi lo fa**:
   *Automatica* (in ordine di priorità), *Massaggiatrice*, *Massaggiatore* o
   un nome. Pallino verde = libera a quell'ora, arancione = impegnata.
   Accessori per persona.
3. **Cliente**: nuovo o esistente (ricerca per nome o telefono, con
   prefisso internazionale), ospite dell'hotel o esterno, partner.
   «Una scheda cliente per ogni persona» solo per omonimi.
4. **Prezzo e pagamento**: listino e prezzo applicato per riga, acconto da
   chiedere, incassi.
5. **Stato e note**: confermata o in attesa, e le due note (3.29):
   - **Note per l'operatrice** (icona WhatsApp): l'operatrice le riceve su
     WhatsApp insieme all'appuntamento («Nuovo appuntamento», «Appuntamento
     assegnato», «Appuntamento modificato», la proposta di turno e i massaggi
     del giorno). Se dopo si cambia solo questa nota, le arriva di nuovo
     l'appuntamento come «Appuntamento modificato» con la nota nuova.
   - **Note reception (riservate)** (lucchetto): restano alla reception, non
     vengono mai inviate a nessuno e le operatrici collegate alla card non
     le vedono (un'operatrice che prenota scrive solo la sua nota).

   Le stesse due note ci sono in Nuova richiesta e in Modifica; nella scheda
   dell'appuntamento compaiono in due riquadri, verde per l'operatrice e
   giallo per la reception, e nell'agenda con la loro icona. Le note scritte
   prima della 3.29 sono diventate note reception. Le **Note cliente** (scheda
   del cliente: allergie, preferenze) continuano ad arrivare all'operatrice.

   ![Le due note](anteprime/168-note-operatrice-reception.png)

   ![Le note nella scheda](anteprime/169-note-dettaglio.png)

![Pacchetti in Nuovo appuntamento](anteprime/72-pacchetti-nuovo.png)

Dopo il salvataggio Spa Booking chiede cosa mandare all'ospite: il
**riepilogo** (confermata) o la **richiesta d'acconto** (in attesa). Le
massaggiatrici ricevono l'**offerta** su WhatsApp o Telegram e rispondono SI o
NO: se nessuna accetta, la reception viene avvisata. Valgono anche
«Conferma», «Confermato», «Ok», «Perfetto» e le reazioni ✅ 👍 👌; una sola
risposta conferma tutti i trattamenti della stessa prenotazione proposti a lei,
anche se la prenotazione è ancora in attesa dell'ospite.

### I controlli

- **Operatrice occupata** e pause dopo i trattamenti: sempre bloccanti.
- **Chiusure** (Fasce bloccate): sempre bloccanti.
- **Regole di giorni e fasce della categoria**: compare un avviso con
  *Prenota comunque* (Reception, Manager, Amministratore) o *Annulla e
  modifica*.
- **Categorie che non si accavallano** (es. Spa privata e Ingresso Spa):
  appena scegli una fascia occupata dall'altra categoria compare il popup
  **Fascia oraria già occupata**; il salvataggio è sempre rifiutato e la
  regola non si può forzare.

| | |
|---|---|
| ![Fascia oraria già occupata](anteprime/77-fascia-occupata.png) | ![Avviso regola della categoria](anteprime/28-avviso-regola.png) |

---

## 5. Richieste

**Messaggi alle operatrici quando si modifica** (3.14): se una prenotazione
cambia giorno, ora o trattamento e l'operatrice resta la stessa, lei riceve
**APPUNTAMENTO MODIFICATO** con il nuovo orario e la riga *Prima: …* (e
risponde CONFERMO o NON DISPONIBILE), non più un «nuovo appuntamento». Se
cambia l'operatrice, la nuova riceve la proposta del turno e la precedente
«Appuntamento non più assegnato a te»; un trattamento tolto dalla
prenotazione manda alla sua operatrice «Appuntamento annullato».

Una **richiesta** non occupa ancora l'agenda: si usa quando l'ospite chiede
ma l'orario va confermato. Arrivano dal [modulo del sito](#13-modulo-del-sito)
o si inseriscono in Nuovo › **Nuova richiesta** (stessi passi, senza
l'operatrice, con la preferenza massaggiatrice/massaggiatore). Al salvataggio
l'ospite riceve la conferma di ricezione su WhatsApp.

| | |
|---|---|
| ![Nuova richiesta](anteprime/v3/v3-06-richiesta.png) | ![Lista richieste](anteprime/v3/v3-07-lista.png) |

**Lista richieste**: numeri in alto (da confermare, dal sito, confermate),
poi una scheda per richiesta con ospite, provenienza, «Nuova», voucher,
codice, persone e trattamenti, note. La campanella in alto conta le
richieste dal sito non ancora aperte (dalla 3.10, insieme ai messaggi
WhatsApp: vedi *Avvisi*).

- **Conferma** apre la richiesta in Nuovo appuntamento già compilata: cambi
  quello che serve, scegli chi fa i massaggi (la preferenza dell'ospite è già
  selezionata) e *Conferma e crea*.
- **Proponi data**: se la data è piena proponi la prima disponibile e, se
  vuoi, **trattamenti alternativi** con prezzo e giorno. Il messaggio è già
  scritto e si può cambiare prima dell'invio.
- **Modifica**, **Invia messaggio**, **Scheda cliente**, cestino.

| | |
|---|---|
| ![Conferma richiesta](anteprime/65-conferma-richiesta.png) | ![Proponi data](anteprime/05b-proponi-data.png) |

---

## 6. Modifica e prenotazioni di gruppo

**Modifica appuntamento** ha gli stessi passi di Nuovo appuntamento, con il
riepilogo a lato. Se cambi operatore (o l'orario) il nuovo operatore riceve
la richiesta da accettare e quello di prima viene avvisato. Se cambi scheda
senza salvare, la modifica si chiude.

Una prenotazione con più persone o più trattamenti ha **un solo codice**.
*Modifica* su uno qualsiasi dei suoi appuntamenti apre **Modifica gruppo**:

- **Scollega** (nel box di ogni persona): la persona diventa una
  prenotazione a parte, con un nuovo codice e i suoi incassi;
- **Aggiungi una prenotazione già inserita**: scrivi il codice di un'altra
  prenotazione e le sue persone entrano nel gruppo;
- pacchetti dello shop, persone e trattamenti si aggiungono come in Nuovo.

| | |
|---|---|
| ![Modifica appuntamento](anteprime/55-modifica-appuntamento.png) | ![Gruppo e codice](anteprime/71-gruppo-codice.png) |

---

## 7. Spa

I comandi della spa da Home Assistant, divisi in sezioni (luci, clima,
servizi e sensori) con un riepilogo per sezione. La sotto-scheda
**Telecamere** (non per le massaggiatrici) mostra le immagini dal vivo. Con
la matita si aggiungono, spostano e nascondono i riquadri.

![Spa](anteprime/v3/v3-08-spa.png)

---

## 8. Clienti

L'elenco dei clienti con telefono, email, ultima visita e numero di visite;
i pulsanti chiamano, scrivono su WhatsApp o aprono una prenotazione. Il
cliente viene riconosciuto dal telefono (anche numeri esteri), quindi non si
creano doppioni. Manager e Amministratore possono creare e unire i clienti.

| | |
|---|---|
| ![Clienti](anteprime/v3/v3-09-clienti.png) | ![Scheda cliente](anteprime/v3/v3-10-scheda-cliente.png) |

**Scheda del cliente**: contatti, «Cliente abituale» (da 3 visite),
iscrizione alle promo, visite e prossimo appuntamento, speso (Manager e
Amministratore), note, **Promo e fedeltà** (promo ricevute, voucher fedeltà
inviati e riscattati, richieste), **punti fedeltà** con la barra verso il
premio, e lo storico degli appuntamenti.

- **Invia voucher fedeltà**: crea un voucher anche senza una visita (sconto,
  validità, spesa minima) e lo invia subito su WhatsApp o per email.
- **Crea buono** quando ha raggiunto la soglia dei punti; **Rettifica punti**.

![Punti nella scheda cliente](anteprime/45-punti-cliente.png)

### Clienti del sito

Clienti › **Sito** (3.3) riunisce le persone che arrivano dal sito, una
sola volta ciascuna: chi si è **iscritto alla newsletter**, chi ha
**acquistato nello shop** e chi ha **prenotato dal modulo del sito**.
Accanto al nome compaiono da dove arriva, gli acquisti, il **codice sconto
della newsletter** con la scadenza (barrato se usato o scaduto) e se può
ricevere offerte. I filtri in alto mostrano un gruppo alla volta; ⋮ apre la
scheda cliente, chiama, scrive su WhatsApp, copia l'email o ferma le
offerte a quella persona.

**Punti fedeltà degli acquisti sul sito** (3.23.1): chi ha comprato nello
shop ha una scheda cliente, creata da sola alla sincronizzazione, e
guadagna i punti di tutto quello che ha speso sul sito, ordini passati
compresi (nella scheda: «Acquisti sul sito»). Un voucher comprato sul sito
conta una volta sola. ⋮ › **Apri la scheda cliente** funziona per tutte le
persone del sito: se la scheda non c'è, viene creata con nome, telefono ed
email del sito.

![Punti degli acquisti sul sito](anteprime/161-punti-acquisti-sito.png)

L'elenco si aggiorna da solo ogni ora (o con **Aggiorna dal sito**) e
richiede il plugin WordPress **Spa Booking Connector 1.2.0** (vedi Shop
online).

**Nuova campagna**: si scelgono i gruppi (iscritti alla newsletter, chi ha
acquistato, chi ha prenotato dal sito accettando le offerte, chi ha un
codice sconto ancora valido), oggetto e testo con i segnaposto `{nome}`,
`{cognome}`, `{codice_sconto}`, `{sconto}`, `{scadenza_sconto}` e
`{link_prenota}`. *Anteprima*, *Invia prova*, poi **Invia**: le email
partono in sottofondo, una al secondo, e la barra mostra l'avanzamento.
Ognuno riceve una sola email anche se è in più gruppi, e in fondo c'è il
link per cancellarsi. Il tasto ✉ sulla riga manda un'email a quella sola
persona.

> Ricevono offerte solo gli iscritti alla newsletter, chi ha acquistato
> (offerte su servizi simili) e chi ha messo la spunta nel modulo; mai chi
> ha cancellato l'iscrizione. Gmail invia circa 500 email al giorno: per
> liste più lunghe conviene un account SMTP.

| | |
|---|---|
| ![Clienti del sito](anteprime/91-clienti-sito.png) | ![Sul telefono](anteprime/92-clienti-sito-telefono.png) |

![Nuova campagna](anteprime/93-campagna-sito.png)

---

## 9. Partner

In Clienti › **Partner** ci sono le strutture e le persone che portano
ospiti (hotel, agenzie, B&B…). *Nuovo partner* o **Importa file** (CSV da
Excel; *Modello* scarica un esempio; chi ha la stessa email non viene
duplicato). La lista mostra 40 partner alla volta (*Mostra altri 100*,
*Mostra tutti*): con centinaia di partner la scheda si apre subito; la
ricerca e i filtri cercano sempre in tutti.

Toccando un partner si apre la sua **scheda**: link da copiare, punti con la
barra verso il premio, **Genera voucher e invia** (crea una gift card del
valore del premio, toglie i punti e la manda su WhatsApp o per email),
**Invia voucher fedeltà**, rettifiche, iscrizione alle email, e le
prenotazioni dei suoi ospiti con importo e punti.

| | |
|---|---|
| ![Scheda partner](anteprime/68-scheda-partner.png) | ![Programma partner](anteprime/69-programma-partner.png) |

**Sul telefono** (3.2) ogni partner è una riga compatta: nome, codice,
città e punti, il tasto **Invia email** e **⋮** con le altre azioni (scheda,
Chiama, WhatsApp, Locandina A5, Copia il link, Modifica, Elimina). Importa,
Modello e Svuota lista sono nel menu **⋯** accanto a *Nuovo partner*.

**Invia email** (dalla riga, dal ⋮ o dalla scheda) manda a quel solo
partner:

- la **locandina A5 per i suoi ospiti**, oppure
- una delle **campagne partner** (solo a lui; la campagna resta da inviare
  agli altri).

La locandina ha il titolo **Spa Sciacca**, cosa offre la spa, i prezzi, lo
sconto riservato agli ospiti del partner e il **codice QR**: inquadrandolo,
l'ospite arriva alla pagina di prenotazione con il codice del partner già
inserito. Nell'email la locandina è un'immagine: toccandola si apre la
pagina per **stamparla in A5 o salvarla in PDF**. *Locandina A5* nel menu
apre la stessa pagina per stamparla subito alla reception.

| | |
|---|---|
| ![Partner sul telefono](anteprime/86-partner-telefono.png) | ![Invia email al partner](anteprime/87-partner-invia-email.png) |
| ![Locandina A5](anteprime/88-locandina-a5.png) | ![Email con la locandina](anteprime/89-locandina-email.png) |

Per l'invio servono: Configurazione › Email attiva, la pagina di
prenotazione dei partner (Programma partner, passo 1) e l'indirizzo
pubblico in Impostazioni › Sito web (il QR e il link della locandina devono
aprirsi da fuori). Ai partner disiscritti o senza email il tasto è spento.

**Programma partner** (Configurazione › Promo › Programma partner):

1. **Il link dei partner**: la pagina del sito con il modulo; ogni partner
   ha il suo link (`?partner=CODICE`) e il modulo compila da solo il codice,
   che l'ospite non vede. Il sito lo ricorda per 30 giorni.
2. **Sconto agli ospiti** (es. 10%, anche diverso per partner): il modulo lo
   annuncia, l'appuntamento nasce col prezzo scontato e la conferma mostra
   lo sconto.
3. **Punti al partner** per ogni euro pagato dai suoi ospiti; un
   appuntamento annullato toglie i suoi punti.
4. **Il premio**: punti necessari, valore del buono e messaggio.
5. **La locandina**: titolo, sopratitolo e sottotitolo, le voci di cosa
   offre la spa (icona, titolo e descrizione, fino a 10), i prezzi (fino a
   4), l'invito sotto al QR, «come funziona» (`{sconto}` diventa lo sconto
   del partner), il piè di pagina e il testo dell'email. **Anteprima
   locandina** la mostra con i testi non ancora salvati; **Invia prova** la
   manda a un tuo indirizzo.

![Editor della locandina](anteprime/90-locandina-editor.png)

**Campagne partner**: email ai partner già pronte (oggetto e testo con i
segnaposto), con anteprima, *Invia prova* e invio in un giorno preciso o a
mano. Ogni email ha il link «Cancella l'iscrizione».

> In Italia le email promozionali richiedono il consenso preventivo del
> destinatario (art. 130 Codice Privacy), anche verso le aziende.

---

### Agenzie (3.36)

In Clienti › **Agenzie** ci sono le agenzie che mandano clienti alla spa.

- **Nuova agenzia**: compili nome, referente, telefono, email, città,
  indirizzo, partita IVA, **commissione (%)** e note. Con **Carica il logo**
  scegli un PNG o un JPG, che viene rimpicciolito da solo. Con l'icona della
  matita la modifichi; togliendo *Attiva* l'agenzia non compare più nelle nuove
  prenotazioni.
- **Scarica il modello** scarica `agenzie-modello.csv`, un file che Excel apre,
  con le colonne giuste e due righe di esempio: *Nome agenzia; Referente;
  Telefono; Email; Città; Indirizzo; Partita IVA; Commissione %; Note*.
  Compilalo con un'agenzia per riga, salvalo come CSV e caricalo con
  **Importa file**. Prima di importare vedi quante agenzie ci sono. Un'agenzia
  già presente (stessa email, o stesso nome e città) non viene duplicata:
  prende solo i dati che le mancavano. Il logo si aggiunge poi dalla modifica.
- **Commissioni del mese**: scegli il mese e vedi, per ogni agenzia e in
  totale, gli appuntamenti, il loro valore e la commissione da riconoscere.
  Gli appuntamenti annullati non contano.

![Agenzie](anteprime/183-agenzie.png)

![Modifica agenzia](anteprime/184-agenzia-modifica.png)

**Sulle prenotazioni.** In Nuovo › Cliente si sceglie *Mandato da un'agenzia*.
Nel dettaglio di un appuntamento la riga **Agenzia** permette di cambiarla o
toglierla, e vale per tutta la prenotazione. In **agenda** gli appuntamenti
dell'agenzia mostrano il suo **logo**, o le iniziali se il logo non c'è, con il
nome dell'agenzia. Il logo compare anche in Uscite, in Prossimi arrivi e
nell'elenco sul telefono.

![Logo dell'agenzia in agenda](anteprime/182-agenda-logo-agenzia.png)

## 10. Voucher

![Voucher](anteprime/v3/v3-12-voucher.png)

- **Riepilogo**: attivi, in scadenza nei prossimi 30 giorni, riscattati nel
  mese e (Manager) valore delle gift card attive. Toccando un numero si filtra.
- **Filtri**: Tutti, Attivi, In scadenza, Riscattati, Scaduti, Fedeltà,
  **Newsletter**; la ricerca trova anche chi ha creato il voucher.
- **Newsletter** (3.3): i codici sconto che il sito regala a chi si iscrive
  alla newsletter, con cliente, email, sconto, spesa minima, scadenza e
  stato (Valido, Scade tra N giorni, Usato, Scaduto). ✓ lo segna usato in
  spa e lo segna usato anche sullo shop; un codice usato sullo shop risulta
  usato anche qui.

![Codici della newsletter](anteprime/94-voucher-newsletter.png)
- **Ogni voucher è un biglietto** colorato secondo lo stato, con codice,
  destinatario, chi l'ha regalato, trattamenti per persona, scadenza e
  **Creato da**. Azioni: *Copia*, *Prenota* (apre la prenotazione già
  compilata), *Invia* su WhatsApp, *Scadenza* ed *Elimina* (Manager).
  Per un voucher venduto sul sito *Scadenza* salva la nuova data anche in
  WordPress (Buoni PDF), anche se è già scaduto, e lascia una nota
  nell'ordine (3.13, plugin 1.7.0); i voucher del sito già scaduti compaiono
  tra gli *Scaduti* proprio per poterli prorogare.

**Nuovo voucher in tre passi**: acquirente e destinatario; persone,
trattamenti, accessori e gift card in euro; riepilogo. *Crea voucher* chiede
il **PIN** di chi lo vende, che resta firmato sul voucher.

| | |
|---|---|
| ![Nuovo voucher](anteprime/09-voucher-nuovo.png) | ![Firma con il PIN](anteprime/21-voucher-pin.png) |

**Clienti e punti fedeltà** (3.23): dopo la firma si apre un popup.

- **Acquirente**: viene registrato tra i clienti (o aggiornata la sua scheda,
  riconosciuta dal telefono) e riceve subito i **punti dell'acquisto**
  (valore del voucher × punti per euro). Con la spunta, gli parte un
  **WhatsApp di conferma** con i punti, il saldo e quanto manca al premio,
  **senza il codice del voucher**. Il testo si cambia in Configurazione ›
  Promo › Punti fedeltà, passo 5.
- **Destinatario**: viene registrato tra i clienti **senza punti**. Quando
  prenota pagando con il voucher non ne guadagna; quando paga lui (contanti,
  carta…) li guadagna come tutti.
- Se sono la stessa persona, c'è una sola scheda.
- **Non ora**: i punti restano da dare; sul voucher compare **Assegna
  punti**, che riapre il popup.
- **Voucher comprati sul sito**: acquirente e destinatario vengono
  registrati e l'acquirente riceve punti e WhatsApp in automatico, alla
  sincronizzazione con lo shop.

| | |
|---|---|
| ![Clienti e punti fedeltà](anteprime/158-voucher-clienti-punti.png) | ![Messaggio dei punti](anteprime/159-messaggio-punti-voucher.png) |

**Voucher creati prima** (3.23.1): se l'acquirente o il destinatario non è
ancora tra i clienti, sul voucher c'è **Crea clienti**, che apre lo stesso
popup. Per un voucher vecchio il WhatsApp dei punti è spento (si può
accendere); se l'acquirente era già cliente, i suoi punti erano già contati.
**Modificando e salvando** un voucher, acquirente e destinatario vengono
registrati da soli (i punti restano da dare con *Assegna punti*).

![Crea clienti su un voucher](anteprime/160-voucher-crea-clienti.png)

**Voucher di un pacchetto** (3.20.3): nel passo *Persone e trattamenti*, in
alto, si sceglie il **pacchetto** dal menu (con *Cerca pacchetto* quando sono
più di otto; quelli di Configurazione › Pacchetti). Il
voucher si compila da solo: tante persone quante sono quelle del pacchetto,
ognuna con i suoi trattamenti e accessori; i nomi già scritti restano e si
può ancora cambiare a mano. Il voucher ricorda il nome del pacchetto e ha
come valore il suo prezzo.

![Voucher di un pacchetto](anteprime/143-voucher-modifica.png)

**Modificare un voucher** (3.20.4, solo amministratore): **Modifica** sul
voucher chiede **prima il PIN di un amministratore** (3.20.6, «Accedi alla
modifica») e solo dopo lo riapre negli stessi tre passi, con il **codice che resta lo
stesso** e la stessa scadenza. Si cambiano acquirente, destinatario e
telefoni; persone, trattamenti e pacchetto finché il voucher non è stato
usato (dopo, solo nomi e telefoni). *Salva modifiche* chiede sempre il **PIN
di un amministratore** e la modifica resta registrata con il suo nome.

| | |
|---|---|
| ![Pulsante Modifica](anteprime/145-voucher-modifica-pulsante.png) | ![PIN dell'amministratore](anteprime/144-voucher-pin-admin.png) |

![PIN per accedere alla modifica](anteprime/149-voucher-pin-modifica.png)

I voucher venduti sullo **shop online** arrivano da soli con l'etichetta
«Sito» (vedi [Shop online](#14-shop-online-woocommerce)). I **voucher
fedeltà** nascono all'uscita, a mano dalla scheda cliente o come premio punti.

---

### Abbonamenti (3.34)

Un abbonamento è un voucher **personale, non cedibile a terzi**, con un numero
di ingressi per uno o più trattamenti: per esempio 10 ingressi Spa, oppure 10
ingressi Spa e 5 massaggi. Lo vende la reception da Voucher › **Nuovo
abbonamento**:

- **Tipo**: *Personale* (un titolare) o *Di coppia*. Per la coppia si scrivono
  tutti e due i nomi, e ogni ingresso vale per tutte e due le persone.
- **Titolare**: nome e telefono (WhatsApp). Il telefono è obbligatorio, perché
  è quello che riconosce il titolare quando prenota.
- **Trattamenti**: uno per riga, con il numero di ingressi
  (*Aggiungi un trattamento* per gli altri).
- **Validità**: 1 anno, 2 anni o fino a una data. Poi il **prezzo pagato** e le
  note.
- **Crea abbonamento** chiede il PIN, come i voucher. Se la casella è spuntata,
  il titolare lo riceve subito su WhatsApp. Il messaggio dice che è personale e
  che un appuntamento non disdetto conta come ingresso usato.

![Nuovo abbonamento](anteprime/180-nuovo-abbonamento.png)

Mentre compili, a destra c'è il **Riepilogo** (3.38): il totale di ogni
trattamento (ingressi × prezzo di listino; per la coppia × 2 persone), il
**totale a listino** e il **prezzo consigliato** per *1 anno* e per *2 anni*,
con lo sconto e il risparmio. **Usa** sceglie quella validità e scrive il
prezzo. Se scrivi tu un prezzo, il riepilogo mostra lo sconto reale sul
listino. Gli sconti consigliati, per default 20% per 1 anno e 10% per 2 anni,
si cambiano in Configurazione › Notifiche › Abbonamento venduto.

![Riepilogo del nuovo abbonamento](anteprime/186-abbonamento-riepilogo.png)

**PDF** (3.39). Nel riepilogo, **Anteprima PDF** mostra come sarà
l'abbonamento prima di crearlo. In ogni abbonamento della lista, **PDF** lo
apre con gli ingressi usati e quelli rimasti, e da lì lo puoi **Scaricare** o
**Inviare su WhatsApp**. Quando l'abbonamento è creato con «Invialo subito»,
e con **Invia**, il titolare riceve su WhatsApp il messaggio e anche il PDF.
Per la coppia lo ricevono tutte e due le persone che hanno un telefono. Il PDF
parte con WhatsApp integrato o con WAHA.

![PDF dell'abbonamento](anteprime/187-abbonamento-pdf.png)

Nel filtro **Abbonamenti** ogni abbonamento mostra la barra degli ingressi di
ogni trattamento («3 di 10 usati · restano 7») e la scadenza. Sotto ci sono i
pulsanti:

- **Usa un ingresso**: per chi arriva senza prenotazione. Scegli i
  trattamenti di oggi e, se vuoi, avvisi il cliente.
- **Invia**: rimanda l'abbonamento su WhatsApp con gli ingressi rimasti.
- **Ingressi**: lo storico, con data, motivo (entrata, a mano, assente senza
  avviso) e chi l'ha registrato. *Annulla ingresso* restituisce un ingresso
  scalato per sbaglio.
- **Elimina**: solo per gli amministratori.

![Abbonamenti](anteprime/179-abbonamenti.png)

**Prenotare con l'abbonamento.** Nel dettaglio di un appuntamento del titolare,
per un trattamento compreso nell'abbonamento, la riga **Abbonamento** mostra
*Usa ABB-…*. Premendolo, l'appuntamento risulta pagato dall'abbonamento: il
prezzo del trattamento va a zero, e gli accessori restano da pagare. In una
prenotazione di coppia vale per tutte e due le persone. Se il cliente non è un
titolare, l'abbonamento non si può usare.

- L'ingresso si scala a **Registra entrata**, e il titolare riceve su WhatsApp
  quanti ne restano. Se annulli l'entrata, l'ingresso torna. Per una coppia si
  scala un ingresso solo, anche se entrano tutte e due.
- Un appuntamento **annullato** (il cliente ha avvisato) non consuma niente.
- Se il cliente **non viene e non ha avvisato**, dal giorno
  dell'appuntamento compare **Assente senza avviso**: l'ingresso viene scalato
  e il cliente riceve il messaggio.
- **Togli** riporta l'appuntamento al suo prezzo.

Messaggi, in Configurazione › Notifiche › **Abbonamenti**:

- *Abbonamento venduto*;
- *Ingresso usato*: avvisa anche quando resta l'ultimo ingresso o sono finiti;
- *Abbonamento in scadenza*: una volta, per default 30 giorni prima, se restano
  ingressi.

## 11. WhatsApp e Telegram

La scheda **WhatsApp** mostra tutto quello che passa da Spa Booking: i
messaggi degli ospiti, conferme, promemoria e richieste d'acconto inviati,
le offerte agli operatori e le loro risposte, i report. Sotto ogni messaggio
c'è chi l'ha mandato («Automatico» se è partito da solo). Filtri *Ospiti* /
*Operatori* e ricerca; *Crea richiesta* e *Salva cliente* dalla chat. Ogni
pulsante WhatsApp della card (agenda, scheda, clienti) apre qui la chat di
quel numero, anche se non avete mai scritto prima.

![WhatsApp](anteprime/v3/v3-13-whatsapp.png)

**WhatsApp di Gestione Hotel** (3.25): se l'hotel usa Gestione Hotel e ha
già collegato lì il suo numero, Spa Booking può usare lo stesso numero
invece di collegarne uno suo. In Configurazione › WhatsApp premi *WhatsApp di
Gestione Hotel*, scrivi l'indirizzo di Gestione Hotel e incolla la chiave
creata in Gestione Hotel › Comunicazioni › Collega WhatsApp › Spa Booking,
poi *Salva e usa Gestione Hotel*. Da quel momento conferme, promemoria,
offerte e risposte partono dal numero dell'hotel; i messaggi degli ospiti e
degli operatori arrivano qui come prima e si vedono anche nella chat di
Gestione Hotel, dove i messaggi della spa hanno l'autore «Spa Booking». Il
numero si collega e si scollega in Gestione Hotel; per tornare al
collegamento proprio premi *Collegamento di Spa Booking*.

**La chat nelle schede** (3.5): la stessa conversazione si legge e si
continua senza cambiare pagina:

- nella **scheda dell'appuntamento**, sezione *Chat WhatsApp*, con due
  linguette: il **cliente** e l'**operatrice** dell'appuntamento (offerte,
  conferme e risposte);
- nella **scheda del cliente** (Clienti) e nella **scheda dell'operatrice**
  (Configurazione › Operatori).

Quando un cliente scrive, accanto al suo nome in agenda (timeline, schede ed
elenco) compare un **pallino verde** finché qualcuno non apre la sua chat.
Il riquadro della chat ha il bordo verde WhatsApp e il pulsante d'invio è
tondo e verde (3.10).

**Risposte dal telefono** (3.11): quello che scrivi dal cellulare (o da
WhatsApp Web) sul numero della SPA compare anche nella chat di Spa Booking,
con la scritta *Dal telefono*, foto comprese; e la chat risulta letta. Con
WhatsApp integrato funziona da sé; con un server WAHA va aggiunto l'evento
`message.any` al webhook della sessione in WAHA. I messaggi scritti prima dell'aggiornamento
non vengono recuperati.

![Chat nella scheda](anteprime/117-chat-verde.png)

**Incolla un'immagine e manda un vocale** (3.32): nella casella del messaggio
si può incollare con **Ctrl+V** (⌘+V sul Mac) un'immagine copiata o uno
screenshot del desktop (es. Win+Shift+S, poi Ctrl+V): compare come allegato,
si aggiunge un testo se serve e si preme Invia. Il tasto **🎤** registra un
**messaggio vocale** con il microfono del computer o del telefono (il browser
chiede il permesso la prima volta): parte il tempo, 🗑 annulla, ➤ ferma e
invia (al massimo 5 minuti). Arriva come vocale di WhatsApp, con il tasto play:
con WhatsApp integrato dalla 3.32.1, con WAHA, e con il WhatsApp di Gestione
Hotel dalla 0.89 (prima come file audio). Dalla 3.32.2 il vocale parte con la
durata e le barre, come quelli registrati sul telefono: prima il telefono
poteva dire «problema del file». I vocali ricevuti e inviati si ascoltano
nella chat con **Ascolta**.

| | |
|---|---|
| ![Vocale](anteprime/175-whatsapp-vocale.png) | ![Immagine incollata](anteprime/176-whatsapp-incolla.png) |

**Elimina per tutti** (3.29): accanto all'ora dei messaggi inviati da Spa
Booking c'è un piccolo cestino. Si preme, si conferma, e il messaggio sparisce
dal WhatsApp del destinatario, che vede «Questo messaggio è stato eliminato».
In Spa Booking resta barrato, con chi l'ha eliminato e quando. Lo può fare
chiunque usi la chat. Limiti di WhatsApp: solo entro circa **2 giorni**
dall'invio, e se il destinatario l'ha già letto (o ha visto l'anteprima nella
notifica) non si può rimediare. Si possono eliminare i messaggi inviati dalla
3.29 in poi, con WAHA, con WhatsApp integrato (dalla 3.32.1) o con il
WhatsApp di Gestione Hotel (dalla 0.89 di Gestione Hotel).

| | |
|---|---|
| ![Elimina per tutti](anteprime/170-elimina-per-tutti.png) | ![Sul telefono](anteprime/171-elimina-per-tutti-telefono.png) |

**Avvisi, la campanella** (3.10): la campanella in alto conta tutti i nuovi
avvisi e, toccata, apre l'elenco **Avvisi**, il più recente in cima:

- le **richieste dal sito** non ancora aperte (chi, cosa, per che giorno);
- le **chat WhatsApp** con messaggi non letti (ospiti, operatrici e gruppi),
  con l'ultimo messaggio e quanti ne sono arrivati.

Le linguette *Tutti · Richieste dal sito · WhatsApp* filtrano; toccando un
avviso si apre la richiesta o la chat, e l'avviso sparisce. **Segna tutto
come letto** svuota l'elenco. Chi non vede le richieste o la chat non ne
riceve gli avvisi.

| | |
|---|---|
| ![Avvisi](anteprime/115-avvisi.png) | ![Avvisi sul telefono](anteprime/116-avvisi-telefono.png) |

**Foto e file**: con 📎 si allega un'immagine o qualsiasi file (PDF,
listino, ricevuta… fino a 12 MB; le foto grandi vengono ridotte); il testo
scritto diventa la didascalia. Le foto, i documenti, i video e i vocali
ricevuti restano nella chat: la foto si apre grande toccandola, il file si
scarica. Serve **WhatsApp integrato** o **WAHA** (con il collegamento
tramite rest_command si inviano solo testi).

In **Impostazioni › Generale › Chat WhatsApp** si sceglie se mostrare la
scheda WhatsApp nel menu in alto e la chat nelle schede.

| | |
|---|---|
| ![Chat con il cliente](anteprime/101-chat-appuntamento.png) | ![Chat con l'operatrice](anteprime/102-chat-operatrice.png) |
| ![Foto e file](anteprime/103-chat-whatsapp-allegati.png) | ![Foto aperta](anteprime/104-chat-foto.png) |

![Impostazioni della chat](anteprime/105-impostazioni-chat.png)

**Collegamento WhatsApp** (Configurazione › Notifiche › Collegamenti): Spa
Booking si collega da solo al numero dell'hotel, come WhatsApp Web. Premi
**Collega WhatsApp** e dal telefono dell'hotel: WhatsApp › Dispositivi
collegati › Collega un dispositivo, inquadra il QR (oppure *Ottieni codice*
con il numero). *Prova WhatsApp* manda un messaggio di prova.

**Bot Telegram integrato**, senza l'integrazione Telegram di Home Assistant:

1. su Telegram scrivi a **@BotFather** › `/newbot` e copia il token;
2. incollalo in Collegamenti e premi **Salva e collega**;
3. ogni operatore cerca il bot e scrive **/start**: il bot risponde con il
   codice della sua chat, che compare anche nella card con *Copia codice*;
4. incolla il codice nel campo Telegram della scheda dell'operatore.

Le offerte arrivano con i pulsanti Accetto / Rifiuto. Un bot si legge da un
solo programma: se era usato dall'integrazione Telegram di Home Assistant,
rimuovila (la card lo segnala). Dalla 3.15.1 lo stato si aggiorna da solo
ogni 30 secondi, un rallentamento della rete non viene più mostrato come
errore, e l'errore dice cosa fare: *un altro programma legge lo stesso bot*
(integrazione Telegram di Home Assistant o una seconda copia di Spa Booking,
come Spa Booking Web), *token non valido*, *Telegram chiede di rallentare*.

![Collegamenti](anteprime/v3/v3-18-collegamenti.png)

---

## 12. Configurazione

Solo per l'Amministratore. Su schermo largo il menu è una colonna a
sinistra, sul telefono una striscia di icone. In ogni pagina la barra
**Salva** compare solo quando cambi qualcosa.

### Categorie

Dalla 3.24.0 le categorie dei trattamenti stanno in **Configurazione ›
Trattamenti › Categorie**, non più come voce a sé del menu.

Ogni categoria ha un colore, se richiede un'operatrice, la **pausa** dopo i
trattamenti, i **giorni** e le **fasce** di mattina e pomeriggio in cui
accetta prenotazioni, e **Non sovrapporre con**: le categorie con cui non
deve mai condividere l'orario (vale nei due sensi e non si può forzare).

![Categorie](anteprime/v3/v3-14-categorie.png)

**Capienza** (3.4), in fondo alla scheda della categoria:

- **Massimo N persone insieme nello stesso orario**: conta tutti i
  trattamenti della categoria, una persona per appuntamento, in ogni
  momento dell'appuntamento (es. Massaggi: 3; se alle 17 ci sono già tre
  massaggi, il quarto non entra finché uno non finisce).
- **Ingressi: massimo N persone ogni 5, 10, 15… minuti**: in qualsiasi
  intervallo di quella durata possono iniziare al massimo N persone (es.
  Spa: 6 ogni 15 minuti, quindi 16:00 sei persone, 16:15 altre sei, 16:30
  le ultime quattro fino a 16 insieme).
- **Vale per gli inizi dalle … alle …**: facoltativo; vuoto = tutto il giorno.
- **La reception può forzare**: senza la spunta il limite è rigido e
  l'orario pieno mostra subito il popup «Fascia oraria già occupata»; con la
  spunta il popup «Capienza al massimo» offre **Prenota comunque**, per far
  entrare un gruppo intero alla stessa ora (anche più di 16 persone).

Il modulo del sito non mostra mai gli orari pieni. Spostare o modificare
un appuntamento senza cambiare orario non rifà il controllo.

| | |
|---|---|
| ![Capienza della categoria](anteprime/97-capienza-categoria.png) | ![Le regole nelle categorie](anteprime/98-capienza-categorie.png) |
| ![Orario pieno](anteprime/99-capienza-piena.png) | ![Prenota comunque](anteprime/100-capienza-forza.png) |

**Interruzione** (3.20.5), sotto la capienza: la spunta **Si può
interrompere per un trattamento** va messa solo sull'*Ingresso spa
condiviso*. L'ospite con ingresso spa 16:00–18:00 e massaggio alle 17:00
esce dalla spa, fa il massaggio e poi rientra:

- la prenotazione **non viene più bloccata** come sovrapposizione della
  stessa persona (due massaggi o due trattamenti con operatrice nello
  stesso orario restano bloccati, e l'operatrice resta occupata);
- al salvataggio (nuova prenotazione o modifica) Spa Booking chiede **ogni
  volta**: «Massaggio delle 17:00 interrompe l'ingresso (16:00–18:00).
  Allungare l'ingresso di 60 minuti, fino alle 19:00?». **OK** allunga
  l'ingresso del tempo passato fuori, **Annulla** lo lascia com'è;
- in agenda (scheda ed Elenco) l'ingresso mostra «Interrotto 17:00–18:00 per
  Massaggio… · allungato di 60 min».

| | |
|---|---|
| ![Interruzione nella categoria](anteprime/146-categoria-interruzione.png) | ![Ingresso interrotto nella scheda](anteprime/147-scheda-interrotto.png) |

![Ingresso interrotto nell'Elenco](anteprime/148-elenco-interrotto.png)

### Trattamenti

Divisi per categoria: durata, prezzo, **aliquota IVA** (22, 10, 5, 4, 0% o
predefinita), persone insieme (minimo e massimo), attivo, visibile sul sito,
operatrici abilitate. Con la **matita** si cambia l'ordine: trascina le
categorie e i trattamenti dalla maniglia ⋮⋮ (le categorie si possono
chiudere). L'ordine vale per il sito e per tutti i menu.

| | |
|---|---|
| ![Trattamenti](anteprime/v3/v3-15-trattamenti.png) | ![Ordinare i trattamenti](anteprime/76-ordina-trattamenti.png) |

### Pacchetti

Tre schede: **Pacchetti**, **Categorie**, **Tag** (3.24.0).

**Pacchetti**: quelli creati qui («Creato qui») e quelli dello shop
abbinati ai trattamenti («Shop»), in un'unica lista. **Nuovo pacchetto**
chiede nome, persone, trattamenti (uguali per ogni persona), accessori
inclusi, valore del pacchetto (per tutte le persone; sotto si vede il
prezzo a listino), categoria, tag, nota e se è attivo. Un pacchetto spento
resta in fondo alla lista ma non si può scegliere. Dei pacchetti dello shop
la matita cambia solo categoria e tag: trattamenti, accessori e persone si
cambiano in Shop online, il prezzo è quello del sito. Due spunte decidono
dove si vedono (**Modulo web**, **Reception**) e si trascinano per cambiare
l'ordine; in alto si cerca per nome e si filtra per categoria o tag. Per
togliere dal modulo del sito l'intera sezione Pacchetti c'è «Mostra la
sezione Pacchetti» in Impostazioni › Sito web.

**Categorie** e **Tag**: si aggiungono con nome e colore, si rinominano,
si riordinano e si eliminano (un'eliminazione li toglie anche dai
pacchetti). Ogni pacchetto ha una categoria e quanti tag servono.

![Pacchetti](anteprime/74-config-pacchetti.png)


**Nei messaggi all'ospite** (3.20.6: conferma, riepilogo, modifica,
richiesta) un pacchetto è un blocco solo: nome e **prezzo del pacchetto**,
poi ogni persona con i suoi trattamenti e gli accessori inclusi. Niente
prezzo scontato trattamento per trattamento; con più pacchetti c'è anche il
**Totale pacchetti**. Due coppie con lo stesso pacchetto: il pacchetto
compare due volte, ognuno con le sue persone.

```
📦 *Coccole di coppia* · 150,00 €
   • Persona 1: 10:00–11:30 Ingresso Spa 90 min, 11:30–12:20 Massaggio schiena · inclusi: Accappatoio, Ciabattine · in più: Wellness Kit 5,00 €
   • Persona 2: 10:00–11:30 Ingresso Spa 90 min, 11:30–12:20 Massaggio schiena · inclusi: Accappatoio, Ciabattine
📦 *Coccole di coppia* · 150,00 €
   • Persona 3: …
   • Persona 4: …
📦 Totale pacchetti: 300,00 €
```

| | |
|---|---|
| ![Totali con accessori inclusi](anteprime/150-totali-pacchetto.png) | ![Riepilogo con accessori inclusi](anteprime/151-riepilogo-pacchetto.png) |


**Pacchetti per una persona creati qui** (3.24.2): compaiono anche loro nel
menu dei pacchetti di Nuovo appuntamento e Nuova richiesta e nel modulo del
sito, con gli interruttori **Modulo web** e **Reception** come gli altri. I
prodotti dello shop per una persona restano fuori dal menu (si usano per i
voucher).

| | |
|---|---|
| ![Pacchetto per una persona](anteprime/162-pacchetto-una-persona.png) | ![Menu dei pacchetti](anteprime/163-menu-pacchetti-reception.png) |

**Accessori di una persona con più trattamenti** (3.24.2): l'accessorio
scelto per una persona (per esempio il Drink) vale per tutta la
prenotazione e si paga **una volta**, sul suo primo trattamento: ingresso +
massaggio con Drink da 10 € = trattamenti + 10 €, non + 20 €.

### Accessori

Kit, accappatoio, cuffia, ciabattine… con simbolo, prezzo e aliquota IVA.
Tra i simboli ci sono anche **Camera** e **Lettino** (3.17.2), per esempio per
la camera dei pacchetti day spa.

**Visibile sul modulo web** (3.17.2): spento, l'accessorio non compare sul
sito (per esempio tra i contenuti di un pacchetto), ma resta in Nuovo
appuntamento e nelle prenotazioni. Nell'elenco porta la scritta *non sul sito*.

| | |
|---|---|
| ![Accessori](anteprime/131-accessori-web.png) | ![Camera e modulo web](anteprime/132-accessorio-camera.png) |

### Operatori

Nome, telefono con prefisso, WhatsApp e/o Telegram, **genere** (per la
preferenza dell'ospite), **priorità** per le offerte automatiche, trattamenti
che fa, attivo.

![Operatori](anteprime/v3/v3-16-operatori.png)

### Fasce bloccate

Chiusure della spa intera, di una categoria o di un'operatrice, a giornata o
con orario. Per i periodi lunghi, **Escludi i giorni** lascia aperti alcuni
giorni (es. tutto novembre chiuso tranne i sabati).

![Fasce bloccate](anteprime/v3/v3-25-blocchi.png)

**Blocca giorni dall'agenda** (3.22): **due tocchi di fila sullo stesso
giorno** — nella striscia dei giorni dell'agenda o nella vista Mese — aprono
*Blocca giorni*:

- **Dal giorno** (quello toccato) e **Fino al**, per un giorno solo o un
  periodo;
- i **giorni della settimana**: tutti bloccati (lucchetto rosso), tocca
  quelli da lasciare aperti, per esempio il sabato. Sotto si legge quanti
  giorni verranno bloccati;
- **Cosa**: tutta la spa, una categoria o un'operatrice; *Tutto il giorno* o
  un orario; la **motivazione** (facoltativa);
- in cima le chiusure già presenti in quel giorno, con il lucchetto per
  riaprirle; un avviso se in quei giorni ci sono già appuntamenti (il blocco
  non li annulla).

Lo possono fare gli amministratori e chi ha la scheda *Fasce bloccate*
accesa in Accessi. Un giorno chiuso per tutta la spa si legge «chiuso» nella
striscia dei giorni. Nella vista Mese il primo tocco sceglie il giorno e
*Apri la giornata* lo apre.

| | |
|---|---|
| ![Blocca giorni](anteprime/155-blocca-giorni.png) | ![Blocca giorni sul telefono](anteprime/156-blocca-giorno-telefono.png) |

![Giorno chiuso nella striscia](anteprime/157-giorno-chiuso-striscia.png)

### Notifiche

- **Messaggi agli ospiti**: ricezione richiesta, proposta di un'altra data,
  conferma, **modifica della prenotazione** (3.16), richiesta d'acconto,
  annullamento, promemoria, recensione. Per
  ognuno: invio automatico e quando, testo con anteprima e segnaposto,
  *Ripristina testo base*, *Prova su WhatsApp*.

  Il **promemoria** (3.20.1) dice anche **cosa portare**: costume da bagno,
  cuffia e ciabattine antiscivolo (obbligatorie), con ciabattine e cuffia
  acquistabili in loco a € 3,00 ciascuna. Se il testo non era stato
  cambiato si aggiorna da solo; un testo scritto a mano resta com'è (si
  aggiunge la riga oppure *Ripristina testo base*).

  ![Promemoria con «Cosa portare»](anteprime/139-promemoria-cosa-portare.png)
- **Operatrici** (3.15): i messaggi che ricevono le operatrici, modificabili
  come quelli degli ospiti (testo, segnaposto, anteprima, *Ripristina testo
  base*, *Prova su WhatsApp*):
  - *Turni da confermare*: **Proposta di turno**, **Appuntamento spostato**
    (con *Prima: …*), **Promemoria di risposta**;
  - *Avvisi*: **Nuovo appuntamento**, **Appuntamento assegnato**,
    **Appuntamento modificato**, **Non più assegnato**, **Appuntamento
    annullato**.

  Segnaposto: `{operatrice}`, `{cliente}`, `{codice}`, `{trattamento}`,
  `{durata}`, `{data}` (14-11-2026), `{giorno}` (sabato 14 novembre),
  `{ora}`, `{fine}`, `{note}`, `{note_cliente}`, `{prima}`, `{motivo}`,
  `{riepilogo}`. Una riga i cui segnaposto restano vuoti (per esempio
  *Note:* senza note) non viene inviata. Il **tempo per rispondere** e i
  passi della proposta sono in *Proposta di turno*, le ore del promemoria
  in *Promemoria di risposta* (3.15.1).

  | | |
  |---|---|
  | ![Messaggi alle operatrici](anteprime/121-messaggi-operatrici.png) | ![Sul telefono](anteprime/122-messaggi-operatrici-telefono.png) |
- **Reception** (3.31): il **promemoria delle richieste da confermare**.
  Finché una richiesta non è confermata (o eliminata), i numeri di «WhatsApp
  avvisi dal sito» (Impostazioni) ricevono un promemoria con il riepilogo:
  codice, nome e telefono, giorno, persone, trattamenti, totale indicativo,
  note e **entro quando rispondere**. Si sceglie:
  - dopo quanti minuti parte il **primo** (30 = mezz'ora dopo l'arrivo);
  - ogni quante ore si **ripete** (24 = una volta al giorno; 0 = mai);
  - **entro quando rispondere**, in ore prima del giorno e dell'ora chiesti
    (24 = richiesta per sabato alle 15:00 → entro venerdì alle 15:00);
  - l'**ultimo avviso** («⚠️ Ultimo avviso»), ore prima di quella scadenza.

  Il testo si cambia con i segnaposto ({codice}, {nome}, {telefono}, {data},
  {ora}, {persone}, {trattamenti}, {totale}, {note}, {voucher}, {origine},
  {entro}); *Anteprima* lo mostra con la prossima richiesta vera, *Invia una
  prova* lo manda al numero di prova. Parte dalle 8 alle 22 e, con due Spa
  Booking collegati, da quello che manda i messaggi automatici. In Lista
  richieste ogni richiesta mostra «Ricordata N volte».

  ![Promemoria richieste](anteprime/172-promemoria-richieste.png)
- **Report**: destinatari del report mensile, invio immediato e anteprima.
- **Ingressi SPA**: il minimo di persone alla SPA, l'avviso alla reception e
  la proposta di un altro giorno agli ospiti (sotto).
- **Collegamenti**: WhatsApp integrato e bot Telegram.

![Notifiche](anteprime/v3/v3-17-notifiche.png)

**Prenotazione modificata** (3.16): dopo **Salva** di una prenotazione
spostata (giorno, ora o trattamento) la card chiede *Avvisare l'ospite della
modifica?*: l'ospite riceve «la Sua prenotazione è stata modificata ed è
confermata» con la prenotazione com'è adesso, non una nuova conferma. Anche
il pulsante dell'appuntamento diventa *Invia modifica* finché l'ospite non è
stato avvisato. Cambiare solo note o pagamenti non conta come modifica.

![Avvisare l'ospite della modifica](anteprime/123-modifica-ospite.png)


**Massaggi del giorno alle operatrici** (3.26): in Notifiche › Operatrici,
gruppo *Programma del giorno*. All'ora scelta (una per tutte) ogni
operatrice riceve su WhatsApp (o Telegram) l'elenco dei **suoi** massaggi,
in ordine di orario: ora, trattamento, nome dell'ospite, chi lavora con lei
nei massaggi di coppia e, se vuoi, le note. Chi quel giorno non ha massaggi
non riceve niente.

- **Quando**: il giorno stesso (i massaggi di oggi) o la sera prima (quelli
  di domani); **Alle ore**: l'ora che vuoi.
- Le spunte di **Chi lo riceve** escludono un'operatrice; **Invia adesso a
  tutte** lo manda subito (per esempio dopo un cambio dell'ultimo
  momento), **Prova con dati veri** manda al numero di prova il programma
  vero della prima operatrice con massaggi.
- Parte una volta al giorno, anche dopo un riavvio; le modifiche fatte dopo
  arrivano con gli avvisi di sempre.

![Massaggi del giorno](anteprime/164-massaggi-del-giorno.png)

### Minimo ingressi alla SPA (Notifiche › Ingressi SPA)

Se in un giorno entrano meno persone del minimo (es. meno di 3), il numero di
ore scelto prima del primo arrivo (24 = il giorno prima) la reception riceve
un WhatsApp sui numeri «WhatsApp avvisi dal sito» e una notifica in Home
Assistant, con l'elenco delle prenotazioni (3.16). Si sceglie cosa conta come
ingresso (di base le categorie chiamate Spa o Ingresso) e si vedono i
prossimi giorni: un giorno in rosso si apre con un tocco.

Dalla 3.17 si decide anche **cosa fare con quelle persone**:

- **Solo l'avviso**: la reception decide e sposta a mano.
- **Proposta all'ospite, la invii tu** (di base): l'avviso dice il *giorno
  consigliato*; nella campanella compare *Pochi ingressi alla SPA*, che apre
  il giorno con le prenotazioni e i giorni vicini (chi c'è già → con loro, ✓
  = si arriva al minimo). **Proponi agli ospiti** manda su WhatsApp il
  messaggio *Proposta di un altro giorno*; **Sposta subito** sposta tutti alla
  stessa ora e invia «prenotazione modificata».
- **Proposta all'ospite, parte da sola**: con l'avviso parte anche la
  proposta del giorno consigliato.
- **Spostamento automatico**: le prenotazioni vengono spostate al giorno
  consigliato e gli ospiti ricevono «prenotazione modificata», senza
  chiedere. Va usato con attenzione.

Il giorno consigliato è, entro i giorni scelti prima e dopo (di base 3), quello
che con loro arriva al minimo, poi quello dove c'è già qualcuno, poi il più
vicino; mai oggi. Una prenotazione si sposta intera (anche il massaggio
prenotato con l'ingresso) e con gli stessi controlli di una modifica: se il
nuovo giorno non ha posto resta dov'è e lo si legge nell'esito.

**La risposta dell'ospite**: con *Se l'ospite risponde SÌ…* attivo, un «Sì» (o
«ok», «va bene», «confermo») sposta la prenotazione e le invia «prenotazione
modificata»; un «No» **annulla l'appuntamento** e le invia il messaggio di
annullamento (3.17.2). In entrambi i casi la reception riceve l'esito su
WhatsApp. Qualunque altro messaggio resta una normale chat. Nel popup una
proposta in attesa ha anche **Ha accettato** e **Ha rifiutato** (per chi
risponde a voce) e **Ritira** (la proposta sparisce, la prenotazione resta).

L'ospite non sa il perché: il messaggio parla di *motivi organizzativi* e
dice che con NO l'appuntamento viene annullato.

| | |
|---|---|
| ![Notifiche › Ingressi SPA](anteprime/128-ingressi-spa.png) | ![Il giorno con pochi ingressi](anteprime/129-proposta-no-annulla.png) |

Il testo della proposta si cambia in Notifiche › Messaggi agli ospiti ›
*Proposta di un altro giorno* (`{data}` il giorno attuale, `{nuova_data}`
quello proposto).

![Proposta di un altro giorno](anteprime/130-proposta-testo.png)


### Promo

- **Campagna promo**: le tue promo (programmata, ogni giorno, inviata,
  scaduta, bozza) e **Crea da un modello** (Natale, San Valentino, Pasqua,
  Black Friday, Weekend relax…): testo, codice e date già pronti. Si sceglie
  a chi va e quando (*Adesso*, *Un giorno preciso*, *Ogni giorno*). Si può
  allegare un **pacchetto dello shop** con prezzo in promo e link d'acquisto.
- **Voucher fedeltà**: regola dopo l'uscita (ore, sconto, spesa minima e
  massima, validità) e messaggio.
  Nell'elenco dei voucher fedeltà (3.31.1) ogni voucher ha i tasti **Invia**
  (manda subito il messaggio al cliente su WhatsApp, o per email; *Invia di
  nuovo* se era già partito), **Riscatta** (il cliente l'ha usato in spa) ed
  **Elimina**. Segnato riscattato per errore, **Annulla riscatto** lo rimette
  valido; un codice newsletter già usato anche sullo shop resta usato.
- **Punti fedeltà**: punti per euro, soglia e valore del buono premio, invio
  automatico, classifica.
- **Programma partner** e **Campagne partner**: vedi [Partner](#9-partner).

| | |
|---|---|
| ![Promo](anteprime/v3/v3-19-promo.png) | ![Pacchetto nella promo](anteprime/67-promo-pacchetto.png) |

### Email

La casella da cui partono le email (voucher, campagne, avvisi):
**Accedi con Google** (senza password, solo permesso di invio) oppure SMTP
con password (Gmail con password per le app, Outlook / Microsoft 365, Aruba,
Libero, altro). Mittente, indirizzo per le risposte, *Invia email di prova*.

![Email con Google](anteprime/48-email-google.png)

### Contabilità › Incassi

(3.19) Tutti gli incassi registrati nelle prenotazioni, in un solo elenco.

- **Periodo**: *Giorno*, *Mese*, *Anno* o *Periodo* (dal… al…), con le frecce
  per passare al precedente o al successivo.
- **Tipo di incasso**: Carta, Contante, Bonifico, Gift card, Voucher (anche
  più di uno); toccando un riquadro del riepilogo si vede solo quel tipo. La
  ricerca trova cliente, codice o trattamento.
- In alto il totale del periodo, quanti incassi e il totale di ogni tipo;
  sotto l'elenco giorno per giorno (mese per mese con *Anno*), con cliente,
  trattamento, data della visita e codice. Un incasso diviso su un gruppo è
  una riga sola.
- **Scarica PDF** e **Scarica Excel** scaricano quello che si vede, con gli
  stessi filtri: il PDF con riepilogo e tabella, l'Excel (.xlsx) con il foglio
  *Incassi* e il foglio *Riepilogo* per tipo.

La data è quella dell'incasso, non della visita: un acconto preso oggi per
una visita del mese prossimo è negli incassi di oggi.

![Contabilità › Incassi](anteprime/136-contabilita-incassi.png)

### Shop online

Vedi [Shop online](#14-shop-online-woocommerce).

### Accessi

Ogni utente con il suo ruolo; nella scheda dell'utente: **È in agenda come**
(collega l'utente alla sua operatrice), **PIN per il tablet**, **Tablet
condiviso**, nuova password, disattiva/riattiva. **Nuovo utente** crea
l'accesso di Home Assistant direttamente da qui (non amministratore, vede
solo questa dashboard). **Esci da solo dopo** imposta i minuti di
inattività del tablet.

![Accessi](anteprime/v3/v3-20-accessi.png)

**Menu visibili** (3.21): nella scheda dell'utente (matita) ci sono tutti i
menu — Agenda, Nuovo e le sue schede, Spa e Telecamere, Clienti, Voucher,
WhatsApp e ogni scheda di Configurazione — ognuno con un **occhio**: acceso
lo vede, barrato è nascosto. All'inizio gli occhi seguono il ruolo; quello
che cambi vale solo per quell'utente e si conferma con **Salva menu**.
**Torna al ruolo** toglie le eccezioni.

- Una **scheda di Configurazione accesa si può anche usare**: per esempio
  con *Trattamenti* accesa, Laura (Reception) aggiunge e modifica i
  trattamenti. Il server le permette solo le schede accese.
- Spegnendo un menu intero si nascondono anche le sue schede; un menu con
  tutte le schede spente non compare.
- **Accessi** resta sempre agli amministratori (lucchetto), e così
  l'*Intelligenza artificiale* in Impostazioni: nessuno può darsi da solo
  altri permessi. Gli amministratori vedono sempre tutto.
- Sul tablet condiviso valgono i menu di chi entra con il PIN.

| | |
|---|---|
| ![Menu visibili di un utente](anteprime/152-accessi-menu-visibili.png) | ![Quello che vede l'utente](anteprime/153-menu-utente-reception.png) |

### Impostazioni

- **Menu** (3.24.0): l'ordine delle schede di Configurazione, per tutti gli
  utenti. Si trascina la maniglia ⋮⋮ o si usano le frecce; Impostazioni
  resta sempre in fondo. «Ripristina l'ordine iniziale» torna al solito.
- **Generale**: aspetto (Segui Home Assistant, Chiaro, Scuro), titolo della
  card, **sottomenu sul telefono**, chat WhatsApp, versione.

  **Sottomenu sul telefono** (3.12): per *Nuovo appuntamento*, *Spa* e
  *Configurazione* si sceglie come appare il menu interno sugli schermi
  stretti: **Verticale** (le icone in colonna a sinistra, come prima),
  **Pillole** (una riga in alto con icona e nome, che si scorre col dito) o
  **Barra** (tutte le voci in alto, larghe uguali, il nome sotto l'icona).
  Vale per tutti i dispositivi; si salva con *Salva* in basso. Sul computer
  il menu resta come sempre.

  ![Sottomenu sul telefono in Impostazioni](anteprime/119-sottomenu-impostazioni.png)

  ![Verticale, Pillole e Barra sul telefono](anteprime/120-sottomenu-telefono.png)
- **Dati fatturazione**: aliquota IVA predefinita e dati dell'azienda per la
  ricevuta.
- **Sito web**: richieste dal sito, orari proposti, numeri della reception
  avvisati (*Prova avviso*), indirizzo pubblico, colore, prezzi, codice da
  incollare in WordPress.
- **Intelligenza artificiale** (3.20): il collegamento per un assistente IA
  (per esempio sul computer del centralino telefonico) che lavora in Spa
  Booking come la reception. Si accende il collegamento, si dà un nome
  all'assistente (compare in «inserito da»), si crea la **chiave** (mostrata
  una volta sola: si copia nella configurazione dell'IA) e si sceglie **cosa
  può fare**: *Consultare* (listino, prezzi, pacchetti, orari liberi,
  voucher), *Ospiti e agenda*, *Richieste*, *Prenotazioni* (anche pacchetti),
  *Spostare e annullare*. Le **istruzioni** (tono, cosa proporre) l'IA le
  riceve a ogni conversazione. Sotto: gli **indirizzi** da dare all'IA (MCP
  oppure JSON semplice), **Prova uno strumento** e le **ultime chiamate**.
  I dettagli per chi configura l'IA sono in [IA.md](IA.md).

  | | |
  |---|---|
  | ![Intelligenza artificiale](anteprime/137-intelligenza-artificiale.png) | ![Indirizzi, prova e chiamate](anteprime/138-ia-indirizzi-prova.png) |
- **Collegamento** (3.27, solo amministratori): due Spa Booking su server
  diversi che lavorano come uno solo, per esempio quello di Home Assistant e
  quello di Gestione Hotel.
  1. Nello Spa Booking che l'altro può raggiungere (di solito quello con
     l'indirizzo pubblico, es. `https://hailmarchese.it`) si preme **Crea la
     chiave** e si copia: si vede una volta sola.
  2. Nell'altro si scrivono **l'indirizzo** del primo e **la chiave**, si
     sceglie cosa fare **la prima volta** (*Unisci i dati* se uno è stato
     creato copiando l'altro; *Copia da qui all'altro* o *Copia dall'altro a
     qui* per partire da uno solo) e chi manda i **messaggi automatici**,
     poi **Collega**.

  Da quel momento ogni modifica fatta da una parte arriva all'altra in pochi
  secondi: appuntamenti e richieste (nuovi, spostati, annullati, pagamenti),
  clienti e punti, voucher, chiusure e blocchi, categorie, trattamenti,
  pacchetti, accessori, operatrici, partner e le impostazioni comuni.
  Restano di ognuno: utenti e menu, chiavi e password, i collegamenti
  WhatsApp, email, Google, Telegram e shop, il modulo del sito. Se un server
  è spento, al ritorno recupera tutto; se le due parti cambiano la stessa
  cosa vince l'ultima modifica.

  **Messaggi automatici**: promemoria, richieste di recensione, voucher
  fedeltà, promo, massaggi del giorno e report partono da **un solo** Spa
  Booking (si cambia in qualsiasi momento); i messaggi mandati a mano
  partono da dove si preme il tasto.

  **Shop online** (3.30): anche i voucher del sito, le persone del sito e le
  gift card li legge solo lo Spa Booking che manda i messaggi automatici;
  l'altro li riceve con il collegamento. Quando ne resterà uno solo (per
  esempio solo Gestione Hotel), premi **Scollega** (o scegli «Questo Spa
  Booking» nei messaggi automatici): da quel momento legge lui lo shop. Il
  collegamento con lo shop (Configurazione › Shop online) deve essere acceso
  su quello che lo legge.

  **Conflitti**: se da una parte e dall'altra si prenota la stessa
  operatrice alla stessa ora, le due prenotazioni restano e una viene
  segnata come conflitto, in cima al Collegamento e nel dettaglio
  dell'appuntamento. Si sposta o si annulla quella sbagliata e si preme
  **Risolto**. In alto si vedono lo stato (verde collegato, rosso non
  raggiungibile), l'ultima sincronizzazione e **Sincronizza ora**.

  ![Collegare un altro Spa Booking](anteprime/165-collegamento-collega.png)

  | | |
  |---|---|
  | ![Collegamento attivo con un conflitto](anteprime/166-collegamento-attivo.png) | ![La chiave per farsi collegare](anteprime/167-collegamento-chiave.png) |
- **Dati e backup**: esporta/importa i clienti in CSV, scarica o ripristina
  il backup completo, **backup automatico su Google Drive** ogni giorno
  (restano gli ultimi 3, con *Ripristina*).

| | |
|---|---|
| ![Impostazioni](anteprime/v3/v3-21-impostazioni.png) | ![Backup su Google Drive](anteprime/62-backup-google-drive.png) |

---

## 13. Modulo del sito

Il modulo che gli ospiti compilano sul sito dell'hotel. Su WordPress ci sono
solo due righe (Impostazioni › Sito web › *Copia codice per il sito*): il
modulo vero arriva da Home Assistant, quindi ogni aggiornamento compare sul
sito da solo, ed è isolato dal tema del sito.

1. **Quando**: data, persone e voucher (un voucher valido sceglie già i suoi
   trattamenti). Vale anche il **codice sconto della newsletter** (3.3): il
   modulo mostra lo sconto e la spesa minima, il totale lo toglie e la
   prenotazione confermata nasce con il prezzo scontato.
2. **Cosa scegliete**: per ogni persona trattamento e orario (solo quelli
   liberi, rispettando chiusure, regole e categorie che non si accavallano),
   preferenza massaggiatrice/massaggiatore; con 2 o più persone i
   **pacchetti dello shop** (si nasconde tutta la sezione togliendo
   «Mostra la sezione Pacchetti» in Impostazioni › Sito web).
3. **I tuoi dati**: nome, cognome, telefono con prefisso, email, note e la
   spunta facoltativa «Voglio ricevere offerte e novità» (3.3).
4. **Controlla e invia**: riepilogo e, se attivo, totale indicativo (con lo
   sconto partner).

La richiesta arriva in Nuovo › Lista richieste con la campanella. Lingue:
italiano, inglese e tedesco (dal browser o con IT, EN, DE).

| | |
|---|---|
| ![Passo 1](anteprime/30-sito-f1-quando.png) | ![Pacchetti nel modulo](anteprime/73-pacchetti-sito.png) |
| ![Codice della newsletter](anteprime/95-sito-codice.png) | ![Sconto nel totale](anteprime/96-sito-codice-totale.png) |
| ![Dati](anteprime/30-sito-f3-dati-de.png) | ![Inviata](anteprime/30-sito-f5-inviata-en.png) |

---

## 14. Shop online (WooCommerce)

I voucher venduti sullo shop WooCommerce (con «Buoni PDF») arrivano in Spa
Booking da soli.

1. Carica il plugin `wordpress/spa-booking-connector.zip` in WordPress e
   attivalo (per aggiornarlo: Plugin › Aggiungi nuovo › Carica plugin ›
   «Sostituisci la versione installata»). La versione **1.2.0** passa anche
   iscritti alla newsletter, clienti dello shop e codici sconto della
   newsletter (Clienti › Sito); la **1.3.0** permette di modificare i
   prodotti da Spa Booking; la **1.4.0** aggiunge stato e disponibilità dei
   prodotti e gli ordini; la **1.5.0** lo *Stile shop* (vedi sotto); la **1.6.0** le varianti attive o
   disattivate; la **1.9.0** la *Data d'arrivo* degli ordini.
2. In Configurazione › Shop online scrivi l'indirizzo del sito, premi
   **Nuova chiave** e copia chiave e indirizzo di notifica in WordPress ›
   WooCommerce › Spa Booking.
3. *Leggi i voucher dal sito*, **Salva**, **Prova collegamento**.
4. **Abbina i prodotti**: ogni prodotto mostra in una riga cosa include;
   **Abbina** (o *Modifica*) apre quel prodotto: i trattamenti, le persone,
   gli accessori inclusi; per le gift card *Valore fisso* o *Prezzo pagato*;
   **Fatto** lo richiude. Un prodotto aperto alla volta tiene la pagina
   veloce anche con molti prodotti e trattamenti (3.10.1).

   ![Prodotti in righe compatte](anteprime/118-shop-compatto.png)

Ogni 15 minuti (e subito a ogni ordine pagato) i nuovi codici diventano
voucher «Sito»; all'**Entrata** del cliente il voucher risulta riscattato
anche su WordPress. I prodotti abbinati diventano i **pacchetti** usati in
prenotazioni, modulo del sito e promo.

Acquirente e destinatario diventano clienti: dal sito spesso arriva solo
l'email, e lo stesso nome con la stessa email è sempre la stessa scheda
(3.30). Se per errore due Spa Booking collegati avevano letto lo stesso
acquisto, alla lettura successiva resta un solo voucher per codice e le schede
doppie si uniscono, senza punti dati due volte.

**Data d'arrivo dallo shop** (3.31, plugin **1.9.0**): se nell'ordine il
cliente ha scelto la *Data d'arrivo*, la data compare nel voucher e Spa
Booking crea **da solo una richiesta** per quel giorno, con i dati di chi ha
acquistato, le persone e i trattamenti del prodotto abbinato (dall'orario di
apertura, uno dopo l'altro: l'orario è da definire) e il codice del voucher,
così confermandola il voucher risulta usato. In Lista richieste ha l'etichetta
**Shop online**; la reception riceve l'avviso e poi i promemoria. All'acquirente
non parte il messaggio «richiesta ricevuta» (l'orario non l'ha scelto lui). La
richiesta si crea una volta sola, solo per un voucher ancora attivo, non
prenotato e con la data non passata.

Il campo dello shop è libero (3.32.3): va bene «28/12/2026», ma anche
«28 dicembre 18.00», «lunedì 5 gennaio ore 10» o «28 dic». Senza l'anno vale
il primo giorno così dopo l'ordine. L'orario scritto compare nel voucher
(«ore 18:00») e la richiesta parte da quell'ora. Se a quell'ora non c'è posto
(3.32.4), la richiesta parte dall'**ora libera più vicina dello stesso
giorno**, anche prima: per esempio le 17:00 invece delle 18:00. I posti liberi
sono controllati come per il sito (operatrici e posti). La nota della
richiesta dice che ora aveva scritto il cliente. Se quel giorno non c'è
nessuna ora libera, la richiesta parte dall'apertura con «orario da
definire». Se la data non si capisce, il voucher mostra il testo scritto dal
cliente.

![Data d'arrivo con l'orario](anteprime/177-voucher-arrivo-ora.png)

| | |
|---|---|
| ![Data d'arrivo nel voucher](anteprime/173-voucher-data-arrivo.png) | ![La richiesta dallo shop](anteprime/174-richiesta-dallo-shop.png) |

**Prenotare con un voucher del sito** (3.30): scelto il voucher, i trattamenti
costano **quanto pagato dal cliente**, diviso in proporzione al listino come
nei pacchetti (es. «Relax SPA You&Me» pagato 200 €: ingresso 45,45 € e massaggio
54,55 € a persona); se il prodotto è un pacchetto, i suoi accessori risultano
inclusi. I prezzi restano modificabili nei Totali.

| | |
|---|---|
| ![Shop online](anteprime/59-shop-online.png) | ![Voucher dal sito](anteprime/60-voucher-sito.png) |

**Gift card di Spa Booking sullo shop** (3.18, plugin 1.8.0): con *Gift card
utilizzabili sullo shop* attivo (Shop online › Il collegamento), ogni gift
card venduta in Spa Booking diventa sullo shop un **codice sconto con lo
stesso codice** (es. VCH-4FQ8TD), del valore del credito rimasto e con la
stessa scadenza. L'ospite lo scrive nel carrello e il valore viene scalato dal
totale.

- Vale per **un solo acquisto**: il credito che l'ordine non usa non resta.
- Vanno sullo shop solo le gift card con solo credito (non i voucher con
  trattamenti ancora da fare), attive e non scadute.
- Usata in un ordine pagato, qui risulta **riscattata** con *Usata sullo
  shop* e il numero dell'ordine; se l'ordine viene annullato o rimborsato il
  credito torna e il codice vale di nuovo.
- Usata in spa, scaduta o eliminata, sparisce dallo shop da sola. Nell'elenco
  dei voucher, *Anche sullo shop* indica quelle utilizzabili sul sito.
- Un coupon dello shop con lo stesso codice creato a mano non viene mai
  toccato (l'esito lo segnala).

| | |
|---|---|
| ![Gift card sullo shop](anteprime/133-gift-card-shop.png) | ![Voucher](anteprime/134-gift-card-voucher.png) |

**Categorie e scheda del prodotto** (3.6): accanto a ogni prodotto ci sono
le sue categorie del sito, e i bottoni sopra la lista la filtrano per
categoria (la ricerca trova anche il nome della categoria). Toccando il nome
del prodotto (✏️) si apre la sua scheda, letta dal sito in quel momento:

- **Nome** e **Categorie** (si toccano per aggiungerle o toglierle);
- **Prezzo** e **In offerta** (vuoto = nessuna offerta); per i prodotti con
  varianti, i due prezzi di ogni variante;
- **Descrizione breve** e **Descrizione** (possono contenere tag HTML: si
  lasciano come sono).

**Salva sul sito** cambia il prodotto su WordPress e rilegge la lista;
*Vedi sul sito* apre la pagina del prodotto, *Apri in WordPress* l'editor
completo (foto, varianti, scorte). Serve il plugin 1.3.0 e il livello
Amministratore.

| | |
|---|---|
| ![Categorie dei prodotti](anteprime/106-shop-categorie.png) | ![Scheda del prodotto](anteprime/107-shop-prodotto.png) |

**Stato e disponibilità** (3.7): ogni prodotto mostra se è *Pubblicato*,
*Bozza*, *In revisione* o *Privato*, e se è *Esaurito* o *Su ordinazione*;
i bottoni sopra la lista filtrano per stato. Nella scheda si sceglie lo
**Stato sul sito** (pubblicarlo o rimetterlo in bozza) e la
**Disponibilità** (o i pezzi in magazzino, se il prodotto li conta).

![Stato del prodotto](anteprime/110-shop-stato-prodotto.png)

**Ordini** (3.7): la linguetta *Ordini* di Shop online elenca gli ordini del
sito, i più recenti prima, con filtri per stato (In lavorazione,
Completato, In sospeso…), ricerca per numero, nome o email e pagine da 30.
Toccando un ordine si apre la sua scheda:

- **Cliente**: nome, email, telefono (chiama o WhatsApp), indirizzo, nota;
- **Articoli** con le opzioni scelte e i **codici voucher** (verde = già in
  Spa Booking, «da leggere» = arriva con la prossima sincronizzazione);
- **Pagamento**: subtotale, sconti e codici sconto, IVA, totale, metodo,
  data e transazione;
- **Verifica**: cambia lo stato (In attesa di pagamento, In lavorazione,
  In sospeso, Completato, Annullato) e aggiungi una nota, anche visibile al
  cliente. I **rimborsi** muovono denaro e si fanno da WordPress (*Apri in
  WordPress*).

| | |
|---|---|
| ![Ordini del sito](anteprime/108-shop-ordini.png) | ![Scheda dell'ordine](anteprime/109-shop-ordine.png) |

**Varianti attive e disattivate** (3.9, plugin 1.6.0): molti prodotti sono
varianti (es. Relax 30′ / Relax 60′). Nella lista ogni variante dice se è
*Variante attiva* o *Variante disattivata* (in WooCommerce: «Abilitata») e
se è esaurita; il filtro **Varianti disattivate** le raccoglie. Nella scheda
del prodotto ogni variante ha l'interruttore **Attiva** accanto ai prezzi:
una variante disattivata non si vede e non si compra sul sito.

![Varianti nella scheda del prodotto](anteprime/114-shop-varianti.png)

**Stile shop** (3.8, plugin 1.5.0): rifà lo shop e le schede prodotto del
sito nello stile del tema, senza toccare il tema né i prodotti. Si attiva in
WordPress › WooCommerce › Spa Booking › *Stile shop* › **Nuovo stile**;
togliendo la spunta tutto torna come prima.

- **Titolo** e **Sottotitolo** in cima allo shop.
- **Categorie in alto**: una per riga, `slug-categoria|Etichetta` (per
  esempio `rituali-romantici|Rituali di coppia`); diventano le linguette
  sopra i prodotti e il «tipo» scritto sopra ogni nome.
- **Prezzi «da»**: per i prodotti con varianti «da 80,00 €» invece di
  «80,00 € – 100,00 €».
- **Nota sotto il prezzo** per tutti i prodotti, e **Rassicurazioni** (una
  per riga) sotto il pulsante del carrello.

In ogni prodotto (Dati prodotto › Generale) ci sono tre campi facoltativi:
**Riga nello shop** («2 persone · 2 ore»), **In breve** (una voce per riga:
«2 ore», «Telo piscina incluso»…) e **Nota sotto il prezzo** (vince su
quella generale).

Nella scheda l'acquisto è in passi numerati: **1. Scegli la formula** (le
varianti diventano riquadri con il prezzo), **2. Come vuoi pagare** (acconto
o intero, con l'importo), **3. Il voucher** (i campi di Buoni PDF, uno sotto l'altro); il
pulsante dice quanto si paga ora («Aggiungi al carrello · 40,00 €»). Sotto
ci sono sempre i moduli originali di WooCommerce, acconti e Buoni PDF: il
carrello e i voucher funzionano come prima.

| | |
|---|---|
| ![Shop con lo stile del sito](anteprime/111-stile-shop.png) | ![Scheda prodotto](anteprime/112-stile-prodotto.png) |

![Scheda prodotto sul telefono](anteprime/113-stile-telefono.png)

---

## 15. Aggiornamenti

Se Spa Booking è installato da HACS, l'Amministratore vede in alto **Nuova
versione di Spa Booking** con *Novità*, *Installa* e *Più tardi*. Finita
l'installazione la card dice se basta **ricaricare la pagina** (solo card o
modulo) o se serve **riavviare Home Assistant** (*Riavvia ora*). Le beta
compaiono se in HACS è attivo «Mostra le versioni beta».

![Aggiornamento](anteprime/29-aggiornamento.png)

---

## 16. Telefono, tablet e tema scuro

Sul telefono le schede diventano icone, l'agenda mostra le schede del giorno
con un solo pulsante (quello che serve adesso), Nuovo appuntamento ha la
barra del totale in basso e WhatsApp mostra prima le conversazioni e poi la
chat.

| | |
|---|---|
| ![Agenda sul telefono](anteprime/v3/v3-22-telefono-agenda.png) | ![Nuovo sul telefono](anteprime/v3/v3-23-telefono-nuovo.png) |

![Tema scuro](anteprime/v3/v3-24-scuro.png)
