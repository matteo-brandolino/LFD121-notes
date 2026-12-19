# LFD121 – Capitolo 15. Other Topics
*Disclosure, assurance case, CI/CD, deployment, AI/ML, metodi formali, liste top* · Parte 3 – Verifica e argomenti specialistici · Lezione: **Other Topics**

> Fonte: [OpenSSF – LFD121, sezione "Other Topics"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#other-topics) (CC-BY 4.0). Riassunto e traduzione miei.

## Obiettivi
1. Gestire correttamente le **segnalazioni di vulnerabilità** (vulnerability disclosure).
2. Le basi degli **assurance case**.
3. Cosa viene dopo lo sviluppo: **distribuzione, deployment, operations, dismissione**.
4. Un'introduzione ai **metodi formali**.
5. Le liste top: **OWASP Top 10** e **CWE Top 25**.

## In breve
- **Ricevere segnalazioni**:
  - dichiara **pubblicamente** come inviarle (`SECURITY.md`, `security@`, `/.well-known/security.txt`, segnalazione privata su GitHub);
  - usa un canale cifrato (almeno STARTTLS);
  - fai monitoraggio con **SCA e SBOM**;
  - **bug bounty** solo dopo aver corretto i bug facili.
- **Rispondere**:
  - triage, fix di qualità e **retrocompatibile**, test automatici;
  - **TLP** per limitare la divulgazione; **CVE + CVSS**;
  - advisory, aggiornamenti automatici, **ringrazia chi ha segnalato**.
- **Segnalare ad altri**: test **legali e autorizzati**; **coordinated disclosure** con un **limite di tempo** (embargo: linux-distros ≤14 giorni, CERT/CC 45, Project Zero 90).
- **Assurance case** = **claim** + **argomenti** + **evidenze e assunzioni**, scomposti finché gli stakeholder sono soddisfatti.
- **Ambienti di sviluppo, build e CI/CD**:
  - least privilege, MFA, sandbox, branch protection;
  - build scriptate, effimere ed ermetiche, con provenance;
  - scansione IaC, **SLSA**, **build riproducibili**. caso **SolarWinds**. OWASP #8.
- **Distribuire e deployare**:
  - verifica **end-to-end** automatica; firma con una chiave **offline** (sigstore);
  - aggiornamenti automatici e **graduali** (caso **CrowdStrike**, 2024);
  - hardening e configurazione; log centralizzati; backup offline; **root cause analysis**; cancellazione sicura dei dati.
- **AI/ML**:
  - **non fidarti ciecamente** del codice generato dall'AI; attenzione allo **slopsquatting**;
  - attacchi ai modelli: **evasion, poisoning, extraction, membership inference, inversion**.
- **Metodi formali**: matematica per specificare e dimostrare, ma **sempre con assunzioni**. Livelli 0, 1, 2. Tool: theorem prover, SAT/SMT, model checker.
- **OWASP Top 10 2021** (web) e **CWE Top 25 2021** (dati NVD/CVSS, tutti i tipi di software).

---

## 1. Vulnerability disclosure: ricevere le segnalazioni
### PSIRT
- **PSIRT** (*Product Security Incident Response Team*): il team che **identifica, valuta e gestisce** i rischi delle vulnerabilità nei **prodotti** dell'organizzazione (definizione **FIRST**).
- **Quando crearlo**: FIRST consiglia **già durante la definizione dei requisiti**, e comunque **prima del primo rilascio**.
- **CSIRT**: si occupa della sicurezza dell'**infrastruttura** dell'organizzazione intera. Il PSIRT si occupa del prodotto.
- **Guide**:
  - **OWASP Vulnerability Disclosure Cheat Sheet** (breve, sia per i ricercatori sia per le organizzazioni);
  - **CERT Guide to Coordinated Vulnerability Disclosure**;
  - FIRST, linee guida multi-party;
  - **OpenSSF Guide to coordinated vulnerability disclosure for OSS projects**: se mantieni un progetto OSS, **applicala prima** che arrivino le segnalazioni.

### Dichiarare pubblicamente come segnalare
- Deve essere **facilissimo da trovare**. Nel **2019** era la **causa n.1** per cui i progetti OSS non ottenevano il badge OpenSSF *passing*.
- **Convenzioni**:
  1. email `security@example.com` (o `abuse@`);
  2. **`SECURITY.md`** nella root o in `docs/` (GitHub lo evidenzia), con un link dal `README.md`;
  3. **`security.txt`** su `/security.txt` o `/.well-known/security.txt` ([securitytxt.org](https://securitytxt.org/));
  4. **segnalazione privata delle vulnerabilità su GitHub** (o equivalenti), indicata nel `SECURITY.md`.
- **Riservatezza**: anche gli attaccanti vogliono le segnalazioni.
  - L'email non è cifrata end-to-end (OpenPGP e S/MIME sono poco usati); gli altri canali sicuri presuppongono che ci si conosca già; i forum e gli issue tracker OSS sono **pubblici**.
  - Soluzione imperfetta ma pratica: provider email con **STARTTLS** (cifratura tra i relay, non end-to-end, spesso *opportunistic*, quindi un attaccante attivo può disattivarla).
  - Cifra anche le comunicazioni tra i maintainer.

### Monitorare
- Google Alerts sul proprio software; **SCA** per le dipendenze.
- **SBOM**: formati SPDX, SWID, CycloneDX.

### Bug bounty
- **Cos'è**: si **pagano** le segnalazioni di difetti importanti. Si può affidare a un'azienda esterna.
- **Regole chiare**:
  - **scope** e importi minimi e massimi per categoria;
  - budget annuale e cosa succede quando finisce;
  - **chi è escluso** (es. gli sviluppatori).
- **Prima correggi i bug facili**. Katie Moussouris: *"Not all bugs are created equal"*; un'azienda ha pagato **29.000 $ all'ora** per bug banali. Usare un bug bounty per trovare XSS facili *"is not appropriate risk management"*.

---

## 2. Rispondere e correggere in tempo
- **Raccomandazioni OWASP**: rispondi in **tempi ragionevoli**, comunica **apertamente** con i ricercatori, **non minacciare azioni legali**.
- **Triage**: alcune segnalazioni non riguardano il tuo software o non sono vulnerabilità. Spesso servono domande in più.
- **Correggere**:
  - prepara **in anticipo** un gruppo ristretto per le discussioni riservate;
  - devi poter **ricreare velocemente** l'ambiente di sviluppo e test per **ogni versione supportata** (version control buono);
  - cerca **la stessa vulnerabilità in altri punti** del codice, e valuta modifiche che **ne impediscano la ricomparsa**;
  - **un fix che rompe qualcosa** insegna agli utenti a **rifiutare gli aggiornamenti futuri**. Serve un fix **di qualità e retrocompatibile**, e quindi una **suite di test automatici** forte; aggiungi test per la correzione.

### TLP (Traffic Light Protocol, FIRST)
- **Cos'è**: un'etichetta che indica **con chi si possono condividere** le informazioni.
- **Dove si mette**:
  - email: nell'oggetto e nel corpo, prima delle informazioni;
  - documenti: in intestazione e piè di pagina.

| Etichetta | Significato |
|---|---|
| **TLP:RED** | **non divulgare**, solo ai partecipanti |
| **TLP:AMBER** | divulgazione limitata alle **organizzazioni dei partecipanti** |
| **TLP:GREEN** | divulgazione limitata alla **comunità** |
| **TLP:WHITE** | nessun limite |
> Nota: la versione TLP 2.0 (2022) ha sostituito WHITE con **CLEAR** e aggiunto AMBER+STRICT. Il corso usa la 1.0.

### CVE e CVSS
- **Quando**: richiedi un **CVE**, se nessuno l'ha già fatto, dopo aver confermato la vulnerabilità e **in parallelo** al fix.
- **CVSS**: calcola il punteggio, una **stima approssimativa della gravità**.
- **Perché servono**: le organizzazioni sono sommerse dagli aggiornamenti e devono **dare priorità**.
- **Sondaggio Ponemon (2019)**:
  - il **60%** delle violazioni è avvenuto tramite una **vulnerabilità nota con patch non applicata**;
  - il CVSS è spesso **l'unica metrica** per decidere le priorità;
  - l'**automazione** riduce i tempi di risposta, ma dipende dall'esistenza di un CVE.
- Il CVSS è **molto criticato**, ma è usato ovunque.

### Rilasciare e comunicare
- **Advisory chiari** e changelog.
- **Workaround** documentati, soprattutto se molti utenti non possono aggiornare o se la vulnerabilità è già pubblica e la patch tarderà.
- **Aggiornamenti automatici** facili, attivi salvo opt-out.
- **Ringrazia e cita chi ha segnalato** (salvo diversa richiesta): molti segnalano proprio per il riconoscimento, e senza collaboreranno meno in futuro.

---

## 3. Inviare segnalazioni ad altri
- **Raccomandazioni OWASP per i ricercatori**:
  - test **legali e autorizzati**;
  - rispetta la privacy;
  - contatta il team di sicurezza;
  - fornisci dettagli sufficienti per **riprodurre**;
  - **non pretendere pagamenti** fuori da un programma di bug bounty.

### Modelli di disclosure
| Modello | Come funziona | Problemi |
|---|---|---|
| **Private** | segnalazione privata; l'organizzazione decide se e quando pubblicare | se il vendor ignora il problema, **non verrà mai reso pubblico**. Richiesto dalla maggior parte dei bug bounty |
| **Full** | tutto pubblico **subito** (a volte con l'exploit) | controverso; **ultima risorsa** (vendor che ignora, exploit già pubblico, vendor **malevolo**) |
| **Coordinated** (un tempo "responsible") | segnalazione privata, **pubblicazione dopo la patch** | serve un **limite di tempo**, altrimenti equivale alla private. "Responsible" è un termine di parte: chi l'ha coniato ora suggerisce "coordinated" |
| **Agli attaccanti** | vendere a broker, governi, eserciti… | **implicazioni etiche** (diritti umani, dissidenti, giornalisti, minoranze) |

**Tempi di embargo (esempi)**
| Chi | Limite |
|---|---|
| **linux-distros** | < 7 giorni preferiti, fino a 14 (19 nei casi gio/ven → lun/mar) |
| **oCERT** | 14 giorni (7 se banale, 30 se critico, 2 mesi in casi eccezionali) |
| **CERT/CC** | 45 giorni |
| **Google Project Zero** | 90 giorni |
- I vendor spingono per tempi lunghi (meno costi); gli enti che tutelano il pubblico per tempi brevi.

---

## 4. Assurance case
- **Il problema**: non esiste una singola azione che renda sicuro un sistema, e **un elenco di "cose fatte"** non mostra se manca qualcosa di importante.
- **Assurance case** (ISO/IEC 15026-2): *"una claim di alto livello su una proprietà del sistema, un'argomentazione sistematica e le evidenze e assunzioni esplicite su cui si basa"*.
  - **Claim**: ciò che vuoi sia vero (es. *"il sistema è adeguatamente sicuro contro minacce moderate"*).
  - **Argomenti**: la giustificazione sistematica.
  - **Evidenze e assunzioni**: ciò su cui poggiano gli argomenti.
- **Come si costruisce**: è **sistematico**; scomponi la claim **ripetutamente**, come un **avvocato davanti a una giuria scettica**. Di solito è un documento con **figure** (struttura) e **testo** (dettagli).
- **Esempio** (Wheeler, 2018):
  - **requisiti di sicurezza** identificati e soddisfatti: CIA, controllo degli accessi, asset e attori della minaccia;
  - **processi del ciclo di vita**:
    - design → principi di **Saltzer & Schroeder**;
    - implementazione → contrasto alle vulnerabilità delle **liste top**;
    - verifica → **tool** prima del rilascio.
  - **Esempio reale**: l'assurance case della BadgeApp OpenSSF.
- **Quando si smette?** Quando **gli stakeholder sono d'accordo** che basta. Se vogliono di più, devono essere disposti a pagarlo.
- **Vantaggio**: chi chiede "è abbastanza sicuro?" può **leggere l'assurance case**. Già *averne uno* dà fiducia.

---

## 5. Proteggere gli ambienti di sviluppo, build, CI/CD e distribuzione
**Assumi che gli attaccanti cerchino di compromettere ogni sistema** usato per sviluppare o distribuire, soprattutto quelli condivisi.

- **Least privilege**:
  - limita chi controlla questi ambienti;
  - **revoca subito** gli accessi di chi se ne va;
  - token di CI con **privilegi minimi**, forniti **solo quando servono** (es. solo sul branch `main`).
- **MFA**: meglio **chiavi hardware**, almeno passkey o altri secondi fattori. Password lunghe e non condivise.
- **Sviluppo in sandbox** (VM o container), soprattutto se usi **agenti AI/ML**.
  - niente `--privileged`, niente accesso a `/var/run/docker.sock`.
  - Pochi dati in chiaro; **password manager** per i segreti (meglio in un altro ambiente); chiavi SSH protette da password.
- **Macchine locali**: disco cifrato, firewall attivo, **non lavorare come amministratore** (usa `sudo` solo quando serve).
- **Branch protection**: revisione umana + controlli automatici prima del merge; niente force push o riscrittura della storia.
- **Hardening dell'hosting**: segui la documentazione della piattaforma (GitHub "securing your repository", GitLab security).
- **Build**:
  - **completamente scriptata e automatizzata**;
  - produce **provenance** (quali componenti sono entrati, con quali tool);
  - **non registra segreti nei log**;
  - fa **cache** degli input (disponibilità, throttling);
  - gira su **runner effimeri** con egress filtrato;
  - idealmente è **ermetica** (usa solo input già in cache).
- **Scansione IaC**: Dockerfile, YAML delle GitHub Actions, Terraform e OpenTofu.
- I tool della pipeline sono **dipendenze anche loro**: valutali e scaricali con le pratiche del cap. 05.
- **SLSA** ("salsa", OpenSSF): checklist di controlli contro la manomissione della supply chain. Vedi anche **CNCF Software Supply Chain Best Practices v2**.
- **Build riproducibile verificata**:
  - **riproducibile** = *"stesso sorgente, ambiente e istruzioni → copie **bit per bit identiche**"* (detta anche build deterministica);
  - **verificata** = riprodotta in modo indipendente su altre macchine. L'attaccante dovrebbe compromettere **più build indipendenti**;
  - si parte dal verificare che sia **ripetibile** sulla stessa macchina;
  - problemi tipici: **timestamp** (→ `SOURCE_DATE_EPOCH`) e **ordine arbitrario** (→ ordina i risultati).
- **Aggiorna i tool**. Se serve una versione vecchia, mettila in **sandbox**. Preferisci standard e interfacce documentate.
- **Tool nella CI**: linter, SAST, fuzzer, WAS, secret scanner. E **valutazioni periodiche delle vulnerabilità** degli ambienti stessi.

> **Caso reale – SolarWinds Orion (2020)**
> - Un attaccante **modifica il sistema di build**: le versioni prodotte contengono codice malevolo, **firmato con il certificato legittimo** di SolarWinds. CISA emette la *Emergency Directive 21-01*.
> - **Perché le difese non hanno funzionato**:
> - la **code review** non serviva: il codice veniva inserito dalla build, gli sviluppatori non lo vedevano;
> - la **verifica della firma** non serviva: la firma era legittima;
> - il **monitoraggio** non serviva: in molte organizzazioni il sistema di monitoraggio *era* Orion.
> - → Servono **build riproducibili verificate**.

Proteggere la CI/CD = **OWASP 2021 #8 Software and Data Integrity Failures**.

---

## 6. Formazione continua e registrazione delle modifiche
- **La formazione deve essere continua**, non solo all'onboarding: da formazione per *compliance* a **cultura della sicurezza**.
- **Caso 1 – una sola organizzazione**:
  - formazione di base (es. questo corso) **prima di dare accesso in scrittura** al repo;
  - formazione inserita nelle valutazioni periodiche;
  - **tempo dedicato** (formarsi è lavoro);
  - **security champion** interni.
- **Caso 2 – più organizzazioni (OSS)**:
  - aspettative scritte in `CONTRIBUTING.md` o `GOVERNANCE.md`;
  - risorse gratuite (corsi OpenSSF); riconoscimento dei certificati;
  - obiettivi come **badge**, Baseline e SLSA;
  - **review come mentorship**: spiega *perché* è una vulnerabilità;
  - programmi di mentorship.
- **Registrare le modifiche**:
  - nel **version control** (git): messaggi di commit che spiegano **cosa e perché**, con le eventuali considerazioni di sicurezza e un oggetto conciso;
  - le analisi di sicurezza dettagliate in un **documento separato** (es. l'assurance case);
  - le modifiche che riguardano gli **utenti** nel **CHANGELOG**;
  - tutte le modifiche passano dalla **CI/CD** prima della distribuzione.

---

## 7. Distribuzione, deployment, operations, dismissione
> Il corso si concentra sullo **sviluppo**: è molto più efficace **partire da software sicuro** che cercare di rendere sicuro con la configurazione un software che non lo è. Ma tutte queste fasi contano (DevOps, DevSecOps).

**Distribuzione**
- Tutto (anche la configurazione fornita) deve superare la **verifica automatica**, compresi i **test end-to-end** del sistema intero, *prima* della distribuzione. Se non ti fidi a rilasciare dopo la verifica automatica, **migliora la verifica**.
- **Processo di distribuzione automatizzato**, che richiama la verifica.
- **HTTPS** per la distribuzione.
- **Firma** con una chiave privata **non presente sul server** di distribuzione, idealmente **mai connessa a Internet**.
  - Così chi riceve verifica anche se il server è compromesso. Va però distribuita in modo sicuro la chiave pubblica.
  - Prassi comune: accettare l'aggiornamento se è firmato **dalla stessa chiave** della versione installata. Progetto **sigstore**.
- **Aggiornamenti automatici di default** (con possibilità di disattivarli). Rilasciali **in fasi** (prima a pochi utenti); usa meccanismi di aggiornamento esistenti.
- **SLSA**.

**Deployment**
- Ambiente di produzione **configurato in modo sicuro** e aggiornato:
  - **least privilege** e impostazioni di sicurezza massime;
  - attenzione a default insicuri, cloud storage aperto, header mal configurati, errori verbosi;
  - **hardening**: rimuovi i componenti inutilizzati (sistema operativo, DB, hypervisor, container…);
  - **aggiornamenti automatici** come default.
- **Niente accesso diretto al database**, a meno che non sia necessario *e* verificato.
- Dati con privilegi **limitati**: es. **bucket S3** non pubblici (molti sono finiti leggibili da chiunque).
- **Cifratura** del disco e del database dove ha senso.
- **Monitoraggio** dei componenti con vulnerabilità note.
- **Log centralizzati e protetti**, con rilevamento automatico.

**Operations**
- **Patch and vulnerability management** tempestivo (tra sviluppatori e operations).
- Esamina log e avvisi; **rispondi agli incidenti**.
- Dopo ogni incidente → **root cause analysis**: capire *perché* è successo, per evitare che si ripeta.
- **Backup**:
  - **protetti**, perché gli attaccanti li adorano;
  - **testati** (verifica di poter ripristinare);
  - con copie **offline ("cold")** contro il **ransomware**.
- Gestisci le segnalazioni e **ringrazia** chi le fa.

**Dismissione**
- **Distruggi davvero** i dati: cancellare un file non ne elimina il contenuto.
- **Metodi**: **crypto-shredding** (distruggere le chiavi di cifratura), sovrascrittura ripetuta con dati casuali, distruzione fisica del supporto.

**Sempre, in modo proattivo**
- **Threat hunting**: cercare attivamente comportamenti anomali sfuggiti alle difese. Gli sviluppatori aiutano con **log di audit di qualità**.
- **Miglioramento continuo**: le lezioni da audit, bug e **"near miss"** tornano in requisiti, design, test, CI e **threat model**.
- Tieniti aggiornato sulle **tendenze** (es. uso dell'AI da parte degli attaccanti, autorizzazione dinamica).

> **Caso reale – CrowdStrike (19/07/2024)**
> - **Cosa è successo**: un aggiornamento difettoso di Falcon Sensor manda in crash **~8,5 milioni** di PC Windows: oltre 5.000 voli cancellati, servizi di emergenza fermi, danni stimati ≥ **10 miliardi di dollari**.
> - **Cause**:
> - il **validatore** dei "template instance" aveva un bug;
> - **nessun test end-to-end** dell'aggiornamento completo, solo la validazione dei componenti isolati;
> - **aggiornamento non graduale**: tutti i sistemi insieme, danno massimo.

**OWASP 2021**: **#5 Security Misconfiguration** · **#6 Vulnerable and Outdated Components** · **#8** (protezione degli aggiornamenti automatici) · **#9 Security Logging and Monitoring Failures**.

---

## 8. AI, ML e sicurezza
- **Definizioni**: **AI** = intelligenza dimostrata dalle macchine; **ML** = metodi che "imparano" dai dati (Tom Mitchell). Il ML comprende gli **LLM**.

### Usare l'AI per scrivere codice
- **Non fidarti ciecamente** del codice generato: interagisci, riformula le domande, **controlla i risultati**.
  - **Perché**: i modelli sono addestrati su codice vulnerabile e **non conoscono il contesto** d'uso.
  - **Perry 2022**: chi usava un assistente AI scriveva codice **meno sicuro**, ma era **più convinto** che fosse sicuro.
  - **Fu 2023**: il **35,8%** degli snippet conteneva vulnerabilità.
- **Slopsquatting**: gli LLM **inventano nomi di pacchetti** inesistenti; gli attaccanti registrano pacchetti malevoli con quei nomi (come il typosquatting, cap. 05).
- Corso successivo consigliato: **LFEL1012 – Secure AI/ML-Driven Software Development**.

### Rendere sicuri i sistemi che *usano* il ML
- **Fasi**: training, test, **inferenza** (l'uso da parte degli utenti).
- Molti progetti ML assumono un ambiente chiuso e fidato, ma **non è realistico**. **Adversarial ML** = proteggere la pipeline ML.

| Attacco | Slogan (Jeff Alstott) | Descrizione | Impatto |
|---|---|---|---|
| **Evasion** | *"do/infer the wrong thing"* | input leggermente modificato (**adversarial input**) per far sbagliare il classificatore durante l'inferenza (es. segni sulla strada per un'auto a guida autonoma) | integrità, disponibilità |
| **Poisoning** | *"learn the wrong thing"* | manipolare i **dati di training** (prestazioni peggiori, backdoor), anche dati pubblici destinati a finire nel training | integrità, disponibilità |
| **Perdita di confidenzialità** | *"reveal the wrong thing"* | si ricavano informazioni nascoste dalle query: | confidenzialità |
| ↳ **Extraction** | | ricavare **parametri e struttura** del modello dalle sue predizioni | |
| ↳ **Membership inference** | | capire se certi dati **facevano parte del training set** | |
| ↳ **Model inversion** | | **ricostruire i dati** di training (anche privati) | |

- Molte difese contro l'evasion **funzionano solo contro attaccanti ingenui**:
  - **adversarial training**: l'attaccante può semplicemente ripetere il processo più del difensore;
  - **null labeling**: debole (Carlini & Wagner 2017, *"Adversarial Examples Are Not Easily Detected"*).
- **Tool**: **Adversarial Robustness Toolbox (ART)**. Verifica sempre che le contromisure siano adeguate al tuo caso (Carlini et al. 2019, *"On Evaluating Adversarial Robustness"*). A volte **non ne esiste nessuna** adeguata.

---

## 9. Metodi formali
- **Definizione**: *tecniche e tool matematicamente rigorosi per specificare, progettare e verificare sistemi software e hardware* (NASA). In breve, **matematica applicata al software**.
- **Pro**: eliminano molte **ambiguità**; permettono di **dimostrare** proprietà, date certe assunzioni.
- **Contro**: richiedono **più lavoro** e **competenze specialistiche**.
- **Usi reali**:
  - **AWS** usa **TLA+** per S3 e DynamoDB;
  - il kernel **seL4** è dimostrato corretto;
  - **s2n** (TLS di Amazon) ha parti verificate formalmente, compreso HMAC;
  - i protocolli crittografici vengono analizzati con **model checker**.
- **I metodi formali richiedono sempre assunzioni**: se sono false, la dimostrazione non vale (es. "se la CPU funziona correttamente"). "Dimostrato" significa *dimostrato date certe assunzioni*: conoscile.

**Livelli**
| Livello | Cosa |
|---|---|
| **0** | **specifica formale**, poi sviluppo informale (*"formal methods lite"*): toglie ambiguità |
| **1** | livello 0 + **dimostrazione di alcune proprietà** o raffinamento formale |
| **2** | **dimostrazione completa**, verificata meccanicamente: il massimo, ma il più costoso |

**Un po' di matematica**
| Notazione | Significato |
|---|---|
| x ∧ y | AND |
| x ∨ y | OR **inclusivo** (vero anche se lo sono entrambi) |
| ￢x | NOT |
| **x → y** | **implicazione materiale**: vera se x è falso **oppure** y è vero (= ￢x ∨ y) |
| x ↔ y | "se e solo se": vera se x e y hanno lo stesso valore |
| A ∈ B | A è un elemento di B |
| A ⊂ B | A è un sottoinsieme di B |
| **∀X expr** | "**per ogni** X" expr è vera |
| **∃X expr** | "**esiste** almeno un X" per cui expr è vera |
- **Tabella di verità di →**: F→F = **T**, F→T = **T**, T→F = **F**, T→T = **T**.
- **Esempio**: ∀X (valid(X) → well_formed(X)) = "se X è valido, allora è ben formato" (vero per l'XML).
- **La matematica non è il mondo reale**: es. l'"or" del linguaggio naturale è spesso **esclusivo** ("andiamo al cinema o a teatro"). Fai **rivedere** le formule da altri.

**Tool**
| Tipo | Cosa fa | Esempi OSS |
|---|---|---|
| Specifica | cattura i requisiti in modo formale e fa controlli rapidi | **Alloy** |
| **Theorem prover** | dimostra obiettivi partendo da assunzioni e regole (automatici o interattivi) | E, SPASS (automatici); **Coq**, **Isabelle** (interattivi) |
| **SAT / SMT solver** | trova valori delle variabili che rendono vere tutte le equazioni (SAT: solo booleane; SMT: anche altri tipi). Li usano anche alcuni package manager | **Z3**, CVC4, Alt-Ergo |
| **Model checker** | dimostra "esaustivamente" che il modello è vero in tutti i casi | **Spin** (ProMeLa), **CBMC** (C/C++: memory safety, UB, asserzioni) |
| Interpretazione astratta / esecuzione simbolica | "esegue" il programma con semplificazioni o simboli | – |
| Ecosistemi | combinano più tool | **Why3/Frama-C**, **TLA+** (sistemi concorrenti e distribuiti) |
- Oggi sono usati solo in casi speciali, ma *non puoi considerare un approccio di cui non hai mai sentito parlare*.

---

## 10. Liste top
- Elencano le vulnerabilità **più comuni e più pericolose**, con **scope diversi**.
  - Es. il **buffer overflow** è nella CWE Top 25 ma **non** nella OWASP Top 10, perché le web app di solito sono scritte in linguaggi memory safe.
- Il corso ha trattato **tutte** le voci di entrambe le liste (anche le edizioni 2017 e 2019 e le "on the cusp").

### OWASP Top 10 (2021) – applicazioni web
| # | Categoria | Dove nelle note |
|---|---|---|
| A01 | **Broken Access Control** | [04](04-secure-design-principles.md), [07](07-input-validation.md) |
| A02 | **Cryptographic Failures** | [14](14-cryptography.md) |
| A03 | **Injection** (compreso l'XSS) | [09](09-calling-other-programs.md), [10](10-sending-output.md) |
| A04 | **Insecure Design** | [04](04-secure-design-principles.md), [13](13-threat-modeling.md) |
| A05 | **Security Misconfiguration** | [07](07-input-validation.md), §7 |
| A06 | **Vulnerable and Outdated Components** | [05](05-reusing-external-software.md), [12](12-verification.md) |
| A07 | **Identification and Authentication Failures** | [03](03-security-basics.md), [07](07-input-validation.md) |
| A08 | **Software and Data Integrity Failures** | [05](05-reusing-external-software.md), §5 |
| A09 | **Security Logging and Monitoring Failures** | [09](09-calling-other-programs.md), §7 |
| A10 | **Server-Side Request Forgery (SSRF)** | [10](10-sending-output.md) |

### CWE Top 25 (2021)
- **Come è costruita**: con **dati reali** (CVE nell'**NVD** + punteggi **CVSS**). Mescola **tutti i tipi di software**.
- **Le voci si sovrappongono** (livelli gerarchici diversi): es. **CWE-119** comprende CWE-125 e CWE-787.

| # | CWE | Nome | | # | CWE | Nome |
|---|---|---|---|---|---|---|
| 1 | **787** | Out-of-bounds Write | | 14 | 287 | Improper Authentication |
| 2 | **79** | **XSS** | | 15 | 476 | NULL Pointer Dereference |
| 3 | **125** | Out-of-bounds Read | | 16 | 798 | Hard-coded Credentials |
| 4 | **20** | Improper Input Validation | | 17 | 119 | Buffer (bounds) restriction |
| 5 | **78** | OS Command Injection | | 18 | 862 | Missing Authorization |
| 6 | **89** | SQL Injection | | 19 | 276 | Incorrect Default Permissions |
| 7 | 416 | Use After Free | | 20 | 200 | Exposure of Sensitive Information |
| 8 | 22 | Path Traversal | | 21 | 522 | Insufficiently Protected Credentials |
| 9 | 352 | CSRF | | 22 | 732 | Incorrect Permission Assignment |
| 10 | 434 | Unrestricted Upload of Dangerous File | | 23 | 611 | XXE |
| 11 | 306 | Missing Authentication for Critical Function | | 24 | 918 | SSRF |
| 12 | 190 | Integer Overflow | | 25 | 77 | Command Injection |
| 13 | 502 | Deserialization of Untrusted Data | | | | |

**"On the cusp" (26–40)**: 295 Improper Certificate Validation · 400 Uncontrolled Resource Consumption · 94 Code Injection · 269 Improper Privilege Management · 917 EL Injection · 59 Link Following · 401 Memory Leak · 362 Race Condition · 427 Uncontrolled Search Path · 319 Cleartext Transmission · 843 Type Confusion · 601 Open Redirect · 863 Incorrect Authorization · 532 Sensitive Info in Log · 770 Resource Allocation Without Limits.

---

## 11. Conclusioni del corso
Mentre sviluppi:
1. **Requisiti**: sappi cosa il software deve fare… e cosa **NON** deve fare.
2. **Design** per la sicurezza: least privilege, non aggirabilità…
3. **Implementazione**: contrasta gli **errori comuni**. Non basta, ma è un grande passo, e ti rende più attento anche agli altri.
4. **Verifica**: tool **prima** del rilascio, attivati presto, **nella CI**.
5. **Messa in campo** e **gestione rapida delle segnalazioni**.
> *La sicurezza è un processo, un viaggio, non un punto d'arrivo.*

---

## Quiz del corso (dal testo)

Prova a rispondere prima di aprire la soluzione.

<details><summary><b>4.1</b> Cosa significa <b>TLP:RED</b>?</summary>
<b>Non divulgare, solo ai partecipanti</b> — <i>Perché:</i> AMBER = organizzazioni dei partecipanti; GREEN = comunità; WHITE = nessun limite</details>

<details><summary><b>4.2</b> Affermazioni vere sugli assurance case — (a) la claim descrive una proprietà importante che vuoi sia vera · (b) si scompone ripetutamente la claim fino a dimostrarla parte per parte · (c) ci si ferma quando gli stakeholder sono d'accordo che basta</summary>
<b>(a) Vero, (b) Vero, (c) Vero</b></details>

<details><summary><b>4.3</b> Affermazioni vere su deployment e operations — (a) niente accesso diretto al DB se non necessario <i>e</i> verificato · (b) log centralizzati e protetti · (c) "correggi in fretta e passa oltre"</summary>
<b>(a) Vero, (b) Vero, (c) Falso</b> — <i>Perché:</i> serve la <b>root cause analysis</b></details>

<details><summary><b>4.4</b> Affermazioni vere sui metodi formali — (a) "∀X foo" è vero se foo è vero per ogni X · (b) "eliminano le assunzioni" · (c) un SAT solver cerca valori booleani che rendano vere tutte le espressioni · (d) un model checker cerca di dimostrare esaustivamente il modello</summary>
<b>(a) Vero, (b) Falso, (c) Vero, (d) Vero</b></details>

<details><summary><b>4.5</b> Affermazioni vere sulla OWASP Top 10 2021 — (a) Injection · (b) Security Misconfiguration · (c) Buffer overflow</summary>
<b>(a) Vero, (b) Vero, (c) Falso</b> — <i>Perché:</i> il buffer overflow è raro nelle web app (linguaggi memory safe)</details>

<details><summary><b>4.6</b> Affermazioni vere sulla CWE Top 25 2021 — (a) basata su dati reali + gravità · (b) mescola tutti i tipi di software · (c) "le voci non si sovrappongono"</summary>
<b>(a) Vero, (b) Vero, (c) Falso</b> — <i>Perché:</i> es. CWE-119 ⊃ 125, 787</details>

---

## Da ricordare
1. **PSIRT** prima del rilascio. **Come segnalare** pubblico e facile da trovare: `SECURITY.md`, `security.txt`, segnalazione privata su GitHub (era la causa n.1 di badge mancati).
2. **Bug bounty** solo dopo aver eliminato i bug facili (29.000 $/ora).
3. **Rispondere**: tempi ragionevoli, niente minacce legali; fix **retrocompatibile** con test; cerca le varianti; **TLP**; **CVE + CVSS**; advisory, aggiornamenti automatici, **ringrazia chi ha segnalato**.
4. **TLP**: RED (partecipanti) · AMBER (le loro organizzazioni) · GREEN (comunità) · WHITE (pubblico).
5. **Coordinated disclosure con un limite di tempo**: linux-distros ≤14, oCERT 14, CERT/CC 45, Project Zero 90 giorni.
6. **Assurance case** = claim + argomenti + evidenze e assunzioni, scomposti finché gli stakeholder sono soddisfatti.
7. **CI/CD**: least privilege, MFA, sandbox, branch protection, build **scriptate, effimere, ermetiche** con provenance, scansione IaC, **SLSA**, **build riproducibili verificate** (SolarWinds). OWASP #8.
8. **Distribuzione**: verifica end-to-end automatica, firma con chiave **offline** (sigstore), aggiornamenti **automatici e graduali** (CrowdStrike).
9. **Operations**: patch tempestive, log centralizzati, **root cause analysis**, backup **offline e testati**; dismissione con **crypto-shredding**.
10. **AI**: controlla il codice generato (35,8% vulnerabile); **slopsquatting**. Attacchi al ML: evasion, poisoning, extraction, membership inference, inversion. Molte difese funzionano solo contro attaccanti ingenui.
11. **Metodi formali**: dimostrano proprietà **date certe assunzioni**; livelli 0, 1, 2; theorem prover, SAT/SMT, model checker (TLA+ in AWS, seL4).
12. **OWASP Top 10 2021** a memoria; **CWE Top 25**: #1 Out-of-bounds Write, #2 XSS, #3 Out-of-bounds Read.

## Domande di ripasso
<details><summary>Quali sono i modi convenzionali per dire come segnalare le vulnerabilità?</summary>
L'email security@, il file SECURITY.md (con un link dal README), security.txt in /.well-known/ e la segnalazione privata delle vulnerabilità di GitHub.</details>

<details><summary>Perché la coordinated disclosure ha bisogno di un limite di tempo?</summary>
Senza una scadenza diventa di fatto una private disclosure: il vendor non ha incentivi a correggere e la vulnerabilità potrebbe non essere mai resa pubblica.</details>

<details><summary>Perché un fix di sicurezza mal fatto è pericoloso anche oltre il bug stesso?</summary>
Perché se un aggiornamento rompe qualcosa, gli utenti imparano a non aggiornare, e così restano vulnerabili anche ai problemi futuri. Il fix deve essere retrocompatibile e testato.</details>

<details><summary>Che cos'è un assurance case e quando si smette di scomporlo?</summary>
È una claim (es. "adeguatamente sicuro") supportata da argomenti sistematici, evidenze e assunzioni esplicite, scomposta ripetutamente. Ci si ferma quando gli stakeholder concordano che basta.</details>

<details><summary>Perché SolarWinds ha aggirato code review, firma e monitoraggio, e quale contromisura aiuta?</summary>
Il codice malevolo era inserito dal sistema di build (gli sviluppatori non lo vedevano), il binario era firmato legittimamente e Orion stesso era il sistema di monitoraggio. Aiutano le build riproducibili verificate, che costringerebbero a compromettere più build indipendenti, oltre a SLSA e build ermetiche.</details>

<details><summary>Quali due errori di processo ha reso evidenti CrowdStrike 2024?</summary>
Nessun test end-to-end dell'aggiornamento completo (solo la validazione dei componenti, con un validatore difettoso) e un rilascio non graduale a tutti i sistemi insieme.</details>

<details><summary>Che differenza c'è tra evasion e poisoning?</summary>
L'evasion agisce durante l'inferenza, con input leggermente modificati che vengono classificati male. Il poisoning agisce durante il training, manipolando i dati in modo che il modello impari la cosa sbagliata (o contenga una backdoor).</details>

<details><summary>Quando è vera "x → y"?</summary>
Quando x è falso oppure y è vero. È falsa solo nel caso T→F.</details>

<details><summary>Che differenza c'è tra PSIRT e CSIRT, e quando si crea un PSIRT?</summary>
<b>PSIRT</b>: gestisce le vulnerabilità dei <b>prodotti</b> dell'organizzazione. <b>CSIRT</b>: gestisce la sicurezza dell'<b>infrastruttura</b> dell'organizzazione. Il PSIRT va creato mentre si definiscono i requisiti, e comunque prima del primo rilascio.</details>

<details><summary>Quando ha senso un bug bounty?</summary>
Dopo aver eliminato i bug facili con strumenti e revisioni, e con regole chiare: ambito, importi, budget, chi è escluso. Altrimenti si paga moltissimo per bug banali (un'azienda ha pagato 29.000 $ all'ora).</details>

<details><summary>Cosa significano le etichette TLP?</summary>
<b>RED</b>: solo i partecipanti, niente divulgazione. <b>AMBER</b>: le organizzazioni dei partecipanti. <b>GREEN</b>: la comunità. <b>WHITE</b> (CLEAR in TLP 2.0): nessun limite.</details>

<details><summary>Quali modelli di disclosure esistono e quale consiglia il corso?</summary>
Privata, completa (full), <b>coordinata</b> (un tempo "responsible") e vendita agli attaccanti. Il corso consiglia quella coordinata, con un <b>limite di tempo</b>.</details>

<details><summary>Quanto durano gli embargo di linux-distros, CERT/CC e Google Project Zero?</summary>
linux-distros: meno di 7 giorni preferibilmente, al massimo 14. CERT/CC: 45 giorni. Project Zero: 90 giorni.</details>

<details><summary>Cos'è una build riproducibile verificata e quali sono i due problemi tipici per ottenerla?</summary>
La stessa sorgente, lo stesso ambiente e le stesse istruzioni producono binari <b>identici bit per bit</b>, e la build viene rifatta indipendentemente su altre macchine. Problemi tipici: <b>timestamp</b> (si usa <code>SOURCE_DATE_EPOCH</code>) e <b>ordinamenti arbitrari</b> (si ordinano i risultati).</details>

<details><summary>Cos'è SLSA?</summary>
Un framework OpenSSF (si pronuncia "salsa") con una checklist di controlli contro la manomissione della supply chain: build scriptate, provenance, protezione dei sistemi di build.</details>

<details><summary>Come si firma una release in modo che resti verificabile anche se il server di distribuzione viene compromesso?</summary>
Con una chiave privata che <b>non sta sul server di distribuzione</b>, idealmente mai collegata a Internet. Chi riceve verifica la firma con la chiave pubblica, distribuita in modo sicuro. Il progetto <b>sigstore</b> semplifica il processo.</details>

<details><summary>Cos'è lo slopsquatting?</summary>
Gli LLM inventano nomi di pacchetti che non esistono; gli attaccanti registrano pacchetti malevoli con quei nomi, aspettando che qualcuno li installi seguendo il codice generato.</details>

<details><summary>Che differenza c'è tra extraction, membership inference e model inversion?</summary>
<b>Extraction</b>: ricavare parametri e struttura del modello dalle sue risposte. <b>Membership inference</b>: capire se un certo dato era nel training set. <b>Model inversion</b>: ricostruire i dati di training.</details>

<details><summary>Quali sono i tre livelli dei metodi formali?</summary>
<b>0</b>: specifica formale, poi sviluppo informale. <b>1</b>: in più si dimostrano alcune proprietà. <b>2</b>: dimostrazione completa verificata meccanicamente, la più forte e la più costosa.</details>

<details><summary>Perché una vulnerabilità come il buffer overflow è nella CWE Top 25 ma non nella OWASP Top 10?</summary>
Perché la OWASP Top 10 riguarda solo le web app, di solito scritte in linguaggi memory safe. La CWE Top 25 copre tutti i tipi di software, compreso quello in C e C++.</details>

## Collegamenti
- CVE, CWE, NIST CSF → [03](03-security-basics.md)
- Saltzer & Schroeder → [04](04-secure-design-principles.md)
- SBOM, typosquatting, download, aggiornamenti → [05](05-reusing-external-software.md)
- SCA, OpenSSF badge, tool in CI → [12](12-verification.md)
- Threat model → [13](13-threat-modeling.md) · firme, chiavi → [14](14-cryptography.md)
