<#
Publish structured-data corrections without replacing newer live page content.
Run from PowerShell:
powershell -NoProfile -ExecutionPolicy Bypass -File "E:\GTA 6 website\publish-schema-update.ps1"
#>
$ErrorActionPreference = 'Stop'
$source = Split-Path -Parent $MyInvocation.MyCommand.Path
$credentialFile = Join-Path $source 'github credentials.txt'
$release = Join-Path $env:TEMP ('gta-schema-release-' + [guid]::NewGuid().ToString('N'))
$clone = Join-Path $release 'repo'

function Run-Git {
    & git @args
    if ($LASTEXITCODE -ne 0) { throw "Git failed (exit $LASTEXITCODE): $($args -join ' ')" }
}

if (-not (Test-Path -LiteralPath $credentialFile)) { throw 'GitHub credentials file is missing' }
$patLine = Get-Content -LiteralPath $credentialFile -Encoding UTF8 |
    Where-Object { $_ -match '^\s*personal access token\s*[:=]\s*\S+' } |
    Select-Object -First 1
if (-not $patLine) { throw 'Could not find the personal access token entry' }

New-Item -ItemType Directory -Path $release -Force | Out-Null
Run-Git clone --depth 1 --branch main --single-branch 'https://github.com/ayanvisionai-code/OpenWorld-Atlas.git' $clone

# Run the generator on the freshly cloned site, preserving all other remote edits.
$scripts = @('scripts/add-page-schema.py', 'scripts/check-page-schema.py')
foreach ($relative in $scripts) {
    Copy-Item -LiteralPath (Join-Path $source $relative) -Destination (Join-Path $clone $relative) -Force
}
Push-Location $clone
try {
    & python 'scripts/add-page-schema.py'
    if ($LASTEXITCODE -ne 0) { throw 'Schema generation failed' }
    & python 'scripts/check-page-schema.py'
    if ($LASTEXITCODE -ne 0) { throw 'Schema verification failed' }
} finally { Pop-Location }

$authorName = (& git -C $source config user.name)
$authorEmail = (& git -C $source config user.email)
if (-not $authorName) { $authorName = 'OpenWorld Atlas' }
if (-not $authorEmail) { $authorEmail = 'ayanvisionai-code@users.noreply.github.com' }
Run-Git -C $clone config user.name $authorName
Run-Git -C $clone config user.email $authorEmail

$pages = @(
    'about.html', 'blog/index.html', 'blog/gta-6-money-cheat.html',
    'blog/gta-6-on-pc.html', 'cheats.html', 'contact.html',
    'disclaimer.html', 'editorial-standards.html', 'guides.html',
    'pc.html', 'weapons.html'
)
& git -C $clone add -- @pages @scripts
if ($LASTEXITCODE -ne 0) { throw 'Could not stage schema changes' }
Run-Git -C $clone diff --cached --check
& git -C $clone diff --cached --quiet
if ($LASTEXITCODE -eq 0) { Write-Host 'Schema update is already on GitHub main.'; exit 0 }
if ($LASTEXITCODE -ne 1) { throw 'Could not inspect staged changes' }
Run-Git -C $clone commit -m 'Add accurate structured data to Atlas indexable pages'

# Git reads the PAT only on its password prompt. Neither the commit nor shell history stores it.
$askPassScript = Join-Path $release 'askpass.ps1'
$askPassCmd = Join-Path $release 'askpass.cmd'
@'
param([string]$Prompt)
if ($Prompt -match 'Username') { Write-Output 'x-access-token'; exit 0 }
$line = Get-Content -LiteralPath $env:ATLAS_GITHUB_CREDENTIALS -Encoding UTF8 |
    Where-Object { $_ -match '^\s*personal access token\s*[:=]\s*\S+' } |
    Select-Object -First 1
if ($line -match '^\s*personal access token\s*[:=]\s*(\S+)') {
    Write-Output $Matches[1]
    exit 0
}
exit 1
'@ | Set-Content -LiteralPath $askPassScript -Encoding UTF8
('@echo off' + "`r`n" + 'powershell -NoProfile -ExecutionPolicy Bypass -File "' + $askPassScript + '" %*') |
    Set-Content -LiteralPath $askPassCmd -Encoding Ascii
$env:ATLAS_GITHUB_CREDENTIALS = $credentialFile
$env:GIT_ASKPASS = $askPassCmd
$env:GIT_TERMINAL_PROMPT = '0'
try {
    Run-Git -C $clone push origin HEAD:main
} finally {
    Remove-Item Env:ATLAS_GITHUB_CREDENTIALS,Env:GIT_ASKPASS,Env:GIT_TERMINAL_PROMPT -ErrorAction SilentlyContinue
}
Write-Host 'Schema update pushed to GitHub main.'
Write-Host ('Commit: ' + (& git -C $clone rev-parse HEAD))
