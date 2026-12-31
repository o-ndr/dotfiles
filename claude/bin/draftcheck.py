#!/usr/bin/env python3
"""Scan a draft for the patterns Oleksandr's CLAUDE.md bans. Usage: draftcheck.py FILE [FILE ...]
Prints one line per hit: file:line: pattern name: the matching text. Exit 1 when anything matched.
Lines inside quotes (> ...) and fenced code are skipped, because quoted text is someone else's."""
import re, sys

RULES = [
 ("em dash", r"—"),
 ("contrast pair", r"\b(rather than|instead of|as opposed to|not about\b|it's not .{1,40}, it's|is not .{1,40}, it is|, not [a-z])"),
 ("does-nothing clause", r"\b(chang(e|es|ed|ing) nothing|do(es)?( not)? nothing|did nothing|means? nothing|adds? nothing|nothing (changed|changes|happens|happened|else)|no (effect|difference|impact) (for|on)|translates? nothing|owns? no)\b"),
 ("work shifted", r"\b(work|job|role|focus) (has |have )?shift(s|ed)?\b"),
 ("gives-no negation", r"\b(gives?|gave|shows?|sends?|raises?) no\b"),
 ("unclear pointer", r"\b(this is (the one|mine)|(this|the) one I|keeps? coming back to)\b"),
 ("stock figure", r"\b(see where (you|we|they) stand|enough .{0,25}to stand on|hold (it )?against (your|our|their) own|mistakes and all|pulls? at you|for another (day|time|season))\b"),
 ("negation opener", r"^\s*(-\s*)?(\*\*)?(Nothing|No \w+ was|There is no|Nobody|No one)\b"),
 ("hidden-mechanism verb", r"\b(went into|goes into|go into|going into|gets into|got into|moves? to|moving to|moved to|feeds? into|flows?|steer(s|ing)?|reach(es|ed)?|rests? on|touch(es|ed)?|maps? onto|lives? in|living in)\b"),
 ("placement metaphor", r"\b(sits?|sat|sitting)\b(?! down)|\b(holds?|holding|held)\b(?! a meeting| on| off| up)|\b(carr(y|ies|ied|ying))\b|\b(belongs?|belonging)\b|\b(stands?|stood)\b(?! for| out| alone)|\b(stays?|stayed|staying)\b(?! on| in touch| awake| open| at | under | the same| unchanged)|\b(surviv(e|es|ed|ing))\b|\bpark(ed|ing)?\b|\bland(s|ed|ing)?\b"),
 ("generic verb", r"\b(became|become|becomes|turned into|turn into|ended up|ends up|came out|comes out|got\b|gets\b)"),
 ("phrasal verb", r"\b(puts? it into|goes? through|gets? merged|get merged|it ships|comes? down to|came down to|have a read|dig into|dug into|digging into|figure[sd]? out)\b"),
 ("bring (metaphor)", r"\b(bring|brings|bringing|brought)\b(?! (back )?(the|a|an|this|that|these|those|my|your|our|her|his|their) (box|boxes|laptop|bag|food|drink|car|cup|key|keys|coffee|tea|water)\b)"),
 ("goes / comes", r"\b(goes?|going|went|gone)\b(?! wrong| ahead)|\b(comes?|coming|came)\b(?! from| with| back)"),
 ("banned word", r"\b(arms?|narrative|vibe|yardstick|crux|retire[sd]?|surfaces?d?|de-risk|actionable|lever|bandwidth|robust|solid|sharp(er)?|cleanly|gist|tackl(e|es|ed|ing)|motivation|prose|drift|reflex|leverage|align on|circle back|loop in|low-hanging|faults?)\b"),
 ("corporate noun", r"\b(an ask|the ask|asks:|a try|a learning|a spend|a read\b|my read|a close\b|a reach out)\b"),
 ("intensifier", r"\b(actually|really|truly|genuinely|very)\b"),
 ("the honest part", r"\b(honest(ly)?\b.{0,10}(part|truth|answer))|to be honest"),
 ("x is real", r"\bis real\b"),
 ("metadiscourse", r"\b(the key point|the important thing|what matters|the real question|the useful question|the right question|in other words|as you can see|this distinction matters|worth noting|it is worth|note that)\b"),
 ("restated point", r"\b(is|was) (a |an )?((story|piece|post|text|article|chapter) )?about (that|this)\b|\bthat is what .{3,40} is about\b"),
 ("cleft sentence", r"^\s*(-\s*)?(\*\*)?What (differs|changed|makes|matters) "),
 ("so opener", r"^\s*(-\s*)?So,? "),
 ("filler clause", r"\b(in a minute of reading|in a few seconds|at a glance|in plain sight|in one place|costs nothing|for free|free of charge|the free \w+)\b"),
 ("absolute", r"\b(never|always|nobody|everyone|every|all of|none of|the entire|anywhere)\b"),
 ("vague actor", r"\b(anyone|someone|something|anything|nothing|people will|no one|without anyone)\b"),
 ("-ing kicker", r",\s*(highlighting|underscoring|reflecting|showcasing|demonstrating|ensuring|making sure)\b"),
 ("colon reveal", r"^[^:|>#`]{3,60}: [a-z][^.]{3,40}\.$"),
 ("document heading", r"^#{1,6}\s*(\*\*)?(What (this|it|we|the \w+) (is|does|builds|changes|means|enables|covers|needs)|How (it|this) (works|is measured|runs|is built)|Why( this)?( matters)?|Summary|Background|Context|Overview|Next steps|The gap|The problem|The plan|The approach|What is (left|missing|next))\b"),
 ("storytelling time", r"\b(the next (morning|day|evening|night|week)|next morning|one (morning|evening|afternoon|night|day)|on a (monday|tuesday|wednesday|thursday|friday|saturday|sunday)|in an? (afternoon|evening|morning)|later that (day|week|morning)|overnight|tonight|this (morning|evening|afternoon)|the following (day|week|morning)|that (morning|evening|afternoon))\b"),
 ("telegraphic fragment", r"^\s*(-\s*)?(\*\*[^*]+\*\*)?\s*[A-Z][\w' ]{0,25}\.\s*$"),
]
hits = 0
for path in sys.argv[1:]:
    in_code = False
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if line.strip().startswith("```"): in_code = not in_code; continue
        if in_code or line.lstrip().startswith(">") or line.startswith("|---"): continue
        plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line)  # link text only
        plain = re.sub(r"`[^`]*`", "`code`", plain)
        for name, pat in RULES:
            for m in re.finditer(pat, plain, flags=re.I):
                print("%s:%d: %s: %s" % (path, n, name, m.group(0).strip())); hits += 1
print("%d hit%s" % (hits, "" if hits == 1 else "s"))
sys.exit(1 if hits else 0)
