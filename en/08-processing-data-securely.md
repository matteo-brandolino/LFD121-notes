# LFD121 – Chapter 08. Processing Data Securely
*Processing data securely* · Part 2 – Implementation · Lesson: **Secure Processing of Data**

> Source: [OpenSSF – LFD121, "Processing Data Securely" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#processing-data-securely) (CC-BY 4.0). My own summary.
> Labs: [hardcoded](https://best.openssf.org/labs/hardcoded.html) · [conversion](https://best.openssf.org/labs/conversion.html) · [oob1](https://best.openssf.org/labs/oob1.html) · [free](https://best.openssf.org/labs/free.html)

## Objectives
1. Process data securely: **untrusted data is dangerous**.
2. Avoid **default and hardcoded credentials**.
3. Understand **memory safety** and the problems when it's missing: out-of-bounds, double-free, use-after-free.
4. Avoid **undefined behavior** and **integer overflow**.

## In short
- **Process data in a trusted environment.** Rule of thumb: **whenever given a choice, use the more trusted data** (the GitHub case with Turkish emails). Treat untrusted data as **radioactive**.
- **Credentials**:
  - **never default** (`admin/admin`) → "first login" mode;
  - **never hardcoded** (not even in Base64 or ROT13);
  - inbound → **Argon2id**; outbound → separate store with minimal permissions.
  - CWE-798.
- **Conversions and casts** = a disproportionate source of bugs: information loss, unexpected values, removing `const`, **type confusion**.
- **Memory safety**: ~**70%** of Microsoft vulnerabilities (2006-2018). C and C++ are **not** memory safe.
  - **Out-of-bounds write = CWE Top 25 #1** (2021). Heartbleed was an out-of-bounds **read**.
  - **Use memory-safe languages** and keep the protection on. If you can't: minimize unsafe code, check every access, `snprintf`, hardening (ASLR, canaries, NX, `_FORTIFY_SOURCE`).
- **Double free / use-after-free** → prefer automatic memory management; otherwise a single `free` point and nulling the pointer (`NULL`).
- **Undefined behavior** (C/C++): *anything can happen*, including with NULL dereferences or signed integer overflow. Flags `-fsanitize=…`, `-fwrapv`.
- **Integer overflow** CWE-190: validate min and max of every untrusted number (NetUSB case).

---

## 1. Prefer trusted data, treat untrusted data as dangerous
- **If the result matters, process the data in a trusted environment.** A result produced by a browser or mobile app (potentially attacker-controlled) is **untrusted data**. That's only fine if the attacker can only harm themselves.
- **Rule of thumb: *whenever given a choice, try to use the more trusted data.***

> **Real case – GitHub password reset (2016)**
> - GitHub compared the attacker-supplied email against those in the DB **ignoring case using English rules**, then sent the reset **to the address the attacker supplied**.
> - The local part of an email (before `@`) is **not** guaranteed case-insensitive (RFC 5321).
> - On a Turkish mail system `MIKE@example.org` → `mıke@` (**dotless** i), a **different** account from `mike@`.
> - Fix: send the reset to the **address already verified in the database**, i.e. the more trusted data.

- When you must process untrusted data, treat it as **radioactive**: carefully at every step.

---

## 2. Default and hardcoded credentials 
- **Two uses of credentials**:
  - **Inbound**: the software receives credentials and verifies them (e.g. user login).
  - **Outbound**: the software sends credentials to authenticate to others (e.g. the DB password).

### Default credentials
- Sooner or later they end up on **public lists** (`admin/admin`), and all installations become vulnerable at once.
- Users **accept the default**: if it's insecure, the software is insecure. **Obfuscation isn't enough.**
- **"First login"** mode: if there's no credential, the user creates a **unique** one. Or ask for it every time without storing it.

### Hardcoded credentials
- **What they are**: credentials in the source, the binary, or anywhere authorized people **can't change quickly**.
- **Why they're a mistake**:
  - the source ends up in version control and **far more people** see it than necessary;
  - Base64 or ROT13 **are useless** (reversible);
  - credentials must be **changed at installation** and **easy to change**.
- **Where to store them**:
  - **Inbound (user passwords)**: separate store with an **iterated per-user salted hash** (**Argon2id**) → see [14](14-cryptography.md).
  - **Outbound**: outside the code, protected from **all outsiders** (including other local users on the same host or cloud).
    - ideal: an **encrypted file or DB** (but where do you keep the key's key?);
    - minimum: a file or table with **the tightest possible permissions**;
    - **environment variables**: weaker (visible to the whole process), but still **much better** than hardcoding.
  - **Public-key certificates** usually aren't secret, but must be kept updated.
- There are tools that find hardcoded credentials in code ([12](12-verification.md)).
- **CWE-798** *Use of Hard-coded Credentials* · **CWE-522** *Insufficiently Protected Credentials*.

---

## 3. Incorrect conversions and casts 
- Conversions and casts are sometimes necessary, but cause a **disproportionate** number of vulnerabilities. **Review every conversion**, especially those that can **lose information**.
- **What's worrying in a cast**:
  1. it **loses information**;
  2. it produces an **unexpected value** in that context;
  3. it **removes `const`**: other code relies on the value not changing.
  - (That the cast *changes the type* isn't a problem in itself: that's its purpose.)
- **Type confusion**: a resource is accessed with a **type incompatible** with its original one (a silent conversion).
  - E.g. `union`s in C/C++: it's up to the programmer to use the right type.
  - It happens elsewhere too: PHP (arrays instead of scalars), Perl (automatic conversions).
- A "truthiness" test (`if p`) does **not** count as a conversion in this sense. (In JS the falsy values are `false 0 -0 0n "" null undefined NaN`.)
- **CWE-704** *Incorrect Type Conversion or Cast* · **CWE-843** *Type Confusion*.

---

## 4. Memory safety and out-of-bounds (buffer overflow) 
### Memory safety
- **Memory-safe languages** = prevent reading or writing unallocated memory (most languages). The cost is some performance overhead.
- **Not memory safe**: **C, C++**, assembly.
- **Memory safe but can be disabled**: **Rust** (`unsafe`), **C#** (`unsafe`), **Ada** (`pragma Suppress`).
- **~70% of Microsoft vulnerabilities (2006-2018)** were memory-safety issues, a stable share over the years.
- Memory safety is a subset of **undefined behavior**.
- Even writing in a safe language, you almost always call **C/C++ code** (libraries, runtimes), so you're exposed indirectly.

### Out-of-bounds read/write
```c
char x[10]; // valid indexes: 0..9
x[i] = y; // what if i is out of range?
```
- **What can happen**:
  1. **resize**: the array grows (safe);
  2. **error or exception** (safe);
  3. **in C/C++ it's undefined behavior**: the program can do *anything*, even **before** the offending statement (*"time travel"*).
- **In practice**:
  - **an out-of-bounds write** corrupts local variables or the return address, and the attacker gets **total control**;
  - **an out-of-bounds read** **reveals secrets** (keys, hardening values);
  - even **a single byte** out of bounds can be enough.
- **Names**:
  - *classic buffer overflow*;
  - **stack smashing** (buffer on the stack) / **heap smashing** (buffer allocated with `malloc` or `new`);
  - historical reference: *"Smashing the Stack for Fun and Profit"* (Aleph One, 1996).
- **2021 CWE Top 25: #1 CWE-787 Out-of-bounds Write · #3 CWE-125 Out-of-bounds Read** · CWE-119 (general case) ⊂ CWE-118.

> **Real case – Heartbleed (CVE-2014-0160)**
> - In **OpenSSL**, a heap **over-read** due to **missing input validation**.
> - It exposed extremely sensitive data, including **servers' private keys**. It hit a huge number of sites: hijacked accounts, data of millions of patients compromised.
> - It shows that out-of-bounds **reads** are very serious too.

### Solutions
1. **Use memory-safe languages and keep the protection on.**
2. **If you can't** (kernels, large C/C++ codebases):
   - **minimize unsafe code**: a Rust, C# or Ada library should be almost entirely safe;
   - **rewrite the most exposed parts** in a safe language (e.g. Firefox → Rust, project *Oxidation*).
3. **Without automatic checks**, check **every** access. It's not hard, but **you must never get it wrong**: use tools and peer review.
   - **If a check fails**: the safest thing is to **reject the input**. Truncating can leave the attacker in control of what remains in the buffer.
4. **In C**:
   - No: `strcpy()`, `strcat()`, loops filling a buffer;
   - `strncpy()` and `strncat()`: easy to get wrong (off-by-one), and `strncpy` is inefficient;
   - `snprintf()`, `memccpy()` (**checking the return value**), `asprintf()`/`vasprintf()` (which reallocate: then `free` exactly once).
   - *If you're not prepared to do it methodically, you probably shouldn't be using C.*
5. **Hardening** (enable in build, test and production):
   | Measure | What it does | gcc/clang flag |
   |---|---|---|
   | **ASLR** | randomized memory locations | `-fPIE` |
   | **Non-executable memory** (NX) | memory is writable **or** executable, not both | – |
   | **Canaries** | a "sentinel" value checked before return | `-fstack-protector` |
   | **Automatic bounds checks** | bounds checks inserted at compile time | `-D_FORTIFY_SOURCE=2` |
   - Hardening **slows down** exploits but doesn't **prevent** them: at best "the program gets taken over" becomes "the program crashes". *The only way to not have vulnerable code is to not have vulnerable code.*

---

## 5. Double free, use-after-free, missing release 
- In most languages memory is managed **automatically** (garbage collection, reference counting). In **C (`free`) and C++ (`delete`)** it must be released by hand.
- **Possible mistakes**:
  - **missing release** (memory leak): memory grows, until slowness or crash (loss of **availability**);
  - **double free**: freeing the same memory **twice**;
  - **use-after-free**: using memory **after** freeing it.
  - The last two corrupt internal structures and can give the attacker **total control**.
- Using freed memory is **never safe**, not even "in the same function": it can work once and not the next time.
- **Solutions**:
  - languages with **automatic memory management**;
  - otherwise simple code, with **one clear release point** (exactly once);
  - **set the pointer to `NULL`** after `free` (if it's pointless, the compiler removes the assignment).
- **CWE-416 Use After Free (#7)** · **CWE-415 Double Free** · **CWE-401 Missing Release of Memory**.

---

## 6. Undefined behavior
- **Write code that conforms to the language specification**, so it keeps working when implementations change.
- **Unspecified behavior** = the specification allows several options (e.g. the evaluation order of arguments in `f(aa, bb, cc)`, thread ordering). Write code that works **with any option** and don't depend on what the compiler does today.
- **Undefined behavior** (C/C++) = the specification **guarantees nothing**: *"Anything at all can happen"* (C FAQ).
  - **Any UB can be a vulnerability**, today or after a compiler or OS update.
  - C has **hundreds** of UBs (C18 annex J.2: 11 pages).
- **Examples**:
  - out-of-bounds, use-after-free, double free;
  - **NULL pointer dereference** (`*p` with `p == NULL`): doesn't necessarily crash, *anything* can happen. **CWE-476**;
  - **signed integer overflow** (`INT_MAX + 1`): it is **not** guaranteed to "wrap". **CWE-190**.
- **If you use C/C++**:
  - **study the standard** and know the common UBs;
  - **enable warnings and sanitizers**: `-fsanitize=address`, `-fsanitize=undefined`, `-fsanitize=signed-overflow`, `-ftrapv`, `-fcatch-undefined-behavior` (they don't find everything);
  - **force a meaning** for some UBs to reduce the impact of a mistake (without relying on it): `-fwrapv`, `-fno-delete-null-pointer-checks`, `-fno-strict-overflow`.
- **The best defense**: use a language with **few or no UBs**.

---

## 7. Integer overflow, wraparound, underflow 
- Fixed-width integers have a minimum and maximum. If the attacker can push a **calculation out of range**, a vulnerability can result.
| Language | Behavior |
|---|---|
| **C/C++, signed integers** | overflow = **undefined behavior** |
| **C/C++, unsigned** | **wraparound** (MAX + 1 = 0), defined but dangerous |
| **Many other languages** | wraparound (two's complement) |
| **Python, Ruby, Scheme** | automatically switch to **big integers**. The problem returns when the number is passed to code in another (fixed-width) language; they can exhaust memory (handle the exception) |
| **JavaScript** | integers are floats: they're **exact only up to 2⁵³**. Beyond that, `+1` may leave the value unchanged. Some operators only work on −2³¹…2³¹−1 or 0…2¹⁶−1 |
- **Main solution**: **validate min and max** of every untrusted integer, so no accepted input can cause overflow. Otherwise **detect** the overflow before or after the calculation and handle it.

> **Real case – NetUSB (CVE-2021-45608)**
> - The KCodes NetUSB kernel module, used in **millions of routers**, took a **client-supplied length**, added `0x11` and allocated that much memory.
> - With a huge length (all bits set) the sum **wrapped around to zero** → allocation too small → **buffer overflow** → remote code execution.
> - **Lessons**:
> - check for wraparound on attacker data, especially for **sizes and allocations**;
> - **validate input** (no allocation should be that large);
> - **least privilege**: the module also listened on the **WAN**, not just the LAN.

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>2.1</b> Password reset: send to the just-supplied email if it matches (case-insensitively) one in the DB?</summary>
<b>False</b> — <i>Why:</i> use the address already verified in the DB (the more trusted data)</details>

<details><summary><b>2.2</b> Secret keys in the source so they aren't easily read?</summary>
<b>False</b> — <i>Why:</i> source gets shared and is in version control; keeping them separate also lets you change them</details>

<details><summary><b>2.3</b> What's worrying in a cast? — (a) information loss · (b) unexpected value · (c) removing <code>const</code> · (d) the type change itself</summary>
<b>(a) True, (b) True, (c) True, (d) False</b> — <i>Why:</i> changing type is the purpose of a cast</details>

<details><summary><b>2.4</b> In C/C++ an out-of-bounds must never be allowed; does <code>snprintf</code> help?</summary>
<b>True</b> — <i>Why:</i> better still, a memory-safe language</details>

<details><summary><b>2.5</b> In C/C++, is using freed memory fine if it's in the same function?</summary>
<b>False</b> — <i>Why:</i> it's never safe</details>

<details><summary><b>2.6</b> Dereferencing NULL in C/C++ isn't serious (at worst a crash)?</summary>
<b>False</b> — <i>Why:</i> it's UB: anything can happen</details>

<details><summary><b>2.7</b> Can integer overflow be ignored with untrusted data?</summary>
<b>False</b> — <i>Why:</i> attackers can exploit it</details>

---

## Key takeaways
1. **Use the more trusted data** (the GitHub case with Turkish emails). Untrusted data is **radioactive**.
2. **No default credentials** (first login) nor **hardcoded** ones (CWE-798). Inbound **Argon2id**; outbound a separate store with minimal permissions; env vars beat hardcoding.
3. **Casts**: information loss, unexpected values, `const`, type confusion (CWE-704/843).
4. **~70%** of Microsoft vulnerabilities = memory safety. **CWE-787 OOB write = #1**, CWE-125 OOB read = #3. **Heartbleed** = over-read.
5. **Memory-safe languages**; in C: `snprintf`/`memccpy` checking the return value, never `strcpy`/`strcat`.
6. **Hardening**: ASLR (`-fPIE`), NX, canaries (`-fstack-protector`), `_FORTIFY_SOURCE=2`. Slows exploits, doesn't prevent them.
7. **UAF (CWE-416) / double free (CWE-415)** → automatic memory, a single `free`, `p = NULL`.
8. **UB in C/C++**: NULL deref (CWE-476), signed integer overflow → **anything**. Sanitizers, `-fwrapv`.
9. **Integer overflow (CWE-190)**: validate min and max; JS is exact up to 2⁵³; the **NetUSB** case (len + 0x11).

## Review questions
<details><summary>What does the GitHub password reset case teach?</summary>
When given a choice, use the more trusted data: send the email to the address verified in the DB, not the one just supplied (case normalization depends on locale, e.g. the Turkish dotless i).</details>

<details><summary>Where should outbound credentials be stored?</summary>
Outside the code, in a file or DB with minimal permissions, ideally encrypted. Environment variables are weaker but acceptable. Never hardcoded, not even in Base64.</details>

<details><summary>Why is an out-of-bounds read as dangerous as a write?</summary>
It can reveal secrets like private keys (Heartbleed). A write, instead, can give control of the program.</details>

<details><summary>Which hardening measures are used for C/C++ code? Are they enough?</summary>
ASLR/PIE, non-executable memory, stack canaries, _FORTIFY_SOURCE. They're not enough: they make exploits harder but don't prevent them.</details>

<details><summary>Why is signed int overflow in C worse than unsigned overflow?</summary>
Signed overflow is undefined behavior (anything can happen, and the compiler may optimize surprisingly). Unsigned overflow is a defined wraparound, still dangerous if unhandled.</details>

<details><summary>What's the difference between inbound and outbound credentials, and where are they stored?</summary>
<b>Inbound</b>: the software receives and verifies them (user login) → iterated salted hash (Argon2id). <b>Outbound</b>: the software uses them to authenticate elsewhere (DB password) → outside the code, in a file or store with minimal permissions or encrypted; environment variables are weaker but better than hardcoding.</details>

<details><summary>Code: <code>DB_PASSWORD = base64.b64decode("c2VncmV0bw==")</code>. Is that acceptable?</summary>
No: it's a <b>hardcoded</b> credential (CWE-798). Base64 is reversible, the source is in version control and the password can't be changed easily.</details>

<details><summary>How do you avoid a default password on a device?</summary>
With a <b>"first login"</b> mode: if no credential exists yet, the user must create a unique one. Alternatively, ask for it every time without storing it.</details>

<details><summary>What is type confusion? Give an example.</summary>
Accessing a resource with a type incompatible with its original one. E.g. a C <code>union</code> read as the wrong type, or in PHP an array passed where a scalar is expected. CWE-843.</details>

<details><summary>Which languages aren't memory safe, and which are but let you turn it off?</summary>
Not memory safe: <b>C, C++</b>, assembly. Memory safe with escape hatches: <b>Rust</b> (<code>unsafe</code>), <b>C#</b> (<code>unsafe</code>), <b>Ada</b> (<code>pragma Suppress</code>).</details>

<details><summary>C code: <code>strcpy(buf, input);</code> with a 64-byte <code>buf</code>. What's wrong and what do you use instead?</summary>
No length check: longer input causes a buffer overflow. Use <code>snprintf()</code> (or <code>memccpy()</code>), check the return value, and reject over-long input rather than truncating it.</details>

<details><summary>How do you reduce the risk of double free and use-after-free in C?</summary>
Simple code with <b>one clear place</b> where memory is freed, and the pointer set to <code>NULL</code> right after <code>free</code>. Better still: a language with automatic memory management.</details>

<details><summary>Why doesn't dereferencing a NULL pointer in C necessarily crash?</summary>
Because it's <b>undefined behavior</b>: the standard guarantees nothing, and the compiler may optimize assuming it never happens (e.g. removing later checks). Anything can happen. CWE-476.</details>

<details><summary>What's the difference between unspecified and undefined behavior?</summary>
<b>Unspecified</b>: the spec allows several options (e.g. argument evaluation order); code must work with all of them. <b>Undefined</b>: the spec guarantees nothing, so anything can happen and every UB is a potential vulnerability.</details>

<details><summary>What happens on integer overflow in signed C, unsigned C, JavaScript and Python?</summary>
Signed C: <b>undefined behavior</b>. Unsigned C: <b>wraparound</b> (MAX + 1 = 0). JavaScript: integers are floats, exact only up to 2⁵³. Python: switches to big integers (the problem returns when the value reaches fixed-width code).</details>

<details><summary>Code: <code>buf = malloc(len + 0x11);</code> where <code>len</code> comes from the client. What's the vulnerability and which real case does it recall?</summary>
With <code>len</code> near the maximum the sum <b>wraps around</b> and the allocation is tiny, then the copy overflows the buffer (CWE-190 → remote code execution). It's the <b>NetUSB</b> case (CVE-2021-45608). Validate <code>len</code>'s min and max before the calculation.</details>

## Links
- Keeping secrets secret, hardening → [04](04-secure-design-principles.md)
- Validating numbers → [07](07-input-validation.md)
- Static and dynamic analysis, sanitizers, secret scanning → [12](12-verification.md)
- Storing passwords (Argon2id) → [14](14-cryptography.md)
