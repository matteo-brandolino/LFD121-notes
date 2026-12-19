# LFD121 – Capitolo 16. Course Completion
*Completamento del corso: feedback, esame finale e ripasso generale* · Lezione: **Feedback · Final Exam**

> L'esame finale **non è incluso** nella versione libera del materiale OpenSSF: le regole qui sotto vanno completate con quanto indicato dalla piattaforma Linux Foundation.

## Feedback
<!-- note sul questionario di feedback -->

## Final Exam
### Istruzioni
<!-- regole dell'esame: numero di domande, punteggio minimo, tentativi, tempo -->
- Numero di domande: …
- Punteggio minimo: …
- Tentativi / tempo: …

### Strategia
- Le domande del corso sono spesso **"select the true statement(s)"**: valuta **ogni** affermazione da sola.
- Diffida degli **assoluti**: "sempre", "tutti", "elimina", "garantisce", "basta". Nel corso sono quasi sempre falsi:
  - *"lo SCA trova tutte le vulnerabilità"*, *"i metodi formali eliminano le assunzioni"*;
  - *"delegare l'autenticazione elimina ogni problema"*, *"fai sempre threat modeling"*.
- Rileggi le colonne **📝 Quiz del corso** e le sezioni **🔑 Da ricordare** di ogni capitolo.

---

## ⚡ Ripasso rapido (tutti i capitoli)

### Parte 1 – Requisiti, design, riuso
| Tema | Da sapere | Cap. |
|---|---|---|
| **CIA** | Confidenzialità, Integrità, Disponibilità (+ authn, authz, audit/non-repudiation) | [03](03-security-basics.md) |
| **Autenticazione** | fattori: qualcosa che *sai*, *hai*, *sei*; **MFA**, passkey | [03](03-security-basics.md) |
| **Controllo degli accessi** | DAC, MAC, RBAC | [03](03-security-basics.md) |
| **Rischio** | non esiste sicurezza perfetta; difesa in ampiezza (*defense-in-breadth*) su tutto il ciclo di vita | [03](03-security-basics.md) |
| **CVE vs CWE** | CVE = una vulnerabilità specifica; CWE = un *tipo* di debolezza | [03](03-security-basics.md) |
| **Saltzer & Schroeder** | least privilege, complete mediation, fail-safe defaults, economy of mechanism, open design, separation of privilege, least common mechanism, psychological acceptability | [04](04-secure-design-principles.md) |
| **Trust boundary** | dove cambia il livello di fiducia: validare e autorizzare qui | [04](04-secure-design-principles.md) |
| **TOCTOU** | race tra controllo e uso | [04](04-secure-design-principles.md) |
| **Riuso** | valuta l'OSS (manutenzione, badge, Scorecard); SBOM; typosquatting; dependency confusion; **aggiorna presto** (Equifax) | [05](05-reusing-external-software.md) |

### Parte 2 – Implementazione
| Tema | Da sapere | Cap. |
|---|---|---|
| **Validazione** | ⭐ **allowlist**, non denylist; validare all'ingresso della trust boundary; regex **ancorate** (`\A…\z`); ReDoS; niente deserializzazione di dati non fidati; XXE | [07](07-input-validation.md) |
| **Authn e authz web** | OIDC, WebAuthn, OAuth con PKCE; autorizzare ogni richiesta; rate limiting | [07](07-input-validation.md) |
| **Memory safety** | out-of-bounds, use-after-free, double free, UB, integer overflow; usa linguaggi memory safe o hardening (ASan, flag del compilatore) | [08](08-processing-data-securely.md) |
| **Credenziali** | mai credenziali di default o hardcoded | [08](08-processing-data-securely.md) |
| **Injection** | ⭐ **query parametrizzate**; evitare la shell; path traversal; link simbolici | [09](09-calling-other-programs.md) |
| **Errori e log** | gestire ogni errore (goto fail); log utili senza segreti | [09](09-calling-other-programs.md) |
| **XSS** | **escaping contestuale** e template con auto-escape; **CSP** | [10](10-sending-output.md) |
| **Web** | cookie `Secure`, `HttpOnly`, `SameSite`; CSRF token; HSTS; open redirect; SSRF; CORS | [10](10-sending-output.md) |
| **Output** | format string (Log4Shell); non rivelare informazioni (stack trace); side channel | [10](10-sending-output.md) |

### Parte 3 – Verifica e argomenti specialistici
| Tema | Da sapere | Cap. |
|---|---|---|
| **FP / FN** | compromesso; tool **in CI**; progetto vecchio → regole graduali, progetto nuovo → massima sensibilità | [12](12-verification.md) |
| **SAST / SCA** | nessun tool trova tutto; **decide l'attaccante** quando aggiornare | [12](12-verification.md) |
| **Test** | test **negativi**; coverage ≥90% statement / ≥80% branch | [12](12-verification.md) |
| **Fuzzing / WAS** | assert + ASan, coverage-guided (AFL, libFuzzer); OWASP ZAP in un ambiente di test | [12](12-verification.md) |
| **STRIDE** | Spoofing, Tampering, Repudiation, Info disclosure, DoS, Elevation of privilege; DFD | [13](13-threat-modeling.md) |
| **Crittografia** | non inventare né implementare; **AES-GCM**, mai ECB; SHA-2/3; X25519; **CSPRNG**; **Argon2id**; TLS con verifica del certificato; confronti a tempo costante; PQC | [14](14-cryptography.md) |
| **Disclosure** | `SECURITY.md`; coordinated disclosure con scadenza; TLP; CVE e CVSS; ringrazia chi segnala | [15](15-other-topics.md) |
| **Supply chain** | SLSA, build riproducibili (SolarWinds), firma offline, rilasci graduali (CrowdStrike) | [15](15-other-topics.md) |
| **Liste top** | OWASP Top 10 2021; CWE Top 25 2021 | [15](15-other-topics.md) |

### OWASP Top 10 (2021) – da sapere a memoria
1. Broken Access Control
2. Cryptographic Failures
3. Injection
4. Insecure Design
5. Security Misconfiguration
6. Vulnerable and Outdated Components
7. Identification and Authentication Failures
8. Software and Data Integrity Failures
9. Security Logging and Monitoring Failures
10. SSRF

### I casi reali del corso
| Caso | Lezione | Cap. |
|---|---|---|
| Equifax (Apache Struts) | aggiornare le dipendenze in fretta | [05](05-reusing-external-software.md) |
| Target | segmentazione, accessi dei fornitori | [07](07-input-validation.md) |
| Heartbleed | lettura fuori dai limiti (memory safety) | [08](08-processing-data-securely.md) |
| Apple goto fail | gestione degli errori, coverage | [09](09-calling-other-programs.md), [12](12-verification.md) |
| Log4Shell | interpolare dati non fidati | [10](10-sending-output.md) |
| Debian OpenSSL | RNG rotto: chiavi prevedibili | [14](14-cryptography.md) |
| Ashley Madison | MD5 accanto a bcrypt | [14](14-cryptography.md) |
| SolarWinds | sistema di build compromesso | [15](15-other-topics.md) |
| CrowdStrike | nessun test end-to-end né rilascio graduale | [15](15-other-topics.md) |

---

## Dopo il corso
- **LFD125** – Security for Software Development Managers.
- **LFEL1012** – Secure AI/ML-Driven Software Development.
- Risorse: [OpenSSF Concise Guides](https://best.openssf.org/), [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/), [OpenSSF Best Practices Badge](https://www.bestpractices.dev/).
