# LFD121 – Capitolo 12. Verification
*Verificare la sicurezza del software* · Parte 3 – Verifica e argomenti specialistici · Lezione: **Verify Software Security**

> Fonte: [OpenSSF – LFD121, sezione "Verification"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#verification) (CC-BY 4.0). Riassunto e traduzione miei.

## Obiettivi
1. Capire i tool di verifica, compresi **falsi positivi e falsi negativi**.
2. Conoscere i principali tool di **analisi statica**, in particolare i **SAST**.
3. Conoscere i principali tool di **analisi dinamica**: **fuzzer** e **web application scanner**.

## In breve
- **Verifica** = controllare che il software rispetti i requisiti. **Statica** (senza eseguire il codice) vs **dinamica** (eseguendolo su input specifici); più la **ibrida**.
- **Ogni tool ha FP e FN**, e di solito ridurre gli uni aumenta gli altri.
  - **Progetto esistente** → parti con poche regole e allarga gradualmente.
  - **Progetto nuovo** → tool **molto sensibili** fin da subito.
  - In entrambi i casi, **nella CI**.
- **Revisione umana**: molto efficace, ma costosa. Concentrala sugli **entry point** e sull'**autorizzazione**.
- **Tool generici di qualità, warning del compilatore, type checking** → attivali presto.
- **SAST**: cercano pattern di vulnerabilità. **Nessuno trova tutto**, conviene usarne più di uno. Esistono SAST specializzati (ReDoS, **secret scanner**).
- **SCA**: individua le dipendenze e i loro **CVE** noti. **Sono gli attaccanti a decidere quando devi aggiornare**: serve SCA automatica + aggiornamento facile + test automatici + deploy rapido. OWASP 2021 #6.
- **Test**: automatici, in CI, e soprattutto **test negativi** (cosa NON deve succedere). Coverage indicativa: **≥90% statement, ≥80% branch**.
- **Fuzzing**: input casuali o mutati per provocare crash. Più efficace con **assert + ASan**. I fuzzer **coverage-guided** (AFL, libFuzzer) sono i più efficaci. Il rendimento **cala** nel tempo.
- **Web application scanner** (OWASP ZAP…): un "utente frenetico e malevolo". Va usato in un **ambiente di test**, con un account fittizio.
- **Pen test**, **security audit**, **OpenSSF Best Practices badge** (passing, silver, gold).

---

## 1. Basi della verifica
- **Verifica** = determinare se qualcosa rispetta i requisiti (anche regolamenti e specifiche). **Testare è solo uno degli approcci.**
- **Approcci tecnici**:
  - **Analisi statica**: senza eseguire il software. Comprende i tool che esaminano sorgente, bytecode o binario, e le **persone che leggono il codice**.
  - **Analisi dinamica**: eseguendo il software su input specifici e controllando i risultati (test tradizionali, fuzzing).
  - **Ibrida**: combina le due (es. coverage, fuzzer coverage-guided).

### Veri e falsi
| | **Segnalazione corretta** | **Segnalazione errata** |
|---|---|---|
| **Segnalato** | **True Positive (TP)** | **False Positive (FP)**: segnala un difetto che non esiste (*errore di tipo I*) |
| **Non segnalato** | **True Negative (TN)** | **False Negative (FN)**: non segnala un difetto reale (*errore di tipo II*) |
- C'è un **compromesso**: meno FP di solito significa più FN, e viceversa (NIST SATE V).

### Come introdurre i tool
- **Progetto esistente**:
  - configura il tool per segnalare **poche cose**, quelle che preoccupano di più;
  - impara a regolarlo, risolvi, poi **aumenta la sensibilità** o aggiungi tool;
  - inutile rilevare più problemi di quanti tu possa gestire.
- **Progetto nuovo**: **molto sensibile** fin dall'inizio. I report sono pochi e il feedback è immediato.
- **Dove**: **nella pipeline CI**, così ogni modifica viene analizzata subito.
- Molti tool commerciali sono **gratuiti o scontati per i progetti OSS**.

---

## 2. Analisi statica
### Revisione umana
- **Pro**: le persone sono bravissime a trovare difetti. L'OSS offre la possibilità di una revisione di massa.
- **Contro**: costa, ci si annoia, ci sono giornate no, l'efficacia varia da persona a persona.
- **Dove concentrarla**: sugli **entry point** lungo la **trust boundary**, per verificare che ogni richiesta sia autorizzata o rifiutata. I tool non sanno farlo. Se per una persona è difficile capirlo, **il software è progettato male**.
- **Se i tool non trovano un tipo di problema**:
  1. **cambia il design** in modo che il problema non possa esistere (es. un linguaggio memory safe);
  2. altrimenti trova o crea un tool;
  3. alla fine, le persone. Ma non dipendere **solo** da loro.
- La revisione umana di codice e configurazione contro le modifiche malevole rientra in **OWASP A08:2021**, e aiuta contro **Broken Access Control** (#1).

### Tool generici: qualità, warning del compilatore, type checking
- **Cosa cercano**: indentazione fuorviante, costrutti sospetti, metodi troppo lunghi… Sono economici e veloci.
- **Perché aiutano la sicurezza**:
  1. alcuni difetti trovati **sono** vulnerabilità;
  2. il codice **pulito** è più facile da analizzare per altri tool e per le persone.
- **Progetto nuovo** → **attivali tutti subito**. **Progetto esistente** → introducili **gradualmente** (es. solo sulle modifiche).
- **Tipi statici**: rallentano lo sviluppo iniziale, ma trovano difetti presto. Se il linguaggio li ha, **sfruttali**.
- Non sono pensati per la sicurezza, quindi **perdono molte vulnerabilità**.

### SAST (Static Application Security Testing) / security code scanner
- **Come funzionano**: cercano **pattern** di vulnerabilità, con euristiche. Ogni tool cerca pattern diversi e supporta solo **certi linguaggi**, con efficacia diversa.
  - Altri nomi: *security source code scanner*, *binary code scanner*, *static code analyzer*.
- **Nessun tool trova tutto**: per trovare di più, **più tool**, anche dello stesso tipo. È un compromesso tra costo (licenze, configurazione, analisi dei report) e rischio.
- **Falsi positivi**:
  - spesso conviene **correggere comunque**: "non può succedere" spesso non è vero, e il codice cambia;
  - se sei **sicuro** che è un FP e correggere non vale la pena, **disattiva quella segnalazione** (es. con un commento nel codice), altrimenti i report si riempiono di rumore.
- **SAST specializzati**, spesso migliori per un singolo problema:
  - **ReDoS** (*evil regex*, *safe regex*): estraggono le regex dal codice e le analizzano;
  - **secret scanner**: trovano **credenziali hardcoded** (CWE-798).

---

## 3. SCA (Software Composition Analysis)
Altri nomi: dependency analysis, origin analysis.

### Perché serve
- Oggi si scrive poco codice proprio: il resto sono **pacchetti riusati**, che a loro volta dipendono da altri pacchetti, e così via (anche immagini di VM e container).
- **Vantaggi del riuso**: si risparmia tempo, e il pacchetto spesso gestisce casi limite che dimenticheresti.
- **Svantaggio**: **verranno trovate vulnerabilità** nelle dipendenze dirette e indirette. Saranno annunciate pubblicamente e corrette, e tu dovrai aggiornare.
- **Using Components with Known Vulnerabilities**: OWASP dal 2013; **Vulnerable and Outdated Components = OWASP 2021 #6**.

### Come funziona
1. **Identifica i componenti e le loro versioni**.
2. **Li confronta** con database di vulnerabilità note (es. **NVD**, con identificativi **CVE**, e database commerciali).
3. **Riporta le corrispondenze**.
- Storicamente nasce per la **conformità delle licenze**: fai anche quell'analisi.
- **Va rieseguita periodicamente**: i database si aggiornano continuamente, e un componente "pulito" ieri può avere un CVE oggi.
- **Cattive pratiche**: **copiare** codice di altri pacchetti nel progetto, o peggio **modificarlo** (fork). Gli SCA che riconoscono le copie riga per riga sono complessi, costosi ed euristici, e aggiornare diventa manuale.
- Usa un **package manager** con le **versioni registrate in un formato standard**, sotto version control.

### Chi decide quanto in fretta aggiornare?
> **Non la policy aziendale, non il CISO o il CIO: sono gli _attaccanti_ a decidere.** La versione corretta deve essere in produzione **prima** che qualcuno sfrutti la vulnerabilità.

**Servono quattro cose:**
1. **SCA automatica** che avvisa quando una dipendenza ha una vulnerabilità nota.
2. **Aggiornamento facile**: un comando al package manager e un commit.
3. **Test automatici** che verificano che nulla si rompa.
4. **Deploy o distribuzione rapidi**.
- Se i test automatici **non bastano** per fidarsi di un aggiornamento, **hai un problema di sicurezza serio**. Lo stesso vale se sei **troppo indietro** per passare a una versione supportata.
- **Falsi positivi** (la vulnerabilità è in metodi o configurazioni che non usi): spesso **costa meno aggiornare** che dimostrare con certezza che non è sfruttabile, e intanto l'attaccante avrebbe tempo.
- **Tool**:
  - GitHub e GitLab (gratis, con formati standard), **LFX**;
  - **OWASP Dependency-Check** (OSS), Sonatype Nexus, Black Duck, Ion Channel, **Snyk**;
  - plugin dei package manager (es. `bundle-audit` per Ruby).

---

## 4. Analisi dinamica
### Il limite fondamentale
- **È impossibile provare tutti gli input**, e nemmeno una frazione ragionevole.
  - Es. una funzione che somma due interi a 64 bit ha 2¹²⁸ input: ~**13,5 × 10²¹ anni** su una CPU, ~1,7 × 10¹⁵ anni su un milione di CPU a 8 core.
- L'analisi dinamica sceglie un **piccolissimo sottoinsieme** di input. Spesso è efficace, ma **non dimostra** la correttezza.

### Test tradizionali
- **Unit test** (funzione o metodo): veloci, comodi per i casi limite, ma **perdono i problemi di sistema**.
- **Integration test** (sistema integrato): li trovano. Con i computer di oggi conviene **puntare di più sugli integration test**, ma servono entrambi.
- **Una suite di test *automatici* buona** (cioè che ha buone probabilità di trovare problemi seri) **nella CI**. È fondamentale soprattutto quando aggiorni le dipendenze.
- **Ogni bug trovato in produzione** → aggiungi un **test di regressione**.
- **Software commissionato a terzi**: fatti consegnare sorgente, diritti, **istruzioni di build e test**, altrimenti non puoi modificarlo in sicurezza.
- No: **Test manuali** (procedure passo-passo): sono "test che non verranno fatti" (costi, ritardi), e scoraggiano i test continui. Diversa è l'**esplorazione manuale libera**, che può essere efficace.
- **Risorse non disponibili** → simulale (mock, hardware simulato, dataset sostitutivi), ma ricorda che **la simulazione non è la realtà**.

### Test per la sicurezza
- Testa i **requisiti di sicurezza**: sia **cosa deve succedere** sia **cosa NON deve succedere** (**test negativi**). Es.:
  - "posso leggere o scrivere **senza** autorizzazione?" → deve fallire;
  - "posso accedere con un certificato **non valido** o senza certificato?" → deve fallire.
- Autenticazione e autorizzazione rotte sono tra le cause più comuni (OWASP #7 Identification and Authentication Failures, CWE-287, CWE-306, Broken Access Control).
- **TDD** (test scritti prima del codice): incoraggia test utili e codice testabile.
  - Molti praticanti **non scrivono test negativi**, e alcune guide TDD sconsigliano perfino di testare altro oltre alla nuova funzionalità.
  - Va bene usare TDD, **ma con i test negativi**.

### Test coverage
- **Statement coverage** = % di istruzioni eseguite da almeno un test.
- **Branch coverage** = % di rami percorsi (`then`/`else`, corpo del ciclo eseguito o no, ogni `case`).
- Sono metriche **ibride** (risultati dei test + informazioni sul codice).
- Il codice **irraggiungibile** abbassa la percentuale: segnalalo con l'equivalente di `assert(false)`. Quello che conta è la percentuale del codice *raggiungibile*.
- **Regola pratica del corso**: **< 90% statement o < 80% branch = suite scarsa**. Alcuni esperti vogliono il 100%; gli ultimi punti percentuali costano molto.
- **Perché sono utili**:
  - un'istruzione non coperta indica **test mancanti** o **codice che non funziona**. Capisci il *perché*, non aggiungere test a caso;
  - es. **Apple "goto fail"**: la statement coverage avrebbe mostrato subito che il codice di verifica dei certificati **non veniva mai eseguito**.
- **Limiti**:
  - si può avere il **100% con una suite pessima** (test che eseguono il codice ma non controllano i risultati);
  - **non rilevano il codice mancante** (es. un caso speciale che nessuno gestisce).

---

## 5. Fuzz testing
- **Cos'è**: genera **moltissimi input casuali**, esegue il programma e verifica che non si comporti male (**crash, hang**). Di solito **non controlla se il risultato è corretto**.
- **Rispetto ai test tradizionali**: non serve conoscere il risultato atteso, quindi si possono provare molti più input, ma alcuni errori sfuggono. È **complementare** ai test, non li sostituisce.
- **Particolarmente efficace** contro gli **errori di memory safety** e per stressare i **validatori di input**.
- **I fuzzer moderni** usano euristiche e modelli di protocollo per generare input per il **SUT** (*software under test*, detto anche TOE o target) e rilevano più tipi di problemi oltre al crash.

### Usarli bene
- **Attiva gli assert**: trasformano un'incoerenza interna in un **crash** visibile al fuzzer.
- **C/C++** → usa **ASan** (*Address Sanitizer*): trasforma accessi di memoria silenziosi in crash. Firefox e Chromium usano fuzzer + ASan.
- **Checksum e CRC**: altrimenti il fuzzer testa solo il controllo del checksum. Prima provalo sul programma invariato, poi **disattiva il controllo** o ricalcolalo. Alcuni fuzzer generano input con CRC validi.
- **Mutation-based** (partono da *seed* e li mutano): l'efficacia **dipende dai seed**. Scegli il **minimo insieme di seed che copre (quasi) tutto il codice**, ciascuno ben diverso dagli altri.

### Coverage-guided fuzzer
- **Strumentano** il SUT per sapere quale codice ogni input esegue (e quante volte), e usano questa informazione per generare gli input successivi.
- **AFL** (American Fuzzy Lop) e **libFuzzer**. Detti anche *feedback-based* o **FAST**. Sono un approccio **ibrido**.

### Limiti
- **Rendimento decrescente**: trovano molto nei programmi mai "fuzzati"; dopo i primi fix, trovare il bug successivo può richiedere tempi esponenziali.
- Possono servire **giorni o settimane** su più macchine.
- **Progetti utili per l'OSS**: **Google OSS-Fuzz** (fuzzing + sanitizer), The Fuzzing Project.

---

## 6. Web Application Scanner (WAS)
- **Cos'è**: un tool che si comporta come un **utente frenetico e malevolo**: clicca tutto, inserisce testo assurdo in ogni campo, simula attacchi. Spesso usa un fuzzer internamente.
- **Cosa distingue un WAS da un altro**:
  - quali **input** sa testare: alcuni generano solo URL e **non** testano bene le app con molto JavaScript lato client;
  - come **rileva i problemi**: crash e **controlli passivi** (es. attributi dei cookie);
  - **regole euristiche**: WAS diversi trovano cose diverse.
- **Usalo in un ambiente di test**, non in produzione, perché cerca *apposta* di causare problemi.
- **Dagli un account fittizio**: altrimenti, se il login è fatto bene, testa solo ciò che vede un utente non autenticato.
- **Tool**:
  - **OSS**: **OWASP ZAP** (facile, buon punto di partenza), W3AF, IronWASP, Skipfish, Wapiti;
  - **commerciali**: IBM AppScan, HP WebInspect, **Burp Suite Pro**.
- Anche i WAS hanno rendimento decrescente, ma per una web app **usane almeno uno**.
- **DAST** (*Dynamic Application Security Testing*): il termine ha significati diversi. Per alcuni equivale ai WAS; per altri comprende anche i fuzzer. Il corso usa termini più specifici.

---

## 7. Combinare gli approcci
- **Penetration test (pen test)**: simula un attacco per entrare nel sistema. Lo fa il **red team**, a volte contrastato da un **blue team** di difesa. Serve a trovare le debolezze **prima** di un attaccante vero.
- **Security audit**: revisione del sistema alla ricerca di vulnerabilità, di solito in modo **metodico** (design e codice). A volte è usato come sinonimo di pen test. Entrambi combinano analisi statica e dinamica.
- **OpenSSF Best Practices badge**: criteri di best practice per i progetti OSS, su **tre livelli: passing → silver → gold**.
  - Ogni livello richiede il precedente; **gold** richiede **più sviluppatori**.
  - **Esempi di criteri**:
    - `[test]` almeno una suite di test automatica pubblicata come FLOSS;
    - `[static_analysis]` almeno un tool di analisi statica prima di ogni release maggiore, se ne esiste uno FLOSS per il linguaggio;
    - `[sites_https]` sito, repo e download in **HTTPS**.
  - **Se usi OSS**, preferisci progetti con il badge. **Se lo sviluppi**, punta a ottenerlo ([bestpractices.dev](https://www.bestpractices.dev/)).

---

## Quiz del corso (dal testo)

Prova a rispondere prima di aprire la soluzione.

<details><summary><b>1.1</b> I tool rischiano falsi negativi (vulnerabilità presenti ma non segnalate)?</summary>
<b>Vero</b></details>

<details><summary><b>1.2</b> Un SAST può non segnalare nulla su software vulnerabile?</summary>
<b>Vero</b> — <i>Perché:</i> usali, ma non bastano</details>

<details><summary><b>1.3</b> Affermazioni vere sulle dipendenze — (a) i tool individuano le dipendenze con vulnerabilità note · (b) servono report automatici + aggiornamento facile + test automatici + deploy rapido · (c) "lo SCA trova <i>tutte</i> le dipendenze vulnerabili" · (d) "aggiorna nei tempi della policy aziendale" (decide l'attaccante) · (e) "i test automatici sono un optional"</summary>
<b>(a) Vero, (b) Vero, (c) Falso, (d) Falso, (e) Falso</b></details>

<details><summary><b>1.4</b> Affermazioni vere sull'analisi dinamica — (a) gli unit test perdono i problemi di sistema · (b) indaga sulle istruzioni non coperte · (c) la coverage non rileva il codice mancante · (d) testare tutti gli input · (e) "la statement coverage misura i rami" · (f) "i test di sicurezza verificano solo le azioni autorizzate" (servono test <b>negativi</b>)</summary>
<b>(a) Vero, (b) Vero, (c) Vero, (d) Falso, (e) Falso, (f) Falso</b></details>

<details><summary><b>1.5</b> Affermazioni vere sul fuzzing — (a) coverage-guided = usa la copertura per scegliere gli input · (b) ASan con C/C++ · (c) serve lavoro extra con i checksum · (d) "il fuzzer verifica che l'output sia corretto" · (e) "trova vulnerabilità a ritmo costante" (rendimento decrescente)</summary>
<b>(a) Vero, (b) Vero, (c) Vero, (d) Falso, (e) Falso</b></details>

<details><summary><b>1.6</b> Il WAS gira a runtime e invia dati per provocare problemi?</summary>
<b>Vero</b></details>

<details><summary><b>1.7</b> Affermazioni vere — (a) il pen test simula un attacco · (b) l'audit è una revisione metodica · (c) l'OpenSSF badge è un insieme di criteri per l'OSS</summary>
<b>(a) Vero, (b) Vero, (c) Vero</b></details>

---

## Da ricordare
1. **Statica** (senza eseguire, anche la lettura umana) · **dinamica** (eseguendo) · **ibrida**.
2. **FP** (tipo I) vs **FN** (tipo II): compromesso. Progetto esistente → poche regole e poi più; progetto nuovo → massima sensibilità. **Tutto in CI.**
3. **Revisione umana** su entry point e autorizzazione; se è difficile, il design è sbagliato.
4. **SAST**: nessuno trova tutto, usane più di uno; disattiva solo i FP certi. Specializzati: ReDoS, **secret scanner**.
5. **SCA**: componenti → CVE (NVD), da rieseguire periodicamente; niente codice copiato. **Decide l'attaccante**: SCA + aggiornamento facile + test automatici + deploy rapido. (OWASP #6)
6. **Test automatici** + **test negativi**; integration > unit (ma servono entrambi); niente test manuali; un test di regressione per ogni bug.
7. **Coverage ≥90% statement / ≥80% branch** (regola pratica). Non rileva il codice mancante (goto fail sì, perché quel codice non veniva eseguito).
8. **Fuzzing**: crash e hang, non la correttezza; **assert + ASan**; seed minimi che coprono il codice; **AFL e libFuzzer** coverage-guided; rendimento decrescente; **OSS-Fuzz**.
9. **WAS** (OWASP ZAP, Burp): in un ambiente di test, con un account fittizio.
10. **Pen test** (red e blue team) · **audit** · **OpenSSF badge** passing → silver → gold.

## Domande di ripasso
<details><summary>Che differenza c'è tra falso positivo e falso negativo?</summary>
FP: il tool segnala un problema che non esiste (errore di tipo I). FN: il tool non segnala un problema reale (errore di tipo II). Ridurre gli uni tende ad aumentare gli altri.</details>

<details><summary>Come introdurresti un SAST in un progetto vecchio e in uno nuovo?</summary>
Nel vecchio: poche regole, quelle più importanti, poi allarghi gradualmente (o solo sulle modifiche). Nel nuovo: massima sensibilità da subito. In entrambi i casi nella pipeline CI.</details>

<details><summary>Chi decide quanto velocemente aggiornare una dipendenza vulnerabile, e cosa serve per farlo?</summary>
Gli attaccanti. Servono SCA automatica, aggiornamento facile via package manager, test automatici affidabili e deploy rapido.</details>

<details><summary>Perché la coverage al 100% non garantisce una buona suite?</summary>
I test potrebbero eseguire il codice senza controllare i risultati, e la coverage non rileva il codice mancante (casi non gestiti).</details>

<details><summary>Come si rende più efficace un fuzzer su codice C/C++?</summary>
Attivando gli assert e ASan (trasformano i problemi silenziosi in crash), scegliendo bene i seed (minimi che coprono il codice), gestendo checksum e CRC e usando un fuzzer coverage-guided (AFL, libFuzzer).</details>

<details><summary>Cosa sono i test negativi e perché contano in TDD?</summary>
Test che verificano che qualcosa NON succeda (es. accesso senza autorizzazione rifiutato). Molti praticanti di TDD li omettono, ma per la sicurezza sono essenziali.</details>

<details><summary>Che differenza c'è tra analisi statica, dinamica e ibrida?</summary>
<b>Statica</b>: esamina il codice senza eseguirlo (compresa la revisione umana). <b>Dinamica</b>: esegue il programma su input specifici (test, fuzzing, scanner). <b>Ibrida</b>: combina le due.</details>

<details><summary>Su cosa concentri la revisione umana del codice?</summary>
Sugli <b>entry point</b> (dove entrano i dati non fidati) e sui controlli di <b>autorizzazione</b>, che i tool verificano male. Se l'autorizzazione è difficile da rivedere, il design va cambiato.</details>

<details><summary>Cos'è un secret scanner e quando lo usi?</summary>
Un SAST specializzato che cerca credenziali, chiavi e token nel codice e nella storia del version control. Va in CI e possibilmente anche nei pre-commit hook, prima che il segreto venga pubblicato.</details>

<details><summary>Cosa fa uno strumento SCA e perché va rieseguito anche senza cambiare il codice?</summary>
Identifica le dipendenze e le confronta con i CVE noti. Va rieseguito periodicamente perché i database si aggiornano: un componente "pulito" ieri può avere un CVE oggi.</details>

<details><summary>Quali valori di coverage indica il corso come regola pratica, e cosa la coverage non può dirti?</summary>
Almeno <b>90% delle istruzioni</b> e <b>80% dei branch</b>. Non rileva il <b>codice mancante</b> (es. un controllo che non è mai stato scritto), perché si possono coprire solo le righe che esistono.</details>

<details><summary>Perché un web application scanner non si lancia sulla produzione?</summary>
Perché prova apposta a causare problemi: invia input malevoli, crea e cancella dati, può bloccare il servizio. Si usa in un ambiente di test, con un account fittizio.</details>

<details><summary>Che differenza c'è tra pen test e security audit?</summary>
<b>Pen test</b>: simula un attacco reale per vedere cosa riesce a un attaccante (red team contro blue team). <b>Audit</b>: una revisione metodica del sistema o del codice rispetto a criteri definiti.</details>

<details><summary>Cos'è l'OpenSSF Best Practices badge e quali livelli ha?</summary>
Un insieme di criteri di buone pratiche per i progetti open source, che i progetti dichiarano di soddisfare. Livelli: <b>passing</b>, <b>silver</b>, <b>gold</b>.</details>

## Collegamenti
- Tool in CI, defense-in-breadth → [03](03-security-basics.md)
- Aggiornare le dipendenze, OpenSSF Scorecard e badge → [05](05-reusing-external-software.md)
- ReDoS → [07](07-input-validation.md) · ASan, memory safety → [08](08-processing-data-securely.md)
- Assert e fuzzing, goto fail → [09](09-calling-other-programs.md)
- Assurance case, metodi formali → [15](15-other-topics.md)
