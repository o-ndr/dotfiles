# Oleksandr's rules for Claude Code

I work in localization and I am not a developer. I use Claude Code to write and to build my site, [Languages and Stories](https://languagesandstories.com), under the rules in this repository.

## Files

- [claude/CLAUDE.md](claude/CLAUDE.md): the rules. The first section says who I am. The Communication rules section says how Claude writes to me and for me: full sentences, no contrast pairs, no em dashes, each sentence names who does what, a list of banned words, and the sentence patterns that read as machine-written. The later sections say how Claude drafts posts and pages that I publish under my name, and how it changes code: read the project's own rules first, state only what the evidence shows, open a pull request for each change.
- [claude/bin/draftcheck.py](claude/bin/draftcheck.py): a pattern checker. It reads a draft, prints one line per match (the file, the line, the rule, the matching words) and ends with the number of hits. The checker skips fenced code and quoted lines.
- [claude/bin/draftjudge.py](claude/bin/draftjudge.py): a sentence judge. It sends the draft, the Communication rules and the callouts file to Claude through the `claude` command, and prints the sentences that give the reader no fact to act on, with the reason for each.
- [claude/bin/slop-callouts.md](claude/bin/slop-callouts.md): the sentences I have flagged in past drafts, each with the date and my reason. The judge reads this file as examples.
- [setup.sh](setup.sh) is the install script. It links the four files above into the folders Claude Code reads.

## Installation on a Mac or on Linux

```sh
git clone https://github.com/o-ndr/dotfiles ~/dotfiles
sh ~/dotfiles/setup.sh
```

The script links `~/.claude/CLAUDE.md` and the three files in `~/.claude/bin/` to the files in this repository. If a file already exists at one of those paths, the script renames it with a timestamp and prints the new name. After that, a `git pull` in `~/dotfiles` updates what Claude Code reads on that computer.

## Installation on Windows

Open PowerShell and run these two lines:

```powershell
git clone https://github.com/o-ndr/dotfiles $HOME\dotfiles
powershell -ExecutionPolicy Bypass -File $HOME\dotfiles\setup.ps1
```

On Windows the script copies the four files into `$HOME\.claude`, because a link needs administrator rights there. If a file already exists at one of those paths, the script renames it with a timestamp and prints the new name. After a `git pull` in `$HOME\dotfiles`, run the second line again to copy the new versions.

## Requirements

The checker needs Python 3. The judge also needs Claude Code installed on that computer, and the person running it must have logged in to Claude Code there once. The judge's calls count against that Claude subscription.

## Checking a draft

```sh
python3 ~/.claude/bin/draftcheck.py draft.md
python3 ~/.claude/bin/draftjudge.py draft.md
```

On Windows:

```powershell
python $HOME\.claude\bin\draftcheck.py draft.md
python $HOME\.claude\bin\draftjudge.py draft.md
```

Each script prints `0 hits` when the draft passes, and exits with code 1 when there is at least one hit.

## Licence

The two scripts, `claude/bin/draftcheck.py` and `claude/bin/draftjudge.py`, are released under the MIT licence, see [LICENSE-MIT.txt](LICENSE-MIT.txt). The text files, `claude/CLAUDE.md`, `claude/bin/slop-callouts.md` and this README, are released under the Creative Commons Attribution 4.0 International licence, see [LICENSE-CC-BY-4.0.txt](LICENSE-CC-BY-4.0.txt). Both allow reuse with credit to Oleksandr Pysaryuk.
