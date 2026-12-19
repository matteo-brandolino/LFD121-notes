# LFD121 – Chapter 01. Introduction
*Course introduction, the Linux Foundation and the OpenSSF* · Lesson: **Course Information**

> Sources: the LF platform's "Course Information" page; [OpenSSF – LFD121, "Course Introduction" section](https://github.com/ossf/secure-sw-dev-fundamentals/blob/main/docs/lfd121.md#course-introduction) (CC-BY 4.0). My own summary.

## ⚡ In short
- **LFD121 – Developing Secure Software** (formerly *Secure Software Development Fundamentals*) is a **free** course from the **OpenSSF**. Its author is **David A. Wheeler** (Linux Foundation).
- **Three parts, ~14-18 hours in total**:
  1. Requirements, design and reuse
  2. Implementation
  3. Verification and more specialized topics
- **Goal**: software that is **hard to attack**, **limits the damage** when it is breached, and is **fixed quickly**.
- It is **practical** and **language-independent**, suited to open source and to organizations of any size.
- The text is **CC-BY 4.0**; the exams are not. You must pass the **final exam** to get the **certificate** and the digital **badge**.

---

## 1. The course
### Structure and duration
| Part | Content | Duration (course only / total with tests and links) |
|---|---|---|
| **I** – Requirements, Design, Reuse | security basics, requirements, design, reuse (supply chain) | ~2-4 h / ~4-5 h |
| **II** – Implementation | input validation, processing data, calling other programs, output, error handling | ~4-6 h / ~5-7 h |
| **III** – Verification & Specialized Topics | verification (SAST, SCA, fuzzing, scanners), threat modeling (STRIDE), cryptography, deployment, vulnerability handling, assurance cases, formal methods | ~3-5 h / ~5-6 h |

### Why secure software matters
Insecure software can cause:
- **loss of confidentiality**: private information is revealed;
- **loss of integrity**: data is lost or corrupted;
- **loss of availability**: service is interrupted.

Each of these losses does **real** damage: money, time, trust, even lives. Yet developers are often never taught how to write secure software.

> 📌 **The course's definition of "secure software"**
> 1. much **harder for an attacker to exploit**;
> 2. **limits the damage** if an attack succeeds;
> 3. vulnerabilities can be **fixed** and the system **recovered** quickly.

### Course features
- **Quizzes** along the way to reinforce concepts.
- **Free**, with **open content** (CC-BY 4.0).
- **Certificate and digital badge** after the final exam on the LF platform.
- **Accessible**.
- Designed with **open source** in mind too.
- **Independent** of organization size and of **programming language** (examples use several languages).
- **Practical**: it explains *what to do* more than theory.
- Knowledge checks are **automatic**, usually 1-2 multiple-choice questions with randomized answer order.

### Alternatives the course mentions
- **Security Engineering** (Ross Anderson): a systems view, but few implementation details.
- **SAFECode training**: good videos, but often on a single topic or language.
- **OWASP Security Knowledge Framework (SKF)**: checklists (ASVS/MASVS) and hands-on labs (e.g. Juice Shop).

---

## 2. Linux Foundation (LF)
- **What it is**: the world's reference point for open source collaboration on software, hardware, standards and data.
- **Main projects**: Linux, Kubernetes, Node.js, ONAP, PyTorch, RISC-V, SPDX, OpenChain.
- **Goal**: to build **sustainable open collaboration** models.
- "Linux" is a registered trademark of **Linus Torvalds**, not of the LF.

## 3. Open Source Security Foundation (OpenSSF)
- **What it is**: a **cross-industry** LF initiative for **open source security**.
- **Approach**: collaboration, working **upstream** (directly in the original projects) and with existing communities.
- **It produced this course**, through its *Best Practices Working Group*.
- **Projects worth knowing**:
  | Project | What it does |
  |---|---|
  | **Allstar** | enforces security policies on GitHub repositories |
  | **OpenSSF Scorecard** | assesses a project's security practices |
  | **SBOMit** | SBOMs (*Software Bills of Materials*) |
  | **Sigstore** | signing and verifying software artifacts |
  > The descriptions in this table are my own addition.

## 4. LF events and education
- **Events**: over **85,000** attendees a year. Useful for networking, visibility, sharing knowledge and spotting trends early.
- **Education**: courses for all levels, taught by experienced instructors, and **verifiable certifications** to show employers.

---

## 🔑 Key takeaways
1. **LFD121** = OpenSSF/LF course by **David A. Wheeler**, 3 parts, ~14-18 h.
2. **Secure software** = hard to exploit + limits damage + quickly fixed.
3. Insecure software loses **C**onfidentiality, **I**ntegrity, **A**vailability (see [03](03-security-basics.md)).
4. **OpenSSF** = open source security within the LF; projects: **Allstar, Scorecard, SBOMit, Sigstore**.
5. Text is **CC-BY 4.0**; certificate and badge after the final exam.

## 🧠 Review questions
<details><summary>What are the three characteristics of "secure software" according to the course?</summary>
It is hard to exploit, limits the damage if breached, and lets you fix vulnerabilities and recover quickly.</details>

<details><summary>What is the OpenSSF and how does it relate to this course?</summary>
It is the Linux Foundation's initiative for open source security. The course was developed by its Best Practices Working Group.</details>

<details><summary>What are the three parts of the course?</summary>
I – Requirements, Design, Reuse · II – Implementation · III – Verification and More Specialized Topics.</details>
