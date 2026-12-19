# LFD121 – Capitolo 04. Secure Design Principles
*Principi di design sicuro* · Parte 1 – Requisiti, design e riuso · Lezione: **Secure Design Basics**

> Fonte: [OpenSSF – LFD121, sezione "Design"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#design) (CC-BY 4.0). Riassunto e traduzione miei.

## Obiettivi
1. Sapere cosa sono i **principi di secure design** e conoscere i principali.
2. Capire il **least privilege**.
3. Capire la **complete mediation** (non-bypassability) e i suoi errori tipici.
4. Fare **input validation in un ambiente fidato**.
5. Conoscere gli altri principi di **Saltzer & Schroeder** e i principi aggiuntivi.

## In breve
- **Design** = scomporre il problema in componenti che collaborano. Si rivede di continuo.
- I principi di design sono **regole pratiche**, non garanzie: *aiutano a pensare, non sostituiscono il pensiero*.
- Individua la **trust boundary** e i **dati sensibili**, e **documenta** il design.
- **Saltzer & Schroeder (1975), 8 principi**: least privilege, complete mediation, economy of mechanism, open design, fail-safe defaults, separation of privilege, least common mechanism, psychological acceptability.
- **Il codice di cui ti devi fidare va eseguito in un ambiente di cui ti puoi fidare.** I controlli lato client (HTML, JS, WASM, app mobile) **non contano** per la sicurezza.
- Altri principi: evitare le **race condition (TOCTOU)**, fare **hardening**, **tenere segreti i segreti**, fidarsi solo di **canali affidabili**, **separare dati e controllo**.

---

## 1. Basi del secure design
- **Design (architetturale)** = decidere come dividere il problema in componenti (classi, metodi, servizi) e come interagiscono. Non è il design dell'interfaccia utente.
- **Si rifà ogni volta** che cambia ciò che il software fa o ci si accorge che il design non funziona.
- **I principi**:
  - sono saggezza distillata dall'esperienza;
  - a volte non si applicano o sono in conflitto tra loro (es. semplicità contro funzionalità);
  - di solito applicarli rende il software più sicuro.

### Trust boundary
**Trust boundary** = il confine tra i componenti di cui ti fidi e quelli di cui non ti fidi necessariamente.
- **App server-side**: ti fidi di server, sistema operativo e container runtime, **non dei client**. Il confine è tra server e client.
- **App mobile con un tuo server**:
  - ti fidi del server, **non** del canale (usa **TLS**) né delle altre app;
  - l'utente stesso potrebbe essere un attaccante, quindi certi segreti **non devono mai stare nell'app**.
- Identifica i **dati sensibili** (PII, password, chiavi private) e **come si muovono** nel sistema: non puoi proteggere ciò che non sai dove sta.

### Documentare e rivedere il design
- **Registra le decisioni** che impattano la sicurezza, inclusi i componenti di terze parti. Va bene un testo semplice o un **DFD** (*Data Flow Diagram*) che mostra trust boundary e dati sensibili.
- **A cosa serve**:
  - permette a te, ad altri e a sistemi AI di revisionare il design;
  - evita che un *"quick fix"* annulli una decisione di sicurezza.

### Guarda oltre il tuo sistema
- Il tuo sistema **contiene** altri sistemi (librerie, servizi cloud) ed è **contenuto** in sistemi più grandi (rete aziendale, cloud).
- **Conflitto di assunzioni**: una causa importante di vulnerabilità. Es. la tua app pensa che un servizio interno abbia già validato i dati, e il servizio pensa che lo faccia la tua app.
- Applica principi e trust boundary in modo **coerente** su tutto l'ambiente, aiutandoti con documentazione e standard. Spesso serve il coinvolgimento del management (corso LFD125).

---

## 2. Gli 8 principi di Saltzer & Schroeder (1975)
Dal paper *"The Protection of Information in Computer Systems"*. Riguardano il **protection system**, cioè la parte da cui dipende la sicurezza. Sono validi ancora oggi.

| # | Principio | Alias | Idea in una riga |
|---|---|---|---|
| 1 | **Least privilege** | – | ogni utente e programma usa i **minimi privilegi** necessari |
| 2 | **Complete mediation** | non-bypassability | **ogni** accesso va controllato, e il controllo non deve poter essere aggirato |
| 3 | **Economy of mechanism** | simplicity | la parte da cui dipende la sicurezza deve essere **piccola e semplice** |
| 4 | **Open design** | no security through obscurity | la sicurezza non deve dipendere dal fatto che l'attaccante **non sappia** come funziona il sistema; segreti solo in pochi elementi facili da cambiare (password, chiavi) |
| 5 | **Fail-safe defaults** | fail-secure defaults | l'installazione di default è **sicura**; nel dubbio, **nega** |
| 6 | **Separation of privilege** | es. **2FA** | l'accesso dipende da **più di una condizione** |
| 7 | **Least common mechanism** | minimize sharing | **condividere il meno possibile** (file, directory, kernel, macchine) con chi ha privilegi diversi o non è fidato |
| 8 | **Psychological acceptability** | easy to use | la protezione dev'essere **facile da usare**, così gli utenti la usano correttamente in automatico |

> **"Privilege separation"** (dividere un programma in parti con privilegi diversi) **non è** separation of privilege: è un esempio di **least privilege**.

---

## 3. Least privilege
**Idea**: ogni utente o programma ha **i privilegi minimi possibili**. Così si limita il danno di incidenti, errori e attacchi, e si riducono le interazioni privilegiate. Vale anche **dentro** il programma: solo la parte minima che ne ha bisogno dovrebbe avere privilegi.

### Come applicarlo
1. **Niente privilegi speciali**, se possibile. Es. evita i programmi **setuid/setgid** su Linux; meglio un login esplicito con privilegi (**sudo**).
2. **Minimizza** i privilegi e i dati accessibili. Es.:
   - utente o gruppo dedicato invece di root;
   - utente DB con permessi limitati (**SQL `GRANT`**, **Redis ACL**).
3. **Rinuncia ai privilegi in modo permanente il prima possibile** (es. drop di uid/gid/capabilities su Linux).
4. Se non puoi rinunciarci, **riduci il tempo** in cui sono attivi. È meno efficace: se l'attaccante esegue codice arbitrario, li ottiene lo stesso.
5. **Dividi il programma in moduli** e dai privilegi solo a uno o pochi. Il modulo privilegiato non si fida degli altri (**mutually suspicious design**). Strumenti utili: container, VM, **seccomp**, security wrapper. Vanno **configurati bene** e non sono infallibili.
6. **Minimizza l'attack surface**, cioè le operazioni raggiungibili da un attaccante (API, porte aperte):
   - se il pubblico non ne ha bisogno, non esporla;
   - niente **operazioni di debug in produzione**.
7. **Valida l'input** prima di accettarlo, senza che la validazione si possa aggirare (vedi complete mediation).
8. **Sandbox**: esegui il programma, o una sua parte, in un ambiente con capacità ridotte.
9. **Permessi minimi su file e risorse**: niente file scrivibili da tutti (e anche leggibili da tutti è dubbio). Su Android un file scrivibile da tutti può essere modificato da un'app malevola.
   - **CWE-732** *Incorrect Permission Assignment for Critical Resource*.
   - **CWE-276** *Incorrect Default Permissions*: il caso peggiore, permessi insicuri **di default**.

### Esempi
- **Web app**: non servire file di **include** o **configurazione** (possono contenere password). Tieni fuori dalla **DOCROOT** tutto ciò che non va servito.
- **`/etc`**: non scrivibile dagli utenti, e se possibile neanche leggibile.
  - Meglio le **directory `.d`** (es. `/etc/app.d/`): il file con i segreti può avere permessi più stretti, e i package manager le gestiscono facilmente.
- **API esterne (REST/GraphQL)**:
  - niente operazioni di "write" se non servono;
  - limita **chi** può scrivere (es. solo il proprietario del dato);
  - se possibile, fai in modo che il software non possa scrivere *nemmeno se compromesso*.
- **Errore tipico**: non rilasciare i privilegi in tutti i casi, per esempio perché un'eccezione salta il codice di drop.
  - **CWE-269** *Improper Privilege Management*.

---

## 4. Complete mediation (non-bypassability)
- **Ogni richiesta** da una fonte non del tutto fidata (oltre la trust boundary) va controllata **prima** di agire: **autenticata, autorizzata, input valido**.
- **Interfacce pubbliche**: si può saltare authn/authz, ma **l'input va validato comunque**.
- **Chokepoint**: definisci punti di passaggio obbligati (es. un'API chiara e non aggirabile) e **documentali**. Così nessuno può raggiungere direttamente le interfacce interne.

### Design insicuri
| Caso | Perché è insicuro |
|---|---|
| **Validazione HTML lato client** (`<input maxlength="100">`) | l'attaccante controlla il browser e può inviare quello che vuole. Va bene solo per gli errori involontari |
| **Validazione in JavaScript/WASM nel browser** | il codice inviato al client si aggira facilmente |
| **Accesso diretto al DB dal client** | viola il least privilege e rende difficile la validazione |
| **App mobile che fa i controlli di sicurezza** | l'attaccante può modificare l'app o scriverne un'altra; anche le altre app possono essere malevole |
| **Client che si fida di un server non fidato** (es. un browser che si fida di qualsiasi sito) | il server remoto può inviare dati malevoli |

> Il messaggio **non è** "server buono, client cattivo".
> **Il codice di cui ti devi fidare va eseguito in un ambiente di cui ti puoi fidare**, non su un sistema che l'attaccante potrebbe controllare.

### Design sicuro
- I controlli lato client vanno bene come **feedback rapido**.
- **Tutti** i controlli di sicurezza vanno fatti (o rifatti) **sul server**. Non è una duplicazione: quelli lato client non contavano.
- Niente accesso diretto al DB. Se proprio serve, privilegi minimi (es. una **view in sola lettura**).
- **L'offuscamento non serve** (es. la minificazione JS serve a ridurre i byte, non a nascondere): ciò che è offuscato si de-offusca facilmente.

### Segnali d'allarme
- HTML, JS o app mobile che fanno validazione di sicurezza **senza** che venga ripetuta in un ambiente fidato.
- Un **database esposto in rete** a client (browser, app).
- Un **canale di rete dirottabile**: solo **TLS (https)** e **SSH** fatti bene resistono al dirottamento.
- Questo errore è **molto costoso da correggere** dopo: può richiedere di riscrivere molto codice.

### Eseguire codice fidato in ambienti non fidati?
Si può provare, ma di solito va male. È un tema avanzato:
- **crittografia omomorfica**: ordini di grandezza più lenta, solo per casi specifici;
- **Intel SGX**: violato più volte;
- **sistemi anti-cheat**: violati di routine.

> Meglio soluzioni semplici che non si fidano di sistemi controllati da attaccanti.

---

## 5. Gli altri principi di S&S, nel dettaglio
- **Economy of mechanism**: la parte critica, se è semplice, è facile da rivedere e difficile da sbagliare.
- **Open design**:
  - ciò che è distribuito non resta segreto (decompilatori);
  - un design aperto permette la revisione pubblica;
  - l'**open source** realizza naturalmente questo principio, ma deve essere *davvero* revisionato.
- **Fail-safe defaults**:
  - niente password vuote o di default: **imponi** di sceglierne una all'installazione;
  - permessi di default sicuri (CWE-276).
- **Separation of privilege**: se c'è un login, **supporta la 2FA**.
- **Least common mechanism**: es. il cloud condiviso con potenziali avversari. È un **compromesso**:
  - il provider spesso isola e monitora meglio di te;
  - se il rischio è troppo alto: single-tenant o private cloud.
- **Psychological acceptability**:
  - se la sicurezza è scomoda, la gente la aggira;
  - sicurezza e usabilità spesso **non** sono in conflitto: una cattiva usabilità "per sicurezza" indica che il software non era progettato per essere sicuro.

---

## 6. Altri principi di design
### Race condition e TOCTOU 
- **Race condition** = il comportamento corretto dipende dall'ordine degli eventi, ma quell'ordine non è controllato (di solito una risorsa condivisa senza sincronizzazione).
- **TOCTOU** (*Time Of Check – Time Of Use*): tra **controllo** dell'autorizzazione e **uso**, l'attaccante cambia la situazione.
- **Soluzione**: API che **controllano e agiscono in modo atomico**.
  1. **Crea le risorse già con privilegi minimi** e allargali dopo; non crearle larghe per poi restringerle.
  2. sbagliato: `access()` seguito da `open()` → corretto: solo `open()`, che già controlla i permessi.
  3. **Creazione esclusiva**: `O_EXCL` in `open()`, `"x"` in `fopen()`.
- **File temporanei**: in directory condivise l'attaccante può creare il file prima di te.
  - Usare solo `O_EXCL` permette comunque un DoS. Serve un nome casuale, creazione esclusiva, permessi minimi e un ciclo di tentativi.
  - Usa le funzioni apposite: Python **`tempfile`**, shell **`mktemp`**.
- **CWE-362** (race condition) · **CWE-377** (insecure temporary file).

### Hardening
- I difetti capitano, ma **non devono diventare vulnerabilità**. Progetta il sistema in modo che un singolo difetto non porti alla compromissione totale.
- Esempi: **CSP** (*Content Security Policy*), **ASLR** (*Address Space Layout Randomization*). Abilitali, o permetti agli utenti di farlo.

### Tenere segreti i segreti
- **Niente segreti reali nel codice sorgente**: il version control lo diffonde più di quanto pensi.
- Password per l'autenticazione in ingresso: **iterated per-user salted hash** (**argon2id, bcrypt, PBKDF2**). Vedi [14](14-cryptography.md).
- **https**, non http.
- Niente segreti come **parametri da riga di comando**: sono visibili agli altri processi.

### Fidarsi solo di canali affidabili
- **https** permette di verificare il certificato del server e impedisce di intercettare o modificare i dati.
- **Non mescolare dati con livelli di fiducia diversi**: segreti in un'area **completamente separata**, non in un file di configurazione che fa anche altro.
- **LLM**: l'input è un unico flusso, quindi comandi dell'utente e comandi nascosti in un file si confondono (**prompt injection**). Le contromisure degli harness sono porose.

### Separare dati e controllo
- I dati passivi non devono poter diventare codice eseguito. È un'altra forma di least privilege.
- **XSS** e **SQL injection** sono, in fondo, fallimenti di questo principio.
- **Esempio CSP**: nessuno script o stile inline, solo da sorgenti fidate. Riduce molto la probabilità e l'impatto dell'XSS.
- **Nelle tue API**: segnalazione **out-of-band**, cioè parametri con fiducia diversa in **campi separati e tipizzati**, non in un unico testo con metacaratteri da interpretare.
- **Insecure Design** = OWASP Top 10 2021 **#4**.

---

## Quiz del corso (dal testo)

Prova a rispondere prima di aprire la soluzione.

<details><summary><b>2.1</b> Se segui i principi di design, il software è sempre sicuro?</summary>
<b>Falso</b> — <i>Perché:</i> sono una guida; serve comunque pensare</details>

<details><summary><b>2.2</b> Se tengo segreto come funziona il sistema, è sicuro?</summary>
<b>Falso</b> — <i>Perché:</i> <b>open design</b>: deve restare sicuro anche se l'attaccante sa come funziona</details>

<details><summary><b>2.3</b> Si può usare SQL <code>GRANT</code> per applicare il least privilege?</summary>
<b>Vero</b> — <i>Perché:</i> il programma non può modificare certi dati nemmeno se viene compromesso</details>

<details><summary><b>2.4</b> Il server può fidarsi dei controlli fatti nel codice React che ha inviato al browser?</summary>
<b>No</b> — <i>Perché:</i> il browser lo controlla l'attaccante, che può modificare il codice o le risposte</details>

<details><summary><b>2.5</b> Quali sono principi accettati? — (a) sicuro di default · (b) 2FA · (c) minimizzare la condivisione tra privilegi diversi · (d) facilità d'uso · (e) codice difficile da capire · (f) design del meccanismo segreto</summary>
<b>(a) Vero, (b) Vero, (c) Vero, (d) Vero, (e) Falso, (f) Falso</b></details>

<details><summary><b>2.6</b> Quali principi aggiuntivi sono validi? — (a) evitare TOCTOU · (b) hardening · (c) password nel codice · (d) mescolare controllo e dati</summary>
<b>(a) Vero, (b) Vero, (c) Falso, (d) Falso</b></details>

---

## Da ricordare
1. I principi sono **regole pratiche**: aiutano a pensare, non lo sostituiscono.
2. **Trust boundary**, dati sensibili, design **documentato** (DFD). Attenzione al **conflitto di assunzioni** tra sistemi.
3. **S&S, gli 8 principi** → mnemonico: *"Least Complete Economy Opens Fail-Safe Separation, Least Common Psychology"*.
4. **Least privilege**: niente setuid, `GRANT`, drop permanente e precoce, moduli separati, attack surface minima, niente debug in produzione, permessi stretti (CWE-732/276/269).
5. **Complete mediation**: ogni richiesta autenticata, autorizzata e validata **sul server** (in un ambiente fidato). I controlli client sono solo UX. L'offuscamento non conta.
6. **TOCTOU**: controllo e uso atomici (`open()` senza `access()`, `O_EXCL`, `tempfile`/`mktemp`).
7. **Niente segreti nel codice**, argon2id/bcrypt/PBKDF2, https, niente segreti da riga di comando.
8. **Separa dati e controllo** (CSP; XSS e SQLi sono violazioni di questo principio). Insecure Design = OWASP #4.

## Domande di ripasso
<details><summary>Perché la validazione in JavaScript lato client non basta?</summary>
Perché l'attaccante controlla il browser e può modificare il codice o inviare richieste direttamente. I controlli di sicurezza vanno fatti (o rifatti) sul server, cioè in un ambiente fidato.</details>

<details><summary>Che differenza c'è tra "separation of privilege" e "privilege separation"?</summary>
Separation of privilege = l'accesso richiede più condizioni (es. 2FA). Privilege separation = dividere il programma in parti con privilegi diversi, che è un esempio di least privilege.</details>

<details><summary>Cos'è un TOCTOU e come si previene?</summary>
Una race condition tra il controllo dell'autorizzazione e l'uso della risorsa. Si previene con operazioni atomiche: open() diretto invece di access()+open(), creazione esclusiva (O_EXCL), funzioni sicure per i file temporanei.</details>

<details><summary>Cosa dice l'open design e perché favorisce l'open source?</summary>
La sicurezza non deve dipendere dal fatto che il meccanismo sia segreto, ma solo da pochi segreti facili da cambiare (chiavi, password). L'open source rende il design pubblico e revisionabile, ma qualcuno deve effettivamente revisionarlo.</details>

<details><summary>Fai tre esempi di fail-safe defaults.</summary>
Nessuna password di default (imporne una all'installazione); permessi di default restrittivi; negare quando non si è sicuri che un'azione vada consentita.</details>

<details><summary>Quali sono gli 8 principi di Saltzer & Schroeder?</summary>
Least privilege, complete mediation, economy of mechanism, open design, fail-safe defaults, separation of privilege, least common mechanism, psychological acceptability.</details>

<details><summary>Quale principio viola ciascun caso? (a) il web server gira come root · (b) un endpoint <code>/admin</code> non controlla l'autorizzazione · (c) il prodotto viene installato con password <code>admin/admin</code> · (d) la sicurezza si basa su un algoritmo segreto.</summary>
(a) <b>Least privilege</b> · (b) <b>Complete mediation</b> · (c) <b>Fail-safe defaults</b> · (d) <b>Open design</b>.</details>

<details><summary>Cos'è una trust boundary? Dov'è in una web app classica?</summary>
Il confine tra componenti di cui ti fidi e componenti di cui non ti fidi necessariamente. In una web app server-side è tra <b>server e client</b>: ti fidi di server, OS e runtime, non del browser.</details>

<details><summary>Cos'è un "conflitto di assunzioni" tra sistemi? Fai un esempio.</summary>
Due componenti presumono ciascuno che l'altro faccia un controllo, e così non lo fa nessuno. Es. l'app pensa che il servizio interno abbia già validato i dati, e il servizio pensa che li validi l'app.</details>

<details><summary>Elenca almeno 4 modi concreti di applicare il least privilege.</summary>
Evitare setuid/setgid · utente DB con <code>GRANT</code> minimi · rinunciare ai privilegi in modo permanente e presto · dividere il programma in moduli (container, seccomp) · ridurre l'attack surface (niente debug in produzione) · sandbox · permessi stretti su file e risorse.</details>

<details><summary>Codice: un programma riduce i privilegi alla fine di una funzione, ma prima può lanciare un'eccezione. Che problema c'è e che CWE è?</summary>
Se l'eccezione salta il codice di drop, il programma resta con i privilegi alti. È <b>CWE-269</b> <i>Improper Privilege Management</i>. Rinuncia ai privilegi il prima possibile e su tutti i percorsi.</details>

<details><summary>Un'app mobile si collega direttamente al database di produzione con un account che può scrivere. Cosa c'è che non va e come si corregge?</summary>
Viola least privilege e complete mediation: chiunque estragga le credenziali dall'app accede al DB. Serve un'API server-side che autentica, autorizza e valida. Se l'accesso diretto è inevitabile, privilegi minimi (es. una view in sola lettura).</details>

<details><summary>Minificare o offuscare il JavaScript protegge la logica di sicurezza lato client?</summary>
No: si de-offusca facilmente, e comunque il codice gira su una macchina che controlla l'attaccante. La minificazione serve solo a ridurre i byte.</details>

<details><summary>Il cloud condiviso viola il least common mechanism? Come si decide?</summary>
In parte sì: condividi hardware con potenziali avversari. È un <b>compromesso</b>: spesso il provider isola e monitora meglio di te. Se il rischio è troppo alto, single-tenant o private cloud.</details>

<details><summary>Come si crea in modo sicuro un file temporaneo in una directory condivisa come <code>/tmp</code>?</summary>
Con le funzioni apposite (Python <code>tempfile</code>, shell <code>mktemp</code>): nome casuale, creazione esclusiva (<code>O_EXCL</code>), permessi minimi e nuovi tentativi in caso di collisione. Solo <code>O_EXCL</code> con un nome prevedibile permette un DoS.</details>

<details><summary>Perché non si passano segreti come parametri da riga di comando?</summary>
Perché gli argomenti dei processi sono visibili agli altri utenti e processi della macchina (es. con <code>ps</code>).</details>

<details><summary>Cosa significa "separare dati e controllo" e quali vulnerabilità ne violano il principio?</summary>
I dati passivi non devono poter diventare istruzioni eseguite. <b>SQL injection</b> e <b>XSS</b> ne sono violazioni; la prompt injection negli LLM è lo stesso problema. Soluzione: parametri in campi separati e tipizzati (out-of-band), CSP.</details>

<details><summary>Cos'è l'hardening? Fai due esempi.</summary>
Progettare in modo che un singolo difetto non diventi una compromissione totale. Es. <b>CSP</b> contro l'XSS, <b>ASLR</b> contro gli exploit di memoria.</details>

## Collegamenti
- Requisiti, CIA, authn/authz → [03](03-security-basics.md)
- Input validation nel dettaglio → [07](07-input-validation.md)
- XSS, CSP → [10](10-sending-output.md) · SQL injection → [09](09-calling-other-programs.md)
- Salvataggio delle password → [14](14-cryptography.md)
