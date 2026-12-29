#!/bin/sh
# Links the files in this repository into the folders Claude Code reads.
# Run it once on each computer:  sh ~/dotfiles/setup.sh
# An existing file at a target path is renamed with a timestamp, so no file is lost.
set -e
REPO="$(cd "$(dirname "$0")" && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"
mkdir -p "$HOME/.claude/bin"

link() {
  src="$1"; dst="$2"
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then
    echo "ok       $dst"
    return
  fi
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    mv "$dst" "$dst.backup-$STAMP"
    echo "backup   $dst -> $dst.backup-$STAMP"
  fi
  ln -s "$src" "$dst"
  echo "linked   $dst -> $src"
}

link "$REPO/claude/CLAUDE.md"            "$HOME/.claude/CLAUDE.md"
link "$REPO/claude/bin/draftcheck.py"    "$HOME/.claude/bin/draftcheck.py"
link "$REPO/claude/bin/draftjudge.py"    "$HOME/.claude/bin/draftjudge.py"
link "$REPO/claude/bin/slop-callouts.md" "$HOME/.claude/bin/slop-callouts.md"
chmod +x "$REPO/claude/bin/draftcheck.py" "$REPO/claude/bin/draftjudge.py"
