# LFD121 – Chapter 13. Threat Modeling
*Threat modeling (attack modeling)* · Part 3 – Verification and More Specialized Topics · Lesson: **Security Threat Modeling**

> Source: [OpenSSF – LFD121, "Threat Modeling" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#threat-modeling) (CC-BY 4.0). My own summary.

## Objectives
1. The basics of **threat modeling**.
2. What **STRIDE** is and how to apply it.

## In short
- **Threat modeling** = examining requirements and design to understand **how an attacker could exploit the system**, and preventing it **before** writing code. It means *thinking like an attacker*.
- **When to do it**: larger systems, with clear **trust boundaries** and real risk. Not needed for a small component with no security relevance.
- **Define the scope**: also consider the **"system of systems"**, i.e. the seams between different systems.
- **Where to start**: the **attacker**, the **assets** or the **design**. For developers, the **design** is often easiest.
- **Methods**: attack trees, **PASTA**, **Trike**, **OCTAVE**… and **STRIDE** (Microsoft), simple and design-centric.
- **STRIDE** = **S**poofing · **T**ampering · **R**epudiation · **I**nformation disclosure · **D**enial of service · **E**levation of privilege.
  - Draw a **DFD** (processes, data stores, flows, interactors, trust boundaries) and for **each element** ask which STRIDE threats apply.
- Not doing threat modeling is part of **OWASP 2021 #4 Insecure Design**.

---

## 1. Introduction to threat modeling
- **The course's definition**: the process of examining **requirements and design** to understand how an attacker might exploit or break into the system, so you can **prevent** the problems.
  - "Attack modeling" is treated as a synonym (industry terminology varies a lot).
- **Advantage**: it can be done **before** the design is decided or code is written.
- **When it's not worth it**: without significant security risk, or for a small component in a system not focused on security (e.g. a small JS text-manipulation function).
  - It makes sense for **larger systems** with **clear trust boundaries**.

### Scope
- It's tempting to look only at your own system, but it pays to include **external components and services**, to find threats that exploit the **seams between systems**.
- A **"system of systems"** view surfaces **conflicting assumptions** and lets you apply design principles consistently across the whole environment.
- A broader scope requires **more information and time**: choose the right one.
- **Management** collaboration is needed (data, prioritizing threats and mitigations, people). Course suggested for managers: **LFD125**.

### Where do you start?
| Starting point | Questions | Notes |
|---|---|---|
| **Attacker** | goals, capabilities, way of operating | security experts often start here; requires knowing attackers well |
| **Assets** to protect | what's valuable? | many organizations have surprising trouble figuring out which assets matter most |
| System **design** (including the system of systems) | how is the problem decomposed? | **the most natural for developers**, who decompose problems for a living |
- Consider **all three** at least a little: only the emphasis changes.

### Methods
- **Attack trees**: start from an event the attacker wants to cause and work backwards to how it could happen. Works, but requires **expertise in attacks**, which few developers have.
- **PASTA** (*Process for Attack Simulation and Threat Analysis*):
  - **7 stages**, attacker- and risk-centric;
  - brings together business objectives and technical requirements, involving decision makers;
  - requires a lot of expertise and active business participation.
- **Trike**:
  - an audit framework that builds an **actors × assets** matrix;
  - for each cell defines CRUD permissions (allowed, disallowed, allowed with rules);
  - then identifies threats (elevation of privilege, DoS). Asset identification is central.
- **OCTAVE**: risk-based strategic assessment, focused on **organizational** risks, not technological ones.
- Some approaches analyze an **organization**, so they work poorly for software used by many different organizations.
- **There's no perfect method**: many developers find **STRIDE** easy to start with.

---

## 2. STRIDE
- A **design-centric** approach developed by **Microsoft**: essentially a **structured brainstorm** of threats and mitigations. The variant used here is **STRIDE-per-element**.
- *Better a simple method you actually use than a complex one you don't.*
- Among the oldest, best known and simplest. References: Hernan, Lambert, Ostwald and Shostack (2006); the book **"Threat Modeling: Designing for Security"** by **Adam Shostack**; GitHub's *How we threat model* (2020).

### The 5 threat modeling steps (Microsoft)
1. **Define security requirements.**
2. **Create an application diagram** (the DFD).
3. **Identify threats** (applying STRIDE to the elements).
4. **Mitigate threats.**
5. **Validate** that threats have been mitigated.

### The DFD (Data Flow Diagram)
| Element | Symbol |
|---|---|
| **Process** | circle |
| **Data store** | two horizontal lines above and below the name (or a cylinder) |
| **Data flow** (including over the network) | arrow |
| **Interactor** (external entity, e.g. a user) | simple icon (stick figure) |
| **Trust boundary** | **dashed** line |
- **Elements** = everything except trust boundaries (processes, data stores, flows, interactors).
- **Rules of thumb**:
  - every data store has **at least one input and one output** (*"no data coming out of thin air"*);
  - **only processes** read and write data stores (*"no psychokinesis"*);
  - **similar elements within the same trust boundary are collapsed** (*"make the model simple"*).

### The 6 threats
| Letter | Threat | Property violated | Example |
|---|---|---|---|
| **S** | **Spoofing** (faking identity) | **Authentication** | forged "remember-me" cookie |
| **T** | **Tampering** (modifying data) | **Integrity** | price modified in a hidden field |
| **R** | **Repudiation** (denying having done something) | **Non-repudiation** | logging disabled: nobody knows who ran `DELETE` |
| **I** | **Information disclosure** | **Confidentiality** | stack trace shown to the user |
| **D** | **Denial of service** | **Availability** | SYN flood |
| **E** | **Elevation of privilege** | **Authorization** | `/admin` accessible without a check |
> The "property violated" column and the threat/element mapping below are Microsoft's standard ones. In the course they appear in an image (SEI/Microsoft).

**STRIDE-per-element: which threats apply to each element type**
| Element | S | T | R | I | D | E |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Interactor (external entity) | X | | X | | | |
| Process | X | X | X | X | X | X |
| Data store | | X | X* | X | X | |
| Data flow | | X | | X | X | |

\* *Repudiation* for data stores applies mainly when the data store holds **audit logs**.

- **Tools**: a drawing program, word processor or spreadsheet is enough. Dedicated tools exist: **Microsoft Threat Modeling Tool**, **OWASP Threat Dragon**.
- Threat modeling **doesn't guarantee** finding all problems, and can be overkill without significant threats. But with real threats, STRIDE is a simple way to think through key questions **before** investing a lot of time.
- Not doing threat modeling is part of **OWASP 2021 #4 Insecure Design**.

---

## 3. Course exercise: identifying threats
**Scenario**: a web app modeled as three nodes: **Web Server / Infrastructure** (network-facing server, OS, web server), **Web Application** (application code, frameworks, sessions), **Database**. For each node, one threat per STRIDE letter.

> Try classifying them yourself before opening the solution.

| # | Threat (summarized) |
|---|---|
| T1 | stolen credentials → **direct** TCP connection **to the DB** as the app's service account, bypassing the application |
| T2 | an unhandled exception shows the **stack trace** (paths, versions, maybe keys) in the HTTP response |
| T3 | a **SYN flood** exhausts the server's TCP slots |
| T4 | someone with write access to the backup server **alters the DB backup**; on restore the false data overwrites the real data |
| T5 | changing `/user/profile` to **`/admin/users`** gives access to the admin panel with no checks |
| T6 | web server with **request logging disabled**: impossible to reconstruct an incident |
| T7 | DB backup **in plaintext** on a network drive readable by all employees |
| T8 | **forged "remember-me" cookie** → treated as a logged-in user |
| T9 | with a shell on the server, the attacker **modifies the web server configuration** to forward `/api/payment` to an attacker host |
| T10 | **DB audit log disabled**: nobody knows who ran `DELETE FROM orders` |
| T11 | **deeply nested JSON**: the framework's deserialization library exhausts the heap |
| T12 | the server's **DNS resolver** is compromised: calls to payment and fraud services go to fake hosts |
| T13 | the DB service account has **full privileges and can grant them** to others: the attacker creates admin accounts |
| T14 | **price in a hidden HTML field**, accepted without rechecking server-side |
| T15 | the **`.git` directory inside the document root**: the whole repo history can be downloaded, secrets included |
| T16 | the app logs that a password-reset email was sent but **not which admin** requested it |
| T17 | the web server **runs as root**: any RCE gives full OS privileges |
| T18 | a flood of connections **to the DB port** with handshakes never completed: exhausts the connection pool |

<details><summary><b>Solution</b></summary>

| Node | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| **Web Server / Infra** | T12 | T9 | T6 | T15 | T3 | T17 |
| **Web Application** | T8 | T14 | T16 | T2 | T11 | T5 |
| **Database** | T1 | T4 | T10 | T7 | T18 | T13 |

**Key distinctions**
- **Spoofing vs Elevation of privilege**:
  - with spoofing the attacker **pretends to be someone else** (T8: a specific user; T1: the service account);
  - with EoP they **stay themselves but gain extra capabilities** (T5: a normal user reaching admin; T13: creates fully privileged accounts).
- **Tampering vs Spoofing**: tampering **modifies a persistent artifact** (T9: the configuration; T4: the backup; T14: the price); spoofing **claims an identity** (T12: fake DNS hosts).
- **Repudiation vs Information disclosure**: repudiation is **being unable to attribute** an action to someone (T6, T10, T16); disclosure is **data read by those who shouldn't** (T2, T7, T15).
- **Which node**: what matters is **where the flaw is**.
  - T15 → web server (static-file configuration, the app isn't even invoked);
  - T11 → application (the web server forwards raw bytes, the crash is in the framework's library);
  - T1 and T18 → database (they connect directly to the DB, bypassing the application).
</details>

## 4. Course exercise: mitigating threats
**Scenario**: a server-side web app that accepts input, queries a DB and communicates with browsers.

| Threat | Mitigation |
|---|---|
| **T1** – a string in the username closes the query and appends an always-true condition → login as the first account | ? |
| **T2** – a comment with a `<script>` stored as-is; whoever views it sends their session token to the attacker | ? |
| **T3** – an attacker on the same network reads the session token from **unencrypted** traffic | ? |
| **T4** – an automated script tries thousands of common passwords on the login | ? |

Mitigations: **M1** limit on failed attempts (blocking or slowing) · **M2** mandatory TLS · **M3** HTML output encoding (`<` → `&lt;`) · **M4** parameterized queries.

<details><summary><b>Solution</b></summary>

| Threat | Mitigation | Why |
|---|---|---|
| T1 (**SQL injection**) | **M4** parameterized queries | input is always a literal value, never query syntax |
| T2 (**stored XSS**) | **M3** output encoding | the browser displays the text, doesn't execute it |
| T3 (**session eavesdropping**) | **M2** TLS | traffic is encrypted |
| T4 (**login brute force**) | **M1** rate limiting | makes trying large password lists impractical |
</details>

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>2.1</b> True statements — (a) threat modeling = examining requirements and design to understand how an attacker might break in, and preventing it · (b) many developers find it easier to start from the design · (c) "<b>always</b> do threat modeling"</summary>
<b>(a) True, (b) True, (c) False</b> — <i>Why:</i> not worth it for small components with no security relevance</details>

<details><summary><b>2.2</b> True statements about STRIDE — (a) uses a simplified representation of the design (usually a DFD) · (b) similar elements are collapsed if they don't cross a trust boundary · (c) "it's only for looking for information disclosure and tampering"</summary>
<b>(a) True, (b) True, (c) False</b> — <i>Why:</i> those are just the I and the T; there are also S, R, D, E</details>

---

## Key takeaways
1. **Threat modeling** = *thinking like an attacker* about requirements and design, **before** code. For larger systems with trust boundaries and real risk.
2. **Scope**: include the system of systems (seams, conflicting assumptions).
3. **Starting points**: attacker, assets, **design** (most natural for developers).
4. **Methods**: attack trees, PASTA (7 stages, business), Trike (actors × assets matrix with CRUD), OCTAVE (organizational), **STRIDE** (design).
5. **Microsoft's 5 steps**: requirements → diagram → threats → mitigations → validation.
6. **DFD**: process (circle), data store (two lines), flow (arrow), interactor (stick figure), **trust boundary (dashed)**. Rules: no data from thin air, only processes touch data stores, collapse similar elements.
7. **STRIDE** ↔ property violated: **S**→authn · **T**→integrity · **R**→non-repudiation · **I**→confidentiality · **D**→availability · **E**→authz.
8. Tools: **Microsoft Threat Modeling Tool**, **OWASP Threat Dragon**. Book: **Shostack**.
9. No threat modeling = **Insecure Design (OWASP #4)**.

## Review questions
<details><summary>What does the acronym STRIDE stand for?</summary>
Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege.</details>

<details><summary>What are the elements of a DFD, and how is a trust boundary drawn?</summary>
Processes (circles), data stores (two lines or a cylinder), data flows (arrows), external interactors (icons). A trust boundary is drawn as a dashed line and is not an element.</details>

<details><summary>What's the difference between spoofing and elevation of privilege?</summary>
Spoofing: the attacker pretends to be another identity (e.g. a forged cookie). Elevation of privilege: they stay themselves but gain capabilities they shouldn't have (e.g. reaching admin without a check).</details>

<details><summary>Why is it better for many developers to start from the design?</summary>
Because decomposing a problem is already their job, while knowing attackers deeply or figuring out which assets matter most is often hard.</details>

<details><summary>When isn't threat modeling worth it?</summary>
When there's no significant security risk, or for small components in a system not focused on security (e.g. a small text-manipulation library).</details>

<details><summary>What are Microsoft's 5 threat modeling steps?</summary>
1. define security requirements · 2. create an application diagram (DFD) · 3. identify threats · 4. mitigate them · 5. validate they're mitigated.</details>

<details><summary>Match each STRIDE letter to the property it violates.</summary>
<b>S</b>poofing → authentication · <b>T</b>ampering → integrity · <b>R</b>epudiation → non-repudiation · <b>I</b>nformation disclosure → confidentiality · <b>D</b>enial of service → availability · <b>E</b>levation of privilege → authorization.</details>

<details><summary>Which STRIDE threats apply to a data flow? And to an external interactor?</summary>
Data flow: <b>T, I, D</b>. External interactor: <b>S, R</b>. (Process: all six. Data store: T, I, D, plus R if it holds audit logs.)</details>

<details><summary>What are the three rules of thumb for drawing a DFD?</summary>
No data out of thin air (every data store has at least one input and one output); no psychokinesis (only processes read and write data stores); keep it simple, collapsing similar elements within the same trust boundary.</details>

<details><summary>Classify with STRIDE: a normal user changes the URL to <code>/admin/users</code> and sees the admin panel.</summary>
<b>Elevation of privilege</b>: they stay themselves but gain capabilities they shouldn't have. (Pretending to be another user would be spoofing.)</details>

<details><summary>Classify with STRIDE: the database backup sits in plaintext on a network share readable by all employees.</summary>
<b>Information disclosure</b>: data read by people who shouldn't read it.</details>

<details><summary>What's the difference between PASTA, Trike and OCTAVE?</summary>
<b>PASTA</b>: 7 stages, attacker- and risk-centric, involves the business. <b>Trike</b>: an actors × assets matrix with CRUD permissions, from which threats are derived. <b>OCTAVE</b>: strategic assessment of <b>organizational</b> risks, not technological ones.</details>

<details><summary>Why consider the "system of systems" in threat modeling?</summary>
Because many threats exploit the seams between different systems and their conflicting assumptions. A wider scope needs more information and time, though, so choose it deliberately.</details>

<details><summary>Which tools exist for threat modeling?</summary>
A drawing program or a spreadsheet is enough. Dedicated tools: <b>Microsoft Threat Modeling Tool</b> and <b>OWASP Threat Dragon</b>.</details>

## Links
- CIA, non-repudiation, abuse cases → [03](03-security-basics.md)
- Trust boundaries, DFDs, conflicting assumptions, Insecure Design → [04](04-secure-design-principles.md)
- SQLi → [09](09-calling-other-programs.md) · XSS, sessions → [10](10-sending-output.md) · rate limiting → [07](07-input-validation.md)
