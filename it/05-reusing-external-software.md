# LFD121 – Capitolo 05. Reusing External Software
*Riutilizzare software esterno (supply chain)* · Parte 1 – Requisiti, design e riuso · Lezione: **Using External Software Securely**

> Fonte: [OpenSSF – LFD121, sezione "Reusing External Software"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#reusing-external-software) (CC-BY 4.0). Riassunto e traduzione miei.

## Obiettivi
1. Capire l'impatto del software esterno sulla sicurezza.
2. Considerare la sicurezza quando si **sceglie** il software.
3. Considerare la sicurezza quando lo si **scarica e installa**.
4. Capire perché bisogna **aggiornarlo**.
5. Evitare o sostituire le **interfacce obsolete**.

## In breve
- Il software moderno è **per lo più riutilizzato**: dal **77% al 90% è open source**. Le sue vulnerabilità diventano tue.
- **Valuta prima di adottare** (*OpenSSF Concise Guide*): serve davvero? È autentico? È mantenuto? Ha buone pratiche di sicurezza? È facile da usare in modo sicuro? Ha una licenza chiara? Si comporta bene?
- **Estensioni e plugin vanno valutati a parte**: spesso il rischio maggiore viene da lì (WordPress: solo lo **0,58%** delle vulnerabilità sta nel core).
- **Scarica il pacchetto giusto nel modo giusto**:
  - attenzione al **typosquatting**;
  - usa **https** e fonti fidate;
  - evita `curl | sh`;
  - verifica le **firme** (Sigstore);
  - difenditi dalla **dependency confusion**.
- **Aggiorna**: sappi sempre quali versioni usi, niente fork locali, resta aggiornato, monitora i CVE. Il caso **Equifax** insegna.
- Riusare **non** è peggio che riscrivere: è un problema di **risk management**.

---

## 1. Basi del riuso
- Si riusano: sistema operativo, container runtime, framework, librerie, estensioni, plugin, temi, tool di sviluppo. **Cosa** riusi e **come lo ottieni** incide sulla sicurezza.
- xkcd *"Dependency"*: tutta l'infrastruttura digitale moderna poggia su un piccolo progetto mantenuto da una sola persona.
- **Estensioni, plugin, temi** vanno **valutati separatamente**: un core sicuro non rende sicure le estensioni.
  - **WordPress 2021** (PatchStack):
    - solo lo **0,58%** delle vulnerabilità era nel core;
    - il **29%** dei plugin con vulnerabilità critiche non ha ricevuto patch;
    - in media un sito ha **18** componenti.
- **OSS** = libertà di eseguire, copiare, distribuire, studiare, modificare e migliorare il software (*Free Software Definition*). La definizione più usata è la **Open Source Definition (OSD)** di **OSI**, che mantiene anche l'elenco delle licenze approvate.
- In media un'applicazione è **77% OSS** (Black Duck 2024) e fino al **90%** (Sonatype 2024).

---

## 2. Selezionare (valutare) software open source
Riferimento: **OpenSSF *Concise Guide for Evaluating Open Source Software*** (versione 2025-03-28). Quasi tutto vale anche per il software closed source.

| Area | Cosa verificare |
|---|---|
| **1. Valutazione iniziale** | **Serve davvero?** Ogni dipendenza (e le sue dipendenze transitive) allarga l'**attack surface**. **È autentico?** Non un fork personale o malevolo (**typosquatting**): controlla nome, sito, relazione di fork, fondazione di appartenenza, data di creazione, popolarità |
| **2. Manutenzione e sostenibilità** | Attività significativa (commit) negli **ultimi 12 mesi** · release o annunci recenti · **più di un maintainer**, meglio se di organizzazioni diverse · ultima release negli ultimi 12 mesi · versione stabile (non `0.x`, alpha, beta). Software non mantenuto = probabilmente insicuro |
| **3. Pratiche di sicurezza** | **OpenSSF Best Practices badge** · dipendenze aggiornate · protezioni del repo (es. **branch protection**) · audit di sicurezza e fix delle falle trovate · segue la *Concise Guide for Developing More Secure Software* o l'**OpenSSF Baseline** · **assurance case** · fix rapidi, fix anche sulle versioni vecchie, **LTS** · punteggio **OpenSSF Scorecard** e vulnerabilità note su **deps.dev** · test automatici in CI e coverage · **nessuna vulnerabilità nota importante** nella versione attuale (OpenChain Security Assurance Spec) |
| **4. Usabilità e sicurezza** | API **facile da usare in modo sicuro** (es. supporta le query parametrizzate) · API **stabile** (un'API instabile rende difficili gli aggiornamenti) · **default sicuri**: se il default o gli esempi base sono insicuri, **evitalo** · guida all'uso sicuro · istruzioni per **segnalare vulnerabilità** |
| **5. Adozione e licenza** | **Licenza chiara**, OSI se è OSS, compatibile con il tuo uso. Chi non chiarisce la licenza spesso trascura anche altre pratiche · c'è un nome simile **più popolare**? (typosquatting) · è **molto usato**? · è adatto al tuo problema? Evita l'**Hype Driven Development** |
| **6. Test pratici** | Provalo in un **ambiente isolato**: tenta di esfiltrare dati? · aggiunge dipendenze indirette inutili in produzione (es. dipendenze di dev o test)? |
| **7. Valutazione del codice** | Molti `TODO`? · **codice malevolo**? Controlla gli script di installazione, l'esfiltrazione da `~/.ssh` e dalle variabili d'ambiente, valori codificati o offuscati che vengono eseguiti, **i commit recenti** · prova in **sandbox** · ci sono segni di attenzione alla sicurezza (validazione dell'input, query parametrizzate)? · review di sicurezza esistenti (OpenSSF *Security Reviews*) · principali problemi segnalati dalla **static analysis** · i test passano? |

**Dove cercare le informazioni**: homepage e repo del progetto, package registry dell'ecosistema, **deps.dev**, metrics.openssf.org, **libraries.io**, OpenHub, **LFX**.

Altre guide: *Tidelift guide to choosing packages well*; *How to Evaluate OSS/FS Programs* (Wheeler).

### SBOM
- **SBOM** (*Software Bill of Materials*) = un **inventario annidato** dei componenti che formano un software.
- **Formati multi-ecosistema**: **SPDX**, **SWID**, **CycloneDX**.
- Aiuta a rispondere alle domande della tabella. **Fornisci anche tu un SBOM** a chi usa il tuo software.

> **Caso reale – `jeIlyfish` / `python3-dateutil` (PyPI, 2019)**
> - `jeIlyfish` (con la **I maiuscola** al posto della l) imitava `jellyfish` e **rubava chiavi SSH e GPG**. È rimasto online quasi **un anno**.
> - `python3-dateutil` imitava `dateutil` e caricava `jeIlyfish` come dipendenza.
> - PyPI li ha rimossi il giorno stesso della segnalazione.

---

## 3. Scaricare e installare in modo sicuro
### A. Il nome esatto (contro il typosquatting)
**Typosquatting** = un nome di pacchetto o dominio **quasi identico** a uno popolare, usato per distribuire malware. È la tecnica **più comune** dei pacchetti OSS malevoli (Ohm et al., 2020).
- **Caratteri che si confondono**: `-` e `_`, `1` e `l`, `0` e `O`, maiuscole e minuscole, caratteri **Unicode** identici all'ASCII (cirillico, greco).
- **Confronta la popolarità** (download): di solito il più scaricato è quello giusto. **Ignora i risultati sponsorizzati** dei motori di ricerca: gli attaccanti pagano per comparire.
- **Controlla la data di rilascio**: di solito quello più vecchio è quello giusto.

### B. Il modo giusto
1. Scarica dal **sito ufficiale** o da un **redistributore fidato** (repo della distro, registry standard del linguaggio).
2. **https**, non http.
3. Valuta di **scaricare e installare qualche giorno dopo**: se il sito era compromesso temporaneamente, nel frattempo se ne accorge qualcuno.
4. **Evita il pipe-to-shell** (`curl … | sh`):
   - non puoi rimandare l'installazione né ispezionare cosa esegui;
   - il server può **riconoscere** chi fa pipe-to-shell e colpire solo loro;
   - perdi la tracciabilità della versione.
   - Più accettabile in un ambiente **isolato e usa-e-getta** (es. un container della CI). *Risk management, non eliminazione totale del rischio.*
5. **Verifica le firme digitali** quando è pratico. Il problema è avere le chiavi pubbliche giuste (**key management**). **Sigstore** semplifica firma e verifica.
6. **Dipendenze scaricate a runtime** da siti esterni (JS, webfont): se il sito sparisce o smette di funzionare, il tuo sistema non è più disponibile. Valutane l'affidabilità e usa CDN note.

### C. Dependency confusion (substitution attack)
- **Quando succede**: il sistema prende le dipendenze da **più repository**, e nulla impone che il pacchetto `P` (interno, privato) venga preso dal repo giusto.
- **L'attacco**: si pubblica un `P` malevolo su un repo **pubblico**, spesso con un **numero di versione altissimo**. Sfruttato ampiamente dal 2021 (Alex Birsan ha colpito così Apple, Microsoft e altri).
- **Contromisure**:
  1. **Un solo feed** (un solo registry).
  2. **Controlled scopes**: per ogni pacchetto dichiari da dove va preso.
  3. **Feed con priorità**: quello più fidato prima; quelli meno fidati solo se il primo dice "non trovato", e **non sovrascrivono mai**.
  4. **Verifica lato client**: **version pinning** con **hash crittografico** e verifica di integrità rispetto al primo download.
- Dependency confusion = un caso di **CWE-427** *Uncontrolled Search Path Element*. Plugin, librerie e CDN non fidati = **OWASP A08:2021** *Software and Data Integrity Failures*.

---

## 4. Aggiornare il software riutilizzato
### Gestire i componenti
1. Usa **package manager, git, build tool, test automatici**: devi sapere **esattamente quali versioni** usi e poterle aggiornare in fretta.
2. Usa solo interfacce **documentate** ed evita quelle obsolete.
3. **Aspettati** di dover aggiornare (anche la piattaforma), magari d'urgenza.
4. **Niente fork locali** dell'OSS: integrare i fix futuri diventa sempre più difficile. Porta le tue modifiche **upstream**.
5. **Resta abbastanza aggiornato**: se sei troppo indietro, passare alla versione corretta diventa difficilissimo.
6. **Monitora** le vulnerabilità note delle versioni che usi (→ **SCA**, cap. 12).

> **Caso reale – Equifax (2017)**
> - **Apache Struts**: vulnerabilità critica corretta il **6 marzo 2017**. Equifax era stata avvisata da Apache, US-CERT e DHS.
> - Attacco il **13 maggio**, patch solo il **29 luglio**.
> - **~145,5 milioni** di americani coinvolti (circa il 44% della popolazione USA), con un rischio di **furto d'identità** che dura anni.
> → **Aggiornare in fretta è un requisito di sicurezza.**

### Aggiornare anche *come* usi i componenti
- **Evita o sostituisci le interfacce obsolete o deprecate**:
  - a volte sono deprecate proprio per motivi di sicurezza;
  - prima o poi vengono rimosse, e allora non puoi aggiornare in fretta.
- **Se sei tu a deprecare un'interfaccia**: prevedi un **lungo periodo di transizione** con vecchia e nuova insieme. Forzare un cambio rapido spinge gli utenti a **non aggiornare**.

---

## Quiz del corso (dal testo)

Prova a rispondere prima di aprire la soluzione.

<details><summary><b>3.1</b> Quali sono buoni segnali per la sicurezza di un componente? — (a) facile da usare in modo sicuro · (b) ha l'OpenSSF Best Practices badge · (c) più contributor attivi nell'ultimo anno · (d) <b>nessuna licenza</b></summary>
<b>(a) Vero, (b) Vero, (c) Vero, (d) Falso</b> — <i>Perché:</i> l'assenza di licenza è un segnale negativo</details>

<details><summary><b>3.2</b> Buoni modi di procurarsi software? — (a) ricontrollare il nome (<code>-</code>/<code>_</code>, <code>O</code>/<code>0</code>) · (b) https · (c) scaricare e installare qualche giorno dopo</summary>
<b>(a) Vero, (b) Vero, (c) Vero</b></details>

<details><summary><b>3.3</b> Il software riutilizzato è così pericoloso che conviene sempre riscriverlo?</summary>
<b>Falso</b> — <i>Perché:</i> anche scriverlo da sé è rischioso e chi l'ha scritto ha più esperienza: è risk management</details>

---

## Da ricordare
1. Il software è al **77-90% OSS**: la supply chain **è** la tua sicurezza. **Valuta anche le estensioni.**
2. **Checklist rapida per scegliere**:
   - serve davvero?
   - è autentico?
   - attivo negli ultimi 12 mesi?
   - più di un maintainer?
   - Best Practices badge o Scorecard (deps.dev)?
   - nessun CVE noto?
   - default sicuri?
   - licenza OSI chiara?
   - popolare, ma non per hype?
3. **SBOM**: SPDX, CycloneDX, SWID.
4. **Typosquatting**: controlla nome, popolarità e data; ignora gli annunci sponsorizzati. (`jeIlyfish`)
5. **Download**: fonte ufficiale, https, eventualmente installazione ritardata, **no `curl | sh`** (tranne in ambienti usa-e-getta), firme (**Sigstore**), attenzione alle dipendenze a runtime.
6. **Dependency confusion**: un solo feed, scope controllati, priorità dei feed, **pinning con hash**. (CWE-427, OWASP A08)
7. **Aggiorna**: versioni tracciate, niente fork locali (vai upstream), resta aggiornato, monitora con la **SCA**. (Equifax)
8. Evita le **API deprecate**; se deprechi tu, dai una lunga transizione.

## Domande di ripasso
<details><summary>Cos'è la dependency confusion e come la si previene?</summary>
Un attaccante pubblica su un repository pubblico un pacchetto con lo stesso nome di uno interno, spesso con versione più alta, e il sistema lo scarica. Si previene con un solo feed, scope controllati, priorità dei feed e version pinning con hash.</details>

<details><summary>Perché il pipe-to-shell (curl | sh) è rischioso?</summary>
Non puoi ispezionare né rimandare l'installazione, il server può colpire selettivamente chi lo usa e perdi la tracciabilità della versione. È accettabile solo in ambienti isolati e usa-e-getta.</details>

<details><summary>Perché non conviene mantenere un fork locale di una libreria OSS?</summary>
Perché integrare i fix di sicurezza delle versioni successive diventa sempre più difficile. Meglio portare le modifiche upstream.</details>

<details><summary>Quali segnali di manutenzione cercare in un progetto OSS?</summary>
Commit e release negli ultimi 12 mesi, più maintainer (meglio di organizzazioni diverse), versione stabile, fix tempestivi e possibilmente una versione LTS.</details>

<details><summary>Cosa insegna il caso Equifax?</summary>
Una patch disponibile e segnalata (Apache Struts, marzo 2017) non applicata per mesi ha portato al furto dei dati di circa 145 milioni di persone. Aggiornare rapidamente è un requisito di sicurezza.</details>

<details><summary>Quali sono le 7 aree della OpenSSF Concise Guide per valutare software open source?</summary>
1. valutazione iniziale (serve? è autentico?) · 2. manutenzione e sostenibilità · 3. pratiche di sicurezza · 4. usabilità e sicurezza · 5. adozione e licenza · 6. test pratici · 7. valutazione del codice.</details>

<details><summary>Scenario: una libreria ha un solo maintainer, l'ultimo commit è di 3 anni fa ed è alla versione 0.4. Cosa ne pensi?</summary>
Segnali negativi: un solo maintainer, nessuna attività negli ultimi 12 mesi, versione non stabile (<code>0.x</code>). Probabilmente non è mantenuta, quindi probabilmente è insicura: cerca un'alternativa.</details>

<details><summary>Una libreria ha esempi d'uso che costruiscono query SQL concatenando stringhe. Perché è un problema per la scelta?</summary>
I <b>default e gli esempi</b> insicuri portano gli utenti a usarla in modo insicuro. La guida dice di <b>evitare</b> componenti con default o esempi base insicuri; preferisci quelli con API facili da usare bene (es. query parametrizzate).</details>

<details><summary>Cos'è il typosquatting e quali tre controlli fai prima di installare un pacchetto?</summary>
Un nome quasi identico a quello di un pacchetto popolare, usato per distribuire malware. Controlli: <b>il nome esatto</b> (<code>-</code>/<code>_</code>, <code>1</code>/<code>l</code>, <code>0</code>/<code>O</code>, Unicode), <b>la popolarità</b> (download; ignora i risultati sponsorizzati), <b>la data</b> (di solito quello giusto è il più vecchio).</details>

<details><summary>Scenario: l'azienda usa un pacchetto interno <code>acme-utils</code> da un registry privato, ma la build guarda anche npm pubblico. Cosa può succedere e come ti difendi?</summary>
<b>Dependency confusion</b>: un attaccante pubblica <code>acme-utils</code> su npm con una versione altissima e la build lo scarica. Difese: un solo feed, scope controllati (es. <code>@acme/</code> dal registry privato), feed con priorità che non sovrascrivono, version pinning con hash.</details>

<details><summary>Perché può avere senso installare un aggiornamento qualche giorno dopo il rilascio?</summary>
Se il sito o il pacchetto è stato compromesso temporaneamente, nel frattempo qualcuno se ne accorge e lo segnala. È un compromesso con la necessità di applicare in fretta le patch di sicurezza.</details>

<details><summary>Qual è il problema principale nel verificare le firme digitali dei pacchetti e quale progetto lo semplifica?</summary>
Avere le <b>chiavi pubbliche giuste</b> (key management). <b>Sigstore</b> semplifica firma e verifica.</details>

<details><summary>Cos'è uno SBOM e quali formati esistono?</summary>
Software Bill of Materials: l'inventario annidato dei componenti di un software (nome, versione, origine, licenza). Formati: <b>SPDX</b>, <b>CycloneDX</b>, <b>SWID</b>.</details>

<details><summary>Il tuo sito carica una libreria JavaScript da un CDN di terzi a ogni visita. Quale rischio introduci?</summary>
Una <b>dipendenza a runtime</b>: se il sito esterno sparisce, va giù o viene compromesso, il tuo sito smette di funzionare o serve codice malevolo. Valuta l'affidabilità della fonte o ospita tu la libreria.</details>

<details><summary>Perché le estensioni (es. plugin WordPress) vanno valutate separatamente dal prodotto principale?</summary>
Perché la maggior parte delle vulnerabilità sta lì: nel 2021 solo lo <b>0,58%</b> di quelle di WordPress era nel core, e il 29% dei plugin con vulnerabilità critiche non ha ricevuto patch. Un core sicuro non rende sicure le estensioni.</details>

<details><summary>Stai deprecando un'API della tua libreria per motivi di sicurezza. Come lo fai?</summary>
Con un <b>lungo periodo di transizione</b> in cui vecchia e nuova API convivono. Un cambio forzato e rapido spinge gli utenti a non aggiornare, lasciandoli esposti.</details>

<details><summary>Quali due tipi di dipendenze superflue cerchi nei test pratici di un componente?</summary>
Dipendenze <b>indirette</b> inutili che finiscono in produzione, ad esempio dipendenze di sviluppo o di test. Ognuna allarga l'attack surface.</details>

## Collegamenti
- Software Composition Analysis (SCA) → [12](12-verification.md)
- Firme e hash crittografici → [14](14-cryptography.md)
- Ambienti di build e distribuzione → [15](15-other-topics.md)
