# LFD121 – Chapter 12. Verification
*Verifying software security* · Part 3 – Verification and More Specialized Topics · Lesson: **Verify Software Security**

> Source: [OpenSSF – LFD121, "Verification" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#verification) (CC-BY 4.0). My own summary.

## Objectives
1. Understand verification tools, including **false positives and false negatives**.
2. Know the main **static analysis** tools, especially **SAST**.
3. Know the main **dynamic analysis** tools: **fuzzers** and **web application scanners**.

## In short
- **Verification** = checking that the software meets its requirements. **Static** (without running the code) vs **dynamic** (running it on specific inputs); plus **hybrid**.
- **Every tool has FPs and FNs**, and reducing one usually increases the other.
  - **Existing project** → start with few rules and widen gradually.
  - **New project** → **very sensitive** tools from day one.
  - Either way, **in CI**.
- **Human review**: very effective, but expensive. Focus it on **entry points** and **authorization**.
- **Generic quality tools, compiler warnings, type checking** → enable them early.
- **SAST**: look for vulnerability patterns. **None finds everything**, so use more than one. There are specialized SASTs (ReDoS, **secret scanners**).
- **SCA**: identifies dependencies and their known **CVEs**. **Attackers decide when you must update**: you need automatic SCA + easy updates + automated tests + fast deployment. OWASP 2021 #6.
- **Tests**: automated, in CI, and above all **negative tests** (what must NOT happen). Rough coverage target: **≥90% statement, ≥80% branch**.
- **Fuzzing**: random or mutated inputs to provoke crashes. More effective with **asserts + ASan**. **Coverage-guided** fuzzers (AFL, libFuzzer) are the most effective. Returns **diminish** over time.
- **Web application scanners** (OWASP ZAP…): a "frenzied malicious user". Use in a **test environment**, with a dummy account.
- **Pen tests**, **security audits**, **OpenSSF Best Practices badge** (passing, silver, gold).

---

## 1. Verification basics
- **Verification** = determining whether something meets its requirements (including regulations and specifications). **Testing is only one approach.**
- **Technical approaches**:
  - **Static analysis**: without running the software. Includes tools examining source, bytecode or binaries, and **people reading code**.
  - **Dynamic analysis**: running the software on specific inputs and checking the results (traditional testing, fuzzing).
  - **Hybrid**: combines both (e.g. coverage, coverage-guided fuzzers).

### True and false
| | **Correct report** | **Incorrect report** |
|---|---|---|
| **Reported** | **True Positive (TP)** | **False Positive (FP)**: reports a defect that doesn't exist (*type I error*) |
| **Not reported** | **True Negative (TN)** | **False Negative (FN)**: fails to report a real defect (*type II error*) |
- There's a **trade-off**: fewer FPs usually means more FNs, and vice versa (NIST SATE V).

### How to introduce tools
- **Existing project**:
  - configure the tool to report **few things**, the ones that worry you most;
  - learn to tune it, fix, then **raise sensitivity** or add tools;
  - no point detecting more problems than you can handle.
- **New project**: **very sensitive** from the start. Reports are few and feedback is immediate.
- **Where**: **in the CI pipeline**, so every change is analyzed right away.
- Many commercial tools are **free or discounted for OSS projects**.

---

## 2. Static analysis
### Human review
- **Pros**: people are great at finding defects. OSS offers the possibility of mass review.
- **Cons**: it's expensive, people get bored, have bad days, effectiveness varies from person to person.
- **Where to focus it**: on **entry points** along the **trust boundary**, to verify that every request is authorized or rejected. Tools can't do this. If it's hard for a person to tell, **the software is badly designed**.
- **If tools don't find a kind of problem**:
  1. **change the design** so the problem can't exist (e.g. a memory-safe language);
  2. otherwise find or create a tool;
  3. finally, people. But don't depend **only** on them.
- Human review of code and configuration against malicious changes is part of **OWASP A08:2021**, and helps against **Broken Access Control** (#1).

### Generic tools: quality, compiler warnings, type checking
- **What they look for**: misleading indentation, suspicious constructs, overly long methods… They're cheap and fast.
- **Why they help security**:
  1. some defects they find **are** vulnerabilities;
  2. **clean** code is easier for other tools and people to analyze.
- **New project** → **enable them all right away**. **Existing project** → introduce them **gradually** (e.g. only on changes).
- **Static types**: slow initial development, but find defects early. If the language has them, **use them**.
- They're not designed for security, so they **miss many vulnerabilities**.

### SAST (Static Application Security Testing) / security code scanners
- **How they work**: look for vulnerability **patterns**, using heuristics. Each tool looks for different patterns and supports only **certain languages**, with varying effectiveness.
  - Other names: *security source code scanner*, *binary code scanner*, *static code analyzer*.
- **No tool finds everything**: to find more, **use several tools**, even of the same kind. It's a trade-off between cost (licenses, setup, triaging reports) and risk.
- **False positives**:
  - often it's worth **fixing anyway**: "it can't happen" often isn't true, and code changes;
  - if you're **sure** it's an FP and fixing isn't worth it, **suppress that report** (e.g. with a code comment), otherwise reports fill with noise.
- **Specialized SASTs**, often better for a single problem:
  - **ReDoS** (*evil regex*, *safe regex*): extract regexes from code and analyze them;
  - **secret scanners**: find **hardcoded credentials** (CWE-798).

---

## 3. SCA (Software Composition Analysis)
Other names: dependency analysis, origin analysis.

### Why it's needed
- Today little code is your own: the rest is **reused packages**, which depend on other packages, and so on (including VM and container images).
- **Benefits of reuse**: saves time, and the package often handles edge cases you'd forget.
- **Drawback**: **vulnerabilities will be found** in direct and indirect dependencies. They'll be publicly announced and fixed, and you'll have to update.
- **Using Components with Known Vulnerabilities**: OWASP since 2013; **Vulnerable and Outdated Components = OWASP 2021 #6**.

### How it works
1. **Identifies components and their versions**.
2. **Compares** them with databases of known vulnerabilities (e.g. **NVD**, with **CVE** identifiers, and commercial databases).
3. **Reports the matches**.
- Historically it was born for **license compliance**: do that analysis too.
- **Rerun it periodically**: databases update constantly, and a component that was "clean" yesterday can have a CVE today.
- **Bad practices**: **copying** code from other packages into your project, or worse **modifying** it (forking). SCAs that recognize line-by-line copies are complex, expensive and heuristic, and updating becomes manual.
- Use a **package manager** with **versions recorded in a standard format**, under version control.

### Who decides how fast to update?
> **Not company policy, not the CISO or CIO: the _attackers_ decide.** The fixed version must be in production **before** someone exploits the vulnerability.

**You need four things:**
1. **Automatic SCA** that alerts you when a dependency has a known vulnerability.
2. **Easy updates**: a package manager command and a commit.
3. **Automated tests** that verify nothing breaks.
4. **Fast deployment or distribution**.
- If automated tests **aren't enough** to trust an update, **you have a serious security problem**. The same goes if you're **too far behind** to move to a supported version.
- **False positives** (the vulnerability is in methods or configurations you don't use): it's often **cheaper to update** than to prove with certainty it's not exploitable, and meanwhile the attacker would have time.
- **Tools**:
  - GitHub and GitLab (free, with standard formats), **LFX**;
  - **OWASP Dependency-Check** (OSS), Sonatype Nexus, Black Duck, Ion Channel, **Snyk**;
  - package manager plugins (e.g. `bundle-audit` for Ruby).

---

## 4. Dynamic analysis
### The fundamental limit
- **It's impossible to try all inputs**, or even a reasonable fraction.
  - E.g. a function adding two 64-bit integers has 2¹²⁸ inputs: ~**13.5 × 10²¹ years** on one CPU, ~1.7 × 10¹⁵ years on a million 8-core CPUs.
- Dynamic analysis picks a **tiny subset** of inputs. It's often effective, but **doesn't prove** correctness.

### Traditional testing
- **Unit tests** (function or method): fast, handy for edge cases, but **miss system-level problems**.
- **Integration tests** (integrated system): find them. With today's computers it pays to **emphasize integration tests**, but you need both.
- **A good *automated* test suite** (one likely to find serious problems) **in CI**. Essential especially when updating dependencies.
- **Every bug found in production** → add a **regression test**.
- **Software contracted out**: get the source, rights, **build and test instructions**, or you can't modify it safely.
- No: **Manual tests** (step-by-step procedures): "tests that won't be done" (cost, delay), and they discourage continuous testing. Free-form **manual exploration** is different and can be effective.
- **Unavailable resources** → simulate them (mocks, simulated hardware, substitute datasets), but remember **simulation isn't reality**.

### Security testing
- Test **security requirements**: both **what must happen** and **what must NOT happen** (**negative tests**). E.g.:
  - "can I read or write **without** authorization?" → must fail;
  - "can I access with an **invalid** certificate or none?" → must fail.
- Broken authentication and authorization are among the most common causes (OWASP #7 Identification and Authentication Failures, CWE-287, CWE-306, Broken Access Control).
- **TDD** (tests written before code): encourages useful tests and testable code.
  - Many practitioners **don't write negative tests**, and some TDD guides even discourage testing anything beyond the new feature.
  - TDD is fine, **but with negative tests**.

### Test coverage
- **Statement coverage** = % of statements executed by at least one test.
- **Branch coverage** = % of branches taken (`then`/`else`, loop body executed or not, each `case`).
- They're **hybrid** metrics (test results + code information).
- **Unreachable** code lowers the percentage: mark it with the equivalent of `assert(false)`. What matters is the percentage of *reachable* code.
- **The course's rule of thumb**: **< 90% statement or < 80% branch = poor suite**. Some experts want 100%; the last few percentage points are costly.
- **Why they're useful**:
  - an uncovered statement signals **missing tests** or **code that doesn't work**. Understand *why*, don't add tests at random;
  - e.g. **Apple "goto fail"**: statement coverage would have shown immediately that the certificate verification code **was never executed**.
- **Limits**:
  - you can have **100% with a terrible suite** (tests that run code but don't check results);
  - they **can't detect missing code** (e.g. a special case nobody handles).

---

## 5. Fuzz testing
- **What it is**: generates **lots of random inputs**, runs the program and checks it doesn't misbehave (**crashes, hangs**). It usually **doesn't check whether the result is correct**.
- **Compared to traditional testing**: you don't need to know the expected result, so you can try far more inputs, but some errors slip by. It's **complementary** to testing, not a replacement.
- **Especially effective** against **memory-safety errors** and for stressing **input validators**.
- **Modern fuzzers** use heuristics and protocol models to generate inputs for the **SUT** (*software under test*, also called TOE or target) and detect more kinds of problems than crashes.

### Using them well
- **Enable asserts**: they turn an internal inconsistency into a **crash** the fuzzer sees.
- **C/C++** → use **ASan** (*Address Sanitizer*): turns silent memory accesses into crashes. Firefox and Chromium use fuzzers + ASan.
- **Checksums and CRCs**: otherwise the fuzzer only tests the checksum check. First try it on the unmodified program, then **disable the check** or recompute it. Some fuzzers generate inputs with valid CRCs.
- **Mutation-based** (start from *seeds* and mutate them): effectiveness **depends on the seeds**. Pick the **minimal set of seeds that covers (almost) all the code**, each quite different from the others.

### Coverage-guided fuzzers
- **Instrument** the SUT to know which code each input executes (and how often), and use that to generate the next inputs.
- **AFL** (American Fuzzy Lop) and **libFuzzer**. Also called *feedback-based* or **FAST**. A **hybrid** approach.

### Limits
- **Diminishing returns**: they find a lot in never-fuzzed programs; after the first fixes, finding the next bug can take exponential time.
- They may need **days or weeks** on multiple machines.
- **Useful projects for OSS**: **Google OSS-Fuzz** (fuzzing + sanitizers), The Fuzzing Project.

---

## 6. Web Application Scanners (WAS)
- **What it is**: a tool that acts like a **frenzied malicious user**: clicks everything, enters absurd text in every field, simulates attacks. Often uses a fuzzer internally.
- **What distinguishes one WAS from another**:
  - which **inputs** it can test: some only generate URLs and do **not** test JavaScript-heavy client apps well;
  - how it **detects problems**: crashes and **passive checks** (e.g. cookie attributes);
  - **heuristic rules**: different WASs find different things.
- **Use it in a test environment**, not production, because it *deliberately* tries to cause problems.
- **Give it a dummy account**: otherwise, if login is done right, it only tests what an unauthenticated user sees.
- **Tools**:
  - **OSS**: **OWASP ZAP** (easy, a good starting point), W3AF, IronWASP, Skipfish, Wapiti;
  - **commercial**: IBM AppScan, HP WebInspect, **Burp Suite Pro**.
- WASs also have diminishing returns, but for a web app **use at least one**.
- **DAST** (*Dynamic Application Security Testing*): the term has different meanings. For some it equals WAS; for others it also includes fuzzers. The course uses more specific terms.

---

## 7. Combining approaches
- **Penetration test (pen test)**: simulates an attack to break into the system. Done by a **red team**, sometimes opposed by a defending **blue team**. Aims to find weaknesses **before** a real attacker.
- **Security audit**: a review of the system looking for vulnerabilities, usually **methodical** (design and code). Sometimes used as a synonym for pen test. Both combine static and dynamic analysis.
- **OpenSSF Best Practices badge**: best-practice criteria for OSS projects, at **three levels: passing → silver → gold**.
  - Each level requires the previous one; **gold** requires **multiple developers**.
  - **Example criteria**:
    - `[test]` at least one automated test suite published as FLOSS;
    - `[static_analysis]` at least one static analysis tool before every major release, if a FLOSS one exists for the language;
    - `[sites_https]` website, repo and downloads over **HTTPS**.
  - **If you use OSS**, prefer projects with the badge. **If you develop it**, aim to earn it ([bestpractices.dev](https://www.bestpractices.dev/)).

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>1.1</b> Do tools risk false negatives (vulnerabilities present but not reported)?</summary>
<b>True</b></details>

<details><summary><b>1.2</b> Can a SAST report nothing on vulnerable software?</summary>
<b>True</b> — <i>Why:</i> use them, but they aren't enough</details>

<details><summary><b>1.3</b> True statements about dependencies — (a) tools identify dependencies with known vulnerabilities · (b) you need automatic reports + easy updates + automated tests + fast deployment · (c) "SCA finds <i>all</i> vulnerable dependencies" · (d) "update on the company policy's schedule" (the attacker decides) · (e) "automated tests are optional"</summary>
<b>(a) True, (b) True, (c) False, (d) False, (e) False</b></details>

<details><summary><b>1.4</b> True statements about dynamic analysis — (a) unit tests miss system-level problems · (b) investigate uncovered statements · (c) coverage can't detect missing code · (d) test all inputs · (e) "statement coverage measures branches" · (f) "security tests only check authorized actions" (you need <b>negative</b> tests)</summary>
<b>(a) True, (b) True, (c) True, (d) False, (e) False, (f) False</b></details>

<details><summary><b>1.5</b> True statements about fuzzing — (a) coverage-guided = uses coverage to choose inputs · (b) ASan with C/C++ · (c) checksums need extra work · (d) "the fuzzer checks that output is correct" · (e) "finds vulnerabilities at a steady rate" (diminishing returns)</summary>
<b>(a) True, (b) True, (c) True, (d) False, (e) False</b></details>

<details><summary><b>1.6</b> Does a WAS run at runtime and send data to provoke problems?</summary>
<b>True</b></details>

<details><summary><b>1.7</b> True statements — (a) a pen test simulates an attack · (b) an audit is a methodical review · (c) the OpenSSF badge is a set of criteria for OSS</summary>
<b>(a) True, (b) True, (c) True</b></details>

---

## Key takeaways
1. **Static** (without running, including human reading) · **dynamic** (running) · **hybrid**.
2. **FP** (type I) vs **FN** (type II): a trade-off. Existing project → few rules, then more; new project → maximum sensitivity. **Everything in CI.**
3. **Human review** on entry points and authorization; if it's hard, the design is wrong.
4. **SAST**: none finds everything, use several; suppress only certain FPs. Specialized: ReDoS, **secret scanners**.
5. **SCA**: components → CVEs (NVD), rerun periodically; no copied code. **The attacker decides**: SCA + easy updates + automated tests + fast deployment. (OWASP #6)
6. **Automated tests** + **negative tests**; integration > unit (but both are needed); no manual tests; a regression test for every bug.
7. **Coverage ≥90% statement / ≥80% branch** (rule of thumb). Can't detect missing code (goto fail yes, because that code wasn't executed).
8. **Fuzzing**: crashes and hangs, not correctness; **asserts + ASan**; minimal seeds covering the code; coverage-guided **AFL and libFuzzer**; diminishing returns; **OSS-Fuzz**.
9. **WAS** (OWASP ZAP, Burp): in a test environment, with a dummy account.
10. **Pen test** (red and blue teams) · **audit** · **OpenSSF badge** passing → silver → gold.

## Review questions
<details><summary>What's the difference between a false positive and a false negative?</summary>
FP: the tool reports a problem that doesn't exist (type I error). FN: the tool fails to report a real problem (type II error). Reducing one tends to increase the other.</details>

<details><summary>How would you introduce a SAST into an old project and a new one?</summary>
Old: few rules, the most important ones, then widen gradually (or only on changes). New: maximum sensitivity from the start. Either way in the CI pipeline.</details>

<details><summary>Who decides how quickly to update a vulnerable dependency, and what do you need to do it?</summary>
The attackers. You need automatic SCA, easy updates via the package manager, reliable automated tests and fast deployment.</details>

<details><summary>Why doesn't 100% coverage guarantee a good suite?</summary>
Tests might run the code without checking results, and coverage can't detect missing code (unhandled cases).</details>

<details><summary>How do you make a fuzzer more effective on C/C++ code?</summary>
By enabling asserts and ASan (they turn silent problems into crashes), choosing good seeds (minimal ones covering the code), handling checksums and CRCs and using a coverage-guided fuzzer (AFL, libFuzzer).</details>

<details><summary>What are negative tests and why do they matter in TDD?</summary>
Tests that verify something does NOT happen (e.g. access without authorization is rejected). Many TDD practitioners omit them, but for security they're essential.</details>

<details><summary>What's the difference between static, dynamic and hybrid analysis?</summary>
<b>Static</b>: examines code without running it (human review included). <b>Dynamic</b>: runs the program on specific inputs (tests, fuzzing, scanners). <b>Hybrid</b>: combines both.</details>

<details><summary>Where do you focus human code review?</summary>
On <b>entry points</b> (where untrusted data comes in) and <b>authorization</b> checks, which tools verify poorly. If authorization is hard to review, the design should change.</details>

<details><summary>What is a secret scanner, and when do you use it?</summary>
A specialized SAST tool that looks for credentials, keys and tokens in the code and version-control history. It belongs in CI and ideally in pre-commit hooks, before the secret is published.</details>

<details><summary>What does an SCA tool do, and why rerun it even when the code doesn't change?</summary>
It identifies dependencies and checks them against known CVEs. Rerun it periodically because the databases keep updating: a component that was clean yesterday may have a CVE today.</details>

<details><summary>What coverage figures does the course give as a rule of thumb, and what can't coverage tell you?</summary>
At least <b>90% statements</b> and <b>80% branches</b>. It can't detect <b>missing code</b> (e.g. a check that was never written), because only existing lines can be covered.</details>

<details><summary>Why don't you run a web application scanner against production?</summary>
Because it deliberately tries to cause problems: it sends malicious input, creates and deletes data, and can take the service down. Use it in a test environment, with a dummy account.</details>

<details><summary>What's the difference between a pen test and a security audit?</summary>
<b>Pen test</b>: simulates a real attack to see what an attacker can achieve (red team vs blue team). <b>Audit</b>: a methodical review of the system or code against defined criteria.</details>

<details><summary>What is the OpenSSF Best Practices badge, and what levels does it have?</summary>
A set of good-practice criteria for open source projects, which projects self-certify against. Levels: <b>passing</b>, <b>silver</b>, <b>gold</b>.</details>

## Links
- Tools in CI, defense-in-breadth → [03](03-security-basics.md)
- Updating dependencies, OpenSSF Scorecard and badge → [05](05-reusing-external-software.md)
- ReDoS → [07](07-input-validation.md) · ASan, memory safety → [08](08-processing-data-securely.md)
- Asserts and fuzzing, goto fail → [09](09-calling-other-programs.md)
- Assurance cases, formal methods → [15](15-other-topics.md)
