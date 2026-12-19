# LFD121 – Chapter 15. Other Topics
*Disclosure, assurance cases, CI/CD, deployment, AI/ML, formal methods, top lists* · Part 3 – Verification and More Specialized Topics · Lesson: **Other Topics**

> Source: [OpenSSF – LFD121, "Other Topics" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#other-topics) (CC-BY 4.0). My own summary.

## Objectives
1. Properly handle **vulnerability reports** (vulnerability disclosure).
2. The basics of **assurance cases**.
3. What comes after development: **distribution, deployment, operations, disposal**.
4. An introduction to **formal methods**.
5. The top lists: **OWASP Top 10** and **CWE Top 25**.

## In short
- **Receiving reports**:
  - state **publicly** how to send them (`SECURITY.md`, `security@`, `/.well-known/security.txt`, GitHub private reporting);
  - use an encrypted channel (at least STARTTLS);
  - monitor with **SCA and SBOMs**;
  - **bug bounties** only after fixing the easy bugs.
- **Responding**:
  - triage, a quality, **backwards-compatible** fix, automated tests;
  - **TLP** to limit disclosure; **CVE + CVSS**;
  - advisories, automatic updates, **thank the reporter**.
- **Reporting to others**: **legal and authorized** testing; **coordinated disclosure** with a **time limit** (embargo: linux-distros ≤14 days, CERT/CC 45, Project Zero 90).
- **Assurance case** = **claims** + **arguments** + **evidence and assumptions**, broken down until stakeholders are satisfied.
- **Development, build and CI/CD environments**:
  - least privilege, MFA, sandboxes, branch protection;
  - scripted, ephemeral, hermetic builds with provenance;
  - IaC scanning, **SLSA**, **reproducible builds**. The **SolarWinds** case. OWASP #8.
- **Distributing and deploying**:
  - automated **end-to-end** verification; signing with an **offline** key (sigstore);
  - automatic and **staged** updates (the **CrowdStrike** case, 2024);
  - hardening and configuration; centralized logs; offline backups; **root cause analysis**; secure data destruction.
- **AI/ML**:
  - **don't blindly trust** AI-generated code; beware **slopsquatting**;
  - attacks on models: **evasion, poisoning, extraction, membership inference, inversion**.
- **Formal methods**: math to specify and prove, but **always with assumptions**. Levels 0, 1, 2. Tools: theorem provers, SAT/SMT, model checkers.
- **OWASP Top 10 2021** (web) and **CWE Top 25 2021** (NVD/CVSS data, all kinds of software).

---

## 1. Vulnerability disclosure: receiving reports
### PSIRT
- **PSIRT** (*Product Security Incident Response Team*): the team that **identifies, assesses and handles** the risks of vulnerabilities in the organization's **products** (**FIRST** definition).
- **When to create it**: FIRST recommends **while requirements are being developed**, and in any case **before the first release**.
- **CSIRT**: handles the security of the whole organization's **infrastructure**. The PSIRT handles the product.
- **Guides**:
  - **OWASP Vulnerability Disclosure Cheat Sheet** (short, for both researchers and organizations);
  - **CERT Guide to Coordinated Vulnerability Disclosure**;
  - FIRST multi-party guidelines;
  - **OpenSSF Guide to coordinated vulnerability disclosure for OSS projects**: if you maintain an OSS project, **apply it before** reports arrive.

### Publicly state how to report
- It must be **extremely easy to find**. In **2019** it was the **#1 reason** OSS projects didn't earn the OpenSSF *passing* badge.
- **Conventions**:
  1. email `security@example.com` (or `abuse@`);
  2. **`SECURITY.md`** in the root or `docs/` (GitHub highlights it), linked from `README.md`;
  3. **`security.txt`** at `/security.txt` or `/.well-known/security.txt` ([securitytxt.org](https://securitytxt.org/));
  4. **GitHub private vulnerability reporting** (or equivalents), pointed to from `SECURITY.md`.
- **Confidentiality**: attackers want reports too.
  - Email isn't end-to-end encrypted (OpenPGP and S/MIME are rarely used); other secure channels assume the parties already know each other; OSS forums and issue trackers are **public**.
  - An imperfect but practical solution: email providers with **STARTTLS** (encryption between relays, not end-to-end, often *opportunistic*, so an active attacker can disable it).
  - Also encrypt communication among maintainers.

### Monitoring
- Google Alerts on your own software; **SCA** for dependencies.
- **SBOM**: SPDX, SWID, CycloneDX formats.

### Bug bounties
- **What they are**: **paying** for reports of important defects. Can be outsourced to a company.
- **Clear rules**:
  - **scope** and minimum and maximum amounts per category;
  - annual budget and what happens when it runs out;
  - **who is ineligible** (e.g. the developers).
- **Fix the easy bugs first**. Katie Moussouris: *"Not all bugs are created equal"*; one company paid **$29,000 an hour** for trivial bugs. Using a bug bounty to find easy XSS *"is not appropriate risk management"*.

---

## 2. Responding and fixing in time
- **OWASP recommendations**: respond in **reasonable timeframes**, communicate **openly** with researchers, **don't threaten legal action**.
- **Triage**: some reports don't apply to your software or aren't vulnerabilities. Follow-up questions are often needed.
- **Fixing**:
  - set up a restricted group for confidential discussion **in advance**;
  - you must be able to **quickly recreate** the dev and test environment for **every supported version** (good version control);
  - look for **the same vulnerability elsewhere** in the code, and consider changes that **prevent its recurrence**;
  - **a fix that breaks things** teaches users to **reject future updates**. You need a **quality, backwards-compatible** fix, hence a strong **automated test suite**; add tests for the fix.

### TLP (Traffic Light Protocol, FIRST)
- **What it is**: a label saying **with whom information may be shared**.
- **Where it goes**:
  - email: in the subject and in the body, before the information;
  - documents: in the header and footer.

| Label | Meaning |
|---|---|
| **TLP:RED** | **not for disclosure**, participants only |
| **TLP:AMBER** | limited disclosure, **participants' organizations** |
| **TLP:GREEN** | limited disclosure, the **community** |
| **TLP:WHITE** | no limit |
> Note: TLP 2.0 (2022) replaced WHITE with **CLEAR** and added AMBER+STRICT. The course uses 1.0.

### CVE and CVSS
- **When**: request a **CVE**, if nobody already has, after confirming the vulnerability and **in parallel** with the fix.
- **CVSS**: compute the score, a **rough estimate of severity**.
- **Why they're needed**: organizations are swamped with updates and must **prioritize**.
- **Ponemon survey (2019)**:
  - **60%** of breaches happened through a **known vulnerability with an unapplied patch**;
  - CVSS is often **the only metric** for prioritizing;
  - **automation** cuts response times, but depends on a CVE existing.
- CVSS is **widely criticized**, but used everywhere.

### Releasing and communicating
- **Clear advisories** and changelogs.
- Documented **workarounds**, especially if many users can't update or the vulnerability is already public and the patch will be late.
- Easy **automatic updates**, on unless opted out.
- **Thank and credit the reporter** (unless they ask otherwise): many report precisely for recognition, and without it they'll cooperate less in future.

---

## 3. Sending reports to others
- **OWASP recommendations for researchers**:
  - **legal and authorized** testing;
  - respect privacy;
  - contact the security team;
  - provide enough detail to **reproduce**;
  - **don't demand payment** outside an established bug bounty program.

### Disclosure models
| Model | How it works | Problems |
|---|---|---|
| **Private** | reported privately; the organization decides whether and when to publish | if the vendor ignores it, it **may never become public**. Required by most bug bounties |
| **Full** | everything public **immediately** (sometimes with the exploit) | controversial; a **last resort** (vendor ignoring it, exploit already public, **malicious** vendor) |
| **Coordinated** (formerly "responsible") | reported privately, **published after the patch** | needs a **time limit**, otherwise it's the same as private. "Responsible" is a biased term: its coiner now suggests "coordinated" |
| **To attackers** | selling to brokers, governments, militaries… | **ethical implications** (human rights, dissidents, journalists, minorities) |

**Embargo periods (examples)**
| Who | Limit |
|---|---|
| **linux-distros** | < 7 days preferred, up to 14 (19 in Thu/Fri → Mon/Tue cases) |
| **oCERT** | 14 days (7 if trivial, 30 if critical, 2 months in exceptional cases) |
| **CERT/CC** | 45 days |
| **Google Project Zero** | 90 days |
- Vendors push for long periods (lower costs); bodies protecting the public push for short ones.

---

## 4. Assurance cases
- **The problem**: no single action makes a system secure, and **a list of "things we did"** doesn't show whether something important is missing.
- **Assurance case** (ISO/IEC 15026-2): *"a top-level claim for a property of a system, systematic argumentation regarding this claim, and the evidence and explicit assumptions that underlie this argumentation"*.
  - **Claim**: what you want to be true (e.g. *"the system is adequately secure against moderate threats"*).
  - **Arguments**: the systematic justification.
  - **Evidence and assumptions**: what the arguments rest on.
- **How it's built**: it's **systematic**; break the claim down **repeatedly**, like a **lawyer before a skeptical jury**. Usually a document with **figures** (structure) and **text** (details).
- **Example** (Wheeler, 2018):
  - **security requirements** identified and met: CIA, access control, assets and threat actors;
  - **life cycle processes**:
    - design → **Saltzer & Schroeder** principles;
    - implementation → countering the vulnerabilities in the **top lists**;
    - verification → **tools** before release.
  - **Real example**: the OpenSSF BadgeApp assurance case.
- **When do you stop?** When **stakeholders agree** it's enough. If they want more, they must be willing to pay for it.
- **Advantage**: whoever asks "is it secure enough?" can **read the assurance case**. Just *having one* gives confidence.

---

## 5. Hardening development, build, CI/CD and distribution environments
**Assume attackers are trying to subvert every system** used to develop or distribute, especially shared ones.

- **Least privilege**:
  - limit who controls these environments;
  - **revoke access promptly** when people leave;
  - CI tokens with **minimal privileges**, provided **only when needed** (e.g. only on the `main` branch).
- **MFA**: preferably **hardware keys**, at least passkeys or other second factors. Long, unshared passwords.
- **Develop in a sandbox** (VM or container), especially if you use **AI/ML agents**.
  - no `--privileged`, no access to `/var/run/docker.sock`.
  - Little plaintext data; a **password manager** for secrets (ideally in another environment); password-protected SSH keys.
- **Local machines**: encrypted disk, firewall on, **don't work as administrator** (use `sudo` only when needed).
- **Branch protection**: human review + automated checks before merge; no force pushes or history rewrites.
- **Hardening the hosting**: follow the platform's documentation (GitHub "securing your repository", GitLab security).
- **Builds**:
  - **fully scripted and automated**;
  - produce **provenance** (which components went in, with which tools);
  - **don't log secrets**;
  - **cache** inputs (availability, throttling);
  - run on **ephemeral runners** with egress filtering;
  - ideally **hermetic** (use only already-cached inputs).
- **IaC scanning**: Dockerfiles, GitHub Actions YAML, Terraform and OpenTofu.
- Pipeline tools are **dependencies too**: evaluate and download them with the practices from ch. 05.
- **SLSA** ("salsa", OpenSSF): a checklist of controls against supply chain tampering. See also **CNCF Software Supply Chain Best Practices v2**.
- **Verified reproducible build**:
  - **reproducible** = *"same source, environment and instructions → **bit-for-bit identical** copies"* (also called a deterministic build);
  - **verified** = independently reproduced on other machines. The attacker would have to subvert **multiple independent builds**;
  - start by checking it's **repeatable** on the same machine;
  - typical problems: **timestamps** (→ `SOURCE_DATE_EPOCH`) and **arbitrary ordering** (→ sort the results).
- **Keep tools updated**. If you need an old version, put it in a **sandbox**. Prefer standards and documented interfaces.
- **Tools in CI**: linters, SAST, fuzzers, WAS, secret scanners. And **periodic vulnerability assessments** of the environments themselves.

> **Real case – SolarWinds Orion (2020)**
> - An attacker **modified the build system**: the produced versions contained malicious code, **signed with SolarWinds' legitimate certificate**. CISA issued *Emergency Directive 21-01*.
> - **Why defenses didn't work**:
> - **code review** didn't help: the code was inserted by the build, developers never saw it;
> - **signature checking** didn't help: the signature was legitimate;
> - **monitoring** didn't help: in many organizations the monitoring system *was* Orion.
> - → You need **verified reproducible builds**.

Hardening CI/CD = **OWASP 2021 #8 Software and Data Integrity Failures**.

---

## 6. Continuous education and recording changes
- **Training must be continuous**, not only at onboarding: from *compliance* training to a **security culture**.
- **Case 1 – a single organization**:
  - baseline training (e.g. this course) **before granting write access** to the repo;
  - training built into periodic reviews;
  - **dedicated time** (learning is work);
  - internal **security champions**.
- **Case 2 – multiple organizations (OSS)**:
  - expectations written in `CONTRIBUTING.md` or `GOVERNANCE.md`;
  - free resources (OpenSSF courses); recognition of certificates;
  - goals like the **badge**, Baseline and SLSA;
  - **review as mentorship**: explain *why* it's a vulnerability;
  - mentorship programs.
- **Recording changes**:
  - in **version control** (git): commit messages explaining **what and why**, with any security considerations and a concise subject line;
  - detailed security analyses in a **separate document** (e.g. the assurance case);
  - changes affecting **users** in the **CHANGELOG**;
  - all changes go through **CI/CD** before distribution.

---

## 7. Distribution, deployment, operations, disposal
> The course focuses on **development**: it's far more effective to **start from secure software** than to try to make insecure software secure through configuration. But all these phases matter (DevOps, DevSecOps).

**Distribution**
- Everything (including shipped configuration) must pass **automated verification**, including **end-to-end tests** of the whole system, *before* distribution. If you don't trust a release after automated verification, **improve the verification**.
- **Automated distribution process** that invokes verification.
- **HTTPS** for distribution.
- **Sign** with a private key **not present on the distribution server**, ideally **never connected to the Internet**.
  - That way recipients can verify even if the server is compromised. The public key, though, must be distributed securely.
  - Common practice: accept an update if it's signed **by the same key** as the installed version. The **sigstore** project.
- **Automatic updates by default** (with an opt-out). Roll them out **in stages** (to a few users first); use existing update mechanisms.
- **SLSA**.

**Deployment**
- Production environment **configured securely** and kept updated:
  - **least privilege** and maximum security settings;
  - beware insecure defaults, open cloud storage, misconfigured headers, verbose errors;
  - **hardening**: remove unused components (OS, DB, hypervisor, containers…);
  - **automatic updates** as the default.
- **No direct database access** unless necessary *and* verified.
- Data with **limited** privileges: e.g. non-public **S3 buckets** (many have ended up world-readable).
- Disk and database **encryption** where it makes sense.
- **Monitoring** of components with known vulnerabilities.
- **Centralized, protected logs**, with automated detection.

**Operations**
- Timely **patch and vulnerability management** (shared between developers and operations).
- Review logs and alerts; **respond to incidents**.
- After every incident → **root cause analysis**: understand *why* it happened, so it doesn't recur.
- **Backups**:
  - **protected**, because attackers love them;
  - **tested** (verify you can restore);
  - with **offline ("cold")** copies against **ransomware**.
- Handle reports and **credit** the reporters.

**Disposal**
- **Really destroy** data: deleting a file doesn't remove its contents.
- **Methods**: **crypto-shredding** (destroying the encryption keys), repeated overwriting with random data, physical destruction of the medium.

**Always, proactively**
- **Threat hunting**: actively looking for anomalous behavior that slipped past defenses. Developers help with **high-quality audit logs**.
- **Continuous improvement**: lessons from audits, bugs and **"near misses"** flow back into requirements, design, tests, CI and the **threat model**.
- Keep up with **trends** (e.g. attackers using AI, dynamic authorization).

> **Real case – CrowdStrike (2024-07-19)**
> - **What happened**: a defective Falcon Sensor update crashed **~8.5 million** Windows PCs: over 5,000 flights cancelled, emergency services down, damage estimated at ≥ **$10 billion**.
> - **Causes**:
> - the "template instance" **validator** had a bug;
> - **no end-to-end test** of the complete update, only validation of isolated components;
> - **no staged rollout**: all systems at once, maximum damage.

**OWASP 2021**: **#5 Security Misconfiguration** · **#6 Vulnerable and Outdated Components** · **#8** (protecting automatic updates) · **#9 Security Logging and Monitoring Failures**.

---

## 8. AI, ML and security
- **Definitions**: **AI** = intelligence demonstrated by machines; **ML** = methods that "learn" from data (Tom Mitchell). ML includes **LLMs**.

### Using AI to write code
- **Don't blindly trust** generated code: engage actively, rephrase questions, **check the results**.
  - **Why**: models are trained on vulnerable code and **don't know the context** of use.
  - **Perry 2022**: people using an AI assistant wrote **less secure** code, yet were **more convinced** it was secure.
  - **Fu 2023**: **35.8%** of snippets contained vulnerabilities.
- **Slopsquatting**: LLMs **hallucinate package names** that don't exist; attackers register malicious packages under those names (like typosquatting, ch. 05).
- Recommended follow-up course: **LFEL1012 – Secure AI/ML-Driven Software Development**.

### Securing systems that *use* ML
- **Phases**: training, testing, **inference** (use by users).
- Many ML projects assume a closed, trusted environment, but **that's unrealistic**. **Adversarial ML** = protecting the ML pipeline.

| Attack | Slogan (Jeff Alstott) | Description | Impact |
|---|---|---|---|
| **Evasion** | *"do/infer the wrong thing"* | a slightly modified input (**adversarial input**) makes the classifier err during inference (e.g. markings on a road for a self-driving car) | integrity, availability |
| **Poisoning** | *"learn the wrong thing"* | manipulating **training data** (worse performance, backdoors), including public data likely to end up in training | integrity, availability |
| **Loss of confidentiality** | *"reveal the wrong thing"* | hidden information is derived from queries: | confidentiality |
| ↳ **Extraction** | | deriving the model's **parameters and structure** from its predictions | |
| ↳ **Membership inference** | | determining whether certain data **was in the training set** | |
| ↳ **Model inversion** | | **reconstructing training data** (even private) | |

- Many defenses against evasion **only work against naive attackers**:
  - **adversarial training**: the attacker can simply repeat the process more than the defender;
  - **null labeling**: weak (Carlini & Wagner 2017, *"Adversarial Examples Are Not Easily Detected"*).
- **Tool**: **Adversarial Robustness Toolbox (ART)**. Always check countermeasures are adequate for your case (Carlini et al. 2019, *"On Evaluating Adversarial Robustness"*). Sometimes **none** is adequate.

---

## 9. Formal methods
- **Definition**: *mathematically rigorous techniques and tools for the specification, design and verification of software and hardware systems* (NASA). In short, **math applied to software**.
- **Pros**: eliminate many **ambiguities**; let you **prove** properties, given certain assumptions.
- **Cons**: require **more effort** and **specialized expertise**.
- **Real uses**:
  - **AWS** uses **TLA+** for S3 and DynamoDB;
  - the **seL4** kernel is proven correct;
  - **s2n** (Amazon's TLS) has formally verified parts, including HMAC;
  - cryptographic protocols are analyzed with **model checkers**.
- **Formal methods always require assumptions**: if they're false, the proof doesn't hold (e.g. "if the CPU works correctly"). "Proven" means *proven given certain assumptions*: know them.

**Levels**
| Level | What |
|---|---|
| **0** | **formal specification**, then informal development (*"formal methods lite"*): removes ambiguity |
| **1** | level 0 + **proving some properties** or formal refinement |
| **2** | **full proof**, mechanically checked: the strongest, but the most costly |

**A bit of math**
| Notation | Meaning |
|---|---|
| x ∧ y | AND |
| x ∨ y | **inclusive** OR (true even if both are) |
| ￢x | NOT |
| **x → y** | **material implication**: true if x is false **or** y is true (= ￢x ∨ y) |
| x ↔ y | "if and only if": true if x and y have the same value |
| A ∈ B | A is a member of B |
| A ⊂ B | A is a subset of B |
| **∀X expr** | "**for all** X" expr is true |
| **∃X expr** | "**there exists** at least one X" for which expr is true |
- **Truth table of →**: F→F = **T**, F→T = **T**, T→F = **F**, T→T = **T**.
- **Example**: ∀X (valid(X) → well_formed(X)) = "if X is valid, it's well-formed" (true for XML).
- **Math isn't the real world**: e.g. natural-language "or" is often **exclusive** ("we'll go to the movies or a play"). Have others **review** your formulas.

**Tools**
| Type | What it does | OSS examples |
|---|---|---|
| Specification | captures requirements formally and runs quick checks | **Alloy** |
| **Theorem prover** | proves goals from assumptions and rules (automated or interactive) | E, SPASS (automated); **Coq**, **Isabelle** (interactive) |
| **SAT / SMT solver** | finds variable values that make all equations true (SAT: booleans only; SMT: other types too). Some package managers use them | **Z3**, CVC4, Alt-Ergo |
| **Model checker** | "exhaustively" shows the model is true in all cases | **Spin** (ProMeLa), **CBMC** (C/C++: memory safety, UB, assertions) |
| Abstract interpretation / symbolic execution | "runs" the program with simplifications or symbols | – |
| Ecosystems | combine several tools | **Why3/Frama-C**, **TLA+** (concurrent and distributed systems) |
- Today they're only used in special cases, but *you can't consider an approach you've never heard of*.

---

## 10. Top lists
- They list the **most common and most dangerous** vulnerabilities, with **different scopes**.
  - E.g. **buffer overflow** is in the CWE Top 25 but **not** in the OWASP Top 10, because web apps are usually written in memory-safe languages.
- The course covered **every** entry of both lists (including the 2017 and 2019 editions and the "on the cusp" ones).

### OWASP Top 10 (2021) – web applications
| # | Category | Where in the notes |
|---|---|---|
| A01 | **Broken Access Control** | [04](04-secure-design-principles.md), [07](07-input-validation.md) |
| A02 | **Cryptographic Failures** | [14](14-cryptography.md) |
| A03 | **Injection** (including XSS) | [09](09-calling-other-programs.md), [10](10-sending-output.md) |
| A04 | **Insecure Design** | [04](04-secure-design-principles.md), [13](13-threat-modeling.md) |
| A05 | **Security Misconfiguration** | [07](07-input-validation.md), §7 |
| A06 | **Vulnerable and Outdated Components** | [05](05-reusing-external-software.md), [12](12-verification.md) |
| A07 | **Identification and Authentication Failures** | [03](03-security-basics.md), [07](07-input-validation.md) |
| A08 | **Software and Data Integrity Failures** | [05](05-reusing-external-software.md), §5 |
| A09 | **Security Logging and Monitoring Failures** | [09](09-calling-other-programs.md), §7 |
| A10 | **Server-Side Request Forgery (SSRF)** | [10](10-sending-output.md) |

### CWE Top 25 (2021)
- **How it's built**: from **real data** (CVEs in the **NVD** + **CVSS** scores). It mixes **all kinds of software**.
- **Entries overlap** (different hierarchical levels): e.g. **CWE-119** includes CWE-125 and CWE-787.

| # | CWE | Name | | # | CWE | Name |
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

## 11. Course conclusions
As you develop:
1. **Requirements**: know what the software must do… and what it must **NOT** do.
2. **Design** for security: least privilege, non-bypassability…
3. **Implementation**: counter **common mistakes**. Not enough on its own, but a big step, and it makes you more aware of the others.
4. **Verification**: tools **before** release, enabled early, **in CI**.
5. **Fielding** and **prompt handling of reports**.
> *Security is a process, a journey, not an endpoint.*

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>4.1</b> What does <b>TLP:RED</b> mean?</summary>
<b>Not for disclosure, participants only</b> — <i>Why:</i> AMBER = participants' organizations; GREEN = community; WHITE = no limit</details>

<details><summary><b>4.2</b> True statements about assurance cases — (a) a claim describes an important property you want to be true · (b) the claim is broken down repeatedly until each part is shown true · (c) you stop when stakeholders agree it's enough</summary>
<b>(a) True, (b) True, (c) True</b></details>

<details><summary><b>4.3</b> True statements about deployment and operations — (a) no direct DB access unless necessary <i>and</i> verified · (b) centralized, protected logs · (c) "fix quickly and move on"</summary>
<b>(a) True, (b) True, (c) False</b> — <i>Why:</i> you need <b>root cause analysis</b></details>

<details><summary><b>4.4</b> True statements about formal methods — (a) "∀X foo" is true if foo is true for every X · (b) "they eliminate assumptions" · (c) a SAT solver looks for boolean values that make all expressions true · (d) a model checker tries to exhaustively prove the model</summary>
<b>(a) True, (b) False, (c) True, (d) True</b></details>

<details><summary><b>4.5</b> True statements about the OWASP Top 10 2021 — (a) Injection · (b) Security Misconfiguration · (c) Buffer overflow</summary>
<b>(a) True, (b) True, (c) False</b> — <i>Why:</i> buffer overflow is rare in web apps (memory-safe languages)</details>

<details><summary><b>4.6</b> True statements about the CWE Top 25 2021 — (a) based on real data + severity · (b) mixes all kinds of software · (c) "entries don't overlap"</summary>
<b>(a) True, (b) True, (c) False</b> — <i>Why:</i> e.g. CWE-119 ⊃ 125, 787</details>

---

## Key takeaways
1. **PSIRT** before release. **How to report** public and easy to find: `SECURITY.md`, `security.txt`, GitHub private reporting (it was the #1 reason for missing badges).
2. **Bug bounties** only after eliminating the easy bugs ($29,000/hour).
3. **Responding**: reasonable timeframes, no legal threats; **backwards-compatible** fix with tests; look for variants; **TLP**; **CVE + CVSS**; advisories, automatic updates, **thank the reporter**.
4. **TLP**: RED (participants) · AMBER (their organizations) · GREEN (community) · WHITE (public).
5. **Coordinated disclosure with a time limit**: linux-distros ≤14, oCERT 14, CERT/CC 45, Project Zero 90 days.
6. **Assurance case** = claims + arguments + evidence and assumptions, broken down until stakeholders are satisfied.
7. **CI/CD**: least privilege, MFA, sandboxes, branch protection, **scripted, ephemeral, hermetic** builds with provenance, IaC scanning, **SLSA**, **verified reproducible builds** (SolarWinds). OWASP #8.
8. **Distribution**: automated end-to-end verification, signing with an **offline** key (sigstore), **automatic and staged** updates (CrowdStrike).
9. **Operations**: timely patches, centralized logs, **root cause analysis**, **offline, tested** backups; disposal with **crypto-shredding**.
10. **AI**: check generated code (35.8% vulnerable); **slopsquatting**. Attacks on ML: evasion, poisoning, extraction, membership inference, inversion. Many defenses only work against naive attackers.
11. **Formal methods**: prove properties **given assumptions**; levels 0, 1, 2; theorem provers, SAT/SMT, model checkers (TLA+ at AWS, seL4).
12. **OWASP Top 10 2021** by heart; **CWE Top 25**: #1 Out-of-bounds Write, #2 XSS, #3 Out-of-bounds Read.

## Review questions
<details><summary>What are the conventional ways to say how to report vulnerabilities?</summary>
A security@ email, a SECURITY.md file (linked from the README), security.txt in /.well-known/ and GitHub private vulnerability reporting.</details>

<details><summary>Why does coordinated disclosure need a time limit?</summary>
Without a deadline it effectively becomes private disclosure: the vendor has no incentive to fix and the vulnerability may never be made public.</details>

<details><summary>Why is a badly made security fix dangerous beyond the bug itself?</summary>
Because if an update breaks something, users learn not to update, and so they stay vulnerable to future problems too. The fix must be backwards-compatible and tested.</details>

<details><summary>What is an assurance case and when do you stop breaking it down?</summary>
A claim (e.g. "adequately secure") supported by systematic arguments, evidence and explicit assumptions, broken down repeatedly. You stop when stakeholders agree it's enough.</details>

<details><summary>Why did SolarWinds get past code review, signing and monitoring, and what countermeasure helps?</summary>
The malicious code was inserted by the build system (developers never saw it), the binary was legitimately signed, and Orion itself was the monitoring system. Verified reproducible builds help, since they'd force subverting multiple independent builds, along with SLSA and hermetic builds.</details>

<details><summary>Which two process failures did CrowdStrike 2024 expose?</summary>
No end-to-end test of the complete update (only component validation, with a buggy validator) and a non-staged rollout to all systems at once.</details>

<details><summary>What's the difference between evasion and poisoning?</summary>
Evasion acts during inference, with slightly modified inputs that get misclassified. Poisoning acts during training, manipulating the data so the model learns the wrong thing (or contains a backdoor).</details>

<details><summary>When is "x → y" true?</summary>
When x is false or y is true. It's false only in the T→F case.</details>

<details><summary>What's the difference between a PSIRT and a CSIRT, and when do you create a PSIRT?</summary>
<b>PSIRT</b>: handles vulnerabilities in the organization's <b>products</b>. <b>CSIRT</b>: handles the security of the organization's <b>infrastructure</b>. Create the PSIRT while requirements are being defined, and in any case before the first release.</details>

<details><summary>When does a bug bounty make sense?</summary>
After eliminating the easy bugs with tools and reviews, and with clear rules: scope, amounts, budget, who's ineligible. Otherwise you pay a lot for trivial bugs (one company paid $29,000 an hour).</details>

<details><summary>What do the TLP labels mean?</summary>
<b>RED</b>: participants only, no disclosure. <b>AMBER</b>: the participants' organizations. <b>GREEN</b>: the community. <b>WHITE</b> (CLEAR in TLP 2.0): no limit.</details>

<details><summary>Which disclosure models exist, and which does the course recommend?</summary>
Private, full, <b>coordinated</b> (formerly "responsible") and selling to attackers. The course recommends coordinated disclosure, with a <b>time limit</b>.</details>

<details><summary>How long are the embargoes for linux-distros, CERT/CC and Google Project Zero?</summary>
linux-distros: preferably under 7 days, at most 14. CERT/CC: 45 days. Project Zero: 90 days.</details>

<details><summary>What is a verified reproducible build, and what are the two typical obstacles?</summary>
The same source, environment and instructions produce <b>bit-for-bit identical</b> binaries, and the build is independently redone on other machines. Typical obstacles: <b>timestamps</b> (use <code>SOURCE_DATE_EPOCH</code>) and <b>arbitrary ordering</b> (sort the results).</details>

<details><summary>What is SLSA?</summary>
An OpenSSF framework (pronounced "salsa") with a checklist of controls against supply chain tampering: scripted builds, provenance, protecting build systems.</details>

<details><summary>How do you sign a release so it stays verifiable even if the distribution server is compromised?</summary>
With a private key that <b>isn't on the distribution server</b>, ideally never connected to the Internet. Recipients verify the signature with the public key, distributed securely. The <b>sigstore</b> project simplifies this.</details>

<details><summary>What is slopsquatting?</summary>
LLMs invent package names that don't exist; attackers register malicious packages under those names, waiting for someone to install them by following generated code.</details>

<details><summary>What's the difference between extraction, membership inference and model inversion?</summary>
<b>Extraction</b>: deriving the model's parameters and structure from its outputs. <b>Membership inference</b>: determining whether some data was in the training set. <b>Model inversion</b>: reconstructing the training data.</details>

<details><summary>What are the three levels of formal methods?</summary>
<b>0</b>: formal specification, then informal development. <b>1</b>: also proving some properties. <b>2</b>: full, mechanically checked proof, the strongest and most costly.</details>

<details><summary>Why is a vulnerability like buffer overflow in the CWE Top 25 but not in the OWASP Top 10?</summary>
Because the OWASP Top 10 covers only web apps, usually written in memory-safe languages. The CWE Top 25 covers all kinds of software, including C and C++.</details>

## Links
- CVE, CWE, NIST CSF → [03](03-security-basics.md)
- Saltzer & Schroeder → [04](04-secure-design-principles.md)
- SBOM, typosquatting, downloading, updating → [05](05-reusing-external-software.md)
- SCA, OpenSSF badge, tools in CI → [12](12-verification.md)
- Threat model → [13](13-threat-modeling.md) · signatures, keys → [14](14-cryptography.md)
