# LFD121 – Chapter 07. Input Validation
*Input validation* · Part 2 – Implementation · Lesson: **Validating and Handling Input**

> Source: [OpenSSF – LFD121, "Input Validation" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#input-validation) (CC-BY 4.0). My own summary.
> Optional (recommended) labs: [hello](https://best.openssf.org/labs/hello.html) · [input1](https://best.openssf.org/labs/input1.html) · [regex0](https://best.openssf.org/labs/regex0.html) · [regex1](https://best.openssf.org/labs/regex1.html) · [input2](https://best.openssf.org/labs/input2.html) · [ReDoS](https://best.openssf.org/labs/redos.html) · [deserialization](https://best.openssf.org/labs/deserialization.html)

## Objectives
1. Input validation basics.
2. Validating **numbers**.
3. **Text** issues: Unicode, encoding, locale.
4. Using **regular expressions** to validate text, and avoiding **ReDoS**.
5. Minimizing the **attack surface**; **authn/authz** in implementation.
6. **Secure defaults** and **secure startup**.
7. Improving **availability** by thinking about inputs.

## In short
- **Allowlist, not denylist**: define **narrowly** what is legal and **reject everything else**. **CWE-20** *Improper Input Validation*.
- Validation must be **non-bypassable** and run **in a trusted environment** (the server, not the browser).
- **Numbers**: min, max, integer type, suitable type (unsigned). **Text**: valid encoding (**UTF-8**), minimum and maximum length, then specific rules.
- **Regexes for validation**: **anchors `^…$`** (the right symbol for your language), **parenthesized branches** `^(a|b)$`, tests with illegal inputs. Beware **ReDoS**: no nested repetition, limit length, timeouts.
- **Complex formats**:
  - **deserializing** untrusted data = danger (`pickle`);
  - **XML** → disable external entities (**XXE**);
  - **CSV** → beware `= + - @` (formula injection);
  - **HTML** → allowlist of tags and attributes;
  - **uploads** → file type, content and name.
- **Authn/authz**: generic "login failed" message, MFA, password managers, OIDC/WebAuthn/OAuth+PKCE, authorization **verifiable by eye** on every request.
- **Environment variables and search paths**: in **setuid** programs they come from the attacker: extract the ones you need, **erase them all**, reset them.
- **Secure by default**; secure examples; a "loosening guide" instead of a "hardening guide".
- **Availability**: eliminate **leveraged** inputs, paging, CDNs, **rate limiting**.

---

## 1. Validation basics
- **Why validate**: rejecting invalid data immediately makes the program **harder to attack**, prevents bugs and **simplifies the code** (no special cases to handle later).
- **Input from trusted users**: worth validating too if cheap, since they make mistakes. The course focuses on **untrusted** input.
- **Steps**:
  1. **Identify all inputs** from untrusted sources.
  2. **Eliminate as many as possible** (minimize the attack surface).
  3. **Validate** the remaining ones, **non-bypassably** and **in a trusted environment**.
  > Reminder: validation done in JavaScript in the browser **doesn't count** for security (see [04](04-secure-design-principles.md)).

### How to validate: allowlist vs denylist
| | **Allowlist** (goodlist, whitelist) | **Denylist** (badlist, blacklist) |
|---|---|---|
| Approach | define **what is legal** and reject the rest | list **what is illegal** and reject it |
| If you forget a case | you get a bug report, but it **fails safely** | **vulnerability**: the attacker uses the forgotten case |
| Use | Yes: almost always | No: only if you're *absolutely* sure you listed all bad cases (rare) |

- Make the pattern **as narrow as possible**, including **maximum** (and minimum) **length**.
- **Use illegal inputs as tests**. Typical things to try:
  - empty string, `.`, `..`, `../`;
  - starting with `/` or `.`, containing `/` or `&`;
  - metacharacters (`;`, `'`, `"`, `<`);
  - control characters (**NUL**, newline);
  - text where a number is expected;
  - **very long** inputs.
- **Fuzzers** help find holes but guarantee nothing: implement well first, then use tools.

---

## 2. Simple types
### Numbers
- Check **minimum and maximum** **after** converting to a number, so the rest of the program only sees valid values. Typical minimums: 0 or 1.
- If it must be an integer, **require an integer**.
- Use a **narrow type**: integer, **unsigned** if negatives aren't allowed (JavaScript has no unsigned).
- **Floats from untrusted sources**: best avoided. If needed, beware **NaN** (not even equal to itself), infinities, −0, underflow and overflow.
- *"Only integers from 0 to 200 inclusive"* is an example of an allowlist.

### Known text formats
- If there's a **trustworthy library** (e.g. for validating email addresses), **use it**, configured as **strictly** as possible.
- **HTML**: accept only the tags and attributes you need (e.g. `<i> <b> <a href> id`). A `<script>` is rejected.
- **Compound formats** (JSON, XML, CSV): extract the data with a trusted library and **validate each piece**.

---

## 3. Text, Unicode and locales *(optional deep dive in the course)*
- **Code points**: Unicode and ISO 10646 assign a number to each character (e.g. "A" = 65). They use **21 bits**, not 16.
  - Java's `char` is 16 bits, so it sometimes represents only **half a character**.
- **Encodings**: UTF-8, UTF-16 (BE/LE), UTF-32 (BE/LE).
  - **Use UTF-8** unless there's a reason not to.
  - UTF-16/32 need a **BOM** (*byte order mark*).
  - **Not every byte sequence is valid**: it must be checked.
- **Locale** (e.g. `en_AU.UTF-8`): affects sorting, character classification (`A-Za-z` does **not** cover all letters) and case conversion. For locale-independent behavior use `C`/`POSIX`.
  - **Turkish**:
    - `i` → uppercase `İ` (dotted);
    - `I` → lowercase `ı` (dotless);
    - so `i` and `I` are **not** equal in a case-insensitive comparison.
    - This has caused several vulnerabilities.
- **Unicode equivalence**:
  - **canonical**: `n` + combining tilde = `ñ`; `Å` U+00C5 = U+212B;
  - **compatibility**: `ﬀ` ≈ `ff`. Equivalent strings are always compatible, but not vice versa.
  - **Normalization**: NFD, NFC, NFKD, NFKC. For security it matters little which one you pick, as long as you're **consistent** in comparisons. Normalization can't be undone.
- **Visual spoofing** (different strings that look the same):
  - in ASCII: `paypa1.com` vs `paypal.com`, `rn` ≈ `m`;
  - decomposition;
  - mixed scripts (Greek omicron vs Latin `o`);
  - similar characters in the same script (hyphen `-` U+002D vs `‐` U+2010);
  - **bidirectional text** (`olleh` displayed as `hello`).

---

## 4. Validating text
Two checks, **always**:
1. **Valid encoding** (UTF-8). Many vulnerabilities come from accepting invalid UTF-8 bytes.
2. Minimum and maximum **length**, if only to stop huge inputs.

Then the specific rules:
- **Closed list of values** → a set or dictionary and a membership check.
- **People's names**: extremely hard to validate (see *"Falsehoods Programmers Believe About Names"*).
- **Dates, codes, phone numbers…** → **regular expressions**.

### Regexes in brief *(optional deep dive)*
| Syntax | Meaning |
|---|---|
| `d` | the character `d` |
| `[brt]` | one of `b`, `r`, `t` |
| `.` | any character (usually except newline); `\.` = literal dot |
| `*` / `+` / `?` | 0 or more / 1 or more / 0 or 1 |
| `( )` | grouping |
| `a\|b` | alternative (branch) |

- By default a regex **searches** for the pattern anywhere: `ca[brt]` matches inside "abdi**cat**e".
- **Case-insensitive**: depends on the locale (e.g. `ß` = `SS` in German). Sometimes you only want *ASCII case-insensitive*.

---

## 5. Regexes for validation
Regexes are quick to write, widespread and compact: if validating is easy, it actually gets done.

### Rule 1: match the whole input, don't search inside
- Use start and end **anchors**: wrong: `ca[brt]` → right: `^ca[brt]$`.
- In **multiline** mode, `^` and `$` may mean the start and end of **each line**.
- In some engines `$` accepts a trailing newline.
- **Correct symbols by platform** (from the OpenSSF guide *Correctly Using Regular Expressions*; no need to memorize them, but do check them):

| Platform | Start | End |
|---|---|---|
| POSIX BRE/ERE, **JavaScript** | `^` | `$` |
| Perl, .NET/C# | `^` or `\A` | `\z` (not `$`) |
| **Java** | `^` or `\A` | `\z` (`$` works, but the documentation is contradictory) |
| PHP | `^` or `\A` | `\z`, or `$` with the `D` modifier |
| PCRE | `^` or `\A` | `\z`, or `$` with `PCRE2_DOLLAR_ENDONLY` |
| **Go**, Rust `regex`, RE2 | `^` or `\A` | `\z` or `$` |
| **Python** | `^` or `\A` | **`\Z`** (not `$`, not `\z`) |
| Ruby | **`\A`** (not `^`) | **`\z`** (not `$`) |

### Rule 2: know your regex engine
- **Three families**:
  - **BRE**: default for grep and sed;
  - **ERE**: adds `+` and `()` groups;
  - **PCRE**: adds `\d` and more; the family used by most languages.
- **What differs between engines**:
  - any "full match" method (careful: some only check the start);
  - meaning of `^` and `$` (multiline);
  - whether `.` matches newline;
  - Unicode support;
  - handling of the **NUL** character (if unhandled, check for it first);
  - default case-sensitivity.

### Rule 3: parenthesize branches 
- `^aa|bb$` means "**starts** with aa **or ends** with bb". Write `^(aa|bb)$`.
- **Whenever you use `|` in a validation regex, wrap the alternation in parentheses.**

### Rule 4: test your validators
Put inputs that **must be rejected** in your automated tests. That way you catch missing anchors and unparenthesized branches.

---

## 6. ReDoS (Regular expression Denial of Service)
- **What it is**: with a small input the attacker forces the regex to run **for a very long time**, causing a DoS.
- **Real examples**: `websocket-extensions` for npm and Ruby (**CVE-2020-7662/7663**).
- **Why it happens**:
  - **DFA** engines: no backtracking, immune but less powerful;
  - **NFA** engines (most): use **backtracking**, and in the worst case time grows **exponentially**.
- **Vulnerable regexes** (*evil regex*, *catastrophic backtracking*): repetitions of complex subexpressions that contain other repetitions or overlapping alternatives.
  - E.g. `^(a+)+$` with `aaaa…aX`: each extra `a` **doubles** the paths. With 80 `a`s the process never finishes.

### Countermeasures
1. Use a **DFA** engine (e.g. **re2**). Rare, since they're less powerful and less convenient to install.
2. **Rewrite the regex** (the normal approach). Distrust repeated groups that contain alternatives or end with a repetition.
   - make the next character decide **unambiguously** whether the repetition continues: `^(a+)+$` → `^a+$`;
   - **possessive quantifiers** or **atomic groups** (no backtracking);
   - **bounded repetition** (`{0,5}`).
   - There are tools that detect vulnerable regexes.
3. **Limit input length** and check it **before** the regex.
4. **Timeouts**: Ruby 3.2 `Regexp.timeout`, .NET `MatchTimeout`.
5. **Don't run attacker-provided regexes** on your systems: a regex is a program.

> **ReDoS often isn't a real vulnerability**: it only is if a vulnerable regex runs **on a trusted system** with **untrusted input**, and even then it causes at most a DoS (no loss of confidentiality or integrity). Many tools raise false alarms: verify.

---

## 7. Beyond numbers and text
### Insecure deserialization 
- **Deserialization** = turning a byte sequence (from the network or disk) into internal objects. With untrusted data:
  1. **unexpected values**: e.g. a cookie `admin=n` changed to `admin=y`;
  2. **code execution**: deserialization creates objects or calls methods chosen by the attacker (e.g. **Python `pickle`**).
- **The safest solution: don't accept serialized objects from untrusted sources.**
- **If you must**:
  - use formats with **only primitive types**: solves code execution, then **validate** the values;
  - **turn untrusted data into trusted data**: verify a **digital signature, MAC or authenticated encryption *before*** deserializing (typical for data sent back by the client, like cookies);
  - an allowlist of deserializable classes is useful as **hardening**, but **not enough** alone: it has been bypassed many times.
- **CWE-502** *Deserialization of Untrusted Data* · OWASP 2017 #8 · part of **A08:2021**. Hard to find, but can give **total control** of the system.

### Structured data formats
**General rule**: use a **library designed for malicious input** → reject anything **not syntactically valid** → check the **schema** → validate individual values.

| Format | Main risk | What to do |
|---|---|---|
| **XML** | **XXE** (*XML External Entities*): entities that load local files or URLs (`<!ENTITY x SYSTEM "../../secrets">`) | **disable external entities** in the parser (and verify it with a test); or allowlist references; or use **JSON**. Check it's **well-formed** (syntax) and **valid** (schema, chosen by you and **not by the attacker**). **CWE-611**, OWASP 2017 #4 |
| **HTML** | dangerous tags (`<script>`) | a library with an **allowlist of tags and attributes** and secure defaults |
| **CSV** | **formula injection**: Excel and LibreOffice **execute** cells starting with `=` (e.g. `=IMPORTXML(...)` sends data out) | validate each cell; beware cells starting with **`= + - @`**. Always include the header row |
| **JSON** | no external entities or executable expressions (an advantage) | a parser that validates syntax; **JSON Schema** for stricter checking |
| **File uploads** | dangerous file types | limit types and check them by **MIME type and content**; **allowlist extensions**; alphanumeric-only filename (no `/` `\`). **CWE-434** |

---

## 8. Attack surface, authentication and authorization
### Minimizing the attack surface
What counts is what the attacker can *reach*, not what you think users will use. **Disable by default**:
- **test** and **debug** interfaces;
- **audit log** access;
- **configuration and administration**;
- **external network** access, if not needed.

For the rest: identification → authentication → authorization, ideally with **trustworthy services, libraries and frameworks**.

### Identification and authentication
- **Validate the identity** (username, email) before using it.
- Reply only **"login failed"**: don't reveal whether the user exists.
- Support **MFA**, directly or through a service.
- **Passwords**:
  1. at most **one visible character** at a time (`<input type="password">`, against *shoulder surfing*);
  2. **allow password managers**: allow copy-paste;
  3. to change it, ask for the **old password** and the new one **twice**;
  4. **notify the user** (email, SMS) when the password or MFA changes.
- OWASP 2021 **#7** *Identification and Authentication Failures* · **CWE-287** *Improper Authentication* · **CWE-306** *Missing Authentication for Critical Function*.

**Public-key authentication**: the party authenticating has a **private** key; the other side uses the **public** key to verify it. All security depends on keeping the private key secret.

**Protocols** (authentication goes **both ways**: the user verifies the server, and authenticates to the server):
- **TLS** (replaced SSL; it's what `https` uses): authenticates the **server** through **certificate authorities**; can also authenticate the client with client-side certificates.
- **SSH**: on first connection it shows the server key fingerprint and saves it among *known hosts* (**TOFU**, *Trust On First Use*). Authenticates the user with passwords, public keys, etc.
- **Federated identity**: the site (**RP**, *Relying Party*) delegates authentication to an **IdP** (*Identity Provider*).
  - **OIDC** (OpenID Connect):
    1. the site redirects the user to the IdP;
    2. the user authenticates;
    3. the IdP returns a **token** (**JWT**);
    4. the site verifies the token.
  - OIDC is built **on top of OAuth 2.0** and replaced OpenID.
- **Credential Management API**: a standard JavaScript API for managing credentials.
- **WebAuthn** (the public-key extension of the Credential Management API; **passkeys** are based on WebAuthn):
  - **phishing-resistant**: the signature is bound to the site's **origin** and there's a unique **challenge** per request;
  - **a data breach does less damage**: the server stores only public keys;
  - **no reused passwords or brute force**.

### Authorization
- Must be checked **in every case** where a request might be unauthorized, **non-bypassably**.
- Tools check it poorly, so **human review** is needed. To make it easier:
  - do the checks **as early as possible** and **consistently** (e.g. in MVC at the entry of every controller or model);
  - make them **easy to verify by eye**.
- **Data** should also be stored so that only authorized requests succeed.
- **Broken Access Control = OWASP 2021 #1** · **CWE-862** *Missing Authorization* · **CWE-863** *Incorrect Authorization*.

### OAuth (authorization framework)
- **Purpose**: give a third-party app **limited** access to a user's resources **without sharing the password**. Uses an **access token** limited by **scope** and **lifetime**.
- **Roles**:
  - **Client**: the app requesting access;
  - **Resource Owner**: the user;
  - **Authorization Server**: authenticates the user, obtains consent, issues tokens;
  - **Resource Server**: hosts the data.
- **Flow**:
  1. the client sends a request with a **PKCE challenge**;
  2. it receives a short-lived **authorization code**;
  3. it exchanges the code and the **PKCE verifier** for the access token;
  4. it uses the token on the resource server.
- **PKCE** (RFC 7636): today **required as best practice**, especially for public clients. Prevents interception or substitution of the code: whoever exchanges the code must be the one who requested it.
- **Advantages over sharing the password**:
  - the app **never sees the password**;
  - **limited access** (e.g. read-only);
  - **per-app revocation**.

### Verifying authn/authz
Tools don't know what's legitimate. You need tests that check **rejection** of unauthorized requests and, above all, a structure where **every input path** is **visibly** authenticated and authorized.

> **Real case – Target (2013)**
> - **40 million** cards and **70 million** personal records stolen; over **$200 million** just to reissue cards.
> - Entry through the **credentials of an HVAC vendor**.
> - The damage was possible because of poor **segmentation** between the non-sensitive and sensitive networks.

---

## 9. Search paths and environment variables (setuid/setgid)
- **Search path**: `PATH`, `PYTHONPATH`, package manager registries.
  - If the attacker **controls** it, they can get malicious code executed.
  - **Current directory in the path** (`.` or an empty entry) **before** trusted ones: dangerous.
  - **Typical bug**: appending `":" + dir` to an empty variable creates an **empty leading entry** (= current directory). Add the separator only if the variable isn't empty.
- **Countermeasures**:
  - at startup check the path (empty entries or `.` before `/usr/bin`; on Windows *safe DLL search mode*) and stop or warn;
  - use **full paths** for executables, libraries and packages (hardening, at the cost of portability).
- **Environment variables**: usually trusted, **except** in **setuid/setgid** programs.
  - These programs run with the **owner's** or **group's** privileges, but **inherit from the calling user**, who may be an attacker, the current directory and environment variables.
  - Best **not to write** setuid programs. If you must, **at startup**, before creating threads:
    1. **extract only** the variables you need;
    2. **validate** their values;
    3. **erase them all** (`environ = NULL`);
    4. **reset** only the necessary ones with safe values.
  - Don't remove only some "dangerous" variables (e.g. `LD_LIBRARY_PATH`): there are too many, and the structure itself can be manipulated. It's **allowlist vs denylist**.
- **CWE-426** *Untrusted Search Path* · **CWE-427** *Uncontrolled Search Path Element*.

---

## 10. Special inputs: secure defaults and secure startup
- People **don't read documentation**: make it **easy** to use the software securely.
- **Secure by default**: with no configuration, do the secure thing (usually **deny**).
  - **Secure examples and sample configurations**, because they get copy-pasted. No "allow all", and clear comments.
  - wrong: "**Hardening guide**" (outdated practice) → right: secure by default + an optional "**loosening guide**" explaining the risks.
  - If the secure example is hard to explain, **fix the code or API**, not the documentation.
- **Document**:
  - options and their **security impact** (which attacks they mitigate);
  - **where secrets live** and **how to rotate them**. Keep secrets separate from the rest of the configuration.
- **Configuration must come from trusted sources**:
  - **desktop apps**: `$HOME/.config` is fine; distrust the **current directory** (it may contain an attacker's archive);
  - **server apps**: only local directories and trusted sources;
  - **web client apps**: **CSP**.
- **Startup (or periodic) checks**: verify your assumptions and **stop** if they don't hold. E.g. private files aren't group/world-readable; the web app uses **https**.
- **Disabling a protection** must be a **deliberate** exception: document it as dangerous and **log at startup** what is disabled and how to re-enable it.
- **Secure boot**: unreliable if the attacker has **physical control** of the device (it has been broken repeatedly). Run code you trust on hardware controlled by someone trusted.
- **Security Misconfiguration** = OWASP 2021 **#5** · **CWE-276** *Incorrect Default Permissions*.

---

## 11. Availability across all inputs
Availability is treated as **risk management**: reduce the likelihood of DoS by making it **expensive** for the attacker.

- **Leverage** (Kaplan-Moss): **little attacker input → lots of resources consumed** = high risk. Resources at risk:
  - **bandwidth**: a small input produces a huge output;
  - **CPU**: heavy computations (e.g. ReDoS);
  - **storage**: e.g. a compressed file that expands (*zip bomb*);
  - **concurrency limits**: threads, processes, DB connections.
- **Countermeasures**:
  - eliminate **at least unauthenticated leveraged inputs**, and consider authentication for the others;
  - **paging**: results in chunks, so the attacker has to make many requests;
  - **distribute the load**: CDNs, torrents;
  - **rate limiting** (per user, API key, IP):
    - high thresholds that don't bother normal use;
    - makes single-system DoS ineffective, helps somewhat against DDoS, also prevents accidental problems;
    - combined with paging, the attacker hits the limit quickly;
    - **not a complete solution, but cheap**.

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>1.1</b> How do you validate untrusted inputs?</summary>
<b>A narrow pattern of what's allowed, rejecting the rest</b> — <i>Why:</i> a denylist never ends: there's always another attack</details>

<details><summary><b>1.2</b> Good practices for validating a number?</summary>
<b>True:</b> all: minimum, maximum, unsigned if negatives aren't allowed, integer if an integer is needed</details>

<details><summary><b>1.3</b> Is a Unicode character 16 bits?</summary>
<b>False</b> — <i>Why:</i> 21 bits are used</details>

<details><summary><b>1.4</b> Regex (ERE, POSIX locale) for "1 or more lowercase Latin letters"?</summary>
<b><code>^[a-z]+$</code></b> — <i>Why:</i> anchors are needed and <code>+</code> means "1 or more"</details>

<details><summary><b>1.5</b> Practical ReDoS mitigations? — (a) DFA engine · (b) no nested repetition · (c) length limit</summary>
<b>(a) True, (b) True, (c) True</b></details>

<details><summary><b>1.6</b> Can deserialization execute attacker code?</summary>
<b>True</b></details>

<details><summary><b>1.7</b> For XML and JSON: secure libraries, reject what's syntactically invalid, check the schema?</summary>
<b>True</b></details>

<details><summary><b>1.8</b> Is it important that people can directly verify authentication can't be bypassed?</summary>
<b>True</b></details>

<details><summary><b>1.9</b> Untrusted environment variables: extract, erase all, reset safe values?</summary>
<b>True</b></details>

<details><summary><b>1.10</b> Ship with a known password and document how to change it?</summary>
<b>False</b> — <i>Why:</i> it would be online immediately; better to require creating the password on first start</details>

---

## Key takeaways
1. **Allowlist > denylist**; the narrowest possible pattern, with a maximum length. Validation **on the server**. (CWE-20)
2. **Numbers**: min, max, integer, narrow type; watch out for NaN. **Text**: valid UTF-8 + length + rules.
3. **Unicode**: 21 bits; normalize **consistently**; Turkish `i/İ/ı/I`; visual spoofing.
4. **Regex**: `^…$` (Python `\Z`, Ruby `\A…\z`, Perl/.NET `\z`), `^(a|b)$`, negative tests.
5. **ReDoS**: no `(a+)+`; limit length; timeouts; DFA (re2). Often only a DoS or a false alarm.
6. **Deserialization**: don't do it from untrusted sources; primitive formats + validation; signature or MAC first. (CWE-502)
7. **XXE** → disable external entities (CWE-611). **CSV** → `= + - @`. **Uploads** → MIME + content + extension + name (CWE-434).
8. **Login**: generic "login failed", MFA, password managers, old password + new one twice, notification.
9. **OIDC** (authentication, on OAuth 2.0, JWT) · **WebAuthn/passkeys** (anti-phishing) · **OAuth** (authorization, tokens with scope and lifetime, **PKCE**).
10. **Broken Access Control = OWASP #1**: authorization on every request, verifiable by eye.
11. **setuid**: extract → validate → erase all → reset. No `.` or empty entries in PATH.
12. **Secure by default**, loosening guide, secure examples, startup checks. (Misconfiguration = OWASP #5)
13. **DoS**: leverage, paging, CDN, **rate limiting**.

## Review questions
<details><summary>Why is a denylist insecure?</summary>
If you forget a bad case, the attacker uses it. With an allowlist, a forgotten case only produces a bug, and the system fails safely.</details>

<details><summary>What's wrong with ^aa|bb$ ?</summary>
It means "starts with aa OR ends with bb". To express "exactly aa or bb" you need ^(aa|bb)$.</details>

<details><summary>Why is ^(a+)+$ dangerous and how is it fixed?</summary>
Nested repetition causes exponential backtracking in an NFA engine (ReDoS). Rewrite it as ^a+$, limit input length, or use a timeout or a DFA engine.</details>

<details><summary>What is an XXE attack and how is it prevented?</summary>
XML with external entities that load local files or URLs. Prevent it by disabling external entities in the parser (and verifying with a test), allowlisting references, or switching to JSON.</details>

<details><summary>What's the difference between OIDC and OAuth?</summary>
OAuth is an authorization framework: it gives an app limited access via tokens without sharing the password. OIDC is an authentication protocol built on OAuth 2.0 that delegates login to an IdP.</details>

<details><summary>How must a setuid program handle environment variables?</summary>
At startup it extracts only the necessary ones, validates their values, erases them all (environ = NULL) and resets only the necessary ones with safe values.</details>

<details><summary>What is "leverage" in a DoS?</summary>
The ratio between the resources the attacker spends and those the server consumes. The higher it is, the more dangerous the input, and the more it should be eliminated or mitigated (authentication, paging, rate limiting).</details>

<details><summary>Which two checks do you <b>always</b> make on text input, before any specific rules?</summary>
<b>Valid encoding</b> (usually UTF-8: many vulnerabilities come from invalid bytes) and <b>minimum and maximum length</b>.</details>

<details><summary>In Python, why isn't <code>re.match(r'^[a-z]+$', s)</code> enough to validate the whole string, and what do you use instead?</summary>
In Python <code>$</code> also matches before a trailing newline, so <code>"abc\n"</code> passes. Use <code>\Z</code> as the end anchor (<code>^[a-z]+\Z</code>) or <code>re.fullmatch</code>.</details>

<details><summary>When is ReDoS a real vulnerability?</summary>
Only when a vulnerable regex runs <b>on a trusted system</b> against <b>untrusted input</b>. Even then the worst impact is a DoS, not a loss of confidentiality or integrity.</details>

<details><summary>An app stores user state in a cookie using Python <code>pickle</code>. What's the risk and what are the fixes?</summary>
Deserializing untrusted data with <code>pickle</code> can <b>execute attacker code</b> (CWE-502). Best not to deserialize untrusted data at all; otherwise use primitive-only formats (e.g. JSON) plus validation, or verify a <b>signature, MAC or authenticated encryption before</b> deserializing.</details>

<details><summary>You export user-entered data to a CSV opened in Excel. Which attack must you consider?</summary>
<b>Formula injection</b>: cells starting with <code>=</code>, <code>+</code>, <code>-</code> or <code>@</code> are executed as formulas (e.g. <code>=IMPORTXML(...)</code> sends data out). Validate or neutralize those cells.</details>

<details><summary>How do you validate a file upload?</summary>
An allowlist of allowed types, checked by <b>MIME type and content</b>, not just the extension; an extension allowlist; alphanumeric-only filenames, without <code>/</code> or <code>\</code>. CWE-434.</details>

<details><summary>Why does WebAuthn (and passkeys) resist phishing?</summary>
The signature is bound to the site's <b>origin</b> and to a unique <b>challenge</b> per request: a fake site can't get a valid signature for the real one. Also the server only stores public keys, so a data breach does less damage.</details>

<details><summary>In OAuth, what is PKCE for?</summary>
It stops an intercepted authorization code from being exchanged by someone else: whoever exchanges the code must present the <b>verifier</b> matching the <b>challenge</b> sent at the start. Today it's best practice, especially for public clients.</details>

<details><summary>Code: <code>PATH = os.environ.get('PATH', '') + ':/opt/tool/bin'</code>. What's the bug if <code>PATH</code> is empty?</summary>
It becomes <code>:/opt/tool/bin</code>: the empty leading entry means the <b>current directory</b>, searched first. An attacker can put a malicious executable there. Only add the separator when the variable isn't empty.</details>

<details><summary>What's the difference between a "hardening guide" and a "loosening guide"?</summary>
Hardening guide (outdated practice): the product is insecure by default and the guide explains how to secure it. Loosening guide: the product is <b>secure by default</b> and the guide explains how to relax protections and what risks that brings.</details>

## Links
- Complete mediation and trust boundaries → [04](04-secure-design-principles.md)
- Dependency confusion (CWE-427) → [05](05-reusing-external-software.md)
- SQL injection, path traversal → [09](09-calling-other-programs.md)
- XSS, CSP, cookies → [10](10-sending-output.md)
- Fuzzing → [12](12-verification.md) · MACs, signatures, TLS → [14](14-cryptography.md)
