# LFD121 – Chapter 16. Course Completion
*Course completion: feedback, final exam and overall review* · Lesson: **Feedback · Final Exam**

> The final exam is **not included** in the free OpenSSF material: complete the rules below with what the Linux Foundation platform states.

## Feedback
<!-- notes on the feedback survey -->

## Final Exam
### Instructions
<!-- exam rules: number of questions, passing score, attempts, time -->
- Number of questions: …
- Passing score: …
- Attempts / time: …

### Strategy
- Course questions are often **"select the true statement(s)"**: evaluate **each** statement on its own.
- Distrust **absolutes**: "always", "all", "eliminates", "guarantees", "is enough". In the course they're almost always false:
  - *"SCA finds all vulnerabilities"*, *"formal methods eliminate assumptions"*;
  - *"delegating authentication eliminates every problem"*, *"always do threat modeling"*.
- Reread the **📝 Course quizzes** tables and the **🔑 Key takeaways** sections of every chapter.

---

## ⚡ Quick review (all chapters)

### Part 1 – Requirements, design, reuse
| Topic | What to know | Ch. |
|---|---|---|
| **CIA** | Confidentiality, Integrity, Availability (+ authn, authz, audit/non-repudiation) | [03](03-security-basics.md) |
| **Authentication** | factors: something you *know*, *have*, *are*; **MFA**, passkeys | [03](03-security-basics.md) |
| **Access control** | DAC, MAC, RBAC | [03](03-security-basics.md) |
| **Risk** | perfect security doesn't exist; defense-in-breadth across the whole life cycle | [03](03-security-basics.md) |
| **CVE vs CWE** | CVE = a specific vulnerability; CWE = a *kind* of weakness | [03](03-security-basics.md) |
| **Saltzer & Schroeder** | least privilege, complete mediation, fail-safe defaults, economy of mechanism, open design, separation of privilege, least common mechanism, psychological acceptability | [04](04-secure-design-principles.md) |
| **Trust boundary** | where the trust level changes: validate and authorize here | [04](04-secure-design-principles.md) |
| **TOCTOU** | race between check and use | [04](04-secure-design-principles.md) |
| **Reuse** | evaluate OSS (maintenance, badge, Scorecard); SBOM; typosquatting; dependency confusion; **update quickly** (Equifax) | [05](05-reusing-external-software.md) |

### Part 2 – Implementation
| Topic | What to know | Ch. |
|---|---|---|
| **Validation** | ⭐ **allowlist**, not denylist; validate at the trust boundary; **anchored** regexes (`\A…\z`); ReDoS; no deserialization of untrusted data; XXE | [07](07-input-validation.md) |
| **Web authn and authz** | OIDC, WebAuthn, OAuth with PKCE; authorize every request; rate limiting | [07](07-input-validation.md) |
| **Memory safety** | out-of-bounds, use-after-free, double free, UB, integer overflow; use memory-safe languages or hardening (ASan, compiler flags) | [08](08-processing-data-securely.md) |
| **Credentials** | never default or hardcoded credentials | [08](08-processing-data-securely.md) |
| **Injection** | ⭐ **parameterized queries**; avoid the shell; path traversal; symlinks | [09](09-calling-other-programs.md) |
| **Errors and logs** | handle every error (goto fail); useful logs without secrets | [09](09-calling-other-programs.md) |
| **XSS** | **contextual escaping** and auto-escaping templates; **CSP** | [10](10-sending-output.md) |
| **Web** | `Secure`, `HttpOnly`, `SameSite` cookies; CSRF tokens; HSTS; open redirect; SSRF; CORS | [10](10-sending-output.md) |
| **Output** | format strings (Log4Shell); don't reveal information (stack traces); side channels | [10](10-sending-output.md) |

### Part 3 – Verification and specialized topics
| Topic | What to know | Ch. |
|---|---|---|
| **FP / FN** | a trade-off; tools **in CI**; old project → gradual rules, new project → maximum sensitivity | [12](12-verification.md) |
| **SAST / SCA** | no tool finds everything; **the attacker decides** when to update | [12](12-verification.md) |
| **Testing** | **negative** tests; coverage ≥90% statement / ≥80% branch | [12](12-verification.md) |
| **Fuzzing / WAS** | asserts + ASan, coverage-guided (AFL, libFuzzer); OWASP ZAP in a test environment | [12](12-verification.md) |
| **STRIDE** | Spoofing, Tampering, Repudiation, Info disclosure, DoS, Elevation of privilege; DFD | [13](13-threat-modeling.md) |
| **Cryptography** | don't invent or implement; **AES-GCM**, never ECB; SHA-2/3; X25519; **CSPRNG**; **Argon2id**; TLS with certificate verification; constant-time comparisons; PQC | [14](14-cryptography.md) |
| **Disclosure** | `SECURITY.md`; coordinated disclosure with a deadline; TLP; CVE and CVSS; credit reporters | [15](15-other-topics.md) |
| **Supply chain** | SLSA, reproducible builds (SolarWinds), offline signing, staged rollouts (CrowdStrike) | [15](15-other-topics.md) |
| **Top lists** | OWASP Top 10 2021; CWE Top 25 2021 | [15](15-other-topics.md) |

### OWASP Top 10 (2021) – know it by heart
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

### The course's real cases
| Case | Lesson | Ch. |
|---|---|---|
| Equifax (Apache Struts) | update dependencies quickly | [05](05-reusing-external-software.md) |
| Target | segmentation, vendor access | [07](07-input-validation.md) |
| Heartbleed | out-of-bounds read (memory safety) | [08](08-processing-data-securely.md) |
| Apple goto fail | error handling, coverage | [09](09-calling-other-programs.md), [12](12-verification.md) |
| Log4Shell | interpolating untrusted data | [10](10-sending-output.md) |
| Debian OpenSSL | broken RNG: predictable keys | [14](14-cryptography.md) |
| Ashley Madison | MD5 alongside bcrypt | [14](14-cryptography.md) |
| SolarWinds | compromised build system | [15](15-other-topics.md) |
| CrowdStrike | no end-to-end test or staged rollout | [15](15-other-topics.md) |

---

## After the course
- **LFD125** – Security for Software Development Managers.
- **LFEL1012** – Secure AI/ML-Driven Software Development.
- Resources: [OpenSSF Concise Guides](https://best.openssf.org/), [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/), [OpenSSF Best Practices Badge](https://www.bestpractices.dev/).
