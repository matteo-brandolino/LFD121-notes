# LFD121 – Developing Secure Software · Appunti

Appunti di studio in italiano del corso **LFD121 – Developing Secure Software** (Linux Foundation / OpenSSF).

English version: [../en/README.md](../en/README.md) · [Home](../README.md)

## Indice

| # | Capitolo | Lezione | Stato |
|---|---|---|---|
| 01 | [Introduction](01-introduction.md) | Course Information | Completo |
| 02 | [Part 1: Requirements, Design, and Reuse](02-part1-overview.md) | Part 1 Overview | Completo |
| 03 | [Security Basics](03-security-basics.md) | Security Fundamentals + Knowledge Check | Completo |
| 04 | [Secure Design Principles](04-secure-design-principles.md) | Secure Design Basics + Knowledge Check | Completo |
| 05 | [Reusing External Software](05-reusing-external-software.md) | Using External Software Securely + Knowledge Check | Completo |
| 06 | [Part 2: Implementation](06-part2-overview.md) | Part 2 Overview | Completo |
| 07 | [Input Validation](07-input-validation.md) | Validating and Handling Input + Knowledge Check | Completo |
| 08 | [Processing Data Securely](08-processing-data-securely.md) | Secure Processing of Data + Knowledge Check | Completo |
| 09 | [Calling Other Programs](09-calling-other-programs.md) | Securely Calling Other Programs + Knowledge Check | Completo |
| 10 | [Sending Output](10-sending-output.md) | Sending Output Securely + Knowledge Check | Completo |
| 11 | [Part 3: Verification and More Specialized Topics](11-part3-overview.md) | Part 3 Overview | Completo |
| 12 | [Verification](12-verification.md) | Verify Software Security + Knowledge Check | Completo |
| 13 | [Threat Modeling](13-threat-modeling.md) | Security Threat Modeling + Knowledge Check | Completo |
| 14 | [Cryptography](14-cryptography.md) | Cryptography Fundamentals + Knowledge Check | Completo |
| 15 | [Other Topics](15-other-topics.md) | Supplementary Security Topics + Knowledge Check | Completo |
| 16 | [Course Completion](16-course-completion.md) | Feedback · Final Exam · **Ripasso generale** | Parziale (dettagli dell'esame da completare) |

## Struttura
- **Parte 1 – Requisiti, design e riuso**: capitoli 03–05
- **Parte 2 – Implementazione**: capitoli 07–10
- **Parte 3 – Verifica e argomenti specialistici**: capitoli 12–15

## Come sono organizzati i capitoli
Ogni capitolo segue lo stesso schema. Il testo serve da **manuale** da consultare; lo studio vero si fa con le **domande**.

| Sezione | A cosa serve |
|---|---|
| **Obiettivi** | cosa bisogna saper fare alla fine |
| **In breve** | il capitolo in 30 secondi |
| Sezioni numerate | il contenuto completo, con tabelle, riferimenti OWASP e CWE e casi reali |
| **Quiz del corso** | le domande presenti nel testo del corso; la risposta si apre con un clic |
| **Da ricordare** | la lista essenziale |
| **Domande di ripasso** | 14–20 domande per capitolo, molte su scenari e codice; la risposta si apre con un clic |
| **Collegamenti** | legami con gli altri capitoli |

## Metodo di studio
1. **Subito dopo la lezione**: leggi il capitolo, poi rispondi a quiz e domande **prima** di aprire le risposte.
2. **Nei giorni e mesi successivi**: ripassa con **Anki** (vedi sotto), che ripropone ogni domanda quando stai per dimenticarla. Quando sbagli, rileggi la sezione del capitolo.
3. **Prima dell'esame**: il [ripasso generale nel cap. 16](16-course-completion.md) e tutte le schede Anki in scadenza.

## Ripasso con Anki
Tutte le domande (quiz del corso e domande di ripasso, circa 260) sono esportate in [`../anki/lfd121-it.txt`](../anki/lfd121-it.txt).
1. Installa [Anki](https://apps.ankiweb.net/).
2. **File → Importa** e scegli `anki/lfd121-it.txt`: crea il mazzo "LFD121 (IT)" con un tag per capitolo (es. `lfd121::ch07`).
3. Studia qualche scheda al giorno: Anki decide gli intervalli.

Se modifichi le domande negli appunti, rigenera il file con `python3 scripts/anki_export.py` e reimportalo con l'opzione "Note esistenti: Aggiorna", così non perdi i progressi.

## Fonte e licenza
Il contenuto è un riassunto e una traduzione in italiano del materiale ufficiale del corso
[**OpenSSF – Secure Software Development Fundamentals**](https://github.com/ossf/secure-sw-dev-fundamentals)
(`docs/lfd121.md`, autore principale David A. Wheeler), rilasciato con licenza
[**CC BY 4.0**](https://creativecommons.org/licenses/by/4.0/).
Questi appunti sono quindi distribuiti anch'essi con licenza **CC BY 4.0**, con attribuzione all'OpenSSF.
