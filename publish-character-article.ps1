<#
Publish the reviewed All Characters of GTA 6 article to the GitHub main branch.
Run: powershell -NoProfile -ExecutionPolicy Bypass -File "E:\GTA 6 website\publish-character-article.ps1"
Only the character article, its images, source records, and discovery links are staged.
#>
$ErrorActionPreference = 'Stop'
$source = Split-Path -Parent $MyInvocation.MyCommand.Path
$credentialFile = Join-Path $source 'github credentials.txt'
$remote = 'https://github.com/ayanvisionai-code/OpenWorld-Atlas.git'
$release = Join-Path $env:TEMP ('gta-character-release-' + [guid]::NewGuid().ToString('N'))
$clone = Join-Path $release 'repo'

function Run-Git {
    & git @args
    if ($LASTEXITCODE -ne 0) { throw "Git failed (exit $LASTEXITCODE): $($args -join ' ')" }
}
function Update-Text([string]$relative, [scriptblock]$transform) {
    $path = Join-Path $clone $relative
    $before = [System.IO.File]::ReadAllText($path)
    $after = & $transform $before
    if ($null -eq $after) { throw "Could not update $relative" }
    if ($after -ne $before) {
        [System.IO.File]::WriteAllText($path, $after, (New-Object System.Text.UTF8Encoding($false)))
    }
}

if (-not (Test-Path -LiteralPath $credentialFile)) { throw "Missing github credentials.txt in $source" }
$patLine = Get-Content -LiteralPath $credentialFile -Encoding UTF8 |
    Where-Object { $_ -match '^\s*personal access token\s*[:=]\s*\S+' } |
    Select-Object -First 1
if (-not $patLine) { throw 'Could not find the personal access token entry in github credentials.txt' }

New-Item -ItemType Directory -Path $release -Force | Out-Null
Write-Host "Cloning the current main branch into a temporary release folder..."
Run-Git clone --depth 1 --branch main --single-branch $remote $clone

# Copy the reviewed article and original artwork. The credential file is never copied.
$files = @(
    'all-characters-of-gta-6.html',
    'images/editorial/all-characters-of-gta-6.webp',
    'images/editorial/all-characters-of-gta-6-portraits.webp',
    'scripts/generate-character-article.py'
)
foreach ($relative in $files) {
    $from = Join-Path $source $relative
    $to = Join-Path $clone $relative
    if (-not (Test-Path -LiteralPath $from)) { throw "Missing source file: $relative" }
    New-Item -ItemType Directory -Path (Split-Path -Parent $to) -Force | Out-Null
    Copy-Item -LiteralPath $from -Destination $to -Force
}

# Merge only records added or updated for this article, preserving other remote records.
$localData = Get-Content -LiteralPath (Join-Path $source 'data/characters.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$remotePath = Join-Path $clone 'data/characters.json'
$remoteData = Get-Content -LiteralPath $remotePath -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($id in @('drequan', 'bae-luxe', 'roxy-rashad')) {
    $item = @($localData.characters | Where-Object { $_.id -eq $id }) | Select-Object -First 1
    if (-not $item) { throw "Missing character record: $id" }
    $found = $false
    for ($i = 0; $i -lt $remoteData.characters.Count; $i++) {
        if ($remoteData.characters[$i].id -eq $id) {
            $remoteData.characters[$i] = $item
            $found = $true
            break
        }
    }
    if (-not $found) { $remoteData.characters += $item }
}
[System.IO.File]::WriteAllText($remotePath, ($remoteData | ConvertTo-Json -Depth 40) + "`n", (New-Object System.Text.UTF8Encoding($false)))

# Keep existing main-branch content and insert just the character discovery links.
$homeHtml = Get-Content -LiteralPath (Join-Path $source 'index.html') -Raw -Encoding UTF8
$homeFragment = [regex]::Match($homeHtml, '(?s)<section class="home-feed" aria-labelledby="all-characters-heading">.*?</section>')
if (-not $homeFragment.Success) { throw 'Character homepage section is missing locally' }
Update-Text 'index.html' {
    param($s)
    if ($s.Contains('id="all-characters-heading"')) { return $s }
    $anchor = '<section class="atlas-categories"'
    if (-not $s.Contains($anchor)) { throw 'Homepage insertion point not found' }
    return $s.Replace($anchor, $homeFragment.Value + "`r`n  " + $anchor)
}
Update-Text 'characters.html' {
    param($s)
    if ($s.Contains('href="/all-characters-of-gta-6"')) { return $s }
    $anchor = '<div class="grid g3" id="chars-root">'
    if (-not $s.Contains($anchor)) { throw 'Characters index insertion point not found' }
    return $s.Replace($anchor, '<p class="lead">Read the illustrated <a href="/all-characters-of-gta-6">All Characters of GTA 6 guide</a> for the named roster, cast connections and source notes.</p>' + $anchor)
}
Update-Text 'sitemap.xml' {
    param($s)
    if ($s.Contains('https://www.openworldatlas.online/all-characters-of-gta-6')) { return $s }
    if (-not $s.Contains('</urlset>')) { throw 'Sitemap closing tag not found' }
    return $s.Replace('</urlset>', '  <url><loc>https://www.openworldatlas.online/all-characters-of-gta-6</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>' + "`r`n</urlset>")
}

$authorName = (& git -C $source config user.name)
$authorEmail = (& git -C $source config user.email)
if (-not $authorName) { $authorName = 'OpenWorld Atlas' }
if (-not $authorEmail) { $authorEmail = 'ayanvisionai-code@users.noreply.github.com' }
Run-Git -C $clone config user.name $authorName
Run-Git -C $clone config user.email $authorEmail
& git -C $clone add -- @files 'data/characters.json' 'index.html' 'characters.html' 'sitemap.xml'
if ($LASTEXITCODE -ne 0) { throw 'Could not stage the character article files' }
Run-Git -C $clone diff --cached --check
& git -C $clone diff --cached --quiet
if ($LASTEXITCODE -eq 0) { Write-Host 'The character article is already present on GitHub main.'; exit 0 }
if ($LASTEXITCODE -ne 1) { throw 'Cannot inspect staged changes' }
Run-Git -C $clone commit -m 'Publish illustrated GTA 6 character guide'

# Git prompts for credentials through this temporary helper; the PAT never enters the commit or command history.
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
Write-Host 'Push complete. GitHub main now includes the character article.'
Write-Host ('Commit: ' + (& git -C $clone rev-parse HEAD))
