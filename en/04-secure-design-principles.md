# LFD121 – Chapter 04. Secure Design Principles
*Secure design principles* · Part 1 – Requirements, Design, and Reuse · Lesson: **Secure Design Basics**

> Source: [OpenSSF – LFD121, "Design" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#design) (CC-BY 4.0). My own summary.

## Objectives
1. Know what **secure design principles** are and the main ones.
2. Understand **least privilege**.
3. Understand **complete mediation** (non-bypassability) and its typical mistakes.
4. Do **input validation in a trusted environment**.
5. Know the other **Saltzer & Schroeder** principles and the additional principles.

## In short
- **Design** = breaking the problem into collaborating components. It is revisited continuously.
- Design principles are **rules of thumb**, not guarantees: *they help you think, they don't replace thinking*.
- Identify the **trust boundary** and **sensitive data**, and **document** the design.
- **Saltzer & Schroeder (1975), 8 principles**: least privilege, complete mediation, economy of mechanism, open design, fail-safe defaults, separation of privilege, least common mechanism, psychological acceptability.
- **Code you need to trust must run in an environment you can trust.** Client-side checks (HTML, JS, WASM, mobile apps) **don't count** for security.
- Other principles: avoid **race conditions (TOCTOU)**, **harden**, **keep secrets secret**, trust only **trustworthy channels**, **separate data and control**.

---

## 1. Secure design basics
- **(Architectural) design** = deciding how to split the problem into components (classes, methods, services) and how they interact. Not user-interface design.
- **Redo it** whenever what the software does changes or you realize the design doesn't work.
- **Principles**:
  - are wisdom distilled from experience;
  - sometimes don't apply or conflict with each other (e.g. simplicity vs functionality);
  - usually make software more secure when applied.

### Trust boundary
**Trust boundary** = the border between components you trust and those you don't necessarily trust.
- **Server-side app**: you trust the server, OS and container runtime, **not the clients**. The boundary is between server and client.
- **Mobile app with your own server**:
  - you trust the server, **not** the channel (use **TLS**) nor other apps;
  - the user may be an attacker, so some secrets must **never be in the app**.
- Identify **sensitive data** (PII, passwords, private keys) and **how it moves** through the system: you can't protect what you don't know the location of.

### Document and review the design
- **Record decisions** that affect security, including third-party components. Plain text works, or a **DFD** (*Data Flow Diagram*) showing trust boundaries and sensitive data.
- **Why**:
  - lets you, others and AI systems review the design;
  - stops a *"quick fix"* from undoing a security decision.

### Look beyond your own system
- Your system **contains** other systems (libraries, cloud services) and is **contained** in larger ones (corporate network, cloud).
- **Conflicting assumptions**: a major cause of vulnerabilities. E.g. your app assumes an internal service already validated the data, and the service assumes your app did.
- Apply principles and trust boundaries **consistently** across the whole environment, helped by documentation and standards. Management involvement is often needed (course LFD125).

---

## 2. Saltzer & Schroeder's 8 principles (1975)
From the paper *"The Protection of Information in Computer Systems"*. They concern the **protection system**, i.e. the part security depends on. Still valid today.

| # | Principle | Alias | One-line idea |
|---|---|---|---|
| 1 | **Least privilege** | – | every user and program uses the **least privilege** necessary |
| 2 | **Complete mediation** | non-bypassability | **every** access is checked, and the check cannot be bypassed |
| 3 | **Economy of mechanism** | simplicity | the part security depends on must be **small and simple** |
| 4 | **Open design** | no security through obscurity | security must not depend on the attacker **not knowing** how the system works; secrets only in a few easily changed items (passwords, keys) |
| 5 | **Fail-safe defaults** | fail-secure defaults | the default installation is **secure**; when in doubt, **deny** |
| 6 | **Separation of privilege** | e.g. **2FA** | access depends on **more than one condition** |
| 7 | **Least common mechanism** | minimize sharing | **share as little as possible** (files, directories, kernels, machines) with those of different privilege or untrusted |
| 8 | **Psychological acceptability** | easy to use | protection must be **easy to use**, so users apply it correctly automatically |

> **"Privilege separation"** (splitting a program into parts with different privileges) **is not** separation of privilege: it's an example of **least privilege**.

---

## 3. Least privilege
**Idea**: every user or program has **the least privileges possible**. This limits the damage from accidents, errors and attacks, and reduces privileged interactions. It also applies **inside** the program: only the minimal part that needs privileges should have them.

### How to apply it
1. **No special privileges**, if possible. E.g. avoid **setuid/setgid** programs on Linux; prefer an explicit privileged login (**sudo**).
2. **Minimize** privileges and accessible data. E.g.:
   - a dedicated user or group instead of root;
   - a DB user with limited permissions (**SQL `GRANT`**, **Redis ACLs**).
3. **Permanently give up privileges as early as possible** (e.g. drop uid/gid/capabilities on Linux).
4. If you can't give them up, **minimize the time** they are active. Less effective: if the attacker runs arbitrary code, they get them anyway.
5. **Split the program into modules** and give privileges to only one or a few. The privileged module doesn't trust the others (**mutually suspicious design**). Useful tools: containers, VMs, **seccomp**, security wrappers. They must be **configured well** and aren't infallible.
6. **Minimize the attack surface**, i.e. operations an attacker can reach (APIs, open ports):
   - if the public doesn't need it, don't expose it;
   - no **debug operations in production**.
7. **Validate input** before accepting it, in a way that can't be bypassed (see complete mediation).
8. **Sandbox**: run the program, or part of it, in an environment with reduced capabilities.
9. **Minimal permissions on files and resources**: no world-writable files (even world-readable is questionable). On Android a world-writable file can be modified by a malicious app.
   - **CWE-732** *Incorrect Permission Assignment for Critical Resource*.
   - **CWE-276** *Incorrect Default Permissions*: the worst case, insecure permissions **by default**.

### Examples
- **Web app**: don't serve **include** or **configuration** files (they may contain passwords). Keep everything that shouldn't be served out of the **DOCROOT**.
- **`/etc`**: not writable by users, and if possible not even readable.
  - Prefer **`.d` directories** (e.g. `/etc/app.d/`): the file with secrets can have stricter permissions, and package managers handle them easily.
- **External APIs (REST/GraphQL)**:
  - no "write" operations unless needed;
  - limit **who** can write (e.g. only the data's owner);
  - if possible, make sure the software can't write *even if compromised*.
- **Typical mistake**: not dropping privileges in every case, e.g. because an exception skips the drop code.
  - **CWE-269** *Improper Privilege Management*.

---

## 4. Complete mediation (non-bypassability)
- **Every request** from a not-fully-trusted source (beyond the trust boundary) must be checked **before** acting: **authenticated, authorized, valid input**.
- **Public interfaces**: authn/authz may be skipped, but **input must still be validated**.
- **Chokepoints**: define mandatory passage points (e.g. a clear, non-bypassable API) and **document them**, so nobody can reach internal interfaces directly.

### Insecure designs
| Case | Why it's insecure |
|---|---|
| **Client-side HTML validation** (`<input maxlength="100">`) | the attacker controls the browser and can send anything. Fine only for accidental mistakes |
| **Validation in JavaScript/WASM in the browser** | code sent to the client is easily bypassed |
| **Direct DB access from the client** | violates least privilege and makes validation hard |
| **Mobile app doing the security checks** | the attacker can modify the app or write another one; other apps may be malicious too |
| **Client trusting an untrusted server** (e.g. a browser trusting any site) | the remote server can send malicious data |

> The message is **not** "server good, client bad".
> **Code you need to trust must run in an environment you can trust**, not on a system the attacker might control.

### Secure design
- Client-side checks are fine as **fast feedback**.
- **All** security checks must be done (or redone) **on the server**. It's not duplication: the client-side ones never counted.
- No direct DB access. If truly needed, minimal privileges (e.g. a **read-only view**).
- **Obfuscation doesn't help** (e.g. JS minification is for reducing bytes, not hiding): obfuscated code is easily deobfuscated.

### Warning signs
- HTML, JS or mobile apps doing security validation **without** it being repeated in a trusted environment.
- A **network-exposed database** accessed by clients (browsers, apps).
- A **hijackable network channel**: only properly used **TLS (https)** and **SSH** resist hijacking.
- This mistake is **very expensive to fix** later: it can require rewriting a lot of code.

### Running trusted code in untrusted environments?
You can try, but it usually goes badly. It's an advanced topic:
- **homomorphic encryption**: orders of magnitude slower, only for specific cases;
- **Intel SGX**: broken repeatedly;
- **anti-cheat systems**: routinely broken.

> Prefer simple solutions that don't trust systems attackers control.

---

## 5. The other S&S principles in detail
- **Economy of mechanism**: if the critical part is simple, it's easy to review and hard to get wrong.
- **Open design**:
  - what is distributed doesn't stay secret (decompilers);
  - an open design allows public review;
  - **open source** naturally implements this principle, but it must *actually* be reviewed.
- **Fail-safe defaults**:
  - no empty or default passwords: **force** choosing one at installation;
  - secure default permissions (CWE-276).
- **Separation of privilege**: if there's a login, **support 2FA**.
- **Least common mechanism**: e.g. a cloud shared with potential adversaries. It's a **trade-off**:
  - the provider often isolates and monitors better than you;
  - if the risk is too high: single-tenant or private cloud.
- **Psychological acceptability**:
  - if security is inconvenient, people bypass it;
  - security and usability are often **not** in conflict: bad usability "for security" signals software not designed to be secure.

---

## 6. Other design principles
### Race conditions and TOCTOU 
- **Race condition** = correct behavior depends on the order of events, but that order isn't controlled (usually a shared resource without synchronization).
- **TOCTOU** (*Time Of Check – Time Of Use*): between the authorization **check** and the **use**, the attacker changes the situation.
- **Solution**: APIs that **check and act atomically**.
  1. **Create resources with minimal privileges** and widen them later; don't create them wide and then narrow them.
  2. wrong: `access()` followed by `open()` → right: just `open()`, which already checks permissions.
  3. **Exclusive creation**: `O_EXCL` in `open()`, `"x"` in `fopen()`.
- **Temporary files**: in shared directories the attacker can create the file before you.
  - Using `O_EXCL` alone still allows DoS. You need a random name, exclusive creation, minimal permissions and a retry loop.
  - Use dedicated functions: Python **`tempfile`**, shell **`mktemp`**.
- **CWE-362** (race condition) · **CWE-377** (insecure temporary file).

### Hardening
- Defects happen, but **they shouldn't become vulnerabilities**. Design the system so a single defect doesn't lead to total compromise.
- Examples: **CSP** (*Content Security Policy*), **ASLR** (*Address Space Layout Randomization*). Enable them, or let users do so.

### Keep secrets secret
- **No real secrets in source code**: version control spreads it further than you think.
- Passwords for inbound authentication: **iterated per-user salted hash** (**argon2id, bcrypt, PBKDF2**). See [14](14-cryptography.md).
- **https**, not http.
- No secrets as **command-line parameters**: other processes can see them.

### Trust only trustworthy channels
- **https** lets you verify the server certificate and prevents data from being intercepted or modified.
- **Don't mix data of different trust levels**: secrets in a **completely separate** area, not in a configuration file that does other things too.
- **LLMs**: input is a single stream, so user commands and commands hidden in a file get mixed up (**prompt injection**). Harness countermeasures are porous.

### Separate data and control
- Passive data must not be able to become executed code. Another form of least privilege.
- **XSS** and **SQL injection** are, at heart, failures of this principle.
- **CSP example**: no inline scripts or styles, only from trusted sources. Greatly reduces the likelihood and impact of XSS.
- **In your APIs**: **out-of-band** signaling, i.e. parameters with different trust in **separate, typed fields**, not a single text string with metacharacters to interpret.
- **Insecure Design** = OWASP Top 10 2021 **#4**.

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>2.1</b> If you follow design principles, is the software always secure?</summary>
<b>False</b> — <i>Why:</i> they're guidance; you still need to think</details>

<details><summary><b>2.2</b> If I keep how the system works secret, is it secure?</summary>
<b>False</b> — <i>Why:</i> <b>open design</b>: it must stay secure even if the attacker knows how it works</details>

<details><summary><b>2.3</b> Can SQL <code>GRANT</code> be used to apply least privilege?</summary>
<b>True</b> — <i>Why:</i> the program can't modify certain data even if compromised</details>

<details><summary><b>2.4</b> Can the server trust checks done in React code it sent to the browser?</summary>
<b>No</b> — <i>Why:</i> the attacker controls the browser and can modify the code or responses</details>

<details><summary><b>2.5</b> Which are accepted principles? — (a) secure by default · (b) 2FA · (c) minimize sharing across privilege levels · (d) ease of use · (e) hard-to-understand code · (f) secret mechanism design</summary>
<b>(a) True, (b) True, (c) True, (d) True, (e) False, (f) False</b></details>

<details><summary><b>2.6</b> Which additional principles are valid? — (a) avoid TOCTOU · (b) hardening · (c) passwords in code · (d) mixing control and data</summary>
<b>(a) True, (b) True, (c) False, (d) False</b></details>

---

## Key takeaways
1. Principles are **rules of thumb**: they help you think, they don't replace it.
2. **Trust boundary**, sensitive data, **documented** design (DFD). Watch out for **conflicting assumptions** between systems.
3. **S&S, the 8 principles** → mnemonic: *"Least Complete Economy Opens Fail-Safe Separation, Least Common Psychology"*.
4. **Least privilege**: no setuid, `GRANT`, early permanent drop, separate modules, minimal attack surface, no debug in production, tight permissions (CWE-732/276/269).
5. **Complete mediation**: every request authenticated, authorized and validated **on the server** (in a trusted environment). Client checks are UX only. Obfuscation doesn't count.
6. **TOCTOU**: atomic check and use (`open()` without `access()`, `O_EXCL`, `tempfile`/`mktemp`).
7. **No secrets in code**, argon2id/bcrypt/PBKDF2, https, no secrets on the command line.
8. **Separate data and control** (CSP; XSS and SQLi violate this principle). Insecure Design = OWASP #4.

## Review questions
<details><summary>Why isn't client-side JavaScript validation enough?</summary>
Because the attacker controls the browser and can modify the code or send requests directly. Security checks must be done (or redone) on the server, i.e. in a trusted environment.</details>

<details><summary>What's the difference between "separation of privilege" and "privilege separation"?</summary>
Separation of privilege = access requires multiple conditions (e.g. 2FA). Privilege separation = splitting the program into parts with different privileges, which is an example of least privilege.</details>

<details><summary>What is TOCTOU and how is it prevented?</summary>
A race condition between the authorization check and the use of the resource. Prevented with atomic operations: direct open() instead of access()+open(), exclusive creation (O_EXCL), safe temporary-file functions.</details>

<details><summary>What does open design say, and why does it favor open source?</summary>
Security must not depend on the mechanism being secret, only on a few easily changed secrets (keys, passwords). Open source makes the design public and reviewable, but someone must actually review it.</details>

<details><summary>Give three examples of fail-safe defaults.</summary>
No default password (force one at installation); restrictive default permissions; deny when unsure whether an action should be allowed.</details>

<details><summary>What are Saltzer & Schroeder's 8 principles?</summary>
Least privilege, complete mediation, economy of mechanism, open design, fail-safe defaults, separation of privilege, least common mechanism, psychological acceptability.</details>

<details><summary>Which principle does each case violate? (a) the web server runs as root · (b) an <code>/admin</code> endpoint doesn't check authorization · (c) the product installs with password <code>admin/admin</code> · (d) security relies on a secret algorithm.</summary>
(a) <b>Least privilege</b> · (b) <b>Complete mediation</b> · (c) <b>Fail-safe defaults</b> · (d) <b>Open design</b>.</details>

<details><summary>What is a trust boundary? Where is it in a classic web app?</summary>
The boundary between components you trust and components you don't necessarily trust. In a server-side web app it's between <b>server and client</b>: you trust the server, OS and runtime, not the browser.</details>

<details><summary>What is a "conflicting assumption" between systems? Give an example.</summary>
Two components each assume the other performs a check, so nobody does. E.g. the app thinks the internal service already validated the data, and the service thinks the app does.</details>

<details><summary>List at least 4 concrete ways to apply least privilege.</summary>
Avoid setuid/setgid · DB user with minimal <code>GRANT</code>s · drop privileges permanently and early · split the program into modules (containers, seccomp) · minimize the attack surface (no debug in production) · sandboxing · tight file and resource permissions.</details>

<details><summary>Code: a program drops privileges at the end of a function, but may throw an exception before that. What's the problem and which CWE is it?</summary>
If the exception skips the drop code, the program keeps elevated privileges. It's <b>CWE-269</b> <i>Improper Privilege Management</i>. Drop privileges as early as possible, on every path.</details>

<details><summary>A mobile app connects directly to the production database with an account that can write. What's wrong and how do you fix it?</summary>
It violates least privilege and complete mediation: anyone extracting the credentials from the app gets into the DB. You need a server-side API that authenticates, authorizes and validates. If direct access is unavoidable, minimal privileges (e.g. a read-only view).</details>

<details><summary>Does minifying or obfuscating JavaScript protect client-side security logic?</summary>
No: it's easily deobfuscated, and the code runs on a machine the attacker controls anyway. Minification only reduces bytes.</details>

<details><summary>Does shared cloud violate least common mechanism? How do you decide?</summary>
Partly, yes: you share hardware with potential adversaries. It's a <b>trade-off</b>: the provider often isolates and monitors better than you would. If the risk is too high, use single-tenant or private cloud.</details>

<details><summary>How do you safely create a temporary file in a shared directory like <code>/tmp</code>?</summary>
With the dedicated functions (Python <code>tempfile</code>, shell <code>mktemp</code>): random name, exclusive creation (<code>O_EXCL</code>), minimal permissions and retries on collision. <code>O_EXCL</code> with a predictable name still allows a DoS.</details>

<details><summary>Why shouldn't secrets be passed as command-line arguments?</summary>
Because process arguments are visible to other users and processes on the machine (e.g. via <code>ps</code>).</details>

<details><summary>What does "separate data and control" mean, and which vulnerabilities violate it?</summary>
Passive data must not be able to become executed instructions. <b>SQL injection</b> and <b>XSS</b> violate it; prompt injection in LLMs is the same problem. Fix: parameters in separate, typed fields (out-of-band), CSP.</details>

<details><summary>What is hardening? Give two examples.</summary>
Designing so a single defect doesn't turn into total compromise. E.g. <b>CSP</b> against XSS, <b>ASLR</b> against memory exploits.</details>

## Links
- Requirements, CIA, authn/authz → [03](03-security-basics.md)
- Input validation in detail → [07](07-input-validation.md)
- XSS, CSP → [10](10-sending-output.md) · SQL injection → [09](09-calling-other-programs.md)
- Storing passwords → [14](14-cryptography.md)
