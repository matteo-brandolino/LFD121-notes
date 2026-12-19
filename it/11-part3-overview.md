# LFD121 – Capitolo 11. Part 3: Verification and More Specialized Topics
*Parte 3: Verifica e argomenti specialistici (panoramica)* · Lezione: **Part 3 Overview**

> Fonte: [OpenSSF – LFD121, "About this course (Part 3)"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md) (CC-BY 4.0). Riassunto e traduzione miei.

## ⚡ In breve
La Parte 3 spiega:
- come **verificare** la sicurezza del software: analisi statica e dinamica, e come inserirle nella pipeline **CI**;
- alcuni **argomenti specialistici**:
  - **threat modeling** con STRIDE;
  - **crittografia applicata**;
  - **gestione delle vulnerabilità**;
  - **deployment** e operations;
  - **assurance case** e **metodi formali**.

---

## 🎯 Obiettivi di apprendimento
1. **Verifica della sicurezza**: come esaminare il software, i principali tipi di tool e come usarli in CI:
   - **SAST** (*security code scanner*, analisi statica);
   - **SCA** (*software composition analysis*, analisi delle dipendenze);
   - **fuzzer**;
   - **web application scanner**.
2. **Threat modeling / attack modeling**: guardare il sistema dal punto di vista dell'attaccante e applicare un'analisi del design semplice chiamata **STRIDE**.
3. **Fielding (messa in campo)**:
   - deployment e operations sicuri;
   - gestione delle **segnalazioni di vulnerabilità**;
   - **aggiornamento rapido** dei componenti con vulnerabilità note.
4. **Assurance case e metodi formali**: le basi degli approcci che analizzano in modo più rigoroso e **giustificano** perché il software è sicuro.

## Capitoli della Parte 3
| Cap. | Titolo | Contenuto |
|---|---|---|
| [12](12-verification.md) | **Verification** | falsi positivi e negativi, revisione umana, SAST, SCA, test, coverage, fuzzing, web application scanner, pen test, OpenSSF badge |
| [13](13-threat-modeling.md) | **Threat Modeling** | modellare le minacce, approcci (focus su attaccante, asset o design), **STRIDE**, DFD |
| [14](14-cryptography.md) | **Cryptography** | cifratura simmetrica, hash, chiave pubblica, CSPRNG, archiviazione delle password, TLS |
| [15](15-other-topics.md) | **Other Topics** | vulnerability disclosure, assurance case, hardening della CI/CD, deployment, AI/ML, metodi formali, OWASP Top 10 e CWE Top 25 |

---

## 🔑 Da ricordare
- **Verificare = controllare che il software rispetti i requisiti**. Il test è solo uno dei modi.
- I tool vanno nella **CI**, ma *nessun tool trova tutto* (vedi [03](03-security-basics.md): *"a fool with a tool is still a fool"*).
- Il **threat modeling** porta in modo sistematico il punto di vista dell'attaccante nel design.
