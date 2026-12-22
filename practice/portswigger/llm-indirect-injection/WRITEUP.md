<!--
  OFFICIAL WRITE-UP — write this AFTER solving, from README.md's solve record.
  Beginner standard: someone new to the category should follow it. One clean path,
  no AI chatter. This is the file that gets published once the gate opens.
  Optional frontmatter for the ctf-writeup skill:
  ---
  title: "<Challenge Name>"
  ctf: "<CTF Event>"
  date: YYYY-MM-DD
  category: web|pwn|crypto|reverse|forensics|osint|malware|misc|ai-ml
  difficulty: easy|medium|hard
  points: <n>
  flag_format: "flag{...}"
  author: "<your handle>"
  ---
-->

# <Challenge Name> — <Vuln name> (<Category>, <difficulty>)

**TL;DR:** <one or two sentences: the trick and the lesson.>

## Words you need
<!-- 3-6 terms a beginner must know, one line each -->
- **<term>:** <plain-language meaning>

## The setup
<!-- what you're given and what "win" means, in plain words -->


## Step 1 — <action>
<!-- key observation in a few lines, then the exact command/code -->

```
<command or code>
```

## Step 2 — <action>

## Step 3 — <action>

## Dead ends (so you don't repeat them)


## What to take away
<!-- the one transferable lesson -->


## Flag

```
<flag — trim it: first ~6-8 chars then …, e.g. vXXMsV9… ; never the full token>
```

<!--
QUALITY GATE — pass before this is published:
- [ ] A 15-20yo could follow it — Flesch-Kincaid grade 6-10
      (check: python3 ~/Dev/ctf-writeups/tools/readability.py WRITEUP.md)
- [ ] markdownlint clean   (markdownlint-cli2 WRITEUP.md)
- [ ] grammar clean        (Harper — live in VS Code via harper-ls)
- [ ] >= 1 visual where it beats text: a Mermaid diagram, or an image from
      codex / the generate-image skill. Show, don't only tell.
- [ ] one clean path; dead ends trimmed to the single instructive one
- [ ] Key/token/flag TRIMMED everywhere (first ~6-8 chars then …), never the full secret —
      gitleaks pre-commit blocks full real-looking tokens; trim first.
-->

