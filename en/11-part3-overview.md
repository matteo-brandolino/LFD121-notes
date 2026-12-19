# LFD121 – Chapter 11. Part 3: Verification and More Specialized Topics
*Part 3 overview* · Lesson: **Part 3 Overview**

> Source: [OpenSSF – LFD121, "About this course (Part 3)"](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md) (CC-BY 4.0). My own summary.

## ⚡ In short
Part 3 explains:
- how to **verify** software security: static and dynamic analysis, and how to put them into the **CI** pipeline;
- some **specialized topics**:
  - **threat modeling** with STRIDE;
  - **applied cryptography**;
  - **vulnerability handling**;
  - **deployment** and operations;
  - **assurance cases** and **formal methods**.

---

## 🎯 Learning objectives
1. **Security verification**: how to examine software, the main kinds of tools and how to use them in CI:
   - **SAST** (*security code scanners*, static analysis);
   - **SCA** (*software composition analysis*, dependency analysis);
   - **fuzzers**;
   - **web application scanners**.
2. **Threat modeling / attack modeling**: looking at the system from the attacker's point of view and applying a simple design analysis called **STRIDE**.
3. **Fielding**:
   - secure deployment and operations;
   - handling **vulnerability reports**;
   - **rapidly updating** components with known vulnerabilities.
4. **Assurance cases and formal methods**: the basics of approaches that analyze more rigorously and **justify** why the software is secure.

## Part 3 chapters
| Ch. | Title | Content |
|---|---|---|
| [12](12-verification.md) | **Verification** | false positives and negatives, human review, SAST, SCA, testing, coverage, fuzzing, web application scanners, pen testing, OpenSSF badge |
| [13](13-threat-modeling.md) | **Threat Modeling** | modeling threats, approaches (attacker-, asset- or design-focused), **STRIDE**, DFDs |
| [14](14-cryptography.md) | **Cryptography** | symmetric encryption, hashes, public key, CSPRNG, password storage, TLS |
| [15](15-other-topics.md) | **Other Topics** | vulnerability disclosure, assurance cases, CI/CD hardening, deployment, AI/ML, formal methods, OWASP Top 10 and CWE Top 25 |

---

## 🔑 Key takeaways
- **Verification = checking that the software meets its requirements**. Testing is only one way.
- Tools belong in **CI**, but *no tool finds everything* (see [03](03-security-basics.md): *"a fool with a tool is still a fool"*).
- **Threat modeling** systematically brings the attacker's point of view into design.
