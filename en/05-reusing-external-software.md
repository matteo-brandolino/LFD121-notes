# LFD121 – Chapter 05. Reusing External Software
*Reusing external software (supply chain)* · Part 1 – Requirements, Design, and Reuse · Lesson: **Using External Software Securely**

> Source: [OpenSSF – LFD121, "Reusing External Software" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#reusing-external-software) (CC-BY 4.0). My own summary.

## Objectives
1. Understand the security impact of external software.
2. Consider security when **selecting** software.
3. Consider security when **downloading and installing** it.
4. Understand why you must **update** it.
5. Avoid or replace **obsolete interfaces**.

## In short
- Modern software is **mostly reused**: **77% to 90% is open source**. Its vulnerabilities become yours.
- **Evaluate before adopting** (*OpenSSF Concise Guide*): do you really need it? Is it authentic? Is it maintained? Does it have good security practices? Is it easy to use securely? Does it have a clear license? Does it behave well?
- **Extensions and plugins must be evaluated separately**: the biggest risk often comes from there (WordPress: only **0.58%** of vulnerabilities are in the core).
- **Download the right package the right way**:
  - watch out for **typosquatting**;
  - use **https** and trusted sources;
  - avoid `curl | sh`;
  - verify **signatures** (Sigstore);
  - defend against **dependency confusion**.
- **Update**: always know which versions you use, no local forks, stay current, monitor CVEs. The **Equifax** case is the lesson.
- Reusing is **not** worse than rewriting: it's a **risk management** problem.

---

## 1. Reuse basics
- You reuse: the OS, container runtime, frameworks, libraries, extensions, plugins, themes, dev tools. **What** you reuse and **how you get it** affect security.
- xkcd *"Dependency"*: all modern digital infrastructure rests on a small project maintained by one person.
- **Extensions, plugins, themes** must be **evaluated separately**: a secure core doesn't make extensions secure.
  - **WordPress 2021** (PatchStack):
    - only **0.58%** of vulnerabilities were in the core;
    - **29%** of plugins with critical vulnerabilities received no patch;
    - an average site has **18** components.
- **OSS** = freedom to run, copy, distribute, study, modify and improve the software (*Free Software Definition*). The most used definition is the **Open Source Definition (OSD)** from **OSI**, which also maintains the list of approved licenses.
- On average an application is **77% OSS** (Black Duck 2024) and up to **90%** (Sonatype 2024).

---

## 2. Selecting (evaluating) open source software
Reference: **OpenSSF *Concise Guide for Evaluating Open Source Software*** (version 2025-03-28). Almost everything applies to closed source too.

| Area | What to check |
|---|---|
| **1. Initial assessment** | **Do you really need it?** Every dependency (and its transitive dependencies) widens the **attack surface**. **Is it authentic?** Not a personal or malicious fork (**typosquatting**): check the name, website, fork relationship, foundation, creation date, popularity |
| **2. Maintenance and sustainability** | Significant activity (commits) in the **last 12 months** · recent releases or announcements · **more than one maintainer**, ideally from different organizations · last release within 12 months · stable version (not `0.x`, alpha, beta). Unmaintained software = probably insecure |
| **3. Security practices** | **OpenSSF Best Practices badge** · dependencies up to date · repo protections (e.g. **branch protection**) · security audits and fixes of the flaws found · follows the *Concise Guide for Developing More Secure Software* or the **OpenSSF Baseline** · **assurance case** · fast fixes, fixes on older versions too, **LTS** · **OpenSSF Scorecard** score and known vulnerabilities on **deps.dev** · automated tests in CI and coverage · **no important known vulnerabilities** in the current version (OpenChain Security Assurance Spec) |
| **4. Usability and security** | API **easy to use securely** (e.g. supports parameterized queries) · **stable** API (an unstable API makes updates hard) · **secure defaults**: if the default or basic examples are insecure, **avoid it** · guidance on secure use · instructions for **reporting vulnerabilities** |
| **5. Adoption and license** | **Clear license**, OSI if OSS, compatible with your use. Those who don't clarify the license often neglect other practices too · is there a **more popular** similar name? (typosquatting) · is it **widely used**? · does it fit your problem? Avoid **Hype Driven Development** |
| **6. Practical testing** | Try it in an **isolated environment**: does it try to exfiltrate data? · does it add unnecessary indirect dependencies in production (e.g. dev or test dependencies)? |
| **7. Code evaluation** | Lots of `TODO`s? · **malicious code**? Check install scripts, exfiltration from `~/.ssh` and environment variables, encoded or obfuscated values that get executed, **recent commits** · try it in a **sandbox** · signs of attention to security (input validation, parameterized queries)? · existing security reviews (OpenSSF *Security Reviews*) · main issues reported by **static analysis** · do the tests pass? |

**Where to find the information**: project homepage and repo, the ecosystem's package registry, **deps.dev**, metrics.openssf.org, **libraries.io**, OpenHub, **LFX**.

Other guides: *Tidelift guide to choosing packages well*; *How to Evaluate OSS/FS Programs* (Wheeler).

### SBOM
- **SBOM** (*Software Bill of Materials*) = a **nested inventory** of the components that make up a piece of software.
- **Cross-ecosystem formats**: **SPDX**, **SWID**, **CycloneDX**.
- Helps answer the questions in the table. **Provide an SBOM yourself** to your users.

> **Real case – `jeIlyfish` / `python3-dateutil` (PyPI, 2019)**
> - `jeIlyfish` (with a **capital I** instead of an l) imitated `jellyfish` and **stole SSH and GPG keys**. It stayed online for almost **a year**.
> - `python3-dateutil` imitated `dateutil` and pulled in `jeIlyfish` as a dependency.
> - PyPI removed them the same day they were reported.

---

## 3. Downloading and installing securely
### A. The exact name (against typosquatting)
**Typosquatting** = a package or domain name **nearly identical** to a popular one, used to distribute malware. It's the **most common** technique of malicious OSS packages (Ohm et al., 2020).
- **Easily confused characters**: `-` and `_`, `1` and `l`, `0` and `O`, upper and lower case, **Unicode** characters identical to ASCII (Cyrillic, Greek).
- **Compare popularity** (downloads): usually the most downloaded one is right. **Ignore sponsored search results**: attackers pay to appear.
- **Check the release date**: usually the older one is right.

### B. The right way
1. Download from the **official site** or a **trusted redistributor** (distro repos, the language's standard registry).
2. **https**, not http.
3. Consider **downloading and installing a few days later**: if the site was temporarily compromised, someone will notice in the meantime.
4. **Avoid pipe-to-shell** (`curl … | sh`):
   - you can't delay installation or inspect what you run;
   - the server can **detect** who pipes to shell and target only them;
   - you lose version traceability.
   - More acceptable in an **isolated, throwaway** environment (e.g. a CI container). *Risk management, not total risk elimination.*
5. **Verify digital signatures** when practical. The problem is having the right public keys (**key management**). **Sigstore** simplifies signing and verification.
6. **Dependencies loaded at runtime** from external sites (JS, webfonts): if the site disappears or stops working, your system is no longer available. Assess their reliability and use well-known CDNs.

### C. Dependency confusion (substitution attack)
- **When it happens**: the system fetches dependencies from **multiple repositories**, and nothing forces package `P` (internal, private) to be taken from the right repo.
- **The attack**: publish a malicious `P` on a **public** repo, often with a **very high version number**. Widely exploited since 2021 (Alex Birsan hit Apple, Microsoft and others this way).
- **Countermeasures**:
  1. **A single feed** (one registry).
  2. **Controlled scopes**: for each package, declare where it must come from.
  3. **Prioritized feeds**: the most trusted one first; less trusted ones only if the first says "not found", and they **never override**.
  4. **Client-side verification**: **version pinning** with a **cryptographic hash** and integrity checking against the first download.
- Dependency confusion = a case of **CWE-427** *Uncontrolled Search Path Element*. Untrusted plugins, libraries and CDNs = **OWASP A08:2021** *Software and Data Integrity Failures*.

---

## 4. Updating reused software
### Managing components
1. Use **package managers, git, build tools, automated tests**: you must know **exactly which versions** you use and be able to update them quickly.
2. Use only **documented** interfaces and avoid obsolete ones.
3. **Expect** to have to update (including the platform), possibly urgently.
4. **No local forks** of OSS: integrating future fixes gets harder and harder. Take your changes **upstream**.
5. **Stay reasonably up to date**: if you fall too far behind, moving to the fixed version becomes extremely hard.
6. **Monitor** known vulnerabilities in the versions you use (→ **SCA**, ch. 12).

> **Real case – Equifax (2017)**
> - **Apache Struts**: critical vulnerability fixed on **March 6, 2017**. Equifax was notified by Apache, US-CERT and DHS.
> - Attack on **May 13**, patch only on **July 29**.
> - **~145.5 million** Americans affected (about 44% of the US population), with an **identity theft** risk lasting years.
> → **Updating quickly is a security requirement.**

### Also update *how* you use components
- **Avoid or replace obsolete or deprecated interfaces**:
  - sometimes they're deprecated precisely for security reasons;
  - sooner or later they're removed, and then you can't update quickly.
- **If you deprecate an interface**: plan a **long transition period** with old and new side by side. Forcing a quick change pushes users to **not update**.

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>3.1</b> Which are good signs of a component's security? — (a) easy to use securely · (b) has the OpenSSF Best Practices badge · (c) several active contributors in the last year · (d) <b>no license</b></summary>
<b>(a) True, (b) True, (c) True, (d) False</b> — <i>Why:</i> missing license is a negative sign</details>

<details><summary><b>3.2</b> Good ways to acquire software? — (a) double-check the name (<code>-</code>/<code>_</code>, <code>O</code>/<code>0</code>) · (b) https · (c) download and install a few days later</summary>
<b>(a) True, (b) True, (c) True</b></details>

<details><summary><b>3.3</b> Is reused software so dangerous you should always rewrite it?</summary>
<b>False</b> — <i>Why:</i> writing it yourself is risky too, and its authors have more experience: it's risk management</details>

---

## Key takeaways
1. Software is **77-90% OSS**: the supply chain **is** your security. **Evaluate extensions too.**
2. **Quick selection checklist**:
   - really needed?
   - authentic?
   - active in the last 12 months?
   - more than one maintainer?
   - Best Practices badge or Scorecard (deps.dev)?
   - no known CVEs?
   - secure defaults?
   - clear OSI license?
   - popular, but not hype?
3. **SBOM**: SPDX, CycloneDX, SWID.
4. **Typosquatting**: check name, popularity and date; ignore sponsored ads. (`jeIlyfish`)
5. **Download**: official source, https, optionally delayed install, **no `curl | sh`** (except in throwaway environments), signatures (**Sigstore**), beware runtime dependencies.
6. **Dependency confusion**: single feed, controlled scopes, feed priority, **pinning with hashes**. (CWE-427, OWASP A08)
7. **Update**: tracked versions, no local forks (go upstream), stay current, monitor with **SCA**. (Equifax)
8. Avoid **deprecated APIs**; if you deprecate, give a long transition.

## Review questions
<details><summary>What is dependency confusion and how is it prevented?</summary>
An attacker publishes a package on a public repository with the same name as an internal one, often with a higher version, and the system downloads it. Prevent it with a single feed, controlled scopes, feed priority and version pinning with hashes.</details>

<details><summary>Why is pipe-to-shell (curl | sh) risky?</summary>
You can't inspect or delay the installation, the server can selectively target those who use it, and you lose version traceability. It's acceptable only in isolated, throwaway environments.</details>

<details><summary>Why shouldn't you maintain a local fork of an OSS library?</summary>
Because integrating security fixes from later versions gets harder and harder. Better to take your changes upstream.</details>

<details><summary>What maintenance signals should you look for in an OSS project?</summary>
Commits and releases in the last 12 months, multiple maintainers (ideally from different organizations), a stable version, timely fixes and ideally an LTS version.</details>

<details><summary>What does the Equifax case teach?</summary>
An available, announced patch (Apache Struts, March 2017) left unapplied for months led to the theft of data on about 145 million people. Updating quickly is a security requirement.</details>

<details><summary>What are the 7 areas of the OpenSSF Concise Guide for evaluating open source software?</summary>
1. initial assessment (needed? authentic?) · 2. maintenance and sustainability · 3. security practices · 4. usability and security · 5. adoption and licensing · 6. practical testing · 7. code evaluation.</details>

<details><summary>Scenario: a library has a single maintainer, the last commit was 3 years ago and it's at version 0.4. What do you make of it?</summary>
Red flags: a single maintainer, no activity in the last 12 months, an unstable version (<code>0.x</code>). It's probably unmaintained, and therefore probably insecure: look for an alternative.</details>

<details><summary>A library's usage examples build SQL queries by string concatenation. Why does that matter when choosing it?</summary>
Insecure <b>defaults and examples</b> lead users to use it insecurely. The guide says to <b>avoid</b> components with insecure defaults or basic examples; prefer ones with APIs that are easy to use correctly (e.g. parameterized queries).</details>

<details><summary>What is typosquatting, and which three checks do you make before installing a package?</summary>
A name nearly identical to a popular package's, used to distribute malware. Checks: <b>the exact name</b> (<code>-</code>/<code>_</code>, <code>1</code>/<code>l</code>, <code>0</code>/<code>O</code>, Unicode), <b>popularity</b> (downloads; ignore sponsored results), <b>date</b> (the right one is usually the older one).</details>

<details><summary>Scenario: a company uses an internal <code>acme-utils</code> package from a private registry, but the build also looks at public npm. What can happen and how do you defend?</summary>
<b>Dependency confusion</b>: an attacker publishes <code>acme-utils</code> on npm with a very high version and the build downloads it. Defenses: a single feed, controlled scopes (e.g. <code>@acme/</code> from the private registry), prioritized feeds that never override, version pinning with hashes.</details>

<details><summary>Why can it make sense to install an update a few days after release?</summary>
If the site or package was temporarily compromised, someone will likely notice and report it in the meantime. It's a trade-off against the need to apply security patches quickly.</details>

<details><summary>What's the main difficulty in verifying package signatures, and which project simplifies it?</summary>
Getting the <b>right public keys</b> (key management). <b>Sigstore</b> simplifies signing and verification.</details>

<details><summary>What is an SBOM and which formats exist?</summary>
Software Bill of Materials: the nested inventory of a software's components (name, version, origin, license). Formats: <b>SPDX</b>, <b>CycloneDX</b>, <b>SWID</b>.</details>

<details><summary>Your site loads a JavaScript library from a third-party CDN on every visit. What risk does that introduce?</summary>
A <b>runtime dependency</b>: if the external site disappears, goes down or is compromised, your site breaks or serves malicious code. Assess the source's reliability or host the library yourself.</details>

<details><summary>Why must extensions (e.g. WordPress plugins) be evaluated separately from the main product?</summary>
Because most vulnerabilities are there: in 2021 only <b>0.58%</b> of WordPress vulnerabilities were in the core, and 29% of plugins with critical vulnerabilities never got a patch. A secure core doesn't make extensions secure.</details>

<details><summary>You're deprecating an API in your library for security reasons. How do you do it?</summary>
With a <b>long transition period</b> where the old and new APIs coexist. A forced, rapid change pushes users not to update, leaving them exposed.</details>

<details><summary>What kind of superfluous dependencies do you look for when test-driving a component?</summary>
Unnecessary <b>indirect</b> dependencies that end up in production, such as development or test dependencies. Each one widens the attack surface.</details>

## Links
- Software Composition Analysis (SCA) → [12](12-verification.md)
- Signatures and cryptographic hashes → [14](14-cryptography.md)
- Build and distribution environments → [15](15-other-topics.md)
