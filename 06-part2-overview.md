# LFD121 – Capitolo 06. Part 2: Implementation
*Parte 2: Implementazione (panoramica)* · Lezione: **Part 2 Overview**

> Fonte: [OpenSSF – LFD121, "Basics of Implementation" e "About this course (Part 2)"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#implementation-overview) (CC-BY 4.0). Riassunto e traduzione miei.

## ⚡ In breve
- Requisiti e design buoni non salvano un'**implementazione cattiva**: *"if your implementation is bad, the software is bad!"*
- **Modello astratto di un programma**: **input → elaborazione → chiamate ad altri programmi → output**. La Parte 2 segue esattamente questo schema.
- **Buona notizia**: quasi tutti gli errori che causano vulnerabilità ricadono in **poche categorie**. Se le conosci, sai cercarle e mitigarle, **elimini la grande maggioranza delle vulnerabilità**.
- Riferimenti ricorrenti: **OWASP Top 10** (web app) e **CWE Top 25** (software in generale).

---

## Modello astratto di un programma
```
            ┌─────────────────────────────┐
  INPUT ──▶ │  validazione → elaborazione │ ──▶ OUTPUT
            │            │  ▲             │
            └────────────┼──┼─────────────┘
                         ▼  │
                  ALTRI PROGRAMMI
       (le chiamate sono output verso di loro
        e le risposte sono input da loro)
```
- Quasi tutti i programmi **ricevono input** (da validare), **elaborano dati**, a volte **chiamano altri programmi** e infine **producono output**.
- Chiamare un altro programma crea, in sostanza, **output verso di lui** e **input da lui**.
- Alcune vulnerabilità comuni sono problemi di **design**, ma la maggior parte sono di **implementazione**.

## Capitoli della Parte 2
| Cap. | Titolo | Contenuto |
|---|---|---|
| [07](07-input-validation.md) | **Input Validation** | **allowlist e non denylist**, numeri e testo, regex e ReDoS, deserializzazione, formati dati, attack surface, authn/authz, variabili d'ambiente, disponibilità |
| [08](08-processing-data-securely.md) | **Processing Data Securely** | dati non fidati, credenziali hardcoded, conversioni, **memory safety** (buffer overflow, use-after-free), undefined behavior, integer overflow |
| [09](09-calling-other-programs.md) | **Calling Other Programs** | **SQL injection** e query parametrizzate, OS command injection, path traversal, gestione degli errori, logging, DoS |
| [10](10-sending-output.md) | **Sending Output** | **XSS**, CSP, header HTTP, cookie, CSRF, open redirect, SSRF, CORS, information exposure, side channel |

## 🎯 Obiettivi della Parte 2
Implementare software molto più sicuro:
- **validare l'input**;
- **elaborare i dati** in modo sicuro;
- **chiamare altri programmi** in modo sicuro;
- **produrre output** in modo sicuro;
- inoltre: basi di crittografia e **gestione degli errori**.

---

## 🔑 Da ricordare
- **Input → Processing → Calling out → Output**: lo schema mentale di tutta la Parte 2.
- Dire "scrivi codice sicuro" non serve; conoscere le **categorie comuni** di vulnerabilità sì: riduce i bug di **ordini di grandezza**.
- 🔔 Nel testo segnala le vulnerabilità presenti in OWASP Top 10 e/o CWE Top 25.
