# LFD121 – Capitolo 13. Threat Modeling
*Modellare le minacce (attack modeling)* · Parte 3 – Verifica e argomenti specialistici · Lezione: **Security Threat Modeling**

> Fonte: [OpenSSF – LFD121, sezione "Threat Modeling"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#threat-modeling) (CC-BY 4.0). Riassunto e traduzione miei.

## Obiettivi
1. Le basi del **threat modeling**.
2. Cos'è **STRIDE** e come si applica.

## In breve
- **Threat modeling** = esaminare requisiti e design per capire **come un attaccante potrebbe sfruttare il sistema**, e prevenirlo **prima** di scrivere codice. Significa *pensare come un attaccante*.
- **Quando farlo**: sistemi più grandi, con **trust boundary** chiare e un rischio reale. Non serve per un piccolo componente senza rilevanza per la sicurezza.
- **Definisci lo scope**: considera anche il **"system of systems"**, cioè i punti di contatto tra sistemi diversi.
- **Da dove partire**: **attaccante**, **asset** o **design**. Per gli sviluppatori è spesso più facile il **design**.
- **Metodi**: attack tree, **PASTA**, **Trike**, **OCTAVE**… e **STRIDE** (Microsoft), semplice e orientato al design.
- **STRIDE** = **S**poofing · **T**ampering · **R**epudiation · **I**nformation disclosure · **D**enial of service · **E**levation of privilege.
  - Si disegna un **DFD** (processi, data store, flussi, interactor, trust boundary) e per **ogni elemento** ci si chiede quali minacce STRIDE lo riguardano.
- Non fare threat modeling rientra in **OWASP 2021 #4 Insecure Design**.

---

## 1. Introduzione al threat modeling
- **Definizione del corso**: processo con cui si esaminano **requisiti e design** per capire come un attaccante potrebbe sfruttare o violare il sistema, così da **prevenire** i problemi.
  - "Attack modeling" è considerato un sinonimo (la terminologia del settore varia molto).
- **Vantaggio**: si può fare **prima** di decidere il design o scrivere codice.
- **Quando non vale la pena**: senza un rischio di sicurezza significativo, o per un piccolo componente in un sistema non orientato alla sicurezza (es. una piccola funzione JS per manipolare testo).
  - Ha senso per **sistemi più grandi** con **trust boundary chiare**.

### Scope
- È forte la tentazione di guardare solo il proprio sistema, ma conviene includere **componenti e servizi esterni**, per trovare le minacce che sfruttano le **giunture tra sistemi**.
- Una visione **"system of systems"** fa emergere i **conflitti di assunzioni** e permette di applicare i principi di design in modo coerente su tutto l'ambiente.
- Uno scope più ampio richiede **più informazioni e più tempo**: scegli quello adatto.
- Serve la collaborazione del **management** (dati, priorità delle minacce e delle mitigazioni, persone). Corso suggerito ai manager: **LFD125**.

### Da dove si parte?
| Punto di partenza | Domande | Note |
|---|---|---|
| **Attaccante** | obiettivi, capacità, modo di operare | i security expert spesso partono da qui; richiede di conoscere bene gli attaccanti |
| **Asset** da proteggere | cosa ha valore? | molte organizzazioni faticano sorprendentemente a capire quali asset contano di più |
| **Design** del sistema (anche il system of systems) | come è scomposto il problema? | **il più naturale per gli sviluppatori**, che scompongono problemi per mestiere |
- Considerali **tutti e tre** almeno un po': cambia solo l'enfasi.

### Metodi
- **Attack tree**: si parte da un evento che l'attaccante vuole provocare e si risale a come potrebbe accadere. Funziona, ma richiede **competenza sugli attacchi**, che pochi sviluppatori hanno.
- **PASTA** (*Process for Attack Simulation and Threat Analysis*):
  - **7 fasi**, centrato su attaccante e rischio;
  - unisce obiettivi di business e requisiti tecnici, coinvolgendo i decisori;
  - richiede molta esperienza e la partecipazione attiva del business.
- **Trike**:
  - framework di audit che costruisce una matrice **attori × asset**;
  - per ogni cella definisce i permessi CRUD (consentito, vietato, consentito con regole);
  - poi individua le minacce (elevation of privilege, DoS). Centrale l'identificazione degli asset.
- **OCTAVE**: valutazione strategica basata sul rischio, centrata sui rischi **organizzativi**, non tecnologici.
- Alcuni approcci analizzano un'**organizzazione**, quindi funzionano male per software usato da molte organizzazioni diverse.
- **Non esiste un metodo perfetto**: molti sviluppatori trovano **STRIDE** facile per iniziare.

---

## 2. STRIDE
- È un approccio **centrato sul design**, sviluppato da **Microsoft**: in pratica un **brainstorming strutturato** di minacce e mitigazioni. Qui si usa la variante **STRIDE-per-element**.
- *Meglio un metodo semplice che si usa davvero di uno complesso che non si usa.*
- Tra i più vecchi, noti e semplici. Riferimenti: Hernan, Lambert, Ostwald e Shostack (2006); libro **"Threat Modeling: Designing for Security"** di **Adam Shostack**; GitHub *How we threat model* (2020).

### I 5 passi del threat modeling (Microsoft)
1. **Definire i requisiti di sicurezza.**
2. **Creare un diagramma dell'applicazione** (il DFD).
3. **Identificare le minacce** (applicando STRIDE agli elementi).
4. **Mitigare le minacce.**
5. **Verificare** che le minacce siano state mitigate.

### Il DFD (Data Flow Diagram)
| Elemento | Simbolo |
|---|---|
| **Processo** | cerchio |
| **Data store** | due linee orizzontali, sopra e sotto il nome (o un cilindro) |
| **Flusso di dati** (anche in rete) | freccia |
| **Interactor** (entità esterna, es. un utente) | icona semplice (omino) |
| **Trust boundary** | linea **tratteggiata** |
- **Elementi** = tutto tranne le trust boundary (processi, data store, flussi, interactor).
- **Regole pratiche**:
  - ogni data store ha **almeno un ingresso e un'uscita** (*"no data coming out of thin air"*);
  - **solo i processi** leggono e scrivono nei data store (*"no psychokinesis"*);
  - **elementi simili dentro la stessa trust boundary si accorpano** (*"make the model simple"*).

### Le 6 minacce
| Lettera | Minaccia | Proprietà violata | Esempio |
|---|---|---|---|
| **S** | **Spoofing** (falsificare l'identità) | **Autenticazione** | cookie "remember-me" falsificato |
| **T** | **Tampering** (manomettere i dati) | **Integrità** | prezzo modificato in un campo nascosto |
| **R** | **Repudiation** (negare di aver fatto qualcosa) | **Non-repudiation** | log disattivato: non si sa chi ha fatto `DELETE` |
| **I** | **Information disclosure** (divulgare informazioni) | **Confidenzialità** | stack trace mostrato all'utente |
| **D** | **Denial of service** | **Disponibilità** | SYN flood |
| **E** | **Elevation of privilege** | **Autorizzazione** | `/admin` accessibile senza controllo |
> La colonna "proprietà violata" e l'associazione minacce/elementi qui sotto sono quelle standard di Microsoft. Nel corso compaiono in un'immagine (SEI/Microsoft).

**STRIDE-per-element: quali minacce riguardano ogni tipo di elemento**
| Elemento | S | T | R | I | D | E |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Interactor (entità esterna) | X | | X | | | |
| Processo | X | X | X | X | X | X |
| Data store | | X | X* | X | X | |
| Flusso di dati | | X | | X | X | |

\* *Repudiation* per i data store vale soprattutto quando il data store contiene **log di audit**.

- **Strumenti**: bastano un programma di disegno, un editor o un foglio di calcolo. Esistono tool dedicati: **Microsoft Threat Modeling Tool**, **OWASP Threat Dragon**.
- Il threat modeling **non garantisce** di trovare tutti i problemi, e può essere eccessivo senza minacce significative. Ma con minacce reali, STRIDE è un modo semplice per affrontare le domande chiave **prima** di investire molto tempo.
- Non fare threat modeling rientra in **OWASP 2021 #4 Insecure Design**.

---

## 3. Esercizio del corso: identificare le minacce
**Scenario**: una web app modellata come tre nodi: **Web Server / Infrastruttura** (server esposto in rete, sistema operativo, web server), **Web Application** (codice applicativo, framework, sessioni), **Database**. Per ogni nodo, una minaccia per ogni lettera di STRIDE.

> Prova a classificarle da solo prima di aprire la soluzione.

| # | Minaccia (riassunta) |
|---|---|
| T1 | credenziali rubate → connessione TCP **diretta al DB** come il service account dell'app, saltando l'applicazione |
| T2 | un'eccezione non gestita mostra lo **stack trace** (percorsi, versioni, forse chiavi) nella risposta HTTP |
| T3 | **SYN flood** esaurisce gli slot TCP del server |
| T4 | chi può scrivere sul server di backup **altera il backup** del DB; al ripristino i dati falsi sovrascrivono quelli veri |
| T5 | cambiando `/user/profile` in **`/admin/users`** si accede al pannello admin senza controlli |
| T6 | web server con **log delle richieste disattivato**: impossibile ricostruire un incidente |
| T7 | backup del DB **in chiaro** su un disco di rete leggibile da tutti i dipendenti |
| T8 | **cookie "remember-me" falsificato** → si viene trattati come un utente loggato |
| T9 | con una shell sul server si **modifica la configurazione** del web server per inoltrare `/api/payment` a un host dell'attaccante |
| T10 | **audit log del DB disattivato**: non si sa chi ha eseguito `DELETE FROM orders` |
| T11 | **JSON profondamente annidato**: la libreria di deserializzazione del framework esaurisce l'heap |
| T12 | **resolver DNS** del server compromesso: le chiamate a pagamenti e antifrode vanno a host falsi |
| T13 | il service account del DB ha **privilegi pieni e può concederli** ad altri: l'attaccante crea account admin |
| T14 | **prezzo in un campo HTML nascosto**, accettato senza ricontrollarlo lato server |
| T15 | la directory **`.git` dentro la document root**: si scarica tutta la storia del repo, compresi i segreti |
| T16 | l'app registra l'invio dell'email di reset ma **non quale admin** l'ha richiesto |
| T17 | il web server **gira come root**: ogni RCE dà pieni privilegi sul sistema operativo |
| T18 | flood di connessioni **alla porta del DB** con handshake mai completati: esaurisce il pool di connessioni |

<details><summary><b>Soluzione</b></summary>

| Nodo | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| **Web Server / Infra** | T12 | T9 | T6 | T15 | T3 | T17 |
| **Web Application** | T8 | T14 | T16 | T2 | T11 | T5 |
| **Database** | T1 | T4 | T10 | T7 | T18 | T13 |

**Distinzioni chiave**
- **Spoofing vs Elevation of privilege**:
  - con lo spoofing l'attaccante **si finge qualcun altro** (T8: un utente specifico; T1: il service account);
  - con l'EoP **resta se stesso ma ottiene capacità in più** (T5: utente normale che accede all'admin; T13: crea account con privilegi pieni).
- **Tampering vs Spoofing**: il tampering **modifica un artefatto persistente** (T9: la configurazione; T4: il backup; T14: il prezzo); lo spoofing **rivendica un'identità** (T12: host DNS falsi).
- **Repudiation vs Information disclosure**: la repudiation è **non poter attribuire** un'azione a qualcuno (T6, T10, T16); la disclosure è **dati letti da chi non dovrebbe** (T2, T7, T15).
- **Quale nodo**: conta **dove sta il difetto**.
  - T15 → web server (configurazione dei file statici, l'app non viene nemmeno invocata);
  - T11 → applicazione (il web server inoltra i byte grezzi, il crash è nella libreria del framework);
  - T1 e T18 → database (si collegano direttamente al DB, saltando l'applicazione).
</details>

## 4. Esercizio del corso: mitigare le minacce
**Scenario**: una web app server-side che riceve input, interroga un DB e comunica con i browser.

| Minaccia | Mitigazione |
|---|---|
| **T1** – stringa nello username che chiude la query e aggiunge una condizione sempre vera → login come il primo account | ? |
| **T2** – commento con uno `<script>` salvato così com'è; chi lo visualizza invia il proprio token di sessione all'attaccante | ? |
| **T3** – attaccante sulla stessa rete legge il token di sessione dal traffico **non cifrato** | ? |
| **T4** – script automatico che prova migliaia di password comuni sul login | ? |

Mitigazioni: **M1** limite ai tentativi falliti (blocco o rallentamento) · **M2** TLS obbligatorio · **M3** encoding HTML dell'output (`<` → `&lt;`) · **M4** query parametrizzate.

<details><summary><b>Soluzione</b></summary>

| Minaccia | Mitigazione | Perché |
|---|---|---|
| T1 (**SQL injection**) | **M4** query parametrizzate | l'input è sempre un dato letterale, mai sintassi della query |
| T2 (**stored XSS**) | **M3** encoding dell'output | il browser mostra il testo, non lo esegue |
| T3 (**intercettazione della sessione**) | **M2** TLS | il traffico è cifrato |
| T4 (**brute force sul login**) | **M1** rate limiting | rende impraticabile provare grandi liste di password |
</details>

---

## Quiz del corso (dal testo)

Prova a rispondere prima di aprire la soluzione.

<details><summary><b>2.1</b> Affermazioni vere — (a) threat modeling = esaminare requisiti e design per capire come l'attaccante potrebbe violare il sistema e prevenirlo · (b) molti sviluppatori trovano più facile partire dal design · (c) "fai <b>sempre</b> threat modeling"</summary>
<b>(a) Vero, (b) Vero, (c) Falso</b> — <i>Perché:</i> non vale la pena per piccoli componenti senza rilevanza per la sicurezza</details>

<details><summary><b>2.2</b> Affermazioni vere su STRIDE — (a) usa una rappresentazione semplificata del design (di solito un DFD) · (b) elementi simili si accorpano se non attraversano una trust boundary · (c) "serve solo a cercare information disclosure e tampering"</summary>
<b>(a) Vero, (b) Vero, (c) Falso</b> — <i>Perché:</i> quelle sono solo la I e la T; ci sono anche S, R, D, E</details>

---

## Da ricordare
1. **Threat modeling** = *pensare come un attaccante* su requisiti e design, **prima** del codice. Per sistemi più grandi con trust boundary e rischio reale.
2. **Scope**: anche il system of systems (giunture, conflitti di assunzioni).
3. **Punti di partenza**: attaccante, asset, **design** (il più naturale per gli sviluppatori).
4. **Metodi**: attack tree, PASTA (7 fasi, business), Trike (matrice attori × asset con CRUD), OCTAVE (organizzativo), **STRIDE** (design).
5. **5 passi Microsoft**: requisiti → diagramma → minacce → mitigazioni → verifica.
6. **DFD**: processo (cerchio), data store (due linee), flusso (freccia), interactor (omino), **trust boundary (tratteggio)**. Regole: niente dati dal nulla, solo i processi toccano i data store, accorpa gli elementi simili.
7. **STRIDE** ↔ proprietà violata: **S**→authn · **T**→integrità · **R**→non-repudiation · **I**→confidenzialità · **D**→disponibilità · **E**→authz.
8. Tool: **Microsoft Threat Modeling Tool**, **OWASP Threat Dragon**. Libro: **Shostack**.
9. Niente threat modeling = **Insecure Design (OWASP #4)**.

## Domande di ripasso
<details><summary>Cosa significa l'acronimo STRIDE?</summary>
Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege.</details>

<details><summary>Quali sono gli elementi di un DFD e come si disegna una trust boundary?</summary>
Processi (cerchi), data store (due linee o cilindro), flussi di dati (frecce), interactor esterni (icone). La trust boundary si disegna con una linea tratteggiata e non è un elemento.</details>

<details><summary>Che differenza c'è tra spoofing ed elevation of privilege?</summary>
Spoofing: l'attaccante si finge un'altra identità (es. cookie falsificato). Elevation of privilege: resta se stesso ma ottiene capacità che non dovrebbe avere (es. accedere all'admin senza controllo).</details>

<details><summary>Perché per molti sviluppatori è meglio partire dal design?</summary>
Perché scomporre un problema è già il loro mestiere, mentre conoscere a fondo gli attaccanti o capire quali asset contano di più è spesso difficile.</details>

<details><summary>Quando il threat modeling non vale la pena?</summary>
Quando non c'è un rischio di sicurezza significativo, o per piccoli componenti in un sistema non orientato alla sicurezza (es. una piccola libreria di manipolazione del testo).</details>

<details><summary>Quali sono i 5 passi del threat modeling secondo Microsoft?</summary>
1. definire i requisiti di sicurezza · 2. creare il diagramma dell'applicazione (DFD) · 3. identificare le minacce · 4. mitigarle · 5. validare che siano mitigate.</details>

<details><summary>Abbina ogni lettera di STRIDE alla proprietà che viola.</summary>
<b>S</b>poofing → autenticazione · <b>T</b>ampering → integrità · <b>R</b>epudiation → non-repudiation · <b>I</b>nformation disclosure → confidenzialità · <b>D</b>enial of service → disponibilità · <b>E</b>levation of privilege → autorizzazione.</details>

<details><summary>Quali minacce STRIDE si applicano a un data flow? E a un interactor esterno?</summary>
Data flow: <b>T, I, D</b>. Interactor esterno: <b>S, R</b>. (Processo: tutte e sei. Data store: T, I, D, e R se contiene log di audit.)</details>

<details><summary>Quali sono le tre regole pratiche per disegnare un DFD?</summary>
Nessun dato dal nulla (ogni data store ha almeno un ingresso e un'uscita); niente psicocinesi (solo i processi leggono e scrivono i data store); semplifica, accorpando gli elementi simili dentro la stessa trust boundary.</details>

<details><summary>Classifica con STRIDE: un utente normale modifica l'URL in <code>/admin/users</code> e vede il pannello di amministrazione.</summary>
<b>Elevation of privilege</b>: resta se stesso ma ottiene capacità che non dovrebbe avere. (Se fingesse di essere un altro utente sarebbe spoofing.)</details>

<details><summary>Classifica con STRIDE: il backup del database è in chiaro su una cartella di rete leggibile da tutti i dipendenti.</summary>
<b>Information disclosure</b>: dati letti da chi non dovrebbe.</details>

<details><summary>Che differenza c'è tra PASTA, Trike e OCTAVE?</summary>
<b>PASTA</b>: 7 fasi, centrato su attaccante e rischio, coinvolge il business. <b>Trike</b>: una matrice attori × asset con permessi CRUD, da cui derivano le minacce. <b>OCTAVE</b>: valutazione strategica dei rischi <b>organizzativi</b>, non tecnologici.</details>

<details><summary>Perché nel threat modeling conviene considerare il "sistema di sistemi"?</summary>
Perché molte minacce sfruttano i punti di contatto tra sistemi diversi e le loro assunzioni in conflitto. Allargare l'ambito richiede però più informazioni e più tempo, quindi va scelto con criterio.</details>

<details><summary>Quali strumenti esistono per il threat modeling?</summary>
Bastano un programma di disegno o un foglio di calcolo. Strumenti dedicati: <b>Microsoft Threat Modeling Tool</b> e <b>OWASP Threat Dragon</b>.</details>

## Collegamenti
- CIA, non-repudiation, abuse case → [03](03-security-basics.md)
- Trust boundary, DFD, conflitto di assunzioni, Insecure Design → [04](04-secure-design-principles.md)
- SQLi → [09](09-calling-other-programs.md) · XSS, sessioni → [10](10-sending-output.md) · rate limiting → [07](07-input-validation.md)
