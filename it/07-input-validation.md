# LFD121 – Capitolo 07. Input Validation
*Validazione dell'input* · Parte 2 – Implementazione · Lezione: **Validating and Handling Input**

> Fonte: [OpenSSF – LFD121, sezione "Input Validation"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#input-validation) (CC-BY 4.0). Riassunto e traduzione miei.
> Lab facoltativi (consigliati): [hello](https://best.openssf.org/labs/hello.html) · [input1](https://best.openssf.org/labs/input1.html) · [regex0](https://best.openssf.org/labs/regex0.html) · [regex1](https://best.openssf.org/labs/regex1.html) · [input2](https://best.openssf.org/labs/input2.html) · [ReDoS](https://best.openssf.org/labs/redos.html) · [deserialization](https://best.openssf.org/labs/deserialization.html)

## Obiettivi
1. Basi della validazione dell'input.
2. Validare i **numeri**.
3. Problemi del **testo**: Unicode, encoding, locale.
4. Usare le **espressioni regolari** per validare il testo, ed evitare il **ReDoS**.
5. Minimizzare l'**attack surface**; **authn/authz** nell'implementazione.
6. **Default sicuri** e **avvio sicuro**.
7. Migliorare la **disponibilità** pensando agli input.

## In breve
- **Allowlist, non denylist**: definisci in modo **stretto** ciò che è lecito e **rifiuta tutto il resto**. **CWE-20** *Improper Input Validation*.
- La validazione deve essere **non aggirabile** e girare **in un ambiente fidato** (il server, non il browser).
- **Numeri**: min, max, tipo intero, tipo adatto (unsigned). **Testo**: encoding valido (**UTF-8**), lunghezza minima e massima, poi le regole specifiche.
- **Regex per validare**: **ancoraggi `^…$`** (il simbolo giusto per il tuo linguaggio), **branch tra parentesi** `^(a|b)$`, test con input illegali. Attenzione al **ReDoS**: niente ripetizioni annidate, limita la lunghezza, timeout.
- **Formati complessi**:
  - **deserializzazione** di dati non fidati = pericolo (`pickle`);
  - **XML** → disabilita le entità esterne (**XXE**);
  - **CSV** → attenzione a `= + - @` (formula injection);
  - **HTML** → allowlist di tag e attributi;
  - **upload** → tipo, contenuto e nome del file.
- **Authn/authz**: messaggio generico "login failed", MFA, password manager, OIDC/WebAuthn/OAuth+PKCE, autorizzazione **verificabile a occhio** su ogni richiesta.
- **Variabili d'ambiente e search path**: nei programmi **setuid** vengono dall'attaccante: estrai quelle che servono, **cancellale tutte**, reimpostale.
- **Secure by default**; esempi sicuri; "loosening guide" invece di "hardening guide".
- **Disponibilità**: elimina gli input **amplificabili** (*leverage*), paging, CDN, **rate limiting**.

---

## 1. Basi della validazione
- **Perché validare**: rifiutare subito i dati invalidi rende il programma **più difficile da attaccare**, previene bug e **semplifica il codice** (niente casi speciali da gestire dopo).
- **Input da utenti fidati**: utile validarli comunque se non costa troppo, perché anche loro sbagliano. Il corso si concentra sugli input **non fidati**.
- **Passi**:
  1. **Identifica tutti gli input** da fonti non fidate.
  2. **Eliminane il più possibile** (minimizza l'attack surface).
  3. **Valida** quelli che restano, in modo **non aggirabile** e **in un ambiente fidato**.
  > Promemoria: la validazione fatta in JavaScript nel browser **non conta** per la sicurezza (vedi [04](04-secure-design-principles.md)).

### Come si valida: allowlist vs denylist
| | **Allowlist** (goodlist, whitelist) | **Denylist** (badlist, blacklist) |
|---|---|---|
| Approccio | definisci **ciò che è lecito** e rifiuti il resto | elenchi **ciò che è illecito** e lo rifiuti |
| Se dimentichi un caso | arriva una segnalazione di bug, ma **fallisce in modo sicuro** | **vulnerabilità**: l'attaccante usa il caso dimenticato |
| Uso | Sì: quasi sempre | No: solo se sei *assolutamente* certo di aver elencato tutti i casi cattivi (raro) |

- Rendi il pattern **più stretto possibile**, compresi **lunghezza massima** (e minima).
- **Usa gli input illegali come test**. Esempi tipici da provare:
  - stringa vuota, `.`, `..`, `../`;
  - inizio con `/` o `.`, presenza di `/` o `&`;
  - metacaratteri (`;`, `'`, `"`, `<`);
  - caratteri di controllo (**NUL**, newline);
  - testo dove serve un numero;
  - input **lunghissimi**.
- I **fuzzer** aiutano a trovare buchi, ma non garantiscono nulla: prima implementa bene, poi usa i tool.

---

## 2. Tipi semplici
### Numeri
- Controlla **minimo e massimo** **dopo** la conversione in numero, così il resto del programma vede solo valori validi. Minimi tipici: 0 o 1.
- Se deve essere intero, **richiedi un intero**.
- Usa un **tipo stretto**: intero, **unsigned** se non sono ammessi negativi (JavaScript non ha unsigned).
- **Float da fonte non fidata**: meglio evitarli. Se servono, attenzione a **NaN** (non è uguale nemmeno a se stesso), infiniti, −0, underflow e overflow.
- *"Solo interi da 0 a 200 inclusi"* è un esempio di allowlist.

### Formati di testo noti
- Se esiste una **libreria affidabile** (es. per validare le email), **usala**, configurata nel modo **più restrittivo** possibile.
- **HTML**: accetta solo i tag e gli attributi che servono (es. `<i> <b> <a href> id`). Un `<script>` viene rifiutato.
- **Formati composti** (JSON, XML, CSV): estrai i dati con una libreria fidata e **valida ogni pezzo**.

---

## 3. Testo, Unicode e locale *(approfondimento facoltativo del corso)*
- **Code point**: Unicode e ISO 10646 assegnano un numero a ogni carattere (es. "A" = 65). Usano **21 bit**, non 16.
  - Il `char` di Java è a 16 bit, quindi a volte rappresenta solo **metà carattere**.
- **Encoding**: UTF-8, UTF-16 (BE/LE), UTF-32 (BE/LE).
  - **Usa UTF-8** salvo motivi contrari.
  - Con UTF-16/32 serve il **BOM** (*byte order mark*).
  - **Non tutte le sequenze di byte sono valide**: va verificato.
- **Locale** (es. `en_AU.UTF-8`): influenza ordinamento, classificazione dei caratteri (`A-Za-z` **non** comprende tutte le lettere) e conversione maiuscole/minuscole. Per un comportamento indipendente dal locale si usa `C`/`POSIX`.
  - **Turco**:
    - `i` → maiuscola `İ` (con il punto);
    - `I` → minuscola `ı` (senza punto);
    - quindi `i` e `I` **non** sono uguali in un confronto case-insensitive.
    - Ha causato diverse vulnerabilità.
- **Equivalenza Unicode**:
  - **canonica**: `n` + tilde combinante = `ñ`; `Å` U+00C5 = U+212B;
  - **compatibilità**: `ﬀ` ≈ `ff`. Le stringhe equivalenti sono sempre compatibili, ma non viceversa.
  - **Normalizzazione**: NFD, NFC, NFKD, NFKC. Per la sicurezza conta poco quale scegli, purché tu sia **coerente** nei confronti. La normalizzazione non si inverte.
- **Visual spoofing** (stringhe diverse che sembrano uguali):
  - in ASCII: `paypa1.com` vs `paypal.com`, `rn` ≈ `m`;
  - decomposizione;
  - mix di alfabeti (omicron greco vs `o` latina);
  - caratteri simili nello stesso alfabeto (trattino `-` U+002D vs `‐` U+2010);
  - **testo bidirezionale** (`olleh` mostrato come `hello`).

---

## 4. Validare il testo
Due controlli **sempre**:
1. **Encoding valido** (UTF-8). Molte vulnerabilità nascono dall'accettare byte UTF-8 non validi.
2. **Lunghezza** minima e massima, anche solo per impedire input enormi.

Poi le regole specifiche:
- **Elenco chiuso di valori** → set o dizionario e controllo di appartenenza.
- **Nomi di persona**: difficilissimi da validare (vedi *"Falsehoods Programmers Believe About Names"*).
- **Date, codici, telefoni…** → **espressioni regolari**.

### Regex in breve *(approfondimento facoltativo)*
| Sintassi | Significato |
|---|---|
| `d` | il carattere `d` |
| `[brt]` | uno tra `b`, `r`, `t` |
| `.` | un carattere qualsiasi (di solito escluso il newline); `\.` = punto letterale |
| `*` / `+` / `?` | 0 o più / 1 o più / 0 o 1 |
| `( )` | raggruppamento |
| `a\|b` | alternativa (branch) |

- Per default una regex **cerca** il pattern ovunque: `ca[brt]` trova una corrispondenza anche in "abdi**cat**e".
- **Case-insensitive**: dipende dal locale (es. `ß` = `SS` in tedesco). A volte serve solo la variante *ASCII case-insensitive*.

---

## 5. Regex per la validazione
Le regex sono veloci da scrivere, diffuse e compatte: se validare è facile, lo si fa davvero.

### Regola 1: verifica l'intero input, non cercare dentro
- Usa gli **ancoraggi** di inizio e fine: sbagliato: `ca[brt]` → corretto: `^ca[brt]$`.
- In modalità **multiline**, `^` e `$` possono indicare l'inizio e la fine di **ogni riga**.
- In alcuni motori `$` accetta un newline finale.
- **Simboli corretti per piattaforma** (dalla guida OpenSSF *Correctly Using Regular Expressions*; non serve impararli a memoria, ma verificarli):

| Piattaforma | Inizio | Fine |
|---|---|---|
| POSIX BRE/ERE, **JavaScript** | `^` | `$` |
| Perl, .NET/C# | `^` o `\A` | `\z` (non `$`) |
| **Java** | `^` o `\A` | `\z` (`$` funziona, ma la documentazione è contraddittoria) |
| PHP | `^` o `\A` | `\z`, oppure `$` con il modificatore `D` |
| PCRE | `^` o `\A` | `\z`, oppure `$` con `PCRE2_DOLLAR_ENDONLY` |
| **Go**, Rust `regex`, RE2 | `^` o `\A` | `\z` o `$` |
| **Python** | `^` o `\A` | **`\Z`** (non `$`, non `\z`) |
| Ruby | **`\A`** (non `^`) | **`\z`** (non `$`) |

### Regola 2: conosci il tuo motore regex
- **Tre famiglie**:
  - **BRE**: default di grep e sed;
  - **ERE**: aggiunge `+` e i gruppi `()`;
  - **PCRE**: aggiunge `\d` e altro; è la famiglia usata dalla maggior parte dei linguaggi.
- **Cosa cambia tra un motore e l'altro**:
  - eventuale metodo di "full match" (attenzione: alcuni controllano solo l'inizio);
  - significato di `^` e `$` (multiline);
  - `.` include il newline oppure no;
  - supporto Unicode;
  - gestione del carattere **NUL** (se non è gestito, controlla prima che non ci sia);
  - case-sensitivity di default.

### Regola 3: metti i branch tra parentesi 
- `^aa|bb$` significa "**inizia** con aa **oppure finisce** con bb". Scrivi `^(aa|bb)$`.
- **Ogni volta che usi `|` in una regex di validazione, racchiudi l'alternativa tra parentesi.**

### Regola 4: testa i validatori
Inserisci nei test automatici gli input che **devono essere rifiutati**. Così scopri ancoraggi mancanti e branch senza parentesi.

---

## 6. ReDoS (Regular expression Denial of Service)
- **Cos'è**: con un input piccolo l'attaccante costringe la regex a girare **per moltissimo tempo**, causando un DoS.
- **Esempi reali**: `websocket-extensions` per npm e Ruby (**CVE-2020-7662/7663**).
- **Perché succede**:
  - motori **DFA**: niente backtracking, immuni ma meno potenti;
  - motori **NFA** (la maggior parte): fanno **backtracking**, e nel caso peggiore il tempo cresce in modo **esponenziale**.
- **Regex vulnerabili** (*evil regex*, *catastrophic backtracking*): ripetizioni di sottoespressioni complesse che contengono altre ripetizioni o alternative sovrapposte.
  - Es. `^(a+)+$` con `aaaa…aX`: ogni `a` in più **raddoppia** i percorsi. Con 80 `a` il processo non finisce più.

### Contromisure
1. Usa un motore **DFA** (es. **re2**). È raro, perché sono meno potenti e più scomodi da installare.
2. **Riscrivi la regex** (l'approccio normale). Diffida dei gruppi ripetuti che contengono alternative o finiscono con una ripetizione.
   - fai in modo che il carattere successivo decida **in modo univoco** se la ripetizione continua: `^(a+)+$` → `^a+$`;
   - **quantificatori possessivi** o **gruppi atomici** (niente backtracking);
   - **ripetizioni limitate** (`{0,5}`).
   - Ci sono tool che rilevano le regex vulnerabili.
3. **Limita la lunghezza dell'input** e controllala **prima** della regex.
4. **Timeout**: Ruby 3.2 `Regexp.timeout`, .NET `MatchTimeout`.
5. **Non eseguire regex fornite da un attaccante** sui tuoi sistemi: una regex è un programma.

> **Spesso il ReDoS non è una vera vulnerabilità**: lo è solo se una regex vulnerabile gira **su un sistema fidato** con **input non fidato**, e anche allora causa al massimo un DoS (non perdita di confidenzialità o integrità). Molti tool generano falsi allarmi: verifica.

---

## 7. Oltre numeri e testo
### Insecure deserialization 
- **Deserializzazione** = trasformare una sequenza di byte (dalla rete o dal disco) in oggetti interni. Con dati non fidati:
  1. **valori inattesi**: es. un cookie `admin=n` modificato in `admin=y`;
  2. **esecuzione di codice**: la deserializzazione crea oggetti o chiama metodi scelti dall'attaccante (es. **Python `pickle`**).
- **La soluzione più sicura: non accettare oggetti serializzati da fonti non fidate.**
- **Se proprio devi**:
  - usa formati **solo con tipi primitivi**: risolve l'esecuzione di codice, poi **valida** i valori;
  - **trasforma i dati non fidati in fidati**: verifica **firma digitale, MAC o cifratura autenticata *prima*** di deserializzare (tipico per i dati rimandati dal client, come i cookie);
  - l'allowlist delle classi deserializzabili è utile come **hardening**, ma **non basta** da sola: è stata aggirata molte volte.
- **CWE-502** *Deserialization of Untrusted Data* · OWASP 2017 #8 · rientra in **A08:2021**. Difficile da trovare, ma può dare il **controllo totale** del sistema.

### Formati di dati strutturati
**Regola generale**: usa una **libreria progettata per input malevoli** → rifiuta ciò che non è **sintatticamente valido** → verifica lo **schema** → valida i singoli valori.

| Formato | Rischio principale | Cosa fare |
|---|---|---|
| **XML** | **XXE** (*XML External Entities*): entità che caricano file locali o URL (`<!ENTITY x SYSTEM "../../secrets">`) | **disabilita le entità esterne** nel parser (e verificalo con un test); oppure allowlist dei riferimenti; oppure usa **JSON**. Verifica che sia **well-formed** (sintassi) e **valid** (schema, scelto da te e **non dall'attaccante**). **CWE-611**, OWASP 2017 #4 |
| **HTML** | tag pericolosi (`<script>`) | libreria con **allowlist di tag e attributi** e default sicuri |
| **CSV** | **formula injection**: Excel e LibreOffice **eseguono** le celle che iniziano con `=` (es. `=IMPORTXML(...)` invia dati all'esterno) | valida ogni cella; attenzione a quelle che iniziano con **`= + - @`**. Includi sempre la riga di intestazione |
| **JSON** | nessuna entità esterna o espressione eseguibile (vantaggio) | parser che valida la sintassi; **JSON Schema** per un controllo più rigoroso |
| **Upload di file** | file di tipo pericoloso | limita i tipi e verificali con **MIME type e contenuto**; **allowlist delle estensioni**; nome file solo alfanumerico (niente `/` `\`). **CWE-434** |

---

## 8. Attack surface, autenticazione e autorizzazione
### Minimizzare l'attack surface
Conta ciò che l'attaccante può *raggiungere*, non ciò che pensi che gli utenti useranno. **Disabilita di default**:
- interfacce di **test** e di **debug**;
- accesso all'**audit log**;
- **configurazione e amministrazione**;
- accesso da **rete esterna**, se non serve.

Per il resto: identificazione → autenticazione → autorizzazione, possibilmente con **servizi, librerie e framework affidabili**.

### Identificazione e autenticazione
- **Valida l'identità** (username, email) prima di usarla.
- Rispondi solo **"login failed"**: non rivelare se l'utente esiste.
- Supporta la **MFA**, direttamente o tramite un servizio.
- **Password**:
  1. al massimo **un carattere visibile** alla volta (`<input type="password">`, contro lo *shoulder surfing*);
  2. **permetti i password manager**: consenti il copia-incolla;
  3. per cambiarla, chiedi la **vecchia password** e la nuova **due volte**;
  4. **notifica l'utente** (email, SMS) quando cambiano password o MFA.
- OWASP 2021 **#7** *Identification and Authentication Failures* · **CWE-287** *Improper Authentication* · **CWE-306** *Missing Authentication for Critical Function*.

**Autenticazione a chiave pubblica**: chi si autentica ha una chiave **privata**; l'altro lato usa la chiave **pubblica** per verificarlo. Tutta la sicurezza dipende dal tenere segreta la chiave privata.

**Protocolli** (l'autenticazione va in **due direzioni**: l'utente verifica il server, e si autentica presso il server):
- **TLS** (ha sostituito SSL; è quello di `https`): autentica il **server** tramite **certificate authority**; può autenticare anche il client con certificati lato client.
- **SSH**: alla prima connessione mostra il fingerprint della chiave del server e la salva tra i *known hosts* (**TOFU**, *Trust On First Use*). Autentica l'utente con password, chiave pubblica, ecc.
- **Identità federata**: il sito (**RP**, *Relying Party*) delega l'autenticazione a un **IdP** (*Identity Provider*).
  - **OIDC** (OpenID Connect):
    1. il sito reindirizza l'utente all'IdP;
    2. l'utente si autentica;
    3. l'IdP restituisce un **token** (**JWT**);
    4. il sito verifica il token.
  - OIDC è costruito **sopra OAuth 2.0** e ha sostituito OpenID.
- **Credential Management API**: un'API JavaScript standard per gestire le credenziali.
- **WebAuthn** (è l'estensione a chiave pubblica della Credential Management API; le **passkey** sono basate su WebAuthn):
  - **resiste al phishing**: la firma è legata all'**origine** del sito e c'è una **challenge** unica per ogni richiesta;
  - **un data breach fa meno danni**: il server conserva solo chiavi pubbliche;
  - **niente password riusate né brute force**.

### Autorizzazione
- Va controllata **in ogni caso** in cui una richiesta potrebbe non essere autorizzata, in modo **non aggirabile**.
- I tool la verificano male, quindi serve la **revisione umana**. Per facilitarla:
  - fai i controlli **il prima possibile** e in modo **coerente** (es. in MVC all'ingresso di ogni controller o model);
  - rendili **facili da verificare a occhio**.
- Anche i **dati** vanno memorizzati in modo che solo le richieste autorizzate abbiano successo.
- **Broken Access Control = OWASP 2021 #1** · **CWE-862** *Missing Authorization* · **CWE-863** *Incorrect Authorization*.

### OAuth (framework di autorizzazione)
- **Scopo**: dare a un'app di terze parti un accesso **limitato** alle risorse di un utente **senza condividere la password**. Usa un **access token** limitato per **ambito** (*scope*) e **durata**.
- **Ruoli**:
  - **Client**: l'app che chiede l'accesso;
  - **Resource Owner**: l'utente;
  - **Authorization Server**: autentica l'utente, ottiene il consenso, emette i token;
  - **Resource Server**: ospita i dati.
- **Flusso**:
  1. il client invia una richiesta con una **challenge PKCE**;
  2. riceve un **authorization code** di breve durata;
  3. scambia codice e **verifier PKCE** con l'access token;
  4. usa il token sul resource server.
- **PKCE** (RFC 7636): oggi **obbligatorio come best practice**, specie per i client pubblici. Impedisce l'intercettazione o la sostituzione del codice: chi scambia il codice deve essere lo stesso che lo ha chiesto.
- **Vantaggi rispetto alla condivisione della password**:
  - l'app **non vede mai la password**;
  - **accesso limitato** (es. sola lettura);
  - **revoca** per singola app.

### Verificare authn/authz
I tool non sanno cosa è lecito. Servono test che controllino il **rifiuto** delle richieste non autorizzate e, soprattutto, una struttura in cui **ogni percorso di input** è autenticato e autorizzato **in modo evidente**.

> **Caso reale – Target (2013)**
> - **40 milioni** di carte e **70 milioni** di record personali rubati; oltre **200 milioni di $** solo per riemettere le carte.
> - Ingresso tramite le **credenziali di un fornitore di climatizzazione (HVAC)**.
> - Il danno è stato possibile per la scarsa **segmentazione** tra rete non sensibile e rete sensibile.

---

## 9. Search path e variabili d'ambiente (setuid/setgid)
- **Search path**: `PATH`, `PYTHONPATH`, i registry dei package manager.
  - Se l'attaccante lo **controlla**, può far eseguire codice malevolo.
  - **Directory corrente nel path** (`.` o una voce vuota) **prima** di quelle fidate: è pericolosa.
  - **Bug tipico**: aggiungere `":" + dir` a una variabile vuota crea una **voce vuota iniziale** (= directory corrente). Aggiungi il separatore solo se la variabile non è vuota.
- **Contromisure**:
  - all'avvio controlla il path (voci vuote o `.` prima di `/usr/bin`; su Windows la *safe DLL search mode*) e fermati o avvisa;
  - usa **percorsi completi** per eseguibili, librerie e pacchetti (hardening, a scapito della portabilità).
- **Variabili d'ambiente**: di solito sono fidate, **tranne** nei programmi **setuid/setgid**.
  - Questi programmi girano con i privilegi del **proprietario** o del **gruppo**, ma **ereditano dall'utente chiamante**, che può essere un attaccante, directory corrente e variabili d'ambiente.
  - Meglio **non scrivere** programmi setuid. Se proprio devi, **all'avvio**, prima di creare thread:
    1. **estrai solo** le variabili che servono;
    2. **valida** i loro valori;
    3. **cancellale tutte** (`environ = NULL`);
    4. **reimposta** solo quelle necessarie con valori sicuri.
  - Non rimuovere solo alcune variabili "pericolose" (es. `LD_LIBRARY_PATH`): sono troppe, e la struttura stessa può essere manipolata. È **allowlist contro denylist**.
- **CWE-426** *Untrusted Search Path* · **CWE-427** *Uncontrolled Search Path Element*.

---

## 10. Input speciali: default sicuri e avvio sicuro
- La gente **non legge la documentazione**: rendi **facile** usare il software in modo sicuro.
- **Secure by default**: senza configurazione, fai la cosa sicura (di solito **negare**).
  - **Esempi e configurazioni d'esempio sicuri**, perché vengono copiati e incollati. Niente "allow all", e commenti chiari.
  - sbagliato: "**Hardening guide**" (pratica superata) → corretto: sicuro di default + una "**loosening guide**" opzionale che spiega i rischi.
  - Se l'esempio sicuro è complicato da spiegare, **correggi il codice o l'API**, non la documentazione.
- **Documenta**:
  - le opzioni e il loro **impatto sulla sicurezza** (quali attacchi mitigano);
  - **dove stanno i segreti** e **come si ruotano**. Tieni i segreti separati dal resto della configurazione.
- **La configurazione deve venire da fonti fidate**:
  - **app desktop**: ok `$HOME/.config`; diffida della **directory corrente** (potrebbe contenere un archivio dell'attaccante);
  - **app server**: solo directory locali e fonti fidate;
  - **app client web**: **CSP**.
- **Controlli all'avvio** (o periodici): verifica le tue assunzioni e **fermati** se non valgono. Es. i file privati non sono leggibili da group/world; la web app usa **https**.
- **Disattivare una protezione** deve essere un'eccezione **consapevole**: documentalo come pericoloso e **registra all'avvio** cosa è disattivato e come riattivarlo.
- **Secure boot**: poco affidabile se l'attaccante ha il **controllo fisico** del dispositivo (è stato violato più volte). Esegui il codice di cui ti fidi su hardware controllato da qualcuno di fidato.
- **Security Misconfiguration** = OWASP 2021 **#5** · **CWE-276** *Incorrect Default Permissions*.

---

## 11. Disponibilità su tutti gli input
La disponibilità si tratta come **risk management**: riduci la probabilità di un DoS rendendolo **costoso** per l'attaccante.

- **Leverage (effetto leva)** (Kaplan-Moss): **poco input dell'attaccante → molte risorse consumate** = rischio alto. Le risorse a rischio:
  - **banda**: un input piccolo genera un output enorme;
  - **CPU**: calcoli pesanti (es. ReDoS);
  - **storage**: es. un file compresso che si espande (*zip bomb*);
  - **limiti di concorrenza**: thread, processi, connessioni al DB.
- **Contromisure**:
  - elimina **almeno gli input amplificabili non autenticati**, e valuta l'autenticazione per gli altri;
  - **paging**: risultati a blocchi, così l'attaccante deve fare molte richieste;
  - **distribuisci il carico**: CDN, torrent;
  - **rate limiting** (per utente, API key, IP):
    - soglie alte, che non disturbano l'uso normale;
    - rende inefficaci i DoS da un singolo sistema, aiuta in parte contro il DDoS, previene anche problemi accidentali;
    - combinato con il paging, l'attaccante arriva presto al limite;
    - **non è una soluzione completa, ma è economica**.

---

## Quiz del corso (dal testo)

Prova a rispondere prima di aprire la soluzione.

<details><summary><b>1.1</b> Come si validano gli input non fidati?</summary>
<b>Pattern stretto di ciò che è permesso, rifiutando il resto</b> — <i>Perché:</i> la denylist non finisce mai: c'è sempre un altro attacco</details>

<details><summary><b>1.2</b> Buone pratiche per validare un numero?</summary>
<b>Vero:</b> tutte: minimo, massimo, unsigned se non sono ammessi negativi, intero se serve un intero</details>

<details><summary><b>1.3</b> In Unicode un carattere è a 16 bit?</summary>
<b>Falso</b> — <i>Perché:</i> si usano 21 bit</details>

<details><summary><b>1.4</b> Regex (ERE, locale POSIX) per "1 o più lettere latine minuscole"?</summary>
<b><code>^[a-z]+$</code></b> — <i>Perché:</i> servono gli ancoraggi e <code>+</code> significa "1 o più"</details>

<details><summary><b>1.5</b> Mitigazioni pratiche del ReDoS? — (a) motore DFA · (b) niente ripetizioni annidate · (c) limite di lunghezza</summary>
<b>(a) Vero, (b) Vero, (c) Vero</b></details>

<details><summary><b>1.6</b> Deserializzare può eseguire codice dell'attaccante?</summary>
<b>Vero</b></details>

<details><summary><b>1.7</b> Per XML e JSON: librerie sicure, rifiutare ciò che è sintatticamente invalido, verificare lo schema?</summary>
<b>Vero</b></details>

<details><summary><b>1.8</b> È importante che le persone possano verificare direttamente che l'autenticazione non si può aggirare?</summary>
<b>Vero</b></details>

<details><summary><b>1.9</b> Variabili d'ambiente non fidate: estrai, cancella tutto, reimposta valori sicuri?</summary>
<b>Vero</b></details>

<details><summary><b>1.10</b> Distribuire con una password nota e documentare come cambiarla?</summary>
<b>Falso</b> — <i>Perché:</i> finirebbe subito online; meglio chiedere di creare la password al primo avvio</details>

---

## Da ricordare
1. **Allowlist > denylist**; il pattern più stretto possibile, con lunghezza massima. Validazione **sul server**. (CWE-20)
2. **Numeri**: min, max, intero, tipo stretto; occhio a NaN. **Testo**: UTF-8 valido + lunghezza + regole.
3. **Unicode**: 21 bit; normalizza in modo **coerente**; turco `i/İ/ı/I`; visual spoofing.
4. **Regex**: `^…$` (Python `\Z`, Ruby `\A…\z`, Perl/.NET `\z`), `^(a|b)$`, test negativi.
5. **ReDoS**: niente `(a+)+`; limita la lunghezza; timeout; DFA (re2). Spesso è solo DoS o un falso allarme.
6. **Deserializzazione**: non farla da fonti non fidate; formati primitivi + validazione; firma o MAC prima. (CWE-502)
7. **XXE** → disabilita le entità esterne (CWE-611). **CSV** → `= + - @`. **Upload** → MIME + contenuto + estensione + nome (CWE-434).
8. **Login**: "login failed" generico, MFA, password manager, vecchia password + nuova due volte, notifica.
9. **OIDC** (autenticazione, su OAuth 2.0, JWT) · **WebAuthn/passkey** (anti-phishing) · **OAuth** (autorizzazione, token con scope e durata, **PKCE**).
10. **Broken Access Control = OWASP #1**: autorizzazione su ogni richiesta, verificabile a occhio.
11. **setuid**: estrai → valida → cancella tutto → reimposta. Niente `.` o voci vuote nel PATH.
12. **Secure by default**, loosening guide, esempi sicuri, controlli all'avvio. (Misconfiguration = OWASP #5)
13. **DoS**: leverage, paging, CDN, **rate limiting**.

## Domande di ripasso
<details><summary>Perché la denylist è insicura?</summary>
Se dimentichi un caso cattivo, l'attaccante lo usa. Con un'allowlist, un caso dimenticato produce solo un bug, e il sistema fallisce in modo sicuro.</details>

<details><summary>Cosa c'è di sbagliato in ^aa|bb$ ?</summary>
Significa "inizia con aa OPPURE finisce con bb". Per indicare "esattamente aa o bb" serve ^(aa|bb)$.</details>

<details><summary>Perché ^(a+)+$ è pericolosa e come si corregge?</summary>
Le ripetizioni annidate causano backtracking esponenziale in un motore NFA (ReDoS). Si riscrive come ^a+$, si limita la lunghezza dell'input o si usa un timeout o un motore DFA.</details>

<details><summary>Cos'è un attacco XXE e come si previene?</summary>
Un XML con entità esterne che caricano file locali o URL. Si previene disabilitando le entità esterne nel parser (e verificandolo con un test), usando un'allowlist dei riferimenti o passando a JSON.</details>

<details><summary>Che differenza c'è tra OIDC e OAuth?</summary>
OAuth è un framework di autorizzazione: dà a un'app un accesso limitato tramite token, senza condividere la password. OIDC è un protocollo di autenticazione costruito su OAuth 2.0 che delega il login a un IdP.</details>

<details><summary>Come deve trattare le variabili d'ambiente un programma setuid?</summary>
All'avvio estrae solo quelle necessarie, ne valida i valori, le cancella tutte (environ = NULL) e reimposta solo quelle necessarie con valori sicuri.</details>

<details><summary>Che cos'è il "leverage" in un DoS?</summary>
Il rapporto tra le risorse che spende l'attaccante e quelle che consuma il server. Più è alto, più l'input è pericoloso e va eliminato o mitigato (autenticazione, paging, rate limiting).</details>

<details><summary>Quali due controlli fai <b>sempre</b> su un input di testo, prima delle regole specifiche?</summary>
<b>Encoding valido</b> (di solito UTF-8: molte vulnerabilità nascono da byte non validi) e <b>lunghezza minima e massima</b>.</details>

<details><summary>In Python, perché <code>re.match(r'^[a-z]+$', s)</code> non basta a validare l'intera stringa, e cosa usi?</summary>
In Python <code>$</code> accetta anche un newline finale, quindi <code>"abc\n"</code> passa. Usa <code>\Z</code> come fine (<code>^[a-z]+\Z</code>) oppure <code>re.fullmatch</code>.</details>

<details><summary>Quando un ReDoS è una vera vulnerabilità?</summary>
Solo se una regex vulnerabile gira <b>su un sistema fidato</b> con <b>input non fidato</b>. Anche allora l'impatto massimo è un DoS, non una perdita di confidenzialità o integrità.</details>

<details><summary>Un'app salva lo stato utente in un cookie con Python <code>pickle</code>. Qual è il rischio e quali sono le soluzioni?</summary>
Deserializzare dati non fidati con <code>pickle</code> può <b>eseguire codice dell'attaccante</b> (CWE-502). Meglio non deserializzare dati non fidati; altrimenti formati con soli tipi primitivi (es. JSON) più validazione, oppure verificare <b>firma, MAC o cifratura autenticata prima</b> di deserializzare.</details>

<details><summary>Esporti dati inseriti dagli utenti in un CSV aperto con Excel. Quale attacco devi considerare?</summary>
<b>Formula injection</b>: le celle che iniziano con <code>=</code>, <code>+</code>, <code>-</code> o <code>@</code> vengono eseguite come formule (es. <code>=IMPORTXML(...)</code> invia dati all'esterno). Valida o neutralizza quelle celle.</details>

<details><summary>Come validi un upload di file?</summary>
Allowlist dei tipi ammessi, verificati con <b>MIME type e contenuto</b>, non solo con l'estensione; allowlist delle estensioni; nome di file solo alfanumerico, senza <code>/</code> o <code>\</code>. CWE-434.</details>

<details><summary>Perché WebAuthn (e le passkey) resiste al phishing?</summary>
La firma è legata all'<b>origine</b> del sito e a una <b>challenge</b> unica per ogni richiesta: un sito falso non ottiene una firma valida per quello vero. Inoltre il server conserva solo chiavi pubbliche, quindi un data breach fa meno danni.</details>

<details><summary>In OAuth, a cosa serve PKCE?</summary>
Impedisce che un authorization code intercettato venga scambiato da qualcun altro: chi scambia il codice deve presentare il <b>verifier</b> che corrisponde alla <b>challenge</b> inviata all'inizio. Oggi è una best practice, soprattutto per i client pubblici.</details>

<details><summary>Codice: <code>PATH = os.environ.get('PATH', '') + ':/opt/tool/bin'</code>. Che bug c'è se <code>PATH</code> è vuoto?</summary>
Diventa <code>:/opt/tool/bin</code>: la voce vuota iniziale equivale alla <b>directory corrente</b>, cercata per prima. Un attaccante può mettere lì un eseguibile malevolo. Aggiungi il separatore solo se la variabile non è vuota.</details>

<details><summary>Che differenza c'è tra una "hardening guide" e una "loosening guide"?</summary>
Hardening guide (pratica superata): il prodotto è insicuro di default e la guida spiega come renderlo sicuro. Loosening guide: il prodotto è <b>sicuro di default</b> e la guida spiega come allentare le protezioni e quali rischi comporta.</details>

## Collegamenti
- Complete mediation e trust boundary → [04](04-secure-design-principles.md)
- Dependency confusion (CWE-427) → [05](05-reusing-external-software.md)
- SQL injection, path traversal → [09](09-calling-other-programs.md)
- XSS, CSP, cookie → [10](10-sending-output.md)
- Fuzzing → [12](12-verification.md) · MAC, firme, TLS → [14](14-cryptography.md)
