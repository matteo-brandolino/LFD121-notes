#!/usr/bin/env python3
"""Export every question in the notes (course quizzes and review questions)
to Anki import files, one per language.

Usage:  python3 scripts/anki_export.py
Output: anki/lfd121-it.txt, anki/lfd121-en.txt

In Anki: File > Import, pick the file. The header lines set the separator,
the deck, the note type and the tags column. When re-importing after editing
the notes, set "Existing notes" to "Update": cards are matched on the front
side, so review history is kept.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DETAILS = re.compile(r'<details><summary>(.*?)</summary>\s*(.*?)</details>', re.S)
SKIP = {'<b>Soluzione</b>', '<b>Solution</b>'}  # exercise solutions, not questions
QUIZ_HEADING = re.compile(r'^## (Quiz del corso|Course quizzes)', re.M)
DECK = {'it': 'LFD121 (IT)', 'en': 'LFD121 (EN)'}


def clean(text):
    text = text.strip().replace('\t', ' ')
    return re.sub(r'\s*\n\s*', '<br>', text)


def cards(path):
    text = path.read_text(encoding='utf-8')
    chapter = path.name[:2]
    quiz = QUIZ_HEADING.search(text)
    next_heading = text.find('\n## ', quiz.end()) if quiz else -1
    for m in DETAILS.finditer(text):
        front, back = m.group(1).strip(), m.group(2)
        if front in SKIP:
            continue
        kind = 'quiz' if quiz and quiz.start() < m.start() < next_heading else 'review'
        yield clean(front), clean(back), f'lfd121 lfd121::ch{chapter} lfd121::{kind}'


def main():
    out_dir = ROOT / 'anki'
    out_dir.mkdir(exist_ok=True)
    for lang in ('it', 'en'):
        rows = []
        for path in sorted((ROOT / lang).glob('[0-9][0-9]-*.md')):
            rows.extend(cards(path))
        header = ['#separator:tab', '#html:true', '#notetype:Basic',
                  f'#deck:{DECK[lang]}', '#tags column:3']
        body = ['\t'.join(r) for r in rows]
        (out_dir / f'lfd121-{lang}.txt').write_text('\n'.join(header + body) + '\n', encoding='utf-8')
        print(f'{lang}: {len(rows)} cards')


if __name__ == '__main__':
    main()
