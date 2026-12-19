# LFD121 – Chapter 09. Calling Other Programs
*Calling other programs securely* · Part 2 – Implementation · Lesson: **Securely Calling Other Programs**

> Source: [OpenSSF – LFD121, "Calling Other Programs" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#calling-other-programs) (CC-BY 4.0). My own summary.
> Labs: [sql-injection](https://best.openssf.org/labs/sql-injection.html) · [shell-injection](https://best.openssf.org/labs/shell-injection.html) · [handling-errors](https://best.openssf.org/labs/handling-errors.html) · [assert](https://best.openssf.org/labs/assert.html)

## Objectives
1. Basics of calling other programs securely.
2. Countering **injection** (SQL injection, OS command injection).
3. Handling **filenames and paths** correctly.
4. **Error handling**, **logging**, debug code and **asserts**, **DoS**.

## In short
- Choosing secure components **isn't enough**: you must **use** them securely (least privilege, only valid values).
- **If a function is hard to use securely and an easier one exists, use that.**
  - **Warning signs**: `eval`/`exec`/`system`, string concatenation with untrusted data, input described by a grammar, an interface designed for humans.
- **Injection** = untrusted data with **metacharacters** passed to an interpreter. Violates **separation of data and control**. Injection = OWASP 2021 **#3**.
- **SQL injection** (CWE-89):
  - No: concatenating (even with f-strings or templates) or escaping by hand;
  - **parameterized queries or prepared statements**, with **every** untrusted value as a parameter;
  - preferably with parameters handled **by the DBMS**;
  - for table and column names: **allowlist mapping**.
- **OS command injection** (CWE-78): **don't go through the shell** (`execve`, `subprocess.run` with `shell=False`). Beware arguments starting with `-`.
- **Files**:
  - **path traversal** (CWE-22): allowlist without `. / ~ \`, or normalize the path and verify it stays inside the directory;
  - **Unix**: filenames are bytes, so use `./*.pdf`;
  - **Windows**: reserved names (`CON`, `COM1`…);
  - **link following** (CWE-59): `O_NOFOLLOW`, sticky bit, `protected_symlinks`.
- **Errors**: return codes are easily forgotten (Apple *goto fail*); with exceptions catch only what you can handle; log at the top level.
- **Logging**: details in the log, not to the user; defend against **log forging**; no passwords (**masking** or **redaction**). OWASP #9.
- **Debug and asserts**: make debug code easy to remove; **never use asserts to validate input**.
- **DoS**: scalability, CDNs, caching, fast restart, resources always released, no infinite loops, **cold-storage backups**.

---

## 1. Basics
- Almost no program is self-contained: it calls the OS, libraries, packages (npm, PyPI, Maven), network APIs (REST, GraphQL) that in turn call other things.
- **Rules**:
  1. If a program is **known to be insecure**, don't use it.
  2. **Limit the privileges** of what you call (e.g. SQL `GRANT`).
  3. **Pass only valid values**: if the function accepts 0-9, the attacker must not be able to send 50.
  4. **Prefer the function that's easiest to use securely.**
- **Signs of a function that's hard to use securely**:
  - it executes what you pass it, with potentially attacker data: `eval()`, `exec()`, `execute()`, `system()`. E.g. wrong: `eval()` on JSON → right: `JSON.parse()`;
  - it requires **concatenating** constant strings with untrusted data;
  - its input format is described by a **grammar** (e.g. BNF);
  - it's designed for **human interaction**, not for being called by a program.
  - If you must use them, create secure **wrappers**.

### Metacharacters and injection
- **Metacharacter** = a character that changes how others are interpreted (e.g. `"` in SQL and the shell). If there's a grammar, there are metacharacters.
- **Injection** = the attacker inserts metacharacters that aren't handled correctly and an **interpreter** executes them.
- Violates the principle of **separating data and control**. When you must send data to such components:
  - **Sanitizing**: removing illegal or dangerous characters;
  - **Escaping**: modifying metacharacters so they aren't interpreted;
  - **Normalizing**: bringing data into a common form.
  - Better to use **libraries and APIs that do it for you**.
- Injection = OWASP 2017 **#1**, 2021 **#3** · **CWE-74** (general) ⊃ CWE-94 (code injection), CWE-77 (command injection), **CWE-89** (SQLi), **CWE-78** (OS command).

---

## 2. SQL injection 
- xkcd *"Exploits of a Mom"* (*Little Bobby Tables*).
```java
// VULNERABLE
String q = "select * from authors where lastname = '" + search_lastname + "';";
rs = statement.executeQuery(q);
// input: Fred' OR 'a'='a → returns the whole table
```
- **Typical metacharacters**: `'`, `;`, `--`, `"`… They vary across DBMSs, versions and configurations, so a denylist is useless and an allowlist with escaping is hard.
- **Don't concatenate strings** to build queries, including Python **f-strings**, `.format`, JS template strings `` `${x}` ``, PHP and Ruby interpolation, Go templates.
- No: **`sql_escape()` on every value**: the **default is insecure**. Sooner or later someone forgets to call it.
- **The three signs together**: concatenation + attacker data + execute.
- **CWE-89**, CWE Top 25 **#6**.

> **Real case – Heartland Payment Systems (2007-2008)**
> - Through SQL injection the attackers inserted code into the login page scripts, then installed a **sniffer** that captured card data for months.
> - Heartland processed 100 million transactions a month. It temporarily lost **PCI DSS** compliance and paid **~$145 million**.

### Parameterized queries and prepared statements
- **Parameterized statement**: placeholders (`?`, `$1`…) for data; the library handles escaping.
- **Prepared statement**: the query is compiled in advance by the DB (faster if repeated). The two terms are often used as synonyms.
- **Rule**: **every** value an attacker could control must be passed **as a separate parameter**.
- **Advantages**: simpler and more likely correct, more readable code, handles DBMS differences.
```java
// Java JDBC
PreparedStatement pstmt = connection.prepareStatement(
    "select * from authors where lastname = ?");
pstmt.setString(1, search_lastname);
ResultSet results = pstmt.execute();
```
  - Java's `PreparedStatement` is **not thread-safe**: declare it as a method variable, not a class variable.
  - Using `prepareStatement` while still **concatenating** data is **insecure**.
```python
# Python (PEP 249, sqlite3); placeholder format is given by `paramstyle`
cur.execute("insert into test(d, ts) values (?, ?)", (today, now))
```
```go
rows, err := db.Query("SELECT * FROM album WHERE artist = ?", artist)
```
```javascript
// node-postgres
client.query('INSERT INTO users(name, email) VALUES($1, $2)', [name, email], cb)
```
- **PostgreSQL libpq**: `PQexec` (direct string) · `PQexecParams` (parameterized, `$1`) · `PQprepare` + `PQexecPrepared`.
- Examples for many languages: **OWASP Query Parameterization Cheat Sheet**, **bobby-tables.com**.

### DBMS-side or application-side?
| | **DBMS-side** (server-side) | **Application-side** (client-side) |
|---|---|---|
| Where escaping happens | inside the DBMS | in a library in the application process (text substitution) |
| Pros | knows current escaping rules, encoding and types; reviewed by experts | **easier to implement**; still better than escaping by hand |
| Risks | – | DBMS version differs from the expected one; **multibyte characters**; **complex types** (objects, arrays) expanded incorrectly |
- **Example `mysqljs/mysql` (Node.js)**:
  - the attacker passes the **object** `{password: 1}` as the password;
  - the query `... AND password = ?` becomes `` password = `password` = 1 ``, always true → **authentication bypassed**.
- **Solutions**:
  - don't expand complex types unless explicitly allowed (`stringifyObjects: true` only helps partly);
  - **check the type** of every value before the call (easy with static types).
- **Prefer DBMS-side** when you can (requesting a prepared statement *sometimes* forces it, but check the documentation).
- **General lesson**: different components can **interpret the same input differently**, and attackers exploit it.

### Alternatives
- **Stored procedures**: if they build dynamic queries, they're vulnerable too → parameterize there as well.
- **When parameters aren't enough** (table or column names, sort direction): concatenate **only after** **allowlist** validation. Even better, **map** the input to internal values (OWASP):
```python
table_name_map = {"table1": "db.table1", "table2": "db.table2"}
table_name = table_name_map[request.get("table_name")] # KeyError if invalid → reject
cur.execute(f"insert into {table_name}(d, ts) values (?, ?)", (today, now))
```
- **ORMs and query builders**: fine if they use parameterized queries internally (good ones do). For direct SQL queries, parameterize.
- No: **Writing your own escaping**: hard and unnecessary.

---

## 3. OS command (shell) injection 
- **Like SQLi**, but the interpreter is the **shell** (bash, sh, zsh, cmd.exe, PowerShell…). There's a shell almost everywhere, even in routers and TVs.
- **To run a program, call it directly, without a shell**. It's also more efficient.
  | Language | Prefer | Avoid |
  |---|---|---|
  | C | `execve()` | `system()` |
  | Python | `subprocess.run()`/`call()` with `shell=False` (default) | `shell=True`, `os.system()` |
  | Node.js | `child_process.spawn()`/`execFile()` | `shell: true`, `child_process.exec()` |
- **If you must go through the shell**:
  - no metacharacter denylist (they're almost always incomplete);
  - **escape everything except an allowlist** (`A-Z a-z 0-9`, then check carefully);
  - **quote** everything needed.
- **Arguments starting with `-` or `/`** may be interpreted as **options** or as the root.
- **CWE-78**, CWE Top 25 2021 **#5**.

## 4. Other injections
- There's a risk whenever you send untrusted data in a format with **metacharacters or a grammar** to an interpreter: **JSON, YAML, XML, LDAP**… Use APIs that escape automatically.
- **Expression Language (EL) injection** (Spring/JSP):
  - an expression **evaluated twice**: e.g. `?message=${applicationScope}` on `<spring:message code="${param['message']}">` reveals the classpath and directories;
  - make sure expressions are evaluated **only once** (configuration);
  - **automated test**: send `${99999+1}` and check that `100000` does **not** appear.
  - **CWE-917**.

---

## 5. Filenames and paths
- **Pathname** = the sequence of names leading to a filesystem object (`/` on Unix). It's often at least partly controlled by untrusted users.

### Path traversal 
- E.g. `trusted_root + username` with `username = "../../../mysecrets"`.
- **Narrow allowlist** for data used in filenames: excluding **`.` `/` `~` `\`** makes traversal much harder.
- Alternatively: **normalize into an absolute path** (removing all `..`) and **verify** it's still inside the expected directory.

> **Real case – SaltStack (CVE-2020-11652)**: an unsanitized parameter accepted `..` in filenames, and attackers could make **whole fleets of machines run commands**.

- **CWE-22**, CWE Top 25 2021 **#8**.

### Windows
- Interpretation depends on the version and API (e.g. the `\\.\` prefix with `CreateFile`). `C:` and `\\server\share` have special meanings.
- **Reserved names**: `CON PRN AUX NUL COM1-9 LPT1-9`, **even with an extension** (`com1.txt`). Drivers can add more, so you can't know them in advance. Here even **alphanumeric characters** can do damage: `com1.txt` may end up on a **device**.
- `\` is the separator, and also the classic escape character. Don't end names with a space or a period.

### Unix/Linux
- **A filename is a sequence of bytes**, not characters: anything except `\0` and `/`. It can contain spaces, **control characters** (newline, tab, ESC), invalid UTF-8, and start with **`-`**.
- **Prefix `./`** to globs and names: wrong: `*.pdf` → right: `./*.pdf` (so they can't be mistaken for options).
- **Displaying a filename** can send **control sequences to the terminal** and execute commands.

### File handling and link following 
- **TOCTOU**: open the file directly (without checking first), use `O_EXCL`/`"x"` to create it, use dedicated APIs for temporary files (see [04](04-secure-design-principles.md)).
- **Hard link** = another name for the same object. **Symlink** = a reference to a path, followed when opened.
  - **Don't assume** files in a directory belong to the directory's owner.
  - If you have elevated privileges, **drop them temporarily** while working on the filesystem.
  - **`O_NOFOLLOW`**: doesn't follow the symlink, but **only for the last component** of the path.
  - **Windows**: creating links usually requires elevated privileges, so the risk is lower but not zero.
- **Hardening on Unix**:
  1. **Sticky bit** on directories writable by multiple users (like `/tmp`): only the file's owner, the directory's owner or root can rename or delete.
  2. **`protected_symlinks`**: follows a symlink in a world-writable sticky directory only if the uid matches (on by default in Ubuntu, Fedora, RHEL).

> **Real case – VestaCP (CVE-2021-30463)**: the panel assumed everything under a user's home belonged to that user. Using **symlinks** the attacker read the admin's `user.conf` and **changed their password**.

- **CWE-59** *Improper Link Resolution Before File Access ('Link Following')*.

---

## 6. Use APIs meant for programs and check what they return
- Don't invoke programs **designed for humans** the way a person would: they have escape codes and "guess" defaults.
- Use the **APIs or options designed for programs**. Conversely: if you develop a human interface, also offer an **API** for programs.
- **Always check for errors** (return code or exception): if a request with untrusted data fails, don't carry on as if it succeeded.

## 7. Error handling
> **Real case – Apple "goto fail" (CVE-2014-1266)**
> ```c
> if ((err = SSLHashSHA1.update(&hashCtx, &signedParams)) != 0)
> goto fail;
> goto fail; // ALWAYS executed (missing braces)
> ... other signature checks ... // never executed
> fail: ... return err; // err == 0 → "no error"
> ```
> TLS accepted **invalid certificates**. The indentation was misleading, and an **automated test** would have caught it immediately.

| Mechanism | Pros | Cons and cautions |
|---|---|---|
| **Return codes** (C: `-1`, `NULL`…) | simple | **easy to forget the check**; different semantics per function; new errors require reviewing all callers; logic and errors mixed, with resources not released. **In C**: error handling **at the end of the function** (Linux kernel style). **Always check them** (2021 IoT case: **~35 billion devices** with weak RNGs because hardware generator errors were ignored) |
| **Exceptions** (Java, Python, JS, C++…) | separate logic and errors | **at the top level** (event loop): catch everything, **log it** (without passwords), release resources, tell the user only "there was a problem", then continue or stop. **Elsewhere**: catch **only the specific exceptions** you can handle. Attackers trigger exceptions on purpose, so handlers must be secure |
| **Maybe/Result types** (Haskell `Maybe`, Rust `Result` with `?`, Swift optionals) | **you can't accidentally ignore the error** | you can still discard it deliberately |
| **Multiple returns** (Go `val, err`) | no overloaded "special" values | you can forget to check `err` |
- **Error handling code must be as secure as the main code.** Prefer approaches that stay correct when others modify the code.

## 8. Logging 
- Attackers sometimes get through: to **respond** you must first **detect**, and **logging** makes that possible. Prefer a **centralized, protected** system, so logs survive even if the app is compromised.
- **Details go in the log, not to the user**: the user only needs "there's a problem".
- **What to log**: important events with their outcome (successful and failed logins, logouts, anything that looks like an attack or an attempt to bypass defenses). Provide **levels** adjustable at runtime.
- **Reuse an existing logging system**. If you write your own: date and time (sub-second precision), source (machine and app), category, details.
- **The log itself can be attacked**:
  - **log forging** (fake entries to frame others): **escape or sanitize** untrusted data. Prefer APIs that do it, or a wrapper;
  - possible crashes of the logging system or attacks on systems that read the logs.
- **Restricted access to logs.**
- **No passwords or highly sensitive data** in logs: more people read them than expected. If you must, use **encrypted or hashed** values, respecting policies and the GDPR.
  - **Data masking**: e.g. a credit card shown as `**** **** **** 1234`;
  - **Redaction**: complete removal (`[REDACTED]`);
  - apply them **as close to the source as possible** (in the logging library's configuration).
- **Security Logging and Monitoring Failures = OWASP 2021 #9** · **CWE-532** *Sensitive Information in Log Files*.

## 9. Debug code and asserts
- **Debug code** (prints, etc.): risky if left in production.
  - **Separate it** so it's **easy to remove** automatically (naming conventions, compiler flags).
  - Even better: **turn it into logging**, which can be enabled in production and resists attacks.
- **Asserts** (Java, Python, C/C++/Rust, Node.js): useful as sanity checks, **but**:
  - **never use them to validate untrusted input**:
    1. rejecting attacker input is **expected** behavior, not an "impossibility";
    2. asserts can be **disabled** with a flag (e.g. `python -O`), and then a security check disappears;
  - **limit the effect** of a failed assert to the **attacker's session** (close that connection, not all of them).
  - Lots of asserts on conditions that are *truly always true* make **fuzzing** more effective.
  - **CWE-617** *Reachable Assertion*.

## 10. Countering DoS
- A well-funded DDoS can only be countered by spending lots of resources. Here's what you can do:
  - **Scale**: containers, cloud with **autoscaling**, **caching**, **CDNs**, less time per request (DB indexes, eliminating **N+1** queries), static sites where possible.
  - **Recover quickly**: **automatic, fast** restart; **backoff** mode (e.g. read-only) to keep *some* services up during the attack.
  - **Use fewer resources**: controlled allocations, **always released**, even when there's an **exception**.
  - **Loops with an unreachable exit condition** that the attacker can trigger.
  - **Backups**: multiple, some old ones in **cold storage** (unmodifiable). They also protect against **ransomware**.
- **CWE-400** *Uncontrolled Resource Consumption* · **CWE-772** *Missing Release of Resource* · **CWE-770** *Allocation Without Limits* · **CWE-835** *Infinite Loop*.

---

## Course quizzes (from the text)

Try to answer before opening the solution.

<details><summary><b>3.1</b> Is choosing secure software to reuse enough?</summary>
<b>False</b> — <i>Why:</i> you must also <b>use</b> it securely</details>

<details><summary>Signs of SQL injection?</summary>
<b>True:</b> concatenation · <b>True:</b> attacker data · <b>True:</b> execution</details>

<details><summary><b>3.2</b> Do parameterized queries only work if you use placeholders for <b>every</b> attacker-controllable value?</summary>
<b>True</b></details>

<details><summary>Advantage of application-side parameterization?</summary>
<b>It's easier to implement</b> — <i>Why:</i> the other options are DBMS-side advantages</details>

<details><summary>Does a good ORM use parameterized queries or equivalent?</summary>
<b>True</b></details>

<details><summary><b>3.3</b> Avoid the shell when you just want to run a program?</summary>
<b>True</b> — <i>Why:</i> more efficient and fewer metacharacters to handle</details>

<details><summary><b>3.4</b> True statements about files — (a) names can contain control characters · (b) a leading <code>-</code> is a risk (use <code>./</code>) · (c) path traversal → allowlist · (d) "Unix filenames are characters" (they're <b>bytes</b>)</summary>
<b>(a) True, (b) True, (c) True, (d) False</b></details>

<details><summary><b>3.5</b> Should a program use the same API as humans?</summary>
<b>False</b> — <i>Why:</i> human interfaces change and "guess"</details>

<details><summary><b>3.6</b> True statements about errors — (a) return codes are easily forgotten · (b) at the top level: log, then decide whether to stop · (c) catch all exceptions everywhere</summary>
<b>(a) True, (b) True, (c) False</b></details>

<details><summary><b>3.7</b> True statements about logging — (a) more details in logs, but no passwords and keys (or encrypted/hashed) · (b) defend against log forging · (c) show the log to the user · (d) "logging isn't needed if the system isn't vulnerable"</summary>
<b>(a) True, (b) True, (c) False, (d) False</b></details>

<details><summary><b>3.8</b> True statements about debug and asserts — (a) debug code easy to remove or turned into logging · (b) asserts help verification (fuzzing) · (c) asserts to validate input</summary>
<b>(a) True, (b) True, (c) False</b></details>

<details><summary><b>3.9</b> What helps against DoS?</summary>
<b>True:</b> all: less time per request, CDN, not leaking resources, fast restart</details>

---

## Key takeaways
1. **Functions that are easy to use securely**; distrust `eval/exec/system`, concatenation and human interfaces.
2. **Injection** = metacharacters to an interpreter (OWASP #3). Sanitize, escape, normalize, preferably via APIs.
3. **SQLi**: wrong: concatenation, f-strings, hand-rolled `sql_escape` → right: **parameterized queries** with every untrusted value as a parameter; preferably **DBMS-side**; check **types** (mysqljs case); table names via **mapping**. (Heartland)
4. **Shell**: call the program directly (`execve`, `shell=False`, `execFile`). Beware a leading `-`.
5. **EL injection**: double evaluation → test with `${99999+1}`.
6. **Path traversal**: allowlist without `. / ~ \` or a normalized absolute path. **Unix**: names = bytes, use `./*`. **Windows**: `CON`, `COM1`…
7. **Links**: `O_NOFOLLOW`, sticky bit, `protected_symlinks`. (VestaCP)
8. **Errors**: always check return codes (goto fail, IoT RNG); specific exceptions; log at the top level.
9. **Logs**: details in the log, not to the user; anti-forging; no secrets (masking and redaction at the source). OWASP #9.
10. No: **Asserts for input** (they can be disabled); debug → logging.
11. **DoS**: scale, CDN, fast restart, release resources, no infinite loops, cold-storage backups.

## Review questions
<details><summary>Why is calling sql_escape() on every value considered a bad idea?</summary>
Because the default is insecure: with many queries, sooner or later someone forgets to call it. Parameterized queries are secure by default.</details>

<details><summary>How do you handle a user-chosen table name, which can't be a parameter?</summary>
Map it from an allowlist: a dictionary from user value to internal name, rejecting anything not in it. Only the internal value is concatenated into the query.</details>

<details><summary>What's the risk of application-side parameterization with complex types?</summary>
The library may expand an object or array into unexpected SQL (e.g. mysqljs: {password:1} → password = `password` = 1, always true) and bypass authentication. Fix: check the type of every parameter.</details>

<details><summary>Why aren't asserts used to validate input?</summary>
Rejecting malicious input is expected behavior, not an impossibility, and asserts can be disabled by optimization flags, removing the security check.</details>

<details><summary>What is log forging and how do you prevent it?</summary>
The attacker inserts data (e.g. newlines) that creates fake or misleading log entries. Prevent it by escaping or sanitizing untrusted data before writing it, with APIs or wrappers that do it automatically.</details>

<details><summary>What does Apple's "goto fail" bug teach?</summary>
A mistake in error handling (a duplicated goto, hidden by indentation) skipped TLS signature verification. Error-handling code must be tested, and an automated test would have caught it.</details>

<details><summary>Which signs show a function is hard to use securely?</summary>
It executes what you pass it (<code>eval</code>, <code>exec</code>, <code>system</code>), takes strings built by concatenating untrusted data, accepts input described by a grammar (a language), or is an interface designed for humans.</details>

<details><summary>Code: <code>cursor.execute(f"SELECT * FROM users WHERE name = '{name}'")</code>. What's wrong and how do you fix it?</summary>
<b>SQL injection</b>: the f-string concatenates untrusted data into the query. Use a parameterized query: <code>cursor.execute("SELECT * FROM users WHERE name = %s", (name,))</code>.</details>

<details><summary>Code: <code>os.system("convert " + filename + " out.png")</code>. What's the vulnerability and how do you avoid it?</summary>
<b>OS command injection</b> (CWE-78): a name like <code>x; rm -rf ~</code> runs commands. Don't go through the shell: <code>subprocess.run(["convert", "--", filename, "out.png"])</code>. Also watch for names starting with <code>-</code>.</details>

<details><summary>A service returns <code>/data/files/</code> + a user-supplied name. What attack is possible and how do you prevent it?</summary>
<b>Path traversal</b> (CWE-22): <code>../../etc/passwd</code> escapes the directory. Use a character allowlist without <code>.</code>, <code>/</code>, <code>~</code>, <code>\</code>, or normalize the absolute path and check it stays under <code>/data/files/</code>.</details>

<details><summary>Why should a shell script use <code>./*.pdf</code> instead of <code>*.pdf</code>?</summary>
Because a file named e.g. <code>-rf</code> would be interpreted as an option by the command. With the <code>./</code> prefix, every name starts with <code>./</code> and can't look like an option.</details>

<details><summary>What is a link-following attack, and what are the defenses?</summary>
The attacker creates a symlink that makes the program act on a different file than intended (CWE-59, VestaCP case). Defenses: <code>O_NOFOLLOW</code>, sticky bit on shared directories, Linux <code>protected_symlinks</code>, not assuming files in a directory belong to the directory's owner.</details>

<details><summary>How should exceptions be handled?</summary>
Catch only the exceptions you know how to handle, not everything generically. At the top level, catch the rest, log it and show the user a generic message.</details>

<details><summary>What is EL injection and how do you detect it in tests?</summary>
Untrusted data ending up in an Expression Language expression (e.g. Java EL) that gets evaluated twice, executing code. Test: submit <code>${99999+1}</code> and see if <code>100000</code> appears in the output.</details>

## Links
- Separating data and control, TOCTOU, temporary files → [04](04-secure-design-principles.md)
- Input validation, regexes → [07](07-input-validation.md)
- XSS (injection into the browser), format strings → [10](10-sending-output.md)
- Fuzzing, static analysis → [12](12-verification.md) · CSPRNG → [14](14-cryptography.md)
