# Copies the files in this repository into the folder Claude Code reads on Windows.
# Run it once, and again after every "git pull":   powershell -ExecutionPolicy Bypass -File $HOME\dotfiles\setup.ps1
# An existing file at a target path is renamed with a timestamp, so no file is lost.
$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent $MyInvocation.MyCommand.Path
$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$Claude = Join-Path $HOME ".claude"
$Bin = Join-Path $Claude "bin"
New-Item -ItemType Directory -Force -Path $Bin | Out-Null

function Install-File($Source, $Target) {
    if (Test-Path $Target) {
        $existing = Get-Item $Target
        if ($existing.LinkType -eq "SymbolicLink" -and $existing.Target -eq $Source) {
            Write-Output "ok       $Target"
            return
        }
        if ((Get-FileHash $Target).Hash -eq (Get-FileHash $Source).Hash) {
            Write-Output "same     $Target"
            return
        }
        Move-Item $Target "$Target.backup-$Stamp"
        Write-Output "backup   $Target -> $Target.backup-$Stamp"
    }
    Copy-Item $Source $Target
    Write-Output "copied   $Target <- $Source"
}

Install-File (Join-Path $Repo "claude\CLAUDE.md")            (Join-Path $Claude "CLAUDE.md")
Install-File (Join-Path $Repo "claude\bin\draftcheck.py")    (Join-Path $Bin "draftcheck.py")
Install-File (Join-Path $Repo "claude\bin\draftjudge.py")    (Join-Path $Bin "draftjudge.py")
Install-File (Join-Path $Repo "claude\bin\slop-callouts.md") (Join-Path $Bin "slop-callouts.md")
Write-Output ""
Write-Output "Done. Check a draft with:  python $HOME\.claude\bin\draftcheck.py FILE"
