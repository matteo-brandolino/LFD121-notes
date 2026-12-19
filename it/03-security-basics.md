# LFD121 – Capitolo 03. Security Basics
*Basi della sicurezza* · Parte 1 – Requisiti, design e riuso · Lezione: **Security Fundamentals**

> Fonte: [OpenSSF – LFD121, sezione "Security Basics"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#security-basics) (CC-BY 4.0). Riassunto e traduzione miei.

## 🎯 Obiettivi
1. Spiegare cosa significa **sicurezza** e i tipi comuni di **requisiti di sicurezza**.
2. Capire cos'è la **privacy**, perché conta e quali requisiti comporta.
3. Saper fare **risk management**.
4. Capire la **defense-in-breadth** nei processi di sviluppo.
5. Capire **Protect, Detect, Respond**.
6. Conoscere le basi della **gestione delle vulnerabilità** (CVE, CWE, top list).

## ⚡ In breve
- Sicurezza = **CIA**: *Confidentiality* (niente letture non autorizzate), *Integrity* (niente modifiche non autorizzate), *Availability* (continua a funzionare sotto attacco).
- Si regge su **I&A, Authorization, Auditing**. **Autenticazione ≠ autorizzazione.**
- **Privacy** = proteggere i dati personali dagli abusi. La strategia migliore è **non raccoglierli**; il riferimento normativo è il **GDPR**.
- Il rischio zero non esiste: si **gestisce** il rischio (likelihood × severity), scegliendo tra **accept / avoid / transfer / control**.
- La sicurezza è **un processo, non un prodotto**. Le checklist aiutano, ma *"there is no substitute for thinking"*.
- Gli strumenti in CI servono ma **non bastano** (*"a fool with a tool is still a fool"*).
- Servono **Protect + Detect + Respond**, tutti e tre.
- **CVE** = una vulnerabilità *specifica*; **CWE** = un *tipo* di vulnerabilità. Le top list (OWASP Top 10, CWE Top 25) coprono il 90-99% dei casi.

---

## 1. Cosa significa "sicurezza"

### Triade CIA (+ non-repudiation)
| Obiettivo | Slogan | Significato |
|---|---|---|
| **Confidentiality** | "No unauthorized read" | si legge solo ciò che si è autorizzati a leggere |
| **Integrity** | "No unauthorized modification" | si modifica (aggiunta, modifica, cancellazione) solo ciò che si è autorizzati a modificare |
| **Availability** | "Keeps working in presence of attack" | il sistema resta disponibile anche sotto attacco (un attacco **DoS** mira proprio a questo) |
| **Non-repudiation** / *accountability* | "Prove someone did something" | poter **dimostrare** più tardi che qualcuno ha fatto un'azione, anche se lo nega |

### Meccanismi di supporto
- **Identification & Authentication (I&A)**: l'utente dichiara chi è (username/email) e lo **dimostra** (password, passkey, token). Di solito avviene al login.
- **Authorization**: decidere se l'utente **può** fare una cosa. È fondamentale per confidenzialità e integrità.
  > ⚠️ **Authentication ≠ Authorization**: posso sapere benissimo chi sei e comunque non permetterti di fare una cosa.
- **Auditing** (logging): registrare gli eventi importanti (login, logout, modifiche) per rilevare gli attacchi e recuperare. È essenziale per la non-repudiation.

### Autenticazione: i fattori
| Fattore | Esempi |
|---|---|
| Something you **know** | password, PIN |
| Something you **have** | token hardware |
| Something you **are** | impronta, volto, iride |
| *Somewhere you are* | IP, geolocalizzazione |
| *Something you do* | profilazione comportamentale, dinamica di tastiera e mouse |

- **MFA** = almeno **due fattori *diversi***. ⚠️ Password + PIN **non** è MFA (sono entrambi "know").
- **Passkey**: di solito sono MFA (il dispositivo, più password o biometria per sbloccarla). Ne esistono tre tipi:
  - *single-device*: molto sicure, ma si perdono con il dispositivo;
  - *single-ecosystem*: comode, ma con rischio di **vendor lock-in**;
  - *portable*: in un password manager, esportabili da un ecosistema all'altro.
- **SSO** (*single sign-on*): un solo login per più sistemi collegati. L'autenticazione deve essere **facile**.

### Autorizzazione: modelli di access control
Una richiesta si legge come una frase: **SUBJECT – OPERATION – OBJECT** (es. "utente X – legge – file Y"). L'insieme delle operazioni consentite sono i **privilegi** (*access rights*).

| Modello | Come funziona | Pro / Contro |
|---|---|---|
| **DAC** – Discretionary | decide il **proprietario** dell'oggetto (di solito chi l'ha creato) | il più comune e semplice; vulnerabile a utenti malevoli o ingannati |
| **MAC** – Mandatory | **etichette** di sicurezza (es. "Secret") su soggetti e oggetti | difficile far trapelare dati (usato in ambito governativo e militare); costoso da amministrare |
| **RBAC** – Role-Based | permessi assegnati al **ruolo**, non alla persona | ottimo se i ruoli sono chiari, debole se non lo sono |

---

## 2. Requisiti di sicurezza
- **Requisito** = ciò che il prodotto deve fare o essere. Comprende: **leggi e regolamenti**, **policy di sicurezza dell'organizzazione**, esigenze di utenti e clienti.
- **Leggi da conoscere**: **EU CRA** (*Cyber Resilience Act*, riguarda quasi tutto il software distribuito commercialmente nell'UE), **GDPR**, **HIPAA** (sanità, USA).
- **Le policy organizzative** coprono di solito: classificazione dei dati (pubblici, interni, riservati, PII), controllo degli accessi, incident response, standard crittografici ammessi.
- I requisiti possono vivere nell'issue tracker, ma conviene **scrivere in un unico posto i requisiti di sicurezza di alto livello**.

### Come ricavarli: passa in rassegna ogni obiettivo
1. **Confidentiality**: quali dati non devono uscire? Chi li può vedere? *Posso evitare di averli?* Le password vanno salvate con algoritmi dedicati (es. **Argon2id**).
2. **Integrity**: chi può modificare cosa?
3. **Availability**: quanto è grave un'interruzione? Contro un **DDoS** ben finanziato non si vince in assoluto. Allora:
   - non essere *facile* da abbattere con input semplici;
   - poter **scalare** rapidamente;
   - **recuperare** in fretta quando l'attacco finisce;
   - fare **backup**, anche in *cold storage*.
4. **Non-repudiation**: ci sono azioni che dovrò poter dimostrare?
5. **I&A**: come si autenticano gli utenti? Supportare la **2FA** (direttamente o tramite un servizio esterno).
6. **Authorization**: chi può fare cosa? Ragiona anche per **ruoli**.
7. **Auditing**: cosa registrare? Almeno login, logout, creazione ed eliminazione di account. Per ogni evento: **quando, cosa, quale componente, chi**.

### Consigli utili
- **Abuse case / misuse case**: l'opposto dello *use case*. Descrive le interazioni pensate per **fare danni** e come il sistema deve contrastarle. Aiuta a *pensare come un attaccante*.
- **Modello dell'attaccante del corso**: attaccanti con risorse **limitate** e attacchi poco mirati, come quelli che affronta un tipico sito commerciale (non uno stato nazionale).
- **Hacker ≠ attacker**: un hacker è chi ama capire a fondo i sistemi (RFC 1983). Il corso parla di *attaccanti*.
- **Common Criteria (CC), parte 2**: un catalogo gratuito di requisiti funzionali di sicurezza da cui prendere idee.
- **Guarda i software simili**: se hanno certe funzioni di sicurezza, c'è un motivo.

### Trust vs Trustworthy (NIST 800-160)
- **Trust** = *credere* che un'entità soddisfi le aspettative. Si può dare fiducia anche a chi non la merita.
- **Trustworthy** = esistono **prove sufficienti** che l'entità sia affidabile.
- **Untrusted user** = un utente di cui non ti fidi del tutto. I suoi dati vanno trattati con cautela, perché **potrebbe essere un attaccante**.

---

## 3. Privacy
- **Definizione (IAPP)**: *"the right to be let alone"*; la privacy dell'informazione è il diritto di controllare come i propri dati vengono raccolti e usati.
- **Privacy ≠ sicurezza**: la privacy riguarda l'**uso e la governance dei dati personali**.
- **Perché conta** (Greenwald, *"Why privacy matters"*): chi si sa osservato diventa conformista; la sorveglianza di massa è una *"prigione nella mente"*.

### Requisiti di privacy
1. **Non raccogliere dati personali** se non servono: non puoi divulgare ciò che non hai. È l'approccio migliore.
2. Se servono, **minimizzali**.
3. **PII** (*Personally Identifiable Information*) = qualsiasi dato che identifica, contatta o localizza una persona, anche combinato con altri dati.

### Leggi
- **ONU, art. 17 del Patto sui diritti civili e politici (1966)**: protegge la privacy.
- **USA**: nessuna legge complessiva, ma leggi di settore:
  - FERPA (istruzione), HIPAA (sanità), COPPA (minori), FACTA (dati finanziari);
  - Privacy Act 1974 (agenzie federali);
  - California: OPPA (obbligo di privacy policy) e CCPA (diritto di sapere e di opporsi alla vendita dei dati).

### GDPR ⭐
- **Ambito**: protegge i dati delle persone **che si trovano nell'UE**, anche se il trattamento avviene fuori dall'UE e anche se non sono cittadini europei.
- **Sanzioni**: fino a **20 milioni di €** o il **4% del fatturato annuo mondiale**, *il più alto dei due*.
- **Dato personale**: qualsiasi informazione su una persona identificata o identificabile, anche indirettamente o collegando più dati.
- **Dati sensibili** (con restrizioni maggiori): origine etnica, opinioni politiche, religione, appartenenza sindacale, dati genetici, biometrici, sulla salute, sulla vita o l'orientamento sessuale.
- **Trattamento** = qualsiasi operazione sui dati: raccolta, conservazione, visualizzazione, invio, cancellazione.
- **Controller** = decide scopi e mezzi del trattamento. **Processor** = tratta i dati per conto del controller.

**I 7 principi**
1. Liceità, correttezza e trasparenza
2. Limitazione della finalità
3. **Minimizzazione** dei dati
4. Esattezza
5. Limitazione della conservazione
6. Integrità e riservatezza
7. **Accountability** (il controller deve *dimostrare* di rispettare i principi)

**Diritti dell'interessato**
| Diritto | Art. |
|---|---|
| Accesso | 15 |
| Rettifica | 16 |
| Cancellazione ("diritto all'oblio") | 17 |
| Limitazione del trattamento | 18 |
| Portabilità | 20 |
| Opposizione (es. marketing, profilazione) | 21 |

**Basi giuridiche** (ne serve almeno una): obbligo di legge, contratto *con l'interessato*, legittimo interesse, **consenso**.

**Un consenso valido è:**
- *specifico* e *informato*;
- dato con un'**azione affermativa chiara**. ⚠️ Una checkbox già spuntata **non vale**;
- **revocabile** in qualsiasi momento.

**Profilazione** = valutare una persona con trattamenti automatici. Richiede di solito consenso esplicito, quindi revocabile.

### Tecniche di protezione
| Tecnica | Reversibile? | Note |
|---|---|---|
| **Anonimizzazione** | ❌ no | i dati non identificano più nessuno; spesso non sono più "dati personali". Usala per i dataset di test |
| **Pseudonimizzazione** | ✅ sì (con la chiave o la tabella di mappatura) | utile per gli analytics: correli le azioni senza conoscere l'identità |

- **Telemetria** ("phone home"): delicata. Gli utenti devono sapere **quali dati vanno a chi** e poterlo controllare.
- **Procedure di trattamento dei dati sensibili**: documenta inventario dei dati, base giuridica, chi accede e come, conservazione e cancellazione. Rivedile periodicamente.

---

## 4. Risk management
> **Rischio** = un *problema potenziale*. Gestiscilo **prima** che diventi un problema.

- 🚩 **Se il tuo software viene usato, *aspettati* che qualcuno provi ad attaccarlo.** Non puoi impedire i tentativi; puoi renderli difficili e ridurne l'impatto.
- **Definizione (Hubbard)**: identificazione, valutazione e prioritizzazione dei rischi, poi uso coordinato ed economico delle risorse per ridurne probabilità e impatto.
- Progettare pensando ai rischi costa **molto meno** che correggere dopo.

### Il processo (US DoD)
1. **Planning**: decidere il processo di gestione del rischio.
2. **Identification**: cosa *potrebbe* andare storto? Guarda i progetti simili e **scrivi la lista**.
3. **Analysis**: **likelihood** (probabilità) e **severity** (gravità).
4. **Handling**: quattro opzioni.
   | Opzione | Cosa significa | Esempio |
   |---|---|---|
   | **Acceptance (& Monitoring)** | accetti il rischio, lo monitori e lo comunichi | rischio basso |
   | **Avoidance** | lo elimini (probabilità zero) | non raccogliere un dato; un linguaggio in cui quella classe di bug non esiste |
   | **Transfer** | lo sposti su altri | un'assicurazione; usare un sistema I&A esistente invece di farne uno |
   | **Control** | lo riduci a un livello accettabile | formazione sugli errori comuni, secure design, linguaggi e API sicuri, tool e review, **hardening** |
5. **Monitoring**: nel tempo i rischi vanno "bruciati" (*burn down*).

### Mentalità
- **Security mindset** (Schneier, la storia delle formiche spedite per posta): vedere il mondo pensando a come potrebbe essere abusato. Si può allenare con checklist e un po' di **sana paranoia**: *"paranoia is a virtue"*.
- **"Security is a process, not a product"**: il mondo, le librerie, le leggi e le vulnerabilità cambiano. Non è "fire and forget".
- **Le checklist non sono la sicurezza**: sono un aiuto, non l'obiettivo. **_There is no substitute for thinking._**

---

## 5. Processi di sviluppo e defense-in-breadth
**Defense-in-breadth** = considerare la sicurezza **in ogni processo**, per tutto lo sviluppo e il deployment.

| Processo | Attenzione alla sicurezza |
|---|---|
| Requisiti | quali requisiti di sicurezza (es. dati confidenziali)? |
| Design architetturale | principi di secure design (cap. 04) |
| Scelta dei componenti riusabili | le loro vulnerabilità diventano tue: **supply chain** (cap. 05) |
| Implementazione | la maggior parte delle vulnerabilità sono di tipi noti (cap. 07-10) |
| Verifica | test e analizzatori prima che arrivino gli attaccanti (cap. 12) |
| Deployment | versione corretta, **sicuro per default**, facile da gestire in modo sicuro |

- ❌ **Waterfall** (tutti i requisiti, poi tutto il design, poi tutto il codice): molto rischioso (Royce, 1970). ❌ Neanche integrare i componenti solo alla fine.
- ✅ I processi vanno in **parallelo**, con feedback continuo (Agile, incrementale, …).
- **CI** = integrare spesso, con una **pipeline** che compila e testa a ogni merge.
- **Termini da conoscere**:
  - **Continuous Delivery (CDE)**: sempre pronto per la produzione; il rilascio può richiedere un'approvazione.
  - **Continuous Deployment (CD)**: il deploy in produzione è automatico.
  - **DevOps**: Dev e Ops collaborano.
  - **DevSecOps**: DevOps con la sicurezza integrata.
  - **GitOps**: un repo Git come *single source of truth* dell'infrastruttura dichiarativa.
- Metti i **tool di sicurezza nella pipeline CI**; quelli lenti possono fare da *gate* per il CDE. **Ma da soli non bastano**:
  - non conoscono i requisiti (es. cosa è confidenziale);
  - non trovano né correggono i problemi di design;
  - perdono molte vulnerabilità;
  - i loro risultati hanno senso solo se conosci la sicurezza.
- **Miglioramento continuo**: riporta le lezioni di audit, bug report e *near miss* in requisiti, design, codice e test.

---

## 6. Protect, Detect, Respond
**NIST Cybersecurity Framework**, 5 funzioni: **Identify, Protect, Detect, Respond, Recover**. In forma ridotta diventano tre: **Protect** (comprende Identify), **Detect**, **Respond** (comprende Recover).

- **Nessuna basta da sola**:
  - solo Protect → chi supera le difese fa ciò che vuole;
  - solo Detect/Respond → passi il tempo a spegnere incendi e nessuno si fida;
  - Respond senza Detect → non sai *quando* intervenire.
- Prevenire costa meno (*"an ounce of prevention…"*). Almeno **logging** (per rilevare) e **backup** (per recuperare).
- **Sii proattivo**:
  - **threat hunting** (cercare attività sospette sfuggite alle difese);
  - miglioramento continuo;
  - restare aggiornati sulle tecniche degli attaccanti.

---

## 7. Vulnerabilità
- **Vulnerabilità** = mancato rispetto di un requisito di sicurezza. Può anche essere **intenzionale**: **backdoor** (accesso non autorizzato) o **logic bomb** (codice malevolo che scatta a certe condizioni).
- **Timed coordinated disclosure**:
  - chi trova la falla la segnala **privatamente** al fornitore;
  - il fornitore ha un **embargo** (di solito **14-90 giorni**) per correggerla;
  - poi la falla viene **resa pubblica**, anche se non è stata corretta.
- Preparati **in anticipo**: un canale per ricevere le segnalazioni, discussione privata, fix rapidi (cap. 15).

### CVE
- **CVE** (*Common Vulnerabilities and Exposures*) = un dizionario globale di vulnerabilità **specifiche** rese pubbliche. Ogni voce ha ID, descrizione e almeno un riferimento pubblico.
- **Formato**: `CVE-anno-numero`. Es. **CVE-2014-0160 = Heartbleed** (OpenSSL).
- **Database**: **NVD** (US National Vulnerability Database).
- **Chi le assegna**: le **CNA** (*CVE Numbering Authority*). Il **CNA di ultima istanza** è **MITRE**; molti vendor (Microsoft, Red Hat) e CERT/CC sono CNA. Ogni CNA ha un blocco di numeri, quindi il numero **non** è un contatore annuale.
- ⚠️ **Non tutte le vulnerabilità hanno un CVE**:
  - qualcuno deve chiederlo;
  - si assegna solo a software **rilasciato pubblicamente**;
  - di solito non a software custom non distribuito né a servizi online.

### CWE e top list
- **CWE** (*Common Weakness Enumeration*) = un **tipo** di vulnerabilità (es. CWE-20).
  > 📌 **CVE = istanza specifica in un prodotto · CWE = categoria**
- **OWASP Top 10**: i rischi più critici per le **web app**. Ci sono anche Mobile Top 10 e IoT Top 10.
- **CWE Top 25**: le debolezze più diffuse e gravi, valide per qualsiasi software. Elenca anche oltre il 25° posto.
- Le top list cambiano **poco**: molte vulnerabilità sono le stesse dagli **anni '70** (Anderson, 1972) e dagli anni '90 per il web.
- 🔔 Nel corso questo simbolo indica una vulnerabilità presente in OWASP Top 10 e/o CWE Top 25.
- **Perché studiarle**:
  - coprono il **90-99%** delle vulnerabilità, quindi evitarle riduce i bug di almeno **un ordine di grandezza**;
  - allenano a vedere *anche le altre*.
  - ⚠️ Ma evitare gli errori comuni **non basta** da solo.

---

## 📝 Quiz del corso (dal testo)
| # | Domanda | Risposta | Perché |
|---|---|---|---|
| 1.1 | Abbina i termini | Confidentiality = letture autorizzate · Integrity = modifiche autorizzate · Availability = funziona sotto attacco · I&A = dichiara chi sei e dimostralo · Authorization = cosa puoi fare · Auditing = registra gli eventi | – |
| 1.2 | Un servizio online può faticare a restare disponibile contro un DDoS molto finanziato? | **Vero** | chi ha molte risorse può saturarlo; tu rendi l'attacco costoso (scalabilità, CDN, recupero rapido) |
| 1.3 | Affermazioni vere sulla privacy | **Vere**: il GDPR ha dati più sensibili con più restrizioni; si può chiedere la cancellazione. **False**: "negli USA non ci sono leggi sulla privacy" (ce ne sono di settore); "il GDPR non conta se tratti i dati fuori dall'UE"; "il consenso non si può revocare"; "basta una checkbox già spuntata" | – |
| 1.4 | Lo scopo è eliminare *tutti* i rischi? | **Falso** | si riducono probabilità e gravità a livelli accettabili |
| 1.5 | Prima tutti i requisiti, poi tutto il design, poi il codice? | **Falso** | è il waterfall: rischioso, perché il feedback cambia i requisiti |
| 1.6 | Basta aggiungere tool di sicurezza in CI? | **Falso** | servono, ma non correggono un cattivo design e perdono vulnerabilità |
| 1.7 | Serve solo protezione, o solo risposta? | **Servono protezione, rilevamento e risposta** | gli errori imprevisti capitano sempre; senza protezione si viene sommersi |
| 1.8 | Quale affermazione è vera? | **Evitare le vulnerabilità comuni non basta, ma aiuta molto** | non tutte le vulnerabilità hanno un CVE; i CVE li assegnano le CNA, non solo MITRE |

## ✅ Knowledge Check (piattaforma)
<!-- domande del quiz LF, risposta corretta e perché -->

---

## 🔑 Da ricordare
1. **CIA** + non-repudiation; supporti: **I&A, Authorization, Auditing**. **Authn ≠ Authz.**
2. **MFA** = fattori di *tipo* diverso (password + PIN non lo è).
3. **DAC** (decide il proprietario) · **MAC** (etichette) · **RBAC** (ruoli).
4. **Privacy**: non raccogliere → minimizzare. **GDPR**: vale per chi si trova nell'UE ovunque avvenga il trattamento; multe fino a 20 M€ / 4%; consenso specifico, attivo e revocabile.
5. **Anonimizzazione** irreversibile vs **pseudonimizzazione** reversibile.
6. **Rischio = likelihood × severity** → Accept / Avoid / Transfer / Control.
7. *Security is a process, not a product* · *No substitute for thinking* · *A fool with a tool is still a fool*.
8. **No waterfall**; tool di sicurezza in CI, ma non bastano.
9. **Protect + Detect + Respond**, tutti necessari.
10. **CVE** (istanza) vs **CWE** (tipo); coordinated disclosure con embargo di 14-90 giorni; **OWASP Top 10** e **CWE Top 25** coprono il 90-99%.

## 🧠 Domande di ripasso
<details><summary>Qual è la differenza tra autenticazione e autorizzazione?</summary>
L'autenticazione verifica <b>chi sei</b>; l'autorizzazione decide <b>cosa puoi fare</b>. Puoi essere autenticato ma non autorizzato.</details>

<details><summary>Password + domanda segreta è MFA?</summary>
No: sono entrambi "something you know". La MFA richiede fattori di tipo diverso.</details>

<details><summary>Quali sono le 4 opzioni per gestire un rischio? Fai un esempio di avoidance.</summary>
Acceptance, Avoidance, Transfer, Control. Avoidance: non raccogliere un dato personale, così non puoi perderlo.</details>

<details><summary>Perché non tutte le vulnerabilità hanno un CVE?</summary>
Il CVE va richiesto a una CNA e si assegna solo a software rilasciato pubblicamente, di solito non a servizi online o software custom.</details>

<details><summary>Quali sono i requisiti di un consenso valido secondo il GDPR?</summary>
Specifico, informato, dato con un'azione affermativa chiara (niente checkbox già spuntate), revocabile in qualsiasi momento.</details>

<details><summary>Cosa significa defense-in-breadth?</summary>
Considerare la sicurezza in ogni processo: requisiti, design, scelta dei componenti, codice, verifica, deployment.</details>

## 🔗 Collegamenti
- Principi di design (least privilege, complete mediation…) → [04](04-secure-design-principles.md)
- Supply chain → [05](05-reusing-external-software.md)
- Salvataggio delle password (Argon2id) → [14](14-cryptography.md)
- Ricevere e inviare segnalazioni di vulnerabilità, OWASP Top 10 / CWE Top 25 nel dettaglio → [15](15-other-topics.md)
