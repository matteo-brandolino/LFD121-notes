# LFD121 – Developing Secure Software · Notes

English study notes for the course **LFD121 – Developing Secure Software** (Linux Foundation / OpenSSF).

Versione italiana: [../it/README.md](../it/README.md) · [Home](../README.md)

## Contents

| # | Chapter | Lesson | Status |
|---|---|---|---|
| 01 | [Introduction](01-introduction.md) | Course Information | Complete |
| 02 | [Part 1: Requirements, Design, and Reuse](02-part1-overview.md) | Part 1 Overview | Complete |
| 03 | [Security Basics](03-security-basics.md) | Security Fundamentals + Knowledge Check | Complete |
| 04 | [Secure Design Principles](04-secure-design-principles.md) | Secure Design Basics + Knowledge Check | Complete |
| 05 | [Reusing External Software](05-reusing-external-software.md) | Using External Software Securely + Knowledge Check | Complete |
| 06 | [Part 2: Implementation](06-part2-overview.md) | Part 2 Overview | Complete |
| 07 | [Input Validation](07-input-validation.md) | Validating and Handling Input + Knowledge Check | Complete |
| 08 | [Processing Data Securely](08-processing-data-securely.md) | Secure Processing of Data + Knowledge Check | Complete |
| 09 | [Calling Other Programs](09-calling-other-programs.md) | Securely Calling Other Programs + Knowledge Check | Complete |
| 10 | [Sending Output](10-sending-output.md) | Sending Output Securely + Knowledge Check | Complete |
| 11 | [Part 3: Verification and More Specialized Topics](11-part3-overview.md) | Part 3 Overview | Complete |
| 12 | [Verification](12-verification.md) | Verify Software Security + Knowledge Check | Complete |
| 13 | [Threat Modeling](13-threat-modeling.md) | Security Threat Modeling + Knowledge Check | Complete |
| 14 | [Cryptography](14-cryptography.md) | Cryptography Fundamentals + Knowledge Check | Complete |
| 15 | [Other Topics](15-other-topics.md) | Supplementary Security Topics + Knowledge Check | Complete |
| 16 | [Course Completion](16-course-completion.md) | Feedback · Final Exam · **Overall review** | Partial (exam details to fill in) |

## Structure
- **Part 1 – Requirements, design and reuse**: chapters 03–05
- **Part 2 – Implementation**: chapters 07–10
- **Part 3 – Verification and specialized topics**: chapters 12–15

## How each chapter is organized
Every chapter follows the same layout. The text is a **reference** to look things up in; the actual studying happens with the **questions**.

| Section | Purpose |
|---|---|
| **Objectives** | what you should be able to do at the end |
| **In short** | the chapter in 30 seconds |
| Numbered sections | the full content, with tables, OWASP and CWE references and real cases |
| **Course quizzes** | the questions in the course text; click to reveal the answer |
| **Key takeaways** | the essential list |
| **Review questions** | 14–20 questions per chapter, many on scenarios and code; click to reveal the answer |
| **Links** | connections to other chapters |

## Study method
1. **Right after the lesson**: read the chapter, then answer the quizzes and questions **before** opening the answers.
2. **In the following days and months**: review with **Anki** (see below), which brings each question back just before you'd forget it. When you get one wrong, reread that section of the chapter.
3. **Before the exam**: the [overall review in ch. 16](16-course-completion.md) and all the Anki cards that are due.

## Reviewing with Anki
All the questions (course quizzes and review questions, about 260) are exported to [`../anki/lfd121-en.txt`](../anki/lfd121-en.txt).
1. Install [Anki](https://apps.ankiweb.net/).
2. **File → Import** and choose `anki/lfd121-en.txt`: it creates the "LFD121 (EN)" deck with a tag per chapter (e.g. `lfd121::ch07`).
3. Study a few cards a day: Anki decides the intervals.

If you edit the questions in the notes, regenerate the file with `python3 scripts/anki_export.py` and re-import it with "Existing notes: Update", so you keep your progress.

## Source and license
The content summarizes the official course material
[**OpenSSF – Secure Software Development Fundamentals**](https://github.com/ossf/secure-sw-dev-fundamentals)
(`docs/lfd121.md`, lead author David A. Wheeler), released under
[**CC BY 4.0**](https://creativecommons.org/licenses/by/4.0/).
These notes are therefore also distributed under **CC BY 4.0**, with attribution to the OpenSSF.
