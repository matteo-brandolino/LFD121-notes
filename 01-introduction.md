# LFD121 – Capitolo 01. Introduction
*Introduzione al corso, Linux Foundation e OpenSSF* · Lezione: **Course Information**

> Fonti: pagina "Course Information" della piattaforma LF; [OpenSSF – LFD121, sezione "Course Introduction"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#course-introduction) (CC-BY 4.0). Riassunto e traduzione miei.

## ⚡ In breve
- **LFD121 – Developing Secure Software** (prima *Secure Software Development Fundamentals*) è un corso **gratuito** dell'**OpenSSF**. L'autore è **David A. Wheeler** (Linux Foundation).
- **Tre parti, ~14-18 ore in totale**:
  1. Requisiti, design e riuso
  2. Implementazione
  3. Verifica e argomenti specialistici
- **Obiettivo**: software **difficile da attaccare**, che **limita i danni** se viene violato e che si **ripara in fretta**.
- È **pratico** e **indipendente dal linguaggio**, adatto all'open source e a organizzazioni di ogni dimensione.
- Il testo è **CC-BY 4.0**, gli esami no. Per il **certificato** e il **badge** digitale bisogna superare il **final exam**.

---

## 1. Il corso
### Struttura e durata
| Parte | Contenuto | Durata (solo corso / totale con test e link) |
|---|---|---|
| **I** – Requirements, Design, Reuse | basi di sicurezza, requisiti, design, riuso (supply chain) | ~2-4 h / ~4-5 h |
| **II** – Implementation | input validation, elaborazione dei dati, chiamate ad altri programmi, output, gestione degli errori | ~4-6 h / ~5-7 h |
| **III** – Verification & Specialized Topics | verifica (SAST, SCA, fuzzing, scanner), threat modeling (STRIDE), crittografia, deployment, gestione delle vulnerabilità, assurance case, metodi formali | ~3-5 h / ~5-6 h |

### Perché è importante il software sicuro
Il software insicuro può:
- **perdere confidenzialità**: rivelare informazioni private;
- **perdere integrità**: perdere o corrompere dati;
- **perdere disponibilità**: interrompere il servizio.

Ognuna di queste perdite causa danni **reali**: soldi, tempo, fiducia, perfino vite. Eppure agli sviluppatori spesso nessuno insegna a scrivere software sicuro.

> 📌 **Definizione di "secure software" nel corso**
> 1. molto più **difficile da sfruttare** per un attaccante;
> 2. **limita i danni** se l'attacco riesce;
> 3. le vulnerabilità si **correggono** e si **recupera** in tempi brevi.

### Caratteristiche del corso
- **Quiz** lungo il percorso, per fissare i concetti.
- **Gratis** e con **contenuto aperto** (CC-BY 4.0).
- **Certificato e badge digitale** dopo il final exam sulla piattaforma LF.
- **Accessibile**.
- Pensato anche per l'**open source**.
- **Indipendente** dalla dimensione dell'organizzazione e dal **linguaggio** (gli esempi sono in vari linguaggi).
- **Pratico**: spiega *cosa fare*, più che la teoria.
- Le knowledge check sono **automatiche**, di solito 1-2 domande a risposta multipla con le risposte in ordine casuale.

### Alternative citate dal corso
- **Security Engineering** (Ross Anderson): visione di sistema, ma pochi dettagli di implementazione.
- **SAFECode training**: buoni video, ma spesso su un solo tema o linguaggio.
- **OWASP Security Knowledge Framework (SKF)**: checklist (ASVS/MASVS) e laboratori pratici (es. Juice Shop).

---

## 2. Linux Foundation (LF)
- **Cos'è**: il punto di riferimento mondiale per la collaborazione open source su software, hardware, standard e dati.
- **Progetti principali**: Linux, Kubernetes, Node.js, ONAP, PyTorch, RISC-V, SPDX, OpenChain.
- **Obiettivo**: creare modelli di **collaborazione aperta sostenibili**.
- "Linux" è un marchio registrato di **Linus Torvalds**, non della LF.

## 3. Open Source Security Foundation (OpenSSF)
- **Cos'è**: un'iniziativa **cross-industry** della LF per la **sicurezza dell'open source**.
- **Approccio**: collaborazione, lavoro **upstream** (direttamente nei progetti d'origine) e con le community esistenti.
- **Ha prodotto questo corso**, tramite il *Best Practices Working Group*.
- **Progetti da conoscere**:
  | Progetto | Cosa fa |
  |---|---|
  | **Allstar** | applica le policy di sicurezza ai repository GitHub |
  | **OpenSSF Scorecard** | valuta le pratiche di sicurezza di un progetto |
  | **SBOMit** | SBOM (*Software Bill of Materials*) |
  | **Sigstore** | firma e verifica degli artefatti software |
  > Le descrizioni in tabella sono un'aggiunta mia.

## 4. Eventi ed Education della LF
- **Eventi**: oltre **85.000** partecipanti l'anno. Servono per networking, visibilità, condividere conoscenze e scoprire presto i trend.
- **Education**: corsi per tutti i livelli, tenuti da istruttori esperti, e **certificazioni verificabili** da mostrare ai datori di lavoro.

---

## 🔑 Da ricordare
1. **LFD121** = corso OpenSSF/LF, autore **David A. Wheeler**, 3 parti, ~14-18 h.
2. **Secure software** = difficile da sfruttare + limita i danni + si ripara in fretta.
3. Il software insicuro fa perdere **C**onfidenzialità, **I**ntegrità, **A**vailability (vedi [03](03-security-basics.md)).
4. **OpenSSF** = la sicurezza dell'open source nella LF; progetti: **Allstar, Scorecard, SBOMit, Sigstore**.
5. Testo **CC-BY 4.0**; certificato e badge dopo il final exam.

## 🧠 Domande di ripasso
<details><summary>Quali sono le tre caratteristiche del "secure software" secondo il corso?</summary>
È difficile da sfruttare, limita i danni se viene violato, permette di correggere le vulnerabilità e recuperare rapidamente.</details>

<details><summary>Che cos'è l'OpenSSF e che rapporto ha con questo corso?</summary>
È l'iniziativa della Linux Foundation per la sicurezza dell'open source. Il corso è stato sviluppato dal suo Best Practices Working Group.</details>

<details><summary>Quali sono le tre parti del corso?</summary>
I – Requirements, Design, Reuse · II – Implementation · III – Verification and More Specialized Topics.</details>
