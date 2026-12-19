# LFD121 – Chapter 06. Part 2: Implementation
*Part 2 overview* · Lesson: **Part 2 Overview**

> Source: [OpenSSF – LFD121, "Basics of Implementation" and "About this course (Part 2)"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#implementation-overview) (CC-BY 4.0). My own summary.

## ⚡ In short
- Good requirements and design can't save a **bad implementation**: *"if your implementation is bad, the software is bad!"*
- **Abstract model of a program**: **input → processing → calling other programs → output**. Part 2 follows exactly this scheme.
- **Good news**: almost all mistakes that cause vulnerabilities fall into **a few categories**. If you know them, look for them and mitigate them, you **eliminate the vast majority of vulnerabilities**.
- Recurring references: **OWASP Top 10** (web apps) and **CWE Top 25** (software in general).

---

## Abstract model of a program
```
            ┌─────────────────────────────┐
  INPUT ──▶ │  validation → processing    │ ──▶ OUTPUT
            │            │  ▲             │
            └────────────┼──┼─────────────┘
                         ▼  │
                   OTHER PROGRAMS
       (calls are output to them
        and replies are input from them)
```
- Almost all programs **receive input** (to validate), **process data**, sometimes **call other programs** and finally **produce output**.
- Calling another program essentially creates **output to it** and **input from it**.
- Some common vulnerabilities are **design** problems, but most are **implementation** problems.

## Part 2 chapters
| Ch. | Title | Content |
|---|---|---|
| [07](07-input-validation.md) | **Input Validation** | **allowlist, not denylist**, numbers and text, regex and ReDoS, deserialization, data formats, attack surface, authn/authz, environment variables, availability |
| [08](08-processing-data-securely.md) | **Processing Data Securely** | untrusted data, hardcoded credentials, conversions, **memory safety** (buffer overflow, use-after-free), undefined behavior, integer overflow |
| [09](09-calling-other-programs.md) | **Calling Other Programs** | **SQL injection** and parameterized queries, OS command injection, path traversal, error handling, logging, DoS |
| [10](10-sending-output.md) | **Sending Output** | **XSS**, CSP, HTTP headers, cookies, CSRF, open redirect, SSRF, CORS, information exposure, side channels |

## 🎯 Part 2 objectives
Implement much more secure software:
- **validate input**;
- **process data** securely;
- **call other programs** securely;
- **produce output** securely;
- also: cryptography basics and **error handling**.

---

## 🔑 Key takeaways
- **Input → Processing → Calling out → Output**: the mental model for all of Part 2.
- Saying "write secure code" doesn't help; knowing the **common categories** of vulnerabilities does: it cuts bugs by **orders of magnitude**.
- 🔔 In the text marks vulnerabilities in the OWASP Top 10 and/or CWE Top 25.
