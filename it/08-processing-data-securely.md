# LFD121 – Capitolo 08. Processing Data Securely
*Elaborare i dati in modo sicuro* · Parte 2 – Implementazione · Lezione: **Secure Processing of Data**

> Fonte: [OpenSSF – LFD121, sezione "Processing Data Securely"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#processing-data-securely) (CC-BY 4.0). Riassunto e traduzione miei.
> Lab: [hardcoded](https://best.openssf.org/labs/hardcoded.html) · [conversion](https://best.openssf.org/labs/conversion.html) · [oob1](https://best.openssf.org/labs/oob1.html) · [free](https://best.openssf.org/labs/free.html)

## Obiettivi
1. Elaborare i dati in modo sicuro: **i dati non fidati sono pericolosi**.
2. Evitare le **credenziali di default e hardcoded**.
3. Capire la **memory safety** e i problemi che nascono quando manca: out-of-bounds, double-free, use-after-free.
4. Evitare l'**undefined behavior** e gli **integer overflow**.

## In breve
- **Elabora i dati in un ambiente fidato.** Regola pratica: **quando puoi scegliere, usa il dato più fidato** (caso GitHub con le email in turco). I dati non fidati vanno trattati come **radioattivi**.
- **Credenziali**:
  - **mai di default** (`admin/admin`) → modalità "primo login";
  - **mai hardcoded** (nemmeno in Base64 o ROT13);
  - in ingresso → **Argon2id**; in uscita → archivio separato con permessi minimi.
  - CWE-798.
- **Conversioni e cast** = fonte sproporzionata di bug: perdita di informazioni, valori inattesi, rimozione di `const`, **type confusion**.
- **Memory safety**: ~**70%** delle vulnerabilità Microsoft (2006-2018). C e C++ **non** sono memory safe.
  - **Out-of-bounds write = CWE Top 25 #1** (2021). Heartbleed era un out-of-bounds **read**.
  - **Usa linguaggi memory safe** e lascia attiva la protezione. Se non puoi: riduci al minimo il codice unsafe, controlla ogni accesso, `snprintf`, hardening (ASLR, canary, NX, `_FORTIFY_SOURCE`).
- **Double free / use-after-free** → meglio la gestione automatica della memoria; altrimenti un solo punto di `free` e azzerare il puntatore (`NULL`).
- **Undefined behavior** (C/C++): *può succedere di tutto*, anche con dereferenziazione di NULL o overflow di interi con segno. Flag `-fsanitize=…`, `-fwrapv`.
- **Integer overflow** CWE-190: valida min e max di ogni numero non fidato (caso NetUSB).

---

## 1. Preferire i dati fidati, trattare quelli non fidati come pericolosi
- **Se il risultato conta, elabora i dati in un ambiente fidato.** Un risultato prodotto da un browser o da un'app mobile (potenzialmente controllati dall'attaccante) è **dato non fidato**. Va bene solo se l'attaccante può fare danni esclusivamente a se stesso.
- **Rule of thumb: *whenever given a choice, try to use the more trusted data.***

> **Caso reale – Reset password di GitHub (2016)**
> - GitHub confrontava l'email fornita dall'attaccante con quelle nel DB **ignorando maiuscole e minuscole secondo le regole inglesi**, poi inviava il reset **all'indirizzo fornito dall'attaccante**.
> - La parte locale dell'email (prima di `@`) **non** è garantita case-insensitive (RFC 5321).
> - In un sistema di posta turco `MIKE@example.org` → `mıke@` (i **senza punto**), che è un account **diverso** da `mike@`.
> - Soluzione: inviare il reset all'**indirizzo già verificato nel database**, cioè il dato più fidato.

- Quando devi elaborare dati non fidati, trattali come **radioattivi**: con cautela in ogni passaggio.

---

## 2. Credenziali di default e hardcoded 
- **Due usi delle credenziali**:
  - **Inbound**: il software riceve credenziali e le verifica (es. il login degli utenti).
  - **Outbound**: il software invia credenziali per autenticarsi presso altri (es. la password del DB).

### Credenziali di default
- Prima o poi finiscono negli **elenchi pubblici** (`admin/admin`), e tutte le installazioni diventano vulnerabili insieme.
- Gli utenti **accettano il default**: se è insicuro, il software è insicuro. **L'offuscamento non basta.**
- Modalità **"primo login"**: se non c'è una credenziale, l'utente ne crea una **unica**. Oppure chiedila ogni volta, senza salvarla.

### Credenziali hardcoded
- **Cosa sono**: credenziali nel sorgente, nel binario o in qualsiasi posto che chi è autorizzato **non può cambiare rapidamente**.
- **Perché sono un errore**:
  - il sorgente finisce nel version control e lo vedono **molte più persone** del necessario;
  - Base64 o ROT13 **non servono a niente** (sono reversibili);
  - le credenziali devono essere **cambiate all'installazione** e **facili da cambiare**.
- **Dove salvarle**:
  - **Inbound (password utenti)**: archivio separato con **iterated per-user salted hash** (**Argon2id**) → vedi [14](14-cryptography.md).
  - **Outbound**: fuori dal codice, protette da **tutti gli estranei** (anche dagli altri utenti locali dello stesso host o cloud).
    - ideale: **file o DB cifrato** (ma dove tieni la chiave della chiave?);
    - minimo: file o tabella con **permessi più stretti possibile**;
    - **variabili d'ambiente**: più deboli (visibili a tutto il processo), ma comunque **molto meglio** dell'hardcoding.
  - I **certificati a chiave pubblica** di solito non sono segreti, ma vanno aggiornati.
- Esistono tool che trovano le credenziali hardcoded nel codice ([12](12-verification.md)).
- **CWE-798** *Use of Hard-coded Credentials* · **CWE-522** *Insufficiently Protected Credentials*.

---

## 3. Conversioni e cast scorretti 
- Conversioni e cast sono a volte necessari, ma causano un numero **sproporzionato** di vulnerabilità. **Rivedi ogni conversione**, specialmente quelle che possono **perdere informazioni**.
- **Cosa preoccupa in un cast**:
  1. **perde informazioni**;
  2. produce un **valore inatteso** in quel contesto;
  3. **rimuove `const`**: altre parti del codice contano sul fatto che il valore non cambi.
  - (Che il cast *cambi il tipo* non è un problema in sé: è il suo scopo.)
- **Type confusion**: si accede a una risorsa con un **tipo incompatibile** con quello originale (una conversione silenziosa).
  - Es. le `union` in C/C++: tocca al programmatore usare il tipo giusto.
  - Succede anche altrove: PHP (array al posto di scalari), Perl (conversioni automatiche).
- Il test di "truthiness" (`if p`) **non** conta come conversione in questo senso. (In JS sono falsy: `false 0 -0 0n "" null undefined NaN`.)
- **CWE-704** *Incorrect Type Conversion or Cast* · **CWE-843** *Type Confusion*.

---

## 4. Memory safety e out-of-bounds (buffer overflow) 
### Memory safety
- **Linguaggi memory safe** = impediscono di leggere o scrivere memoria non allocata (la maggior parte). Il costo è un certo overhead di prestazioni.
- **Non memory safe**: **C, C++**, assembly.
- **Memory safe ma disattivabili**: **Rust** (`unsafe`), **C#** (`unsafe`), **Ada** (`pragma Suppress`).
- **~70% delle vulnerabilità Microsoft (2006-2018)** riguardava la memory safety, con una percentuale stabile negli anni.
- La memory safety è un sottoinsieme dell'**undefined behavior**.
- Anche se scrivi in un linguaggio sicuro, chiami quasi sempre **codice C/C++** (librerie, runtime), quindi sei esposto indirettamente.

### Out-of-bounds read/write
```c
char x[10]; // indici validi: 0..9
x[i] = y; // e se i è fuori dall'intervallo?
```
- **Cosa può succedere**:
  1. **resize**: l'array si ingrandisce (sicuro);
  2. **errore o eccezione** (sicuro);
  3. **in C/C++ è undefined behavior**: il programma può fare *qualsiasi cosa*, anche **prima** dell'istruzione colpevole (*"time travel"*).
- **In pratica**:
  - **una scrittura fuori dai limiti** corrompe variabili locali o l'indirizzo di ritorno, e l'attaccante ottiene il **controllo totale**;
  - **una lettura fuori dai limiti** **rivela segreti** (chiavi, valori di hardening);
  - anche **un solo byte** fuori dai limiti può bastare.
- **Nomi**:
  - *classic buffer overflow*;
  - **stack smashing** (buffer sullo stack) / **heap smashing** (buffer allocato con `malloc` o `new`);
  - riferimento storico: *"Smashing the Stack for Fun and Profit"* (Aleph One, 1996).
- **2021 CWE Top 25: #1 CWE-787 Out-of-bounds Write · #3 CWE-125 Out-of-bounds Read** · CWE-119 (caso generale) ⊂ CWE-118.

> **Caso reale – Heartbleed (CVE-2014-0160)**
> - In **OpenSSL**, un **over-read** sull'heap dovuto a una **validazione dell'input mancante**.
> - Esponeva dati sensibilissimi, comprese le **chiavi private dei server**. Ha colpito moltissimi siti: account dirottati, dati di milioni di pazienti compromessi.
> - Dimostra che anche le **letture** fuori dai limiti sono gravissime.

### Soluzioni
1. **Usa linguaggi memory safe e tieni attiva la protezione.**
2. **Se non puoi** (kernel, grandi codebase C/C++):
   - **riduci al minimo il codice unsafe**: una libreria Rust, C# o Ada dovrebbe essere quasi tutta safe;
   - **riscrivi le parti più esposte** in un linguaggio sicuro (es. Firefox → Rust, progetto *Oxidation*).
3. **Senza controlli automatici**, controlla **ogni** accesso. Non è difficile, ma **non devi sbagliare mai**: aiutati con tool e peer review.
   - **Se un controllo fallisce**: la cosa più sicura è **rifiutare l'input**. Troncare può lasciare all'attaccante il controllo su cosa resta nel buffer.
4. **In C**:
   - No: `strcpy()`, `strcat()`, cicli che riempiono un buffer;
   - `strncpy()` e `strncat()`: facili da sbagliare (off-by-one), e `strncpy` è inefficiente;
   - `snprintf()`, `memccpy()` (**controllando il valore di ritorno**), `asprintf()`/`vasprintf()` (che riallocano: poi va fatto `free` una sola volta).
   - *Se non sei pronto a farlo con metodo, probabilmente non dovresti usare C.*
5. **Hardening** (da attivare in build, test e produzione):
   | Misura | Cosa fa | Flag gcc/clang |
   |---|---|---|
   | **ASLR** | posizioni di memoria casuali | `-fPIE` |
   | **Memoria non eseguibile** (NX) | memoria scrivibile **o** eseguibile, non entrambe | – |
   | **Canary** | un valore "sentinella" controllato prima del return | `-fstack-protector` |
   | **Bounds check automatici** | controlli dei limiti inseriti in compilazione | `-D_FORTIFY_SOURCE=2` |
   - L'hardening **rallenta** gli exploit, ma non li **impedisce**: nel migliore dei casi "il programma viene preso" diventa "il programma si blocca". *L'unico modo per non avere codice vulnerabile è non avere codice vulnerabile.*

---

## 5. Double free, use-after-free, missing release 
- Nella maggior parte dei linguaggi la memoria è gestita **automaticamente** (garbage collection, reference counting). In **C (`free`) e C++ (`delete`)** va rilasciata a mano.
- **Errori possibili**:
  - **missing release** (memory leak): la memoria cresce, fino a lentezza o crash (perdita di **disponibilità**);
  - **double free**: liberare **due volte** la stessa memoria;
  - **use-after-free**: usare la memoria **dopo** averla liberata.
  - Gli ultimi due corrompono le strutture interne e possono dare all'attaccante il **controllo totale**.
- Usare memoria liberata **non è mai sicuro**, nemmeno "nella stessa funzione": può funzionare una volta e non la successiva.
- **Soluzioni**:
  - linguaggi con **gestione automatica della memoria**;
  - altrimenti codice semplice, con **un punto chiaro di rilascio** (esattamente una volta);
  - **imposta il puntatore a `NULL`** dopo il `free` (se è inutile, il compilatore elimina l'assegnazione).
- **CWE-416 Use After Free (#7)** · **CWE-415 Double Free** · **CWE-401 Missing Release of Memory**.

---

## 6. Undefined behavior
- **Scrivi codice conforme alla specifica** del linguaggio, così continua a funzionare quando cambiano le implementazioni.
- **Unspecified behavior** = la specifica ammette più opzioni (es. l'ordine di valutazione degli argomenti in `f(aa, bb, cc)`, l'ordine dei thread). Scrivi codice che funzioni **con qualunque opzione** e non dipendere da ciò che fa oggi il compilatore.
- **Undefined behavior** (C/C++) = la specifica **non garantisce nulla**: *"Anything at all can happen"* (C FAQ).
  - **Ogni UB può essere una vulnerabilità**, oggi o dopo un aggiornamento del compilatore o del sistema operativo.
  - C ha **centinaia** di UB (C18 annex J.2: 11 pagine).
- **Esempi**:
  - out-of-bounds, use-after-free, double free;
  - **dereferenziazione di un puntatore NULL** (`*p` con `p == NULL`): non porta per forza a un crash, può succedere *qualunque cosa*. **CWE-476**;
  - **overflow di interi *con segno*** (`INT_MAX + 1`): **non** è garantito che "giri". **CWE-190**.
- **Se usi C/C++**:
  - **studia lo standard** e conosci gli UB più comuni;
  - **attiva i warning e i sanitizer**: `-fsanitize=address`, `-fsanitize=undefined`, `-fsanitize=signed-overflow`, `-ftrapv`, `-fcatch-undefined-behavior` (non trovano tutto);
  - **forza un significato** per alcuni UB, per ridurre l'impatto di un errore (senza farci affidamento): `-fwrapv`, `-fno-delete-null-pointer-checks`, `-fno-strict-overflow`.
- **La difesa migliore**: usare un linguaggio con **pochi o nessun UB**.

---

## 7. Integer overflow, wraparound, underflow 
- Gli interi a larghezza fissa hanno un minimo e un massimo. Se l'attaccante fa **uscire un calcolo dall'intervallo**, può nascere una vulnerabilità.
| Linguaggio | Comportamento |
|---|---|
| **C/C++, interi con segno** | overflow = **undefined behavior** |
| **C/C++, unsigned** | **wraparound** (MAX + 1 = 0), comportamento definito ma pericoloso |
| **Molti altri linguaggi** | wraparound (complemento a due) |
| **Python, Ruby, Scheme** | passano automaticamente ai **big integer**. Il problema si ripresenta quando il numero viene passato a codice in un altro linguaggio (a larghezza fissa); possono esaurire la memoria (gestisci l'eccezione) |
| **JavaScript** | gli interi sono float: sono **esatti solo fino a 2⁵³**. Oltre, `+1` può lasciare il valore invariato. Alcuni operatori lavorano solo su −2³¹…2³¹−1 o 0…2¹⁶−1 |
- **Soluzione principale**: **valida min e max** di ogni intero non fidato, in modo che nessun input accettato possa causare overflow. Altrimenti **rileva** l'overflow prima o dopo il calcolo e gestiscilo.

> **Caso reale – NetUSB (CVE-2021-45608)**
> - Il modulo kernel KCodes NetUSB, usato da **milioni di router**, prendeva una **lunghezza fornita dal client**, aggiungeva `0x11` e allocava quella quantità di memoria.
> - Con una lunghezza enorme (tutti bit a 1) la somma **ripartiva da zero** → allocazione troppo piccola → **buffer overflow** → esecuzione di codice remoto.
> - **Lezioni**:
> - controlla il wraparound sui dati dell'attaccante, soprattutto per **dimensioni e allocazioni**;
> - **valida l'input** (nessuna allocazione dovrebbe essere così grande);
> - **least privilege**: il modulo ascoltava anche dalla **WAN**, non solo dalla LAN.

---

## Quiz del corso (dal testo)

Prova a rispondere prima di aprire la soluzione.

<details><summary><b>2.1</b> Reset password: inviare all'email appena fornita se corrisponde (case-insensitive) a una nel DB?</summary>
<b>Falso</b> — <i>Perché:</i> usa l'indirizzo già verificato nel DB (il dato più fidato)</details>

<details><summary><b>2.2</b> Chiavi segrete nel sorgente così non si leggono facilmente?</summary>
<b>Falso</b> — <i>Perché:</i> il sorgente viene condiviso ed è nel version control; tenerle separate permette anche di cambiarle</details>

<details><summary><b>2.3</b> Cosa preoccupa in un cast? — (a) perdita di informazioni · (b) valore inatteso · (c) rimozione di <code>const</code> · (d) il cambio di tipo in sé</summary>
<b>(a) Vero, (b) Vero, (c) Vero, (d) Falso</b> — <i>Perché:</i> cambiare tipo è lo scopo del cast</details>

<details><summary><b>2.4</b> In C/C++ non va mai permesso un out-of-bounds; <code>snprintf</code> aiuta?</summary>
<b>Vero</b> — <i>Perché:</i> meglio ancora un linguaggio memory safe</details>

<details><summary><b>2.5</b> In C/C++ usare memoria liberata va bene se è nella stessa funzione?</summary>
<b>Falso</b> — <i>Perché:</i> non è mai sicuro</details>

<details><summary><b>2.6</b> Dereferenziare NULL in C/C++ non è grave (al massimo un crash)?</summary>
<b>Falso</b> — <i>Perché:</i> è UB: può succedere qualsiasi cosa</details>

<details><summary><b>2.7</b> Si possono ignorare gli integer overflow con dati non fidati?</summary>
<b>Falso</b> — <i>Perché:</i> gli attaccanti possono sfruttarli</details>

---

## Da ricordare
1. **Usa il dato più fidato** (caso GitHub con le email in turco). I dati non fidati sono **radioattivi**.
2. **Niente credenziali di default** (primo login) né **hardcoded** (CWE-798). In ingresso **Argon2id**; in uscita archivio separato con permessi minimi; le env var sono meglio dell'hardcoding.
3. **Cast**: perdita di informazioni, valori inattesi, `const`, type confusion (CWE-704/843).
4. **~70%** delle vulnerabilità Microsoft = memory safety. **CWE-787 OOB write = #1**, CWE-125 OOB read = #3. **Heartbleed** = over-read.
5. **Linguaggi memory safe**; in C: `snprintf`/`memccpy` con controllo del ritorno, mai `strcpy`/`strcat`.
6. **Hardening**: ASLR (`-fPIE`), NX, canary (`-fstack-protector`), `_FORTIFY_SOURCE=2`. Rallenta gli exploit, non li impedisce.
7. **UAF (CWE-416) / double free (CWE-415)** → memoria automatica, un solo `free`, `p = NULL`.
8. **UB in C/C++**: NULL deref (CWE-476), overflow di interi con segno → **qualsiasi cosa**. Sanitizer, `-fwrapv`.
9. **Integer overflow (CWE-190)**: valida min e max; JS è esatto fino a 2⁵³; caso **NetUSB** (len + 0x11).

## Domande di ripasso
<details><summary>Cosa insegna il caso del reset password di GitHub?</summary>
Quando puoi scegliere, usa il dato più fidato: invia l'email all'indirizzo verificato nel DB, non a quello appena fornito (la normalizzazione delle maiuscole dipende dal locale, es. la i senza punto in turco).</details>

<details><summary>Dove vanno salvate le credenziali in uscita (outbound)?</summary>
Fuori dal codice, in un file o DB con permessi minimi, idealmente cifrato. Le variabili d'ambiente sono più deboli ma accettabili. Mai hardcoded, nemmeno in Base64.</details>

<details><summary>Perché un out-of-bounds read è pericoloso quanto un write?</summary>
Può rivelare segreti come le chiavi private (Heartbleed). Un write invece può dare il controllo del programma.</details>

<details><summary>Quali misure di hardening si usano per il codice C/C++? Bastano?</summary>
ASLR/PIE, memoria non eseguibile, stack canary, _FORTIFY_SOURCE. Non bastano: rendono gli exploit più difficili, ma non li impediscono.</details>

<details><summary>Perché l'overflow di un int con segno in C è più grave di quello di un unsigned?</summary>
Quello con segno è undefined behavior (può succedere di tutto, e il compilatore può ottimizzare in modo sorprendente). Quello unsigned è un wraparound definito, comunque pericoloso se non è gestito.</details>

<details><summary>Che differenza c'è tra credenziali inbound e outbound, e dove si salvano?</summary>
<b>Inbound</b>: il software le riceve e le verifica (login utenti) → iterated salted hash (Argon2id). <b>Outbound</b>: il software le usa per autenticarsi altrove (password del DB) → fuori dal codice, in un file o archivio con permessi minimi o cifrato; le variabili d'ambiente sono più deboli ma meglio dell'hardcoding.</details>

<details><summary>Codice: <code>DB_PASSWORD = base64.b64decode("c2VncmV0bw==")</code>. È accettabile?</summary>
No: è una credenziale <b>hardcoded</b> (CWE-798). Base64 è reversibile, il sorgente è nel version control e la password non si può cambiare facilmente.</details>

<details><summary>Come eviti una password di default in un dispositivo?</summary>
Con una modalità <b>"primo login"</b>: se non c'è ancora una credenziale, l'utente deve crearne una unica. In alternativa la si chiede ogni volta senza salvarla.</details>

<details><summary>Cos'è la type confusion? Fai un esempio.</summary>
Accedere a una risorsa con un tipo incompatibile con quello originale. Es. una <code>union</code> in C letta con il tipo sbagliato, o in PHP un array passato dove ci si aspetta uno scalare. CWE-843.</details>

<details><summary>Quali linguaggi non sono memory safe e quali lo sono ma permettono di disattivarlo?</summary>
Non memory safe: <b>C, C++</b>, assembly. Memory safe con eccezioni: <b>Rust</b> (<code>unsafe</code>), <b>C#</b> (<code>unsafe</code>), <b>Ada</b> (<code>pragma Suppress</code>).</details>

<details><summary>Codice C: <code>strcpy(buf, input);</code> con <code>buf</code> di 64 byte. Cosa c'è che non va e cosa usi al suo posto?</summary>
Nessun controllo della lunghezza: un input più lungo causa un buffer overflow. Usa <code>snprintf()</code> (o <code>memccpy()</code>) controllando il valore di ritorno, e rifiuta gli input troppo lunghi invece di troncarli.</details>

<details><summary>Come riduci il rischio di double free e use-after-free in C?</summary>
Codice semplice con <b>un solo punto chiaro</b> in cui la memoria viene liberata, e il puntatore impostato a <code>NULL</code> subito dopo il <code>free</code>. Meglio ancora: un linguaggio con gestione automatica della memoria.</details>

<details><summary>Perché dereferenziare un puntatore NULL in C non porta per forza a un crash?</summary>
Perché è <b>undefined behavior</b>: lo standard non garantisce nulla, e il compilatore può ottimizzare presumendo che non succeda (es. eliminando controlli successivi). Può succedere qualsiasi cosa. CWE-476.</details>

<details><summary>Che differenza c'è tra unspecified behavior e undefined behavior?</summary>
<b>Unspecified</b>: la specifica ammette più opzioni (es. ordine di valutazione degli argomenti); il codice deve funzionare con tutte. <b>Undefined</b>: la specifica non garantisce nulla, quindi qualsiasi cosa può succedere e ogni UB è una potenziale vulnerabilità.</details>

<details><summary>Cosa succede in caso di overflow intero in C con segno, C unsigned, JavaScript e Python?</summary>
C con segno: <b>undefined behavior</b>. C unsigned: <b>wraparound</b> (MAX + 1 = 0). JavaScript: gli interi sono float esatti solo fino a 2⁵³. Python: passa ai big integer (il problema torna quando il valore va a codice a larghezza fissa).</details>

<details><summary>Codice: <code>buf = malloc(len + 0x11);</code> dove <code>len</code> arriva dal client. Che vulnerabilità c'è e quale caso reale la ricorda?</summary>
Con <code>len</code> vicino al massimo la somma va in <b>wraparound</b> e l'allocazione è minuscola, poi la copia causa un buffer overflow (CWE-190 → esecuzione di codice remoto). È il caso <b>NetUSB</b> (CVE-2021-45608). Valida min e max di <code>len</code> prima del calcolo.</details>

## Collegamenti
- Tenere segreti i segreti, hardening → [04](04-secure-design-principles.md)
- Validazione dei numeri → [07](07-input-validation.md)
- Analisi statica e dinamica, sanitizer, secret scanning → [12](12-verification.md)
- Archiviazione delle password (Argon2id) → [14](14-cryptography.md)
