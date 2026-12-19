# LFD121 – Chapter 03. Security Basics
*Security basics* · Part 1 – Requirements, Design, and Reuse · Lesson: **Security Fundamentals**

> Source: [OpenSSF – LFD121, "Security Basics" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#security-basics) (CC-BY 4.0). My own summary.

## Objectives
1. Explain what **security** means and the common kinds of **security requirements**.
2. Understand what **privacy** is, why it matters and what requirements it implies.
3. Be able to do **risk management**.
4. Understand **defense-in-breadth** in development processes.
5. Understand **Protect, Detect, Respond**.
6. Know the basics of **vulnerability handling** (CVE, CWE, top lists).

## In short
- Security = **CIA**: *Confidentiality* (no unauthorized reads), *Integrity* (no unauthorized modification), *Availability* (keeps working under attack).
- It relies on **I&A, Authorization, Auditing**. **Authentication ≠ authorization.**
- **Privacy** = protecting personal data from misuse. The best strategy is **not collecting it**; the key regulation is the **GDPR**.
- Zero risk does not exist: you **manage** risk (likelihood × severity), choosing among **accept / avoid / transfer / control**.
- Security is **a process, not a product**. Checklists help, but *"there is no substitute for thinking"*.
- Tools in CI are needed but **not enough** (*"a fool with a tool is still a fool"*).
- You need **Protect + Detect + Respond**, all three.
- **CVE** = a *specific* vulnerability; **CWE** = a *kind* of vulnerability. Top lists (OWASP Top 10, CWE Top 25) cover 90-99% of cases.

---

## 1. What "security" means

### The CIA triad (+ non-repudiation)
| Objective | Slogan | Meaning |
|---|---|---|
| **Confidentiality** | "No unauthorized read" | you can only read what you are authorized to read |
| **Integrity** | "No unauthorized modification" | you can only change (add, modify, delete) what you are authorized to change |
| **Availability** | "Keeps working in presence of attack" | the system stays available even under attack (a **DoS** attack targets exactly this) |
| **Non-repudiation** / *accountability* | "Prove someone did something" | being able to **prove** later that someone performed an action, even if they deny it |

### Supporting mechanisms
- **Identification & Authentication (I&A)**: the user claims who they are (username/email) and **proves** it (password, passkey, token). Usually at login.
- **Authorization**: deciding whether the user **may** do something. Essential for confidentiality and integrity.
  > **Authentication ≠ Authorization**: I can know exactly who you are and still not let you do something.
- **Auditing** (logging): recording important events (login, logout, changes) to detect attacks and recover. Essential for non-repudiation.

### Authentication factors
| Factor | Examples |
|---|---|
| Something you **know** | password, PIN |
| Something you **have** | hardware token |
| Something you **are** | fingerprint, face, iris |
| *Somewhere you are* | IP, geolocation |
| *Something you do* | behavioral profiling, keystroke and mouse dynamics |

- **MFA** = at least **two *different* factors**. Password + PIN is **not** MFA (both are "know").
- **Passkeys**: usually MFA (the device, plus a password or biometrics to unlock it). Three kinds:
  - *single-device*: very secure, but lost with the device;
  - *single-ecosystem*: convenient, but risk of **vendor lock-in**;
  - *portable*: in a password manager, exportable across ecosystems.
- **SSO** (*single sign-on*): one login for several connected systems. Authentication should be **easy**.

### Authorization: access control models
A request reads like a sentence: **SUBJECT – OPERATION – OBJECT** (e.g. "user X – reads – file Y"). The set of allowed operations is the **privileges** (*access rights*).

| Model | How it works | Pros / Cons |
|---|---|---|
| **DAC** – Discretionary | the object's **owner** decides (usually its creator) | most common and simplest; vulnerable to malicious or tricked users |
| **MAC** – Mandatory | security **labels** (e.g. "Secret") on subjects and objects | hard to leak data (used in government and military); costly to administer |
| **RBAC** – Role-Based | permissions are assigned to **roles**, not people | great when roles are clear, weak when they are not |

---

## 2. Security requirements
- **Requirement** = what the product must do or be. Includes **laws and regulations**, **organizational security policies**, user and customer needs.
- **Laws to know**: **EU CRA** (*Cyber Resilience Act*, covers almost all software commercially distributed in the EU), **GDPR**, **HIPAA** (US healthcare).
- **Organizational policies** usually cover data classification (public, internal, confidential, PII), access control, incident response, approved cryptographic standards.
- Requirements can live in the issue tracker, but it helps to **record high-level security requirements in one place**.

### How to derive them: go through each objective
1. **Confidentiality**: what data must not leak? Who may see it? *Can I avoid having it at all?* Passwords must be stored with dedicated algorithms (e.g. **Argon2id**).
2. **Integrity**: who can modify what?
3. **Availability**: how bad is an outage? You cannot absolutely win against a well-funded **DDoS**. So:
   - don't be *easy* to take down with simple inputs;
   - be able to **scale** quickly;
   - **recover** fast when the attack ends;
   - make **backups**, including *cold storage*.
4. **Non-repudiation**: are there actions I will need to prove?
5. **I&A**: how do users authenticate? Support **2FA** (directly or through an external service).
6. **Authorization**: who can do what? Think in terms of **roles** too.
7. **Auditing**: what to log? At least login, logout, account creation and deletion. For each event: **when, what, which component, who**.

### Useful tips
- **Abuse case / misuse case**: the opposite of a *use case*. It describes interactions meant to **cause harm** and how the system must counter them. Helps you *think like an attacker*.
- **The course's attacker model**: attackers with **limited** resources and untargeted attacks, like those a typical commercial site faces (not a nation-state).
- **Hacker ≠ attacker**: a hacker is someone who delights in deeply understanding systems (RFC 1983). The course talks about *attackers*.
- **Common Criteria (CC), part 2**: a free catalog of security functional requirements to draw ideas from.
- **Look at similar software**: if it has certain security features, there is a reason.

### Trust vs trustworthy (NIST 800-160)
- **Trust** = *believing* an entity meets expectations. You can trust something that doesn't deserve it.
- **Trustworthy** = there is **sufficient evidence** that the entity is reliable.
- **Untrusted user** = a user you don't fully trust. Treat their data with care, because **they might be an attacker**.

---

## 3. Privacy
- **Definition (IAPP)**: *"the right to be let alone"*; information privacy is the right to control how your data is collected and used.
- **Privacy ≠ security**: privacy is about the **use and governance of personal data**.
- **Why it matters** (Greenwald, *"Why privacy matters"*): people who know they are watched conform; mass surveillance is a *"prison in the mind"*.

### Privacy requirements
1. **Don't collect personal data** unless needed: you can't disclose what you don't have. This is the best approach.
2. If you need it, **minimize** it.
3. **PII** (*Personally Identifiable Information*) = any data that identifies, contacts or locates a person, even combined with other data.

### Laws
- **UN, art. 17 of the International Covenant on Civil and Political Rights (1966)**: protects privacy.
- **US**: no comprehensive law, but sector laws:
  - FERPA (education), HIPAA (health), COPPA (children), FACTA (financial data);
  - Privacy Act 1974 (federal agencies);
  - California: OPPA (privacy policy required) and CCPA (right to know and to opt out of data sale).

### GDPR
- **Scope**: protects the data of people **located in the EU**, even if processing happens outside the EU and even if they are not EU citizens.
- **Fines**: up to **€20 million** or **4% of annual worldwide turnover**, *whichever is higher*.
- **Personal data**: any information about an identified or identifiable person, even indirectly or by linking data.
- **Sensitive data** (stricter rules): ethnic origin, political opinions, religion, trade union membership, genetic, biometric and health data, sex life or orientation.
- **Processing** = any operation on data: collection, storage, viewing, sending, deletion.
- **Controller** = decides the purposes and means of processing. **Processor** = processes data on the controller's behalf.

**The 7 principles**
1. Lawfulness, fairness and transparency
2. Purpose limitation
3. Data **minimization**
4. Accuracy
5. Storage limitation
6. Integrity and confidentiality
7. **Accountability** (the controller must *demonstrate* compliance)

**Data subject rights**
| Right | Art. |
|---|---|
| Access | 15 |
| Rectification | 16 |
| Erasure ("right to be forgotten") | 17 |
| Restriction of processing | 18 |
| Portability | 20 |
| Objection (e.g. marketing, profiling) | 21 |

**Lawful bases** (at least one is needed): legal obligation, contract *with the data subject*, legitimate interest, **consent**.

**Valid consent is:**
- *specific* and *informed*;
- given by a **clear affirmative action**. A pre-ticked checkbox **does not count**;
- **withdrawable** at any time.

**Profiling** = evaluating a person through automated processing. Usually requires explicit consent, hence withdrawable.

### Protection techniques
| Technique | Reversible? | Notes |
|---|---|---|
| **Anonymization** | no | data no longer identifies anyone; often no longer "personal data". Use it for test datasets |
| **Pseudonymization** | yes (with the key or mapping table) | useful for analytics: correlate actions without knowing identities |

- **Telemetry** ("phone home"): sensitive. Users must know **what data goes to whom** and be able to control it.
- **Procedures for processing sensitive data**: document the data inventory, lawful basis, who accesses it and how, retention and deletion. Review them periodically.

---

## 4. Risk management
> **Risk** = a *potential problem*. Manage it **before** it becomes a problem.

- **If your software is used, *expect* someone to try to attack it.** You can't stop attempts; you can make them hard and reduce their impact.
- **Definition (Hubbard)**: identifying, assessing and prioritizing risks, then coordinated and economical use of resources to reduce their likelihood and impact.
- Designing with risks in mind costs **far less** than fixing later.

### The process (US DoD)
1. **Planning**: decide the risk management process.
2. **Identification**: what *could* go wrong? Look at similar projects and **write the list down**.
3. **Analysis**: **likelihood** and **severity**.
4. **Handling**: four options.
   | Option | Meaning | Example |
   |---|---|---|
   | **Acceptance (& Monitoring)** | accept the risk, monitor and communicate it | low risk |
   | **Avoidance** | eliminate it (zero likelihood) | don't collect a piece of data; a language where that bug class can't exist |
   | **Transfer** | shift it to others | insurance; use an existing I&A system instead of building one |
   | **Control** | reduce it to an acceptable level | training on common mistakes, secure design, safe languages and APIs, tools and review, **hardening** |
5. **Monitoring**: over time, risks should be "burned down".

### Mindset
- **Security mindset** (Schneier, the story of ants sent by mail): seeing the world in terms of how it could be abused. You can train it with checklists and some **healthy paranoia**: *"paranoia is a virtue"*.
- **"Security is a process, not a product"**: the world, libraries, laws and vulnerabilities change. It's not "fire and forget".
- **Checklists are not security**: they are an aid, not the goal. **_There is no substitute for thinking._**

---

## 5. Development processes and defense-in-breadth
**Defense-in-breadth** = considering security **in every process**, throughout development and deployment.

| Process | Security focus |
|---|---|
| Requirements | which security requirements (e.g. confidential data)? |
| Architectural design | secure design principles (ch. 04) |
| Selecting reusable components | their vulnerabilities become yours: **supply chain** (ch. 05) |
| Implementation | most vulnerabilities are of known kinds (ch. 07-10) |
| Verification | tests and analyzers before attackers arrive (ch. 12) |
| Deployment | correct version, **secure by default**, easy to operate securely |

- No: **Waterfall** (all requirements, then all design, then all code): very risky (Royce, 1970). Nor integrating components only at the end.
- Processes run **in parallel**, with continuous feedback (Agile, incremental, …).
- **CI** = integrate often, with a **pipeline** that builds and tests on every merge.
- **Terms to know**:
  - **Continuous Delivery (CDE)**: always production-ready; release may need approval.
  - **Continuous Deployment (CD)**: deployment to production is automatic.
  - **DevOps**: Dev and Ops collaborate.
  - **DevSecOps**: DevOps with security built in.
  - **GitOps**: a Git repo as the *single source of truth* for declarative infrastructure.
- Put **security tools in the CI pipeline**; slow ones can be a *gate* for CDE. **But alone they are not enough**:
  - they don't know the requirements (e.g. what is confidential);
  - they don't find or fix design problems;
  - they miss many vulnerabilities;
  - their results only make sense if you know security.
- **Continuous improvement**: feed lessons from audits, bug reports and *near misses* back into requirements, design, code and tests.

---

## 6. Protect, Detect, Respond
**NIST Cybersecurity Framework**, 5 functions: **Identify, Protect, Detect, Respond, Recover**. In short form they become three: **Protect** (includes Identify), **Detect**, **Respond** (includes Recover).

- **None is enough on its own**:
  - Protect only → whoever gets past the defenses does as they please;
  - Detect/Respond only → you spend your time fighting fires and nobody trusts you;
  - Respond without Detect → you don't know *when* to act.
- Prevention is cheaper (*"an ounce of prevention…"*). At least **logging** (to detect) and **backups** (to recover).
- **Be proactive**:
  - **threat hunting** (looking for suspicious activity that slipped past defenses);
  - continuous improvement;
  - keeping up with attacker techniques.

---

## 7. Vulnerabilities
- **Vulnerability** = failure to meet a security requirement. It can even be **intentional**: a **backdoor** (unauthorized access) or a **logic bomb** (malicious code triggered under certain conditions).
- **Timed coordinated disclosure**:
  - the finder reports the flaw **privately** to the supplier;
  - the supplier has an **embargo** (usually **14-90 days**) to fix it;
  - then the flaw is **made public**, even if not fixed.
- Prepare **in advance**: a channel to receive reports, private discussion, fast fixes (ch. 15).

### CVE
- **CVE** (*Common Vulnerabilities and Exposures*) = a global dictionary of publicly disclosed **specific** vulnerabilities. Each entry has an ID, a description and at least one public reference.
- **Format**: `CVE-year-number`. E.g. **CVE-2014-0160 = Heartbleed** (OpenSSL).
- **Database**: **NVD** (US National Vulnerability Database).
- **Who assigns them**: **CNAs** (*CVE Numbering Authorities*). The **CNA of last resort** is **MITRE**; many vendors (Microsoft, Red Hat) and CERT/CC are CNAs. Each CNA has a block of numbers, so the number is **not** a yearly counter.
- **Not every vulnerability has a CVE**:
  - someone has to request it;
  - it is only assigned to **publicly released** software;
  - usually not to undistributed custom software or online services.

### CWE and top lists
- **CWE** (*Common Weakness Enumeration*) = a **kind** of vulnerability (e.g. CWE-20).
  > **CVE = a specific instance in a product · CWE = a category**
- **OWASP Top 10**: the most critical risks for **web apps**. There are also the Mobile Top 10 and IoT Top 10.
- **CWE Top 25**: the most widespread and dangerous weaknesses, for any software. It also lists entries beyond 25th place.
- Top lists change **little**: many vulnerabilities have been the same since the **1970s** (Anderson, 1972) and since the 1990s for the web.
- In the course, this symbol marks a vulnerability in the OWASP Top 10 and/or CWE Top 25.
- **Why study them**:
  - they cover **90-99%** of vulnerabilities, so avoiding them cuts bugs by at least **an order of magnitude**;
  - they train you to spot *the others too*.
  - But avoiding common mistakes is **not enough** on its own.

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>1.1</b> Match the terms</summary>
Confidentiality = authorized reads · Integrity = authorized changes · Availability = works under attack · I&A = claim who you are and prove it · Authorization = what you may do · Auditing = record events</details>

<details><summary><b>1.2</b> Can an online service struggle to stay available against a well-funded DDoS?</summary>
<b>True</b> — <i>Why:</i> a well-resourced attacker can saturate it; you make the attack expensive (scalability, CDN, fast recovery)</details>

<details><summary><b>1.3</b> True statements about privacy</summary>
<b>True</b>: the GDPR has more sensitive data with more restrictions; you can request erasure. <b>False</b>: "the US has no privacy laws" (it has sector laws); "GDPR doesn't matter if you process data outside the EU"; "consent cannot be withdrawn"; "a pre-ticked checkbox is enough"</details>

<details><summary><b>1.4</b> Is the goal to eliminate <i>all</i> risks?</summary>
<b>False</b> — <i>Why:</i> you reduce likelihood and severity to acceptable levels</details>

<details><summary><b>1.5</b> All requirements first, then all design, then code?</summary>
<b>False</b> — <i>Why:</i> that's waterfall: risky, because feedback changes requirements</details>

<details><summary><b>1.6</b> Is adding security tools to CI enough?</summary>
<b>False</b> — <i>Why:</i> they're needed, but don't fix bad design and miss vulnerabilities</details>

<details><summary><b>1.7</b> Do you need only protection, or only response?</summary>
<b>You need protection, detection and response</b> — <i>Why:</i> unexpected mistakes always happen; without protection you get overwhelmed</details>

<details><summary><b>1.8</b> Which statement is true?</summary>
<b>Avoiding common vulnerabilities isn't enough, but helps a lot</b> — <i>Why:</i> not every vulnerability has a CVE; CVEs are assigned by CNAs, not only MITRE</details>

---

## Key takeaways
1. **CIA** + non-repudiation; supports: **I&A, Authorization, Auditing**. **Authn ≠ Authz.**
2. **MFA** = factors of different *kinds* (password + PIN is not).
3. **DAC** (owner decides) · **MAC** (labels) · **RBAC** (roles).
4. **Privacy**: don't collect → minimize. **GDPR**: applies to people in the EU wherever processing happens; fines up to €20M / 4%; consent is specific, active and withdrawable.
5. **Anonymization** is irreversible vs **pseudonymization** is reversible.
6. **Risk = likelihood × severity** → Accept / Avoid / Transfer / Control.
7. *Security is a process, not a product* · *No substitute for thinking* · *A fool with a tool is still a fool*.
8. **No waterfall**; security tools in CI, but they aren't enough.
9. **Protect + Detect + Respond**, all needed.
10. **CVE** (instance) vs **CWE** (kind); coordinated disclosure with a 14-90 day embargo; **OWASP Top 10** and **CWE Top 25** cover 90-99%.

## Review questions
<details><summary>What is the difference between authentication and authorization?</summary>
Authentication verifies <b>who you are</b>; authorization decides <b>what you may do</b>. You can be authenticated but not authorized.</details>

<details><summary>Is password + security question MFA?</summary>
No: both are "something you know". MFA requires factors of different kinds.</details>

<details><summary>What are the 4 options for handling a risk? Give an example of avoidance.</summary>
Acceptance, Avoidance, Transfer, Control. Avoidance: don't collect a piece of personal data, so you can't lose it.</details>

<details><summary>Why doesn't every vulnerability have a CVE?</summary>
A CVE must be requested from a CNA and is only assigned to publicly released software, usually not to online services or custom software.</details>

<details><summary>What makes consent valid under the GDPR?</summary>
Specific, informed, given by a clear affirmative action (no pre-ticked checkboxes), withdrawable at any time.</details>

<details><summary>What does defense-in-breadth mean?</summary>
Considering security in every process: requirements, design, component selection, code, verification, deployment.</details>

<details><summary>Scenario: a user signs in with a password and then enters a code from a hardware token. Which factors are used, and is it MFA?</summary>
Something you <b>know</b> (password) + something you <b>have</b> (token). They're different factor types, so it's MFA.</details>

<details><summary>Which security goal does each attack violate? (a) an attacker reads payslips · (b) changes an order's price · (c) floods the server with requests · (d) a user denies making a transfer and there's no way to prove it.</summary>
(a) <b>Confidentiality</b> · (b) <b>Integrity</b> · (c) <b>Availability</b> · (d) <b>Non-repudiation</b>.</details>

<details><summary>DAC, MAC or RBAC? (a) whoever creates a file decides who can read it · (b) documents carry "Secret" labels and users have a clearance level · (c) anyone with the "accountant" role can approve invoices.</summary>
(a) <b>DAC</b> · (b) <b>MAC</b> · (c) <b>RBAC</b>.</details>

<details><summary>What is an abuse case (misuse case) and what is it for?</summary>
The opposite of a use case: it describes how someone might use the system to <b>cause harm</b> and how the system must respond. It helps you think like an attacker while writing requirements.</details>

<details><summary>What's the difference between "trusted" and "trustworthy"?</summary>
<b>Trusted</b> = someone <i>believes</i> the entity meets expectations (even without reason). <b>Trustworthy</b> = there's <b>sufficient evidence</b> that it does.</details>

<details><summary>A US-based company processes data of tourists who are in Italy. Does the GDPR apply? What's the maximum fine?</summary>
Yes: the GDPR protects people <b>located in the EU</b>, wherever the processing happens and whatever their citizenship. Fines up to <b>€20 million</b> or <b>4% of worldwide annual turnover</b>, whichever is higher.</details>

<details><summary>You need one dataset for testing and one for analytics. Anonymization or pseudonymization, and why?</summary>
Testing: <b>anonymization</b> (irreversible, the data is often no longer personal). Analytics: <b>pseudonymization</b> (reversible with the key: you can correlate the same user's actions without knowing who they are).</details>

<details><summary>Risk handling: classify each choice. (a) you use an external login service instead of writing one · (b) you write in a memory-safe language · (c) you train the team on common mistakes · (d) you document a low risk and keep an eye on it.</summary>
(a) <b>Transfer</b> · (b) <b>Avoidance</b> (that bug class doesn't exist) · (c) <b>Control</b> · (d) <b>Acceptance (& monitoring)</b>.</details>

<details><summary>What are the 5 functions of the NIST Cybersecurity Framework, and how does the course reduce them?</summary>
Identify, Protect, Detect, Respond, Recover. The course reduces them to <b>Protect</b> (including Identify), <b>Detect</b>, <b>Respond</b> (including Recover).</details>

<details><summary>What's the difference between Continuous Delivery and Continuous Deployment?</summary>
<b>Continuous Delivery</b>: the software is always production-ready, but releasing may need approval. <b>Continuous Deployment</b>: deployment to production is automatic.</details>

<details><summary>What is timed coordinated disclosure?</summary>
The finder reports the vulnerability <b>privately</b> to the supplier, who gets an <b>embargo</b> (usually 14–90 days) to fix it. Then it's made public, even if it hasn't been fixed.</details>

<details><summary>Who assigns CVEs, and is the number a yearly counter?</summary>
<b>CNAs</b> (CVE Numbering Authorities); MITRE is the CNA of last resort. Each CNA has a block of numbers, so the number is <b>not</b> a yearly counter.</details>

<details><summary>What are a backdoor and a logic bomb?</summary>
<b>Intentional</b> vulnerabilities. Backdoor: a hidden unauthorized access path. Logic bomb: malicious code that triggers when certain conditions are met.</details>

## Links
- Design principles (least privilege, complete mediation…) → [04](04-secure-design-principles.md)
- Supply chain → [05](05-reusing-external-software.md)
- Storing passwords (Argon2id) → [14](14-cryptography.md)
- Receiving and sending vulnerability reports, OWASP Top 10 / CWE Top 25 in detail → [15](15-other-topics.md)
