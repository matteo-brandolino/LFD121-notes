# LFD121 – Capitolo 02. Part 1: Requirements, Design, and Reuse
*Parte 1: Requisiti, design e riuso (panoramica)* · Lezione: **Part 1 Overview**

> Fonti: pagina "Part 1 Overview" della piattaforma LF; [OpenSSF – LFD121, "About this course (Part 1)"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md) (CC-BY 4.0). Riassunto e traduzione miei.

## ⚡ In breve
La Parte 1 copre tre temi:
- le **basi della sicurezza**;
- come **progettare** software sicuro;
- come **riutilizzare software esterno** in modo sicuro (open source compreso), cioè la **supply chain del software**.

> La sicurezza parte dai **requisiti** e dal **design**: non si aggiunge alla fine.

---

## Argomenti
- **Basi della sicurezza**: cosa significa davvero **risk management**.
- **Sicurezza nei requisiti**: quali requisiti di sicurezza considerare fin dall'inizio.
- **Secure design**: principi per **evitare i design sbagliati** e adottare quelli buoni.
- **Supply chain**: come **scegliere e procurarsi** in modo sicuro il software riutilizzato.

## 🎯 Obiettivi di apprendimento
1. **Basi della sicurezza**: risk management, triade **CIA**, requisiti.
2. **Principi di secure design**, ad esempio il **least privilege**, e come applicarli.
3. **Valutare la supply chain**:
   - come **scegliere i pacchetti** da riutilizzare;
   - come riutilizzarli per essere **avvisati in fretta** e **aggiornarli** quando serve.

## Capitoli della Parte 1
| Cap. | Titolo | Contenuto |
|---|---|---|
| [03](03-security-basics.md) | **Security Basics** | sicurezza e privacy, requisiti, risk management, processi, CVE e CWE |
| [04](04-secure-design-principles.md) | **Secure Design Principles** | least privilege, complete mediation, gli altri principi di Saltzer & Schroeder |
| [05](05-reusing-external-software.md) | **Reusing External Software** | selezione, download, installazione e aggiornamento dei componenti |

---

## 🔑 Da ricordare
- Concetti chiave della parte: **risk management**, **triade CIA**, **least privilege**, **complete mediation**, **input validation**.
- Le **dipendenze** fanno parte della tua superficie d'attacco: vanno **scelte bene** e **tenute aggiornate**.
