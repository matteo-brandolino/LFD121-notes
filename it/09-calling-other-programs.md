# LFD121 – Capitolo 09. Calling Other Programs
*Chiamare altri programmi in modo sicuro* · Parte 2 – Implementazione · Lezione: **Securely Calling Other Programs**

> Fonte: [OpenSSF – LFD121, sezione "Calling Other Programs"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#calling-other-programs) (CC-BY 4.0). Riassunto e traduzione miei.
> Lab: [sql-injection](https://best.openssf.org/labs/sql-injection.html) · [shell-injection](https://best.openssf.org/labs/shell-injection.html) · [handling-errors](https://best.openssf.org/labs/handling-errors.html) · [assert](https://best.openssf.org/labs/assert.html)

## Obiettivi
1. Basi per chiamare altri programmi in modo sicuro.
2. Contrastare le **injection** (SQL injection, OS command injection).
3. Gestire correttamente **nomi di file e percorsi**.
4. **Gestione degli errori**, **logging**, codice di debug e **assert**, **DoS**.

## In breve
- Scegliere componenti sicuri **non basta**: bisogna **usarli** in modo sicuro (least privilege, solo valori validi).
- **Se una funzione è difficile da usare in modo sicuro e ne esiste una più facile, usa quella.**
  - **Segnali d'allarme**: `eval`/`exec`/`system`, concatenazione di stringhe con dati non fidati, input descritto da una grammatica, interfaccia pensata per gli esseri umani.
- **Injection** = dati non fidati con **metacaratteri** passati a un interprete. Viola la **separazione tra dati e controllo**. Injection = OWASP 2021 **#3**.
- **SQL injection** (CWE-89):
  - No: concatenare (anche con f-string o template) o fare l'escape a mano;
  - **query parametrizzate o prepared statement**, con **ogni** dato non fidato come parametro;
  - meglio se i parametri sono elaborati **dal DBMS**;
  - per nomi di tabelle e colonne: **mappatura da allowlist**.
- **OS command injection** (CWE-78): **non passare dalla shell** (`execve`, `subprocess.run` con `shell=False`). Attenzione agli argomenti che iniziano con `-`.
- **File**:
  - **path traversal** (CWE-22): allowlist senza `. / ~ \`, oppure normalizza il percorso e verifica che resti nella directory;
  - **Unix**: i nomi di file sono byte, quindi usa `./*.pdf`;
  - **Windows**: nomi riservati (`CON`, `COM1`…);
  - **link following** (CWE-59): `O_NOFOLLOW`, sticky bit, `protected_symlinks`.
- **Errori**: i return code si dimenticano facilmente (Apple *goto fail*); con le eccezioni cattura solo ciò che sai gestire; al top level registra nel log.
- **Logging**: dettagli nel log, non all'utente; difenditi dal **log forging**; niente password (**masking** o **redaction**). OWASP #9.
- **Debug e assert**: rendi il debug facile da rimuovere; **mai usare assert per validare l'input**.
- **DoS**: scalabilità, CDN, cache, riavvio rapido, risorse sempre rilasciate, niente loop infiniti, **backup in cold storage**.

---

## 1. Basi
- Quasi nessun programma è autosufficiente: chiama sistema operativo, librerie, pacchetti (npm, PyPI, Maven), API di rete (REST, GraphQL) che a loro volta chiamano altro.
- **Regole**:
  1. Se un programma è **noto come insicuro**, non usarlo.
  2. **Limita i privilegi** di ciò che chiami (es. SQL `GRANT`).
  3. **Passa solo valori validi**: se la funzione accetta 0-9, l'attaccante non deve poter mandare 50.
  4. **Preferisci la funzione più facile da usare in modo sicuro.**
- **Segnali di una funzione difficile da usare in modo sicuro**:
  - esegue ciò che le passi, con dati potenzialmente dell'attaccante: `eval()`, `exec()`, `execute()`, `system()`. Es. sbagliato: `eval()` su JSON → corretto: `JSON.parse()`;
  - richiede di **concatenare** stringhe costanti con dati non fidati;
  - il formato di input è descritto da una **grammatica** (es. BNF);
  - è pensata per l'**interazione umana**, non per essere chiamata da un programma.
  - Se proprio devi usarle, crea dei **wrapper** sicuri.

### Metacaratteri e injection
- **Metacarattere** = un carattere che cambia l'interpretazione degli altri (es. `"` in SQL e nella shell). Se c'è una grammatica, ci sono metacaratteri.
- **Injection** = l'attaccante inserisce metacaratteri non gestiti correttamente e un **interprete** li esegue.
- Viola il principio di **separare dati e controllo**. Quando devi mandare dati a questi componenti:
  - **Sanitizing**: rimuovere i caratteri illegali o pericolosi;
  - **Escaping**: modificare i metacaratteri perché non vengano interpretati;
  - **Normalizing**: portare i dati in una forma comune.
  - Meglio usare **librerie e API che lo fanno per te**.
- Injection = OWASP 2017 **#1**, 2021 **#3** · **CWE-74** (generale) ⊃ CWE-94 (code injection), CWE-77 (command injection), **CWE-89** (SQLi), **CWE-78** (OS command).

---

## 2. SQL injection 
- xkcd *"Exploits of a Mom"* (*Little Bobby Tables*).
```java
// VULNERABILE
String q = "select * from authors where lastname = '" + search_lastname + "';";
rs = statement.executeQuery(q);
// input: Fred' OR 'a'='a → restituisce tutta la tabella
```
- **Metacaratteri tipici**: `'`, `;`, `--`, `"`… Cambiano tra DBMS, versioni e configurazioni, quindi la denylist è inutile e l'allowlist con escape è difficile.
- **Non concatenare stringhe** per costruire query, compresi **f-string** Python, `.format`, template string JS `` `${x}` ``, interpolazione PHP e Ruby, template Go.
- No: **`sql_escape()` su ogni valore**: il **default è insicuro**. Prima o poi qualcuno si dimentica di chiamarlo.
- **I tre segnali insieme**: concatenazione + dati dell'attaccante + execute.
- **CWE-89**, CWE Top 25 **#6**.

> **Caso reale – Heartland Payment Systems (2007-2008)**
> - Con una SQL injection gli attaccanti hanno inserito codice negli script della pagina di login, poi installato uno **sniffer** che ha catturato i dati delle carte per mesi.
> - Heartland processava 100 milioni di transazioni al mese. Ha perso temporaneamente la conformità **PCI DSS** e pagato **~145 milioni di $**.

### Query parametrizzate e prepared statement
- **Parameterized statement**: segnaposto (`?`, `$1`…) per i dati; la libreria si occupa dell'escape.
- **Prepared statement**: la query viene compilata in anticipo dal DB (più veloce se ripetuta). Spesso i due termini si usano come sinonimi.
- **Regola**: **ogni** dato potenzialmente controllabile dall'attaccante va passato **come parametro separato**.
- **Vantaggi**: più semplice e più probabilmente corretto, codice più leggibile, gestisce le differenze tra DBMS.
```java
// Java JDBC
PreparedStatement pstmt = connection.prepareStatement(
    "select * from authors where lastname = ?");
pstmt.setString(1, search_lastname);
ResultSet results = pstmt.execute();
```
  - Il `PreparedStatement` di Java **non è thread-safe**: dichiaralo come variabile di metodo, non di classe.
  - Usare `prepareStatement` **concatenando** comunque i dati è **insicuro**.
```python
# Python (PEP 249, sqlite3); il formato dei segnaposto è indicato da `paramstyle`
cur.execute("insert into test(d, ts) values (?, ?)", (today, now))
```
```go
rows, err := db.Query("SELECT * FROM album WHERE artist = ?", artist)
```
```javascript
// node-postgres
client.query('INSERT INTO users(name, email) VALUES($1, $2)', [name, email], cb)
```
- **PostgreSQL libpq**: `PQexec` (stringa diretta) · `PQexecParams` (parametrizzata, `$1`) · `PQprepare` + `PQexecPrepared`.
- Esempi per molti linguaggi: **OWASP Query Parameterization Cheat Sheet**, **bobby-tables.com**.

### Lato DBMS o lato applicazione?
| | **DBMS-side** (server-side) | **Application-side** (client-side) |
|---|---|---|
| Dove avviene l'escape | dentro il DBMS | in una libreria nel processo dell'applicazione (sostituzione di testo) |
| Pro | conosce le regole di escape aggiornate, l'encoding e i tipi; è revisionato da esperti | **più facile da implementare**; comunque meglio dell'escape fatto a mano |
| Rischi | – | versione del DBMS diversa da quella prevista; **caratteri multibyte**; **tipi complessi** (oggetti, array) espansi in modo errato |
- **Esempio `mysqljs/mysql` (Node.js)**:
  - l'attaccante passa come password l'**oggetto** `{password: 1}`;
  - la query `... AND password = ?` diventa `` password = `password` = 1 ``, sempre vera → **autenticazione aggirata**.
- **Soluzioni**:
  - non espandere i tipi complessi se non esplicitamente consentito (`stringifyObjects: true` aiuta solo in parte);
  - **verifica il tipo** di ogni valore prima della chiamata (facile con i tipi statici).
- **Preferisci DBMS-side** quando puoi (chiedere un prepared statement *a volte* lo impone, ma controlla la documentazione).
- **Lezione generale**: componenti diversi possono **interpretare in modo diverso** lo stesso input, e l'attaccante lo sfrutta.

### Alternative
- **Stored procedure**: se costruiscono query dinamiche, sono vulnerabili anch'esse → parametrizza anche lì.
- **Quando i parametri non bastano** (nomi di tabelle o colonne, direzione dell'ordinamento): concatena **solo dopo** una validazione con **allowlist**. Ancora meglio, **mappa** l'input su valori interni (OWASP):
```python
table_name_map = {"table1": "db.table1", "table2": "db.table2"}
table_name = table_name_map[request.get("table_name")] # KeyError se non è valido → rifiuta
cur.execute(f"insert into {table_name}(d, ts) values (?, ?)", (today, now))
```
- **ORM e query builder**: vanno bene se usano internamente query parametrizzate (quelli buoni lo fanno). Per le query SQL dirette, parametrizza.
- No: **Scrivere il proprio escape**: difficile e inutile.

---

## 3. OS command (shell) injection 
- **Come la SQLi**, ma l'interprete è la **shell** (bash, sh, zsh, cmd.exe, PowerShell…). Una shell c'è quasi ovunque, anche nei router e nelle TV.
- **Per eseguire un programma, chiamalo direttamente, senza shell**. È anche più efficiente.
  | Linguaggio | Preferisci | Evita |
  |---|---|---|
  | C | `execve()` | `system()` |
  | Python | `subprocess.run()`/`call()` con `shell=False` (default) | `shell=True`, `os.system()` |
  | Node.js | `child_process.spawn()`/`execFile()` | `shell: true`, `child_process.exec()` |
- **Se proprio devi passare dalla shell**:
  - niente denylist di metacaratteri (sono quasi sempre incomplete);
  - **fai l'escape di tutto tranne un'allowlist** (`A-Z a-z 0-9`, poi verifica con attenzione);
  - **metti tra virgolette** tutto ciò che serve.
- **Argomenti che iniziano con `-` o `/`** possono essere interpretati come **opzioni** o come la root.
- **CWE-78**, CWE Top 25 2021 **#5**.

## 4. Altre injection
- C'è rischio ogni volta che mandi dati non fidati in un formato con **metacaratteri o grammatica** a un interprete: **JSON, YAML, XML, LDAP**… Usa API che fanno l'escape automaticamente.
- **Expression Language (EL) injection** (Spring/JSP):
  - un'espressione **valutata due volte**: es. `?message=${applicationScope}` su `<spring:message code="${param['message']}">` rivela classpath e directory;
  - assicurati che le espressioni vengano valutate **una sola volta** (configurazione);
  - **test automatico**: invia `${99999+1}` e verifica che **non** compaia `100000`.
  - **CWE-917**.

---

## 5. Nomi di file e percorsi
- **Pathname** = la sequenza di nomi che porta a un oggetto del filesystem (`/` su Unix). Spesso è controllato almeno in parte da utenti non fidati.

### Path traversal 
- Es. `trusted_root + username` con `username = "../../../mysecrets"`.
- **Allowlist stretta** per i dati usati nei nomi di file: escludere **`.` `/` `~` `\`** rende il traversal molto più difficile.
- In alternativa: **normalizza in un percorso assoluto** (eliminando tutti i `..`) e **verifica** che sia ancora nella directory prevista.

> **Caso reale – SaltStack (CVE-2020-11652)**: un parametro non sanificato accettava `..` nei nomi di file, e gli attaccanti potevano far **eseguire comandi a interi parchi di macchine**.

- **CWE-22**, CWE Top 25 2021 **#8**.

### Windows
- L'interpretazione dipende dalla versione e dall'API (es. il prefisso `\\.\` con `CreateFile`). Hanno significati speciali `C:` e `\\server\share`.
- **Nomi riservati**: `CON PRN AUX NUL COM1-9 LPT1-9`, **anche con estensione** (`com1.txt`). I driver possono aggiungerne altri, quindi non li conosci in anticipo. Qui anche **caratteri alfanumerici** possono fare danni: `com1.txt` può finire su una **periferica**.
- `\` è il separatore, ed è anche il classico carattere di escape. Non terminare i nomi con uno spazio o un punto.

### Unix/Linux
- **Un nome di file è una sequenza di byte**, non di caratteri: tutto tranne `\0` e `/`. Può contenere spazi, **caratteri di controllo** (newline, tab, ESC), UTF-8 non valido e iniziare con **`-`**.
- **Prefissa `./`** ai glob e ai nomi: sbagliato: `*.pdf` → corretto: `./*.pdf` (così non possono essere scambiati per opzioni).
- **Mostrare un nome di file** può inviare **sequenze di controllo al terminale** ed eseguire comandi.

### Gestione dei file e link following 
- **TOCTOU**: apri direttamente il file (senza controllare prima), usa `O_EXCL`/`"x"` per crearlo, usa le API dedicate per i file temporanei (vedi [04](04-secure-design-principles.md)).
- **Hard link** = un altro nome per lo stesso oggetto. **Symlink** = un riferimento a un percorso, che viene seguito all'apertura.
  - **Non assumere** che i file in una directory appartengano al proprietario della directory.
  - Se hai privilegi elevati, **rilasciali temporaneamente** mentre lavori sul filesystem.
  - **`O_NOFOLLOW`**: non segue il symlink, ma **solo sull'ultimo componente** del percorso.
  - **Windows**: creare link richiede di solito privilegi elevati, quindi il rischio è minore ma non nullo.
- **Hardening su Unix**:
  1. **Sticky bit** sulle directory scrivibili da più utenti (come `/tmp`): solo il proprietario del file, il proprietario della directory o root possono rinominare o cancellare.
  2. **`protected_symlinks`**: segue un symlink in una directory sticky scrivibile da tutti solo se l'uid coincide (attivo di default su Ubuntu, Fedora, RHEL).

> **Caso reale – VestaCP (CVE-2021-30463)**: il pannello presumeva che tutto ciò che stava sotto la home di un utente fosse dell'utente. Con dei **symlink** l'attaccante leggeva il `user.conf` dell'admin e ne **cambiava la password**.

- **CWE-59** *Improper Link Resolution Before File Access ('Link Following')*.

---

## 6. Usare API per programmi e controllare ciò che restituiscono
- Non invocare programmi **pensati per gli esseri umani** come farebbe una persona: hanno codici di escape e "indovinano" i default.
- Usa le **API o le opzioni pensate per i programmi**. Viceversa: se sviluppi un'interfaccia per esseri umani, offri anche un'**API** per i programmi.
- **Controlla sempre gli errori** (codice di ritorno o eccezione): se una richiesta con dati non fidati fallisce, non andare avanti come se fosse riuscita.

## 7. Gestione degli errori
> **Caso reale – Apple "goto fail" (CVE-2014-1266)**
> ```c
> if ((err = SSLHashSHA1.update(&hashCtx, &signedParams)) != 0)
> goto fail;
> goto fail; // eseguito SEMPRE (manca la graffa)
> ... altri controlli della firma ... // mai eseguiti
> fail: ... return err; // err == 0 → "nessun errore"
> ```
> TLS accettava **certificati non validi**. L'indentazione traeva in inganno, e un **test automatico** lo avrebbe scoperto subito.

| Meccanismo | Pro | Contro e cautele |
|---|---|---|
| **Return code** (C: `-1`, `NULL`…) | semplice | **facile dimenticare il controllo**; semantica diversa per ogni funzione; nuovi errori richiedono di rivedere tutti i chiamanti; logica ed errori mescolati, con risorse non rilasciate. **In C**: gestione degli errori **in fondo alla funzione** (stile del kernel Linux). **Controllali sempre** (caso IoT 2021: **~35 miliardi di dispositivi** con RNG debole perché gli errori del generatore hardware venivano ignorati) |
| **Eccezioni** (Java, Python, JS, C++…) | separano logica ed errori | **al top level** (event loop): cattura tutto, **registra nel log** (senza password), rilascia le risorse, all'utente dì solo "c'è stato un problema", poi continua o fermati. **Altrove**: cattura **solo le eccezioni specifiche** che sai gestire. Gli attaccanti provocano eccezioni apposta, quindi i gestori devono essere sicuri |
| **Tipi Maybe/Result** (Haskell `Maybe`, Rust `Result` con `?`, optional di Swift) | **non puoi ignorare l'errore per sbaglio** | si può comunque scartare l'errore di proposito |
| **Ritorni multipli** (Go `val, err`) | niente valori "speciali" sovraccaricati | puoi dimenticare di controllare `err` |
- **Il codice di gestione degli errori deve essere sicuro quanto il codice principale.** Preferisci approcci che restano corretti anche quando altri modificano il codice.

## 8. Logging 
- Gli attaccanti a volte passano: per **rispondere** bisogna prima **rilevare**, e il **logging** lo permette. Meglio un sistema **centralizzato e protetto**, così i log restano anche se l'app viene compromessa.
- **I dettagli vanno nel log, non all'utente**: all'utente basta "c'è un problema".
- **Cosa registrare**: eventi importanti con il loro esito (login riusciti e falliti, logout, qualunque cosa sembri un attacco o un tentativo di aggirare le difese). Prevedi **livelli** regolabili a runtime.
- **Riusa un sistema di logging esistente**. Se lo scrivi tu: data e ora (con precisione sotto il secondo), sorgente (macchina e app), categoria, dettagli.
- **Il log stesso è attaccabile**:
  - **log forging** (voci false per incastrare altri): fai **escape o sanitizzazione** dei dati non fidati. Preferisci API che lo fanno, o un wrapper;
  - possibili crash del sistema di log o attacchi ai sistemi che leggono i log.
- **Accesso ai log limitato.**
- **Niente password né dati molto sensibili** nei log: spesso li legge più gente del previsto. Se devi, usa valori **cifrati o hashati**, nel rispetto delle policy e del GDPR.
  - **Data masking**: es. carta di credito mostrata come `**** **** **** 1234`;
  - **Redaction**: rimozione totale (`[REDACTED]`);
  - applicali **il più vicino possibile alla sorgente** (nella configurazione della libreria di logging).
- **Security Logging and Monitoring Failures = OWASP 2021 #9** · **CWE-532** *Sensitive Information in Log Files*.

## 9. Codice di debug e assert
- **Codice di debug** (print, ecc.): rischioso se resta in produzione.
  - **Separalo** in modo che sia **facile da rimuovere** automaticamente (convenzioni di nome, flag del compilatore).
  - Ancora meglio: **trasformalo in logging**, attivabile anche in produzione e resistente agli attacchi.
- **Assert** (Java, Python, C/C++/Rust, Node.js): utili come sanity check, **ma**:
  - **mai usarli per validare input non fidati**:
    1. respingere l'input dell'attaccante è un comportamento **atteso**, non un'"impossibilità";
    2. gli assert si possono **disattivare** con un flag (es. `python -O`), e così salta un controllo di sicurezza;
  - **limita l'effetto** di un assert fallito alla **sessione dell'attaccante** (chiudi quella connessione, non tutte).
  - Tanti assert su condizioni *davvero sempre vere* rendono il **fuzzing** più efficace.
  - **CWE-617** *Reachable Assertion*.

## 10. Contrastare i DoS
- Un DDoS ben finanziato si contrasta solo spendendo molte risorse. Ecco cosa si può fare:
  - **Scalare**: container, cloud con **autoscaling**, **cache**, **CDN**, meno tempo per richiesta (indici sul DB, eliminare le query **N+1**), sito statico quando possibile.
  - **Recuperare in fretta**: riavvio **automatico e rapido**; modalità **backoff** (es. sola lettura) per mantenere *alcuni* servizi durante l'attacco.
  - **Usare meno risorse**: allocazioni controllate e **rilasciate sempre**, anche quando c'è un'**eccezione**.
  - **Loop con condizione d'uscita irraggiungibile**, che l'attaccante può provocare.
  - **Backup**: multipli, alcuni vecchi in **cold storage** (non modificabili). Proteggono anche dal **ransomware**.
- **CWE-400** *Uncontrolled Resource Consumption* · **CWE-772** *Missing Release of Resource* · **CWE-770** *Allocation Without Limits* · **CWE-835** *Infinite Loop*.

---

## Quiz del corso (dal testo)

Prova a rispondere prima di aprire la soluzione.

<details><summary><b>3.1</b> Basta scegliere software sicuro da riusare?</summary>
<b>Falso</b> — <i>Perché:</i> bisogna anche <b>usarlo</b> in modo sicuro</details>

<details><summary>Segnali di SQL injection?</summary>
<b>Vero:</b> concatenazione · <b>Vero:</b> dati dell'attaccante · <b>Vero:</b> esecuzione</details>

<details><summary><b>3.2</b> Le query parametrizzate funzionano solo se si usano segnaposto per <b>ogni</b> dato controllabile dall'attaccante?</summary>
<b>Vero</b></details>

<details><summary>Vantaggio della parametrizzazione lato applicazione?</summary>
<b>È più facile da implementare</b> — <i>Perché:</i> le altre opzioni sono vantaggi del lato DBMS</details>

<details><summary>Un buon ORM usa query parametrizzate o equivalenti?</summary>
<b>Vero</b></details>

<details><summary><b>3.3</b> Evitare la shell quando vuoi solo eseguire un programma?</summary>
<b>Vero</b> — <i>Perché:</i> più efficiente e meno metacaratteri da gestire</details>

<details><summary><b>3.4</b> Affermazioni vere sui file — (a) i nomi possono contenere caratteri di controllo · (b) il <code>-</code> iniziale è un rischio (usa <code>./</code>) · (c) path traversal → allowlist · (d) "i nomi di file Unix sono caratteri" (sono <b>byte</b>)</summary>
<b>(a) Vero, (b) Vero, (c) Vero, (d) Falso</b></details>

<details><summary><b>3.5</b> Da un programma usare la stessa API degli esseri umani?</summary>
<b>Falso</b> — <i>Perché:</i> le interfacce per esseri umani cambiano e "indovinano"</details>

<details><summary><b>3.6</b> Affermazioni vere sugli errori — (a) i return code si dimenticano facilmente · (b) al top level: log e poi decidi se fermarti · (c) catturare tutte le eccezioni ovunque</summary>
<b>(a) Vero, (b) Vero, (c) Falso</b></details>

<details><summary><b>3.7</b> Affermazioni vere sul logging — (a) più dettagli nei log, ma niente password e chiavi (o cifrate/hashate) · (b) difendersi dal log forging · (c) mostrare il log all'utente · (d) "il log non serve se il sistema non è vulnerabile"</summary>
<b>(a) Vero, (b) Vero, (c) Falso, (d) Falso</b></details>

<details><summary><b>3.8</b> Affermazioni vere su debug e assert — (a) debug facile da rimuovere o trasformato in log · (b) gli assert aiutano la verifica (fuzzing) · (c) assert per validare l'input</summary>
<b>(a) Vero, (b) Vero, (c) Falso</b></details>

<details><summary><b>3.9</b> Cosa aiuta contro i DoS?</summary>
<b>Vero:</b> tutto: meno tempo per richiesta, CDN, non perdere risorse, riavvio rapido</details>

---

## Da ricordare
1. **Funzioni facili da usare in modo sicuro**; diffida di `eval/exec/system`, delle concatenazioni e delle interfacce per esseri umani.
2. **Injection** = metacaratteri verso un interprete (OWASP #3). Sanitize, escape, normalize, meglio tramite API.
3. **SQLi**: sbagliato: concatenazione, f-string, `sql_escape` a mano → corretto: **query parametrizzate** con ogni dato non fidato come parametro; preferibilmente **DBMS-side**; verifica i **tipi** (caso mysqljs); nomi di tabella tramite **mappatura**. (Heartland)
4. **Shell**: chiama direttamente il programma (`execve`, `shell=False`, `execFile`). Attenzione al `-` iniziale.
5. **EL injection**: valutazione doppia → test con `${99999+1}`.
6. **Path traversal**: allowlist senza `. / ~ \` o percorso assoluto normalizzato. **Unix**: nomi = byte, usa `./*`. **Windows**: `CON`, `COM1`…
7. **Link**: `O_NOFOLLOW`, sticky bit, `protected_symlinks`. (VestaCP)
8. **Errori**: controlla sempre i return code (goto fail, RNG IoT); eccezioni specifiche; log al top level.
9. **Log**: dettagli nel log e non all'utente; anti-forging; niente segreti (masking e redaction alla sorgente). OWASP #9.
10. No: **Assert per l'input** (si possono disattivare); debug → logging.
11. **DoS**: scala, CDN, riavvio rapido, rilascio delle risorse, niente loop infiniti, backup in cold storage.

## Domande di ripasso
<details><summary>Perché chiamare sql_escape() su ogni valore è considerato una cattiva idea?</summary>
Perché il default è insicuro: con molte query, prima o poi qualcuno si dimentica di chiamarlo. Le query parametrizzate sono sicure per default.</details>

<details><summary>Come gestisci un nome di tabella scelto dall'utente, che non può essere un parametro?</summary>
Lo mappi da un'allowlist: un dizionario da valore dell'utente a nome interno, e rifiuti tutto ciò che non è nel dizionario. Nella query concateni solo il valore interno.</details>

<details><summary>Che rischio ha la parametrizzazione lato applicazione con i tipi complessi?</summary>
La libreria può espandere un oggetto o un array in SQL inatteso (es. mysqljs: {password:1} → password = `password` = 1, sempre vero) e aggirare l'autenticazione. Soluzione: verificare il tipo di ogni parametro.</details>

<details><summary>Perché non si usano gli assert per validare l'input?</summary>
Respingere un input malevolo è un comportamento atteso, non un'impossibilità, e gli assert possono essere disattivati da flag di ottimizzazione, eliminando il controllo di sicurezza.</details>

<details><summary>Cos'è il log forging e come lo previeni?</summary>
L'attaccante inserisce dati (es. newline) che creano voci di log false o fuorvianti. Si previene facendo escape o sanitizzazione dei dati non fidati prima di scriverli, con API o wrapper che lo fanno automaticamente.</details>

<details><summary>Cosa insegna il bug "goto fail" di Apple?</summary>
Un errore nella gestione degli errori (un goto duplicato, nascosto dall'indentazione) ha saltato la verifica delle firme TLS. Il codice di gestione degli errori va testato, e un test automatico l'avrebbe scoperto.</details>

<details><summary>Quali segnali indicano che una funzione è difficile da usare in modo sicuro?</summary>
Esegue ciò che le passi (<code>eval</code>, <code>exec</code>, <code>system</code>), riceve stringhe costruite concatenando dati non fidati, accetta input descritto da una grammatica (un linguaggio), oppure è un'interfaccia pensata per gli esseri umani.</details>

<details><summary>Codice: <code>cursor.execute(f"SELECT * FROM users WHERE name = '{name}'")</code>. Cosa c'è che non va e come lo correggi?</summary>
<b>SQL injection</b>: l'f-string concatena dati non fidati nella query. Usa una query parametrizzata: <code>cursor.execute("SELECT * FROM users WHERE name = %s", (name,))</code>.</details>

<details><summary>Codice: <code>os.system("convert " + filename + " out.png")</code>. Che vulnerabilità c'è e come la eviti?</summary>
<b>OS command injection</b> (CWE-78): un nome come <code>x; rm -rf ~</code> esegue comandi. Non passare dalla shell: <code>subprocess.run(["convert", "--", filename, "out.png"])</code>. Attenzione anche ai nomi che iniziano con <code>-</code>.</details>

<details><summary>Un servizio restituisce <code>/data/files/</code> + il nome fornito dall'utente. Che attacco è possibile e come lo previeni?</summary>
<b>Path traversal</b> (CWE-22): <code>../../etc/passwd</code> esce dalla directory. Usa un'allowlist di caratteri senza <code>.</code>, <code>/</code>, <code>~</code>, <code>\</code>, oppure normalizza il percorso assoluto e verifica che resti sotto <code>/data/files/</code>.</details>

<details><summary>Perché in uno script shell conviene scrivere <code>./*.pdf</code> invece di <code>*.pdf</code>?</summary>
Perché un file chiamato ad esempio <code>-rf</code> verrebbe interpretato come opzione dal comando. Con <code>./</code> davanti, ogni nome inizia con <code>./</code> e non può sembrare un'opzione.</details>

<details><summary>Cos'è un attacco di link following e quali sono le difese?</summary>
L'attaccante crea un symlink che fa agire il programma su un file diverso da quello previsto (CWE-59, caso VestaCP). Difese: <code>O_NOFOLLOW</code>, sticky bit sulle directory condivise, <code>protected_symlinks</code> su Linux, non presumere che i file in una directory appartengano al proprietario della directory.</details>

<details><summary>Come si gestiscono bene le eccezioni?</summary>
Cattura solo le eccezioni che sai gestire, non tutte in modo generico. Al livello più alto cattura il resto, registralo nel log e mostra all'utente un messaggio generico.</details>

<details><summary>Cos'è l'EL injection e come la si scopre nei test?</summary>
Dati non fidati che finiscono in un'espressione di un Expression Language (es. Java EL) e vengono valutati due volte, eseguendo codice. Test: inserire <code>${99999+1}</code> e vedere se nell'output compare <code>100000</code>.</details>

## Collegamenti
- Separare dati e controllo, TOCTOU, file temporanei → [04](04-secure-design-principles.md)
- Validazione dell'input, regex → [07](07-input-validation.md)
- XSS (injection verso il browser), format string → [10](10-sending-output.md)
- Fuzzing, analisi statica → [12](12-verification.md) · CSPRNG → [14](14-cryptography.md)
