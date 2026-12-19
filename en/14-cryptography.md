# LFD121 – Chapter 14. Cryptography
*Using cryptography correctly* · Part 3 – Verification and More Specialized Topics · Lesson: **Applying Cryptography**

> Source: [OpenSSF – LFD121, "Cryptography" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#cryptography) (CC-BY 4.0). My own summary.

## Objectives
1. What cryptography is.
2. The basics of **symmetric** (shared-key) encryption.
3. The basics of **cryptographic hashes**.
4. The basics of **public-key** (asymmetric) cryptography.
5. How to store **passwords** *securely*.
6. The basics of **CSPRNGs**.
7. The basics of **TLS**.
8. Other key topics (constant time, quantum, TEEs…).

## In short
- **The 3 rules**:
  1. **Never invent** cryptographic algorithms or protocols;
  2. **never implement them yourself** (if there's an alternative);
  3. **sooner or later they get broken**: be ready to replace them (*crypto agility*).
- **Symmetric**: **AES** (128/192/256 bits) in an **AEAD** mode, e.g. **GCM**. **Never ECB**. No: DES, RC4, 3DES, Blowfish.
- **Hashes**: SHA-2 and SHA-3 (ok). No: MD4, MD5, SHA-0, **SHA-1**.
- **Public key**: RSA only via a library and with padding (OAEP), **≥ 3072 bits**. Elliptic curves are better: **X25519** (key exchange) and **EdDSA** (signatures).
- **Random numbers for security** → **CSPRNG** (`SecureRandom`, `crypto.getRandomValues`, `secrets` / `os.urandom`, `getrandom`). No: `random` is predictable. No `%` to get a range (*modulo bias*).
- **Passwords**: **Argon2id** (or bcrypt; PBKDF2 is the weakest). No: plaintext, plain hash, salted but fast hash.
- **TLS**: **really** verify the certificate (many libraries don't fully); **Mozilla "intermediate"** configuration; test with **SSL Labs**.
- **Comparing secrets** → **constant-time** functions.
- **Quantum**: breaks classic public-key crypto (Shor) and halves symmetric key bits (Grover) → **PQC** (ML-KEM, ML-DSA…), **PQ/T hybrid** schemes, **AES-256**.
- **Cryptographic Failures = OWASP 2021 #2**.

---

## 1. Introduction
- **Cryptography** = transforming data into unintelligible form and back. **Cryptanalysis** = undoing that transformation without knowing its details.
- **Cryptography doesn't solve everything**: most vulnerabilities **have nothing to do** with cryptography (xkcd 538: the "$5 wrench").
- **What it's for**:
  - **confidentiality** (encryption);
  - within limits, **integrity** and **origin** of data (digital signatures).
- **Where it applies**:
  - **at rest** (stored data);
  - **in transit** (transmitted data);
  - **in use** (computing on data that stays protected; rarer).
- **Not encrypting** sensitive data at rest or in transit (**cleartext** / *plaintext*) **is a vulnerability**. Financial and health data, **PII** → encrypt them in transit and at rest, whenever practical.
- Cryptography used badly gives **false confidence**, and the mistakes are hard for non-experts to spot, so they're exploited for years.
- **Laws**: US exports were heavily restricted until 1992. Since 2021, OSS projects only need to notify if they use **"non-standard" cryptography**.
- **Cryptographic Failures** = **OWASP 2021 #2** (in 2017 it was #3 *Sensitive Data Exposure*). **CWE-319** cleartext transmission of sensitive information; **CWE-326** inadequate encryption strength.

### The 3 rules
1. **_Never_ develop your own cryptographic algorithm or protocol.** It takes a PhD in cryptography. Use what has been **publicly vetted** by reputable cryptographers.
2. **_Never_ implement cryptographic algorithms or protocols yourself** (if there's an alternative). There are special implementation rules most developers don't know: **tiny mistakes become massive vulnerabilities**. Reuse good implementations.
3. **Algorithms and protocols get broken, sooner or later.** Check that the ones you choose are still strong and **be ready to replace them**.
- **Choosing a library**: lots of **public review** and an **API that's easy to use correctly**. Before choosing an algorithm, **check it hasn't been broken recently**.

---

## 2. Symmetric (shared-key) encryption
- Cleartext + key → **ciphertext**, and back with the **same key**. So the key has to reach whoever must decrypt.
- **Very fast** (often hardware-accelerated) and the basis of many systems.

### Algorithms
| Algorithm | Status | Why |
|---|---|---|
| **AES** (128/192/256 bits) | Yes: standard | extremely fast; 128 bits is enough for most uses (but see quantum, §8) |
| **Twofish** | Yes | AES contest finalist, no known practical vulnerabilities |
| **DES** | No | 56-bit key, far too short |
| **RC4** | No | many vulnerabilities |
| **3DES** | No | 64-bit blocks → **birthday attack** on large amounts of data with the same key |
| **Blowfish** | No | 64-bit blocks, same problem |

### Modes (for block algorithms)
> **Never use ECB (Electronic Code Book) mode.**
- **ECB**: identical blocks give identical ciphertext, so it reveals the data's structure. It's essentially a debug mode. E.g. the **"ECB penguin"**: Tux encrypted in ECB is still recognizable, while in GCM it looks like noise.
- **CBC**: historical, but **sequential** (slow on multiple cores), and often vulnerable unless the data is integrity-checked first (padding oracle) → **avoid it**.
- **AEAD** (*Authenticated Encryption with Associated Data*): provides **confidentiality + integrity** thanks to a **tag** that detects tampering. Many other modes provide only confidentiality.
- **GCM** (*Galois/Counter Mode*): the most common AEAD, fast and **parallelizable** (the *counter* enables parallelization, the *Galois* part integrity). **AES-GCM** is widespread.

---

## 3. Cryptographic hashes (digital fingerprints)
- **What it is**: a function that takes data of **arbitrary length** and produces a **fixed-length** value. It's **one-way**: you can't get the data back from the hash.
- **It must be infeasible to find**:
  1. **a message with a given hash** → *preimage resistance*;
  2. **another message with the same hash as a given message** → *second preimage resistance*;
  3. **any two messages with the same hash** → *collision resistance*.

| Algorithm | Status |
|---|---|
| **SHA-2** (SHA-256, SHA-512) | Yes (no public full break) |
| **SHA-3** | Yes |
| **SHA-1** | No: deprecated by NIST in **2011**: no longer a cryptographic hash. Move away **now** |
| **MD4, MD5, SHA-0** | No: broken |

- **Real case: Git and SHA-1**:
  - git depended on SHA-1 by design. It uses a "hardened" variant, but attacks keep improving;
  - migrating to SHA-256 was hard because **git wasn't designed to switch algorithms**;
  - **lesson**: design for **replaceability** (*crypto agility*).

---

## 4. Public-key (asymmetric) cryptography
- **Key pair**: a **private** one (must be kept secret!) and a **public** one (distributed).
- **Uses**:
  - **Encryption**: anyone encrypts with the public key, only the private-key holder decrypts. It's slow, so usually a **symmetric key** is encrypted, and the message with that (hybrid encryption).
  - **Digital signatures**: sign with the private key, anyone verifies with the public one.
  - **Key exchange**: two parties obtain a shared key without a passive observer being able to derive it.

### RSA
- Can be used for all three purposes, but **don't implement it yourself**: "it's just exponentiation" is a trap.
  - Weak parameters that *look* acceptable make it trivial to break.
  - It needs **padding** (**OAEP**), which is hard to implement (**Manger's** attack).
  - Trail of Bits: *"Seriously, stop using RSA"*.
- **Key lengths** (NIST SP 800-57):

| RSA | Symmetric equivalent | Status |
|---|---|---|
| 1024 bits | ~80 bits | No: insecure |
| 2048 bits | 112 bits | barely acceptable (NIST: until 2030) |
| **3072 bits** | **128 bits** | Yes: **recommended minimum** |
| 15360 bits | 256 bits | – |

### Elliptic curves (ECC)
- **Much shorter keys** for the same strength; patents have largely expired.
- **X25519** for **key exchange**, **EdDSA** for **signatures**. **ECIES** combines ECC key exchange with symmetric encryption.
- **DSS** (FIPS 186-5): NIST's signature standard; supports RSA, **ECDSA** and **EdDSA**.
- **Key exchange**: **Diffie-Hellman** (the oldest), **ECDH** (with elliptic curves).
- Use trustworthy implementations and **check the parameters**, especially key length.

---

## 5. CSPRNG (Cryptographically Secure Pseudo-Random Number Generator)
- **When it's needed**: for any value **an attacker must not be able to guess** (private keys, nonces, **session ids**, tokens…), including past and future values.
- **"random" in languages = predictable**. A legacy of **Monte Carlo simulations**, where sequences had to be reproducible: algorithms like **LCG** with guessable seeds (date and time).
- A **good CSPRNG**:
  - doesn't let you predict the next output from past ones;
  - doesn't reveal past outputs if its internal state is compromised.
  - Usually has **"secure" or "crypto" in its name**. Well-known algorithms: Yarrow, Fortuna, Hash_DRBG, HMAC_DRBG, CTR_DRBG.
- **Never Dual_EC_DRBG**: it's considered **subverted**.

| Language | Predictable | Cryptographically secure |
|---|---|---|
| Java | `Random()` | `SecureRandom()` |
| C# | `System.Random` | `System.Security.Cryptography.RandomNumberGenerator` |
| JavaScript | `Math.random` | `window.crypto.getRandomValues` / `crypto.randomBytes` |
| Python | `random` | `os.urandom` *(the course writes `os.random`, a typo)*; or the `secrets` module |
| Ruby | `rand` | `SecureRandom.rand` |

- **Seeding**:
  - normally **not needed**, libraries seed themselves securely. Having to do it is a **bad sign**;
  - never use date and time as a seed;
  - use the **kernel's CSPRNG**, which gathers entropy from multiple hardware devices.
- **Linux**:
  - **`getrandom()`** is the preferred choice;
  - **`/dev/urandom`** when `getrandom` is awkward (e.g. in shell scripts);
  - **`/dev/random`** (or `getrandom`'s equivalent option) **blocks** until estimated entropy is high: only in special cases, like long-lived keys, and usually unnecessary.
- **IoT**:
  - a 2021 report found ~**35 billion** devices with insecure RNGs;
  - causes: **direct access to the hardware RNG** and **ignored error codes**. Hardware RNGs have limited speed and may not be truly random;
  - use the CSPRNG of an IoT OS, fed by multiple hardware sources, and run **statistical tests**.
- **Real case: Crypto AG**: the CIA, together with West German intelligence, owned the company and sold crypto products with deliberately subverted "random" number generation (revealed in 2020).
- **Random range (0..N)**:
  - **never `%`** (or `mod`): some values become more likely (**modulo bias**);
  - use the CSPRNG library's function that returns an **unbiased** range (techniques: rejection sampling, Lemire's algorithm).

> **Real case – Debian/Ubuntu OpenSSL (CVE-2008-0166)**
> - **2006**: to silence a warning, Debian modified OpenSSL and **destroyed the random generator** for keys. The change was **not proposed upstream**, where it could have been checked.
> - **Until 2008**: all keys generated on Debian and Ubuntu (including **SSH** keys) were **predictable**.
> - **2015**: many of these keys were still in use, including on important GitHub repos (Spotify, Yandex, Python core).

---

## 6. Storing passwords
**Inbound authentication**: three approaches.
1. **Delegate** to another service (OAuth, OpenID). Convenient, but you must **trust** the service, and it **sees every login** (privacy).
2. The user's **private key** (SSH, HTTPS with client certificates). The server stores only the **public key**: integrity matters, confidentiality is less critical. But the user has to set it up.
3. **Passwords** (at least in part). They have known problems, so if you use them, **do it right**.

> A password database is a prized target: **it must be designed so that, even if stolen, it can't easily be exploited.**

| Approach | Works? | Why |
|---|---|---|
| Plaintext passwords | No | whoever steals the DB has every password |
| Plain hash (MD5, SHA-1, SHA-256) | No | brute force at **billions** of guesses per second |
| Per-user **salted** hash | No | modern hashes are too fast: passwords are still guessed |
| **Iterated per-user salted cryptographic hash** (*key derivation*) | Yes | makes every guess **expensive** |

**The right algorithms**
| Algorithm | Assessment |
|---|---|
| **Argon2id** | **the default choice today**: strong against software and hardware attacks |
| **bcrypt** | good against software; needs more RAM than PBKDF2 but weaker than Argon2id against hardware |
| **PBKDF2** | the **most vulnerable** to hardware attacks (GPUs, custom circuits: small circuit, little RAM). Avoid it in new systems |
| **scrypt** | strong against hardware, but less studied than Argon2id |
- **Parameters**: follow the **OWASP Password Storage Cheat Sheet**.
- Let users enable **2FA**.
- **Never client-side only**: hashing on the client is fine (the server never sees the password), but **it must also happen server-side**. Otherwise the stored hash **is equivalent to a plaintext password**: whoever steals it modifies the client and logs in.

> **Real case – Ashley Madison (2015)**: it correctly used **bcrypt**, but in many cases *also* stored an **MD5** hash. Attackers used the MD5s to crack **11 million** passwords in **10 days**.
>
> **Real case: Meta (2024)**: fined **€91 million** for storing passwords **in plaintext**.

---

## 7. TLS (Transport Layer Security)
- **What it is**: a protocol that provides **confidentiality and integrity** between two parties on a network. Its insecure predecessor is **SSL** (the two terms are often confused).
- **Where it's used**: behind `https://`, and also protecting email exchange between MTAs.

### Validating the certificate
- **Server side**: needs a **certificate**.
  - A self-signed certificate is fine **only for testing**.
  - Otherwise get one from a **CA**; **Let's Encrypt** is free.
- **Browsers** have a configurable set of CA public keys (their own or the OS's) and verify everything automatically.
- **If you write a non-browser client**: many TLS libraries **don't fully verify** the certificate. They may accept:
  - no certificate;
  - a certificate for **another** site;
  - an **expired** certificate.
  - See *"The Most Dangerous Code in the World"* (2012). You're probably using a low-level API.
- **CWE-295 Improper Certificate Validation** (CWE Top 25).

### Ciphersuites
- **Ciphersuite** = the set of algorithms (and key lengths) negotiated at the start of the connection. Defaults and deployment configuration matter.
- E.g. `TLS_AES_128_GCM_SHA256` = 128-bit AES in GCM + SHA-256.
- **Mozilla "Security/Server Side TLS"** offers three profiles:
  - **Modern**: most secure, but some clients can't connect;
  - **Intermediate**: a compromise, **recommended in most cases**;
  - **Old**: for very old clients, much weaker.
- **Testing**: **Qualys SSL Labs – SSL Server Test** (works with TLS despite the name, and flags SSL if enabled).

---

## 8. Other topics
### Where to get advice
- The rule stands: **don't create or implement cryptography**, reuse what's well respected.
- **Sources**: Mozilla Server Side TLS, **NIST SP 800-57**, Cisco *Next Generation Cryptography*.

### Constant-time comparisons
- **The problem**: a normal `==` stops at the first differing byte, so **response time leaks information**. The attacker guesses one character at a time.
- *"These differences can't be measured over a network"* is **false**: statistics removes latency noise.
- Use a **constant-time comparison** (*fixed-time*): depends only on length, not on values. Unrelated to O(1).

| Platform | Function |
|---|---|
| Node.js | `crypto.timingSafeEqual` |
| Rails | `ActiveSupport::SecurityUtils.secure_compare` |
| Java | `MessageDigest.isEqual` (Guava: `HashCode::equals`) |
| C#/.NET | `CryptographicOperations.FixedTimeEquals` |
| C/OpenSSL | `CRYPTO_memcmp` |
- **When to use it**:
  - **needed** when directly comparing **session keys, tokens, MACs** with a stored value;
  - not needed for an iterated hash computed on the server (it would take the attacker too long to generate values).

### Minimizing the time keys and decrypted data exist
- **Least privilege over time**: keys, passwords and decrypted data should stay in memory as briefly as possible.
- **Locking memory**: `mlock()` / `VirtualLock()`, so it doesn't end up on disk (swap).
- **Erasing after use**:
  - the compiler may **eliminate** the overwrite if nobody reads those values again;
  - **garbage-collected** languages make hidden copies and often don't allow erasure.
  - **C/C++**: `explicit_bzero` (Linux), `SecureZeroMemory` (Windows). **.NET**: `SecureString`.

### Confidential computing (TEE)
- Computing inside a **hardware-based trusted execution environment** (**TEE**, "enclave"), in the CPU or GPU.
- **What it must provide**: **isolation** and **remote attestation** (proving the environment is genuine and runs the expected code).
- TEEs have been **broken repeatedly** by those with physical access to the hardware.
  - **Don't rely on them** if the attacker controls the hardware.
  - Use them to **strengthen least privilege** when you trust whoever runs the hardware.

### Homomorphic encryption
- **Computing directly on encrypted data**, without ever decrypting it.
- Costs **orders of magnitude** more computation, so it's rare today.
- **FHE** (*fully homomorphic*, arbitrary computations, the slowest) vs **partially homomorphic** (only certain operations, more efficient).

### Quantum computing
- **Shor's algorithm**: a *cryptographically relevant* quantum computer would break **all classic public-key cryptography** (RSA, ECC, DH). Nobody knows if or when one will arrive.
- **Post-Quantum Cryptography (PQC)**: NIST standards.
  - **ML-KEM** (FIPS 203, from Kyber) for **key establishment**;
  - **ML-DSA** (FIPS 204, Dilithium), **SLH-DSA** (FIPS 205, SPHINCS+) and **FN-DSA** (FIPS 206, Falcon, not yet final at the time of writing) for **signatures**.
  - **Implementations**: **Open Quantum Safe** (Linux Foundation, PQCA). Already used by Signal, Chrome, iMessage, Cisco.
- **Grover's algorithm**: **halves the effective bits** of symmetric cryptography.
  - **AES-128** → equivalent to 64 bits (no); **AES-256** → 128 bits (ok).
  - Symmetric crypto and hashes survive with **longer** keys and outputs. ENISA-ECCG (2025): symmetric keys ≥ **192 bits**, hashes ≥ **384 bits**.
- **Crypto agility**: design so you can switch algorithms (e.g. from RSA to ML-KEM) without rewriting code.
- **"Harvest now, decrypt later"**: some record traffic today to decrypt it tomorrow. If your data must stay secret for years, **act now**.
- **PQC challenges**: hardware support lags; **much larger** ciphertexts and signatures (heavy on small-MTU networks like Zigbee and BLE).
- **About half** of the PQC algorithms in the NIST competition **didn't hold** their claimed security. **SIKE** was broken in 2022 by an **ordinary computer**.
  - → Use a **PQ/T hybrid** (*Post-Quantum/Traditional*, RFC 9794): **post-quantum algorithm + classic algorithm**, so if the first falls you're still protected by the second.

### Humility
- Thinking current algorithms will never be broken is **hubris**.
- **Plan for "when", not "if"**, and document the plan for all developers (e.g. in `CONTRIBUTING.md`).
- Seek **expert** advice: cryptographic mistakes are devastating and last for years because they're not visible.

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>3.1a</b> True statements — (a) AES supports 128/192/256-bit keys · (b) GCM is a good mode · (c) "3DES is secure for large amounts of data" · (d) "use ECB for reproducibility"</summary>
<b>(a) True, (b) True, (c) False, (d) False</b> — <i>Why:</i> 3DES has 64-bit blocks (birthday attack); ECB reveals structure</details>

<details><summary><b>3.1b</b> Which mode is fast, parallelizable and protects integrity?</summary>
<b>GCM</b> — <i>Why:</i> not ECB or CBC</details>

<details><summary><b>3.2</b> True statements about hashes — (a) it must be infeasible to create another message with the same hash as a given one · (b) SHA-1 no longer meets the criteria, move to SHA-2 or SHA-3 · (c) arbitrary-length input, fixed-length output</summary>
<b>(a) True, (b) True, (c) True</b></details>

<details><summary><b>3.3</b> True statements about public key — (a) "1024-bit RSA is secure" · (b) "better to reimplement RSA" · (c) X25519 is widely used and considered secure</summary>
<b>(a) False, (b) False, (c) True</b></details>

<details><summary><b>3.4</b> True statements about CSPRNGs — (a) often have "secure" or "crypto" in the name · (b) "random" with no other hint is predictable · (c) "it's easy to tell whether a CSPRNG is subverted"</summary>
<b>(a) True, (b) True, (c) False</b></details>

<details><summary><b>3.5</b> True statements about passwords — (a) "delegating authentication eliminates all problems" (trust, privacy) · (b) "SHA-1 is fine for storing passwords" · (c) "PBKDF2 is more secure than Argon2id" · (d) Argon2id, bcrypt and PBKDF2 are iterated salted hashes; among them prefer <b>Argon2id</b></summary>
<b>(a) False, (b) False, (c) False, (d) True</b></details>

<details><summary><b>3.6</b> True statements about TLS — (a) "TLS libraries always fully verify the certificate" · (b) browsers use TLS (or SSL) with <code>https:</code> · (c) browsers use a configurable set of CA public keys · (d) recommended configurations on Mozilla Server Side TLS</summary>
<b>(a) False, (b) True, (c) True, (d) True</b></details>

<details><summary><b>3.7</b> True statements — (a) "latency of a comparison can't be measured over a network" · (b) minimize the time data is in plaintext · (c) "quantum will make all encryption useless"</summary>
<b>(a) False, (b) True, (c) False</b> — <i>Why:</i> it breaks classic public key and halves symmetric bits; AES-256 stays secure</details>

---

## Key takeaways
1. **3 rules**: don't invent, don't implement, be ready to replace (**crypto agility**, the git/SHA-1 lesson).
2. Cryptography doesn't solve most problems, but **not encrypting at rest and in transit is a vulnerability**. **OWASP #2**.
3. **AES-GCM** (AEAD = confidentiality + integrity). No: **ECB** (penguin), CBC, DES, RC4, 3DES, Blowfish (64-bit blocks → birthday attack).
4. Hashes: **SHA-2 and SHA-3** (ok); MD5, SHA-0, **SHA-1** (no). Properties: preimage, second preimage, collision resistance.
5. RSA only via a library with OAEP, **≥ 3072 bits** (1024 ≈ 80 bits: no). Better **X25519** and **EdDSA**.
6. **CSPRNG** for anything that mustn't be guessed: "secure" or "crypto" in the name; `getrandom` / `/dev/urandom`. No: `random`, date/time seeds, `%` (modulo bias), **Dual_EC_DRBG**. Debian OpenSSL (CVE-2008-0166).
7. **Passwords**: **Argon2id** > bcrypt > PBKDF2 (OWASP parameters); never plaintext, never a fast hash, never client-side only. Ashley Madison (MD5 alongside bcrypt).
8. **TLS**: verify the certificate in non-browser clients (CWE-295); **Let's Encrypt**; **Mozilla intermediate**; **SSL Labs**.
9. **Constant-time** comparisons for secrets (`timingSafeEqual`…).
10. Keys in memory as briefly as possible: `mlock`, `explicit_bzero` / `SecureZeroMemory`.
11. **Quantum**: Shor → public key broken → **ML-KEM / ML-DSA**, **PQ/T hybrid**; Grover → **AES-256**. "Harvest now, decrypt later".

## Review questions
<details><summary>Why must ECB never be used?</summary>
Because identical plaintext blocks produce identical ciphertext blocks, so the data's structure stays visible (the ECB penguin). Use an AEAD mode like GCM.</details>

<details><summary>Why isn't a salted SHA-256 hash enough to store passwords?</summary>
Because SHA-256 is fast: an attacker tries billions of passwords per second. You need a deliberately expensive algorithm (iterated, and memory-hard) like Argon2id.</details>

<details><summary>What's wrong with the code <code>token = random.randint(0, 10**6)</code> in Python?</summary>
It uses a predictable PRNG. Tokens need the <code>secrets</code> module (or <code>os.urandom</code>). Also, ranges must be generated without bias, not with <code>%</code>.</details>

<details><summary>What can go wrong using a TLS library in a custom client?</summary>
It may not fully verify the certificate: it accepts no certificate, one for another host, or an expired one (CWE-295). You must check what the library verifies and use the high-level API.</details>

<details><summary>Why do session tokens need a constant-time comparison?</summary>
Because a normal comparison stops at the first differing byte: by measuring times (even over a network, with statistics) the attacker can reconstruct the token one character at a time.</details>

<details><summary>What changes with quantum computers and how do you respond?</summary>
Shor breaks RSA, ECC and DH → move to PQC (ML-KEM, ML-DSA), preferably in PQ/T hybrid schemes. Grover halves symmetric bits → use AES-256 and longer hashes. You need crypto agility, and for long-lived data you must act now (harvest now, decrypt later).</details>

<details><summary>What does the Debian OpenSSL case teach?</summary>
A small change by a non-expert (to silence a warning) made all keys predictable for two years. Changes to cryptographic code must be proposed and checked upstream, and a broken RNG can look like it works.</details>

<details><summary>Why are 3DES and Blowfish discouraged even with a long enough key?</summary>
They have <b>64-bit blocks</b>: with large amounts of data under the same key they become vulnerable to a <b>birthday attack</b>.</details>

<details><summary>What are the three resistance properties of a cryptographic hash?</summary>
<b>Preimage resistance</b> (you can't find a message with a given hash), <b>second preimage resistance</b> (you can't find another message with the same hash as a given one), <b>collision resistance</b> (you can't find any two messages with the same hash).</details>

<details><summary>What does the git and SHA-1 case teach?</summary>
Git depended on SHA-1 by design and wasn't built to switch algorithms, so migrating to SHA-256 was hard. Design so algorithms can be replaced (<b>crypto agility</b>).</details>

<details><summary>What's the recommended minimum RSA length, and what elliptic-curve alternatives exist?</summary>
At least <b>3072 bits</b> (equivalent to 128-bit symmetric; 2048 is barely acceptable, 1024 is insecure). Alternatives: <b>X25519</b> for key exchange, <b>EdDSA</b> for signatures.</details>

<details><summary>To generate a random token in a range, why not use <code>csprng() % N</code>?</summary>
The modulo introduces <b>bias</b>: some values become more likely than others. Use the library function that returns an unbiased range (rejection sampling).</details>

<details><summary>In which order does the course recommend password-storage algorithms?</summary>
<b>Argon2id</b> (today's default choice), then <b>bcrypt</b>, then <b>PBKDF2</b> (the most vulnerable to hardware attacks). <b>scrypt</b> is strong but less studied. Parameters per the OWASP Password Storage Cheat Sheet.</details>

<details><summary>Why isn't hashing the password only on the client enough?</summary>
Because the sent hash effectively becomes the password: whoever steals the hash database modifies the client and logs in directly. The iterated hash must also happen on the server.</details>

<details><summary>Which Mozilla TLS configuration does the course recommend, and how do you check it?</summary>
The <b>"intermediate"</b> profile, a compromise between security and compatibility. Check it with <b>Qualys SSL Labs – SSL Server Test</b>.</details>

<details><summary>Why use PQ/T hybrid schemes instead of post-quantum algorithms alone?</summary>
Because about half the PQC algorithms in the NIST competition didn't hold their claimed security (SIKE was broken in 2022 on an ordinary computer). Combining a post-quantum and a classic algorithm means that if the first falls, the second still protects you.</details>

## Links
- CIA, authentication, MFA and passkeys → [03](03-security-basics.md)
- Least privilege, secrets → [04](04-secure-design-principles.md)
- OAuth, OIDC, WebAuthn, rate limiting → [07](07-input-validation.md)
- Cookies, sessions, HSTS, side channels → [10](10-sending-output.md)
