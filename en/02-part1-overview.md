# LFD121 – Chapter 02. Part 1: Requirements, Design, and Reuse
*Part 1 overview* · Lesson: **Part 1 Overview**

> Sources: the LF platform's "Part 1 Overview" page; [OpenSSF – LFD121, "About this course (Part 1)"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md) (CC-BY 4.0). My own summary.

## ⚡ In short
Part 1 covers three topics:
- **security basics**;
- how to **design** secure software;
- how to **reuse external software** securely (including open source), i.e. the **software supply chain**.

> Security starts with **requirements** and **design**: it is not bolted on at the end.

---

## Topics
- **Security basics**: what **risk management** really means.
- **Security in requirements**: which security requirements to consider from the start.
- **Secure design**: principles for **avoiding bad designs** and adopting good ones.
- **Supply chain**: how to **select and acquire** reused software securely.

## 🎯 Learning objectives
1. **Security basics**: risk management, the **CIA** triad, requirements.
2. **Secure design principles**, such as **least privilege**, and how to apply them.
3. **Evaluating the supply chain**:
   - how to **select packages** to reuse;
   - how to reuse them so you are **alerted quickly** and can **update** them when needed.

## Part 1 chapters
| Ch. | Title | Content |
|---|---|---|
| [03](03-security-basics.md) | **Security Basics** | security and privacy, requirements, risk management, processes, CVE and CWE |
| [04](04-secure-design-principles.md) | **Secure Design Principles** | least privilege, complete mediation, the other Saltzer & Schroeder principles |
| [05](05-reusing-external-software.md) | **Reusing External Software** | selecting, downloading, installing and updating components |

---

## 🔑 Key takeaways
- Key concepts of this part: **risk management**, the **CIA triad**, **least privilege**, **complete mediation**, **input validation**.
- **Dependencies** are part of your attack surface: **choose them well** and **keep them updated**.
