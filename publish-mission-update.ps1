<#
Publish the reviewed GTA VI cheat, mission and news update to GitHub main.
Run from Windows PowerShell:
powershell -NoProfile -ExecutionPolicy Bypass -File "E:\GTA 6 website\publish-mission-update.ps1"
Clones latest main to a temporary folder, merges just this release and never stages credentials.
#>
$ErrorActionPreference = 'Stop'
$source = Split-Path -Parent $MyInvocation.MyCommand.Path
$credentialFile = Join-Path $source 'github credentials.txt'
$remote = 'https://github.com/ayanvisionai-code/OpenWorld-Atlas.git'
$release = Join-Path $env:TEMP ('gta-mission-release-' + [guid]::NewGuid().ToString('N'))
$clone = Join-Path $release 'repo'

function Run-Git {
    & git -c http.sslBackend=openssl -c credential.helper= @args
    if ($LASTEXITCODE -ne 0) { throw "Git failed (exit $LASTEXITCODE): $($args -join ' ')" }
}
function Update-Text([string]$relative, [scriptblock]$transform) {
    $path = Join-Path $clone $relative
    $before = [System.IO.File]::ReadAllText($path)
    $after = & $transform $before
    if ($null -eq $after) { throw "Could not update $relative" }
    if ($after -ne $before) { [System.IO.File]::WriteAllText($path, $after, (New-Object System.Text.UTF8Encoding($false))) }
}

if (-not (Test-Path -LiteralPath $credentialFile)) { throw 'Missing github credentials.txt beside this script' }
if (-not (Get-Content -LiteralPath $credentialFile -Encoding UTF8 | Where-Object { $_ -match '^\s*personal access token\s*[:=]\s*\S+' } | Select-Object -First 1)) {
    throw 'No PAT entry was found in github credentials.txt'
}
New-Item -ItemType Directory -Path $release -Force | Out-Null
Run-Git clone --depth 1 --branch main --single-branch $remote $clone

$files = @('gta-6-side-missions.html', 'gta-6-original-score-by-justice.html', 'blog/gta-6-money-cheat.html', 'mission-update.css',
    'gta-6-leonida-map-regions.html', 'gta-6-towns-ranked.html', 'map.html', 'top-gta-6-locations.html',
    'images/editorial/gta-6-leonida-map-regions.webp', 'images/editorial/gta-6-towns-ranked.png',
    'images/editorial/gta-6-side-missions.png', 'images/editorial/gta-6-original-score-by-justice.png',
    'scripts/build-mission-update.py', 'scripts/finish-mission-update.py', 'scripts/validate-mission-update.py',
    'missions.html', 'cheats.html', 'news.html', 'data/main-mission-index.json',
    'scripts/build-main-missions.py', 'scripts/refresh-mission-navigation.py',
    'images/editorial/gta-6-main-missions.png', 'gta-6-main-missions.html',
    'scripts/expand-side-missions.py', 'scripts/rename-mission-navigation.py', 'scripts/build-query-guides.py', 'scripts/audit-recent-indexing.py',
    'data/side-mission-sources-clean.json', 'data/side-mission-research.json', 'app.js')
$files += @(Get-ChildItem -LiteralPath $source -File -Filter 'gta-6-side-mission-*.html' | ForEach-Object { $_.Name })
$files += @(Get-ChildItem -LiteralPath (Join-Path $source 'images/editorial') -File -Filter 'gta-6-side-mission-*' | ForEach-Object { 'images/editorial/' + $_.Name })
if (@(Get-ChildItem -LiteralPath $source -File -Filter 'gta-6-side-mission-*.html').Count -ne 69) { throw 'Expected a guide for all 69 side tasks' }
if (@($files | Sort-Object -Unique).Count -ne $files.Count) { throw 'Duplicate release file in publish list' }
foreach ($relative in $files) {
    $from = Join-Path $source $relative
    $to = Join-Path $clone $relative
    if (-not (Test-Path -LiteralPath $from)) { throw "Missing file $relative" }
    New-Item -ItemType Directory -Path (Split-Path -Parent $to) -Force | Out-Null
    Copy-Item -LiteralPath $from -Destination $to -Force
}

$localCheats = Get-Content -LiteralPath (Join-Path $source 'data/cheats.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$cheatFile = Join-Path $clone 'data/cheats.json'
$remoteCheats = Get-Content -LiteralPath $cheatFile -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($item in $localCheats.cheats) {
    if (-not $item.input) { continue }
    $match = @($remoteCheats.cheats | Where-Object { $_.id -eq $item.id }) | Select-Object -First 1
    if ($match) {
        $match.input = $item.input
        $match.inputStatus = $item.inputStatus
        $match.sources = @($item.sources)
    }
}
$remoteCheats.meta.updated = '2026-12-15'
$remoteCheats.howTo = $localCheats.howTo
$remoteCheats.meta | Add-Member -NotePropertyName verificationNote -NotePropertyValue $localCheats.meta.verificationNote -Force
[System.IO.File]::WriteAllText($cheatFile, ($remoteCheats | ConvertTo-Json -Depth 40) + "`n", (New-Object System.Text.UTF8Encoding($false)))

$localNews = Get-Content -LiteralPath (Join-Path $source 'data/news.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$newsFile = Join-Path $clone 'data/news.json'
$remoteNews = Get-Content -LiteralPath $newsFile -Raw -Encoding UTF8 | ConvertFrom-Json
$newItem = @($localNews.news | Where-Object { $_.id -eq 'official-gta-vi-score-justice-december-11-2026' }) | Select-Object -First 1
if (-not $newItem) { throw 'The verified December 11 news record is missing locally' }
if (-not @($remoteNews.news | Where-Object { $_.id -eq $newItem.id }).Count) {
    $remoteNews.news = @($newItem) + @($remoteNews.news)
}
for ($i = 0; $i -lt $remoteNews.news.Count; $i++) {
    if ($remoteNews.news[$i].id -eq 'cheat-inputs-still-being-discovered-15-of-61-known') {
        $remoteNews.news[$i] = @($localNews.news | Where-Object { $_.id -eq $remoteNews.news[$i].id }) | Select-Object -First 1
    }
}
[System.IO.File]::WriteAllText($newsFile, ($remoteNews | ConvertTo-Json -Depth 40) + "`n", (New-Object System.Text.UTF8Encoding($false)))

# Add the home discovery section without copying other unrelated local edits.
$homeHtml = Get-Content -LiteralPath (Join-Path $source 'index.html') -Raw -Encoding UTF8
$fragment = [regex]::Match($homeHtml, '(?s)<section class="home-feed mission-home-discovery" aria-labelledby="side-missions-home-heading".*?</section>')
if (-not $fragment.Success) { throw 'Mission homepage section is missing' }
Update-Text 'index.html' {
    param($s)
    $existing = [regex]::new('(?s)<section class="home-feed(?: mission-home-discovery)?" aria-labelledby="side-missions-home-heading".*?</section>')
    if ($existing.IsMatch($s)) { $s = $existing.Replace($s, $fragment.Value, 1) }
    else {
    $anchor = '<section class="atlas-categories"'
    if ($s.Contains($anchor)) { $s = $s.Replace($anchor, $fragment.Value + "`r`n  " + $anchor) }
    elseif ($s.Contains('</main>')) { $s = $s.Replace('</main>', $fragment.Value + "`r`n</main>") }
    else { throw 'Homepage insertion point missing' }
    }
    $s = $s.Replace('href="/missions"', 'href="/gta-6-main-missions"')
    if (-not $s.Contains('<!-- regional-query-guides -->')) {
        $links = '<!-- regional-query-guides --><nav class="query-links" aria-label="More Leonida guides"><a href="/gta-6-leonida-map-regions">GTA 6 Leonida Map Regions</a> · <a href="/gta-6-towns-ranked">GTA 6 Towns Ranked</a> · <a href="/top-gta-6-locations">Top GTA 6 Locations</a></nav>'
        $s = $s.Replace('</main>', $links + '</main>')
    }
    $s = $s.Replace('<a href="/gta-6-main-missions">Missions</a>', '<a href="/gta-6-main-missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a>')
    $s = $s.Replace('<h3>Missions</h3>', '<h3>Main missions</h3>')
    if (-not $s.Contains('/mission-update.css')) { $s = $s.Replace('</head>', '<link rel="stylesheet" href="/mission-update.css?v=3"></head>') }
    return $s
}
Update-Text 'guides.html' {
    param($s)
    $s = $s.Replace('href="/missions"', 'href="/gta-6-main-missions"')
    return $s.Replace('<a href="/gta-6-main-missions">Missions</a>', '<a href="/gta-6-main-missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a>')
}
Get-ChildItem -LiteralPath $clone -File -Filter '*.html' -Recurse | ForEach-Object {
    if ($_.Name -eq 'missions.html') { return }
    $path = $_.FullName
    $s = [System.IO.File]::ReadAllText($path)
    $updated = $s.Replace('href="/missions"', 'href="/gta-6-main-missions"')
    $updated = $updated.Replace('<a href="/gta-6-main-missions">Missions</a>', '<a href="/gta-6-main-missions">Main missions</a><a href="/gta-6-side-missions">Side missions</a>')
    if ($updated -ne $s) { [System.IO.File]::WriteAllText($path,$updated,(New-Object System.Text.UTF8Encoding($false))) }
}
Update-Text 'vercel.json' {
    param($s)
    if ($s.Contains('"source": "/missions"')) { return $s }
    $anchor = '"redirects": ['
    if (-not $s.Contains($anchor)) { throw 'Missing redirects in vercel.json' }
    return $s.Replace($anchor, $anchor + "`r`n    { `"source`": `"/missions`", `"destination`": `"/gta-6-main-missions`", `"permanent`": true }," + "`r`n    { `"source`": `"/missions.html`", `"destination`": `"/gta-6-main-missions`", `"permanent`": true },")
}
Update-Text 'sitemap.xml' {
    param($s)
    if (-not $s.Contains('</urlset>')) { throw 'Sitemap closing tag missing' }
    $urls = @('/gta-6-main-missions','/gta-6-side-missions','/gta-6-original-score-by-justice','/gta-6-leonida-map-regions','/gta-6-towns-ranked')
    $urls += @(Get-ChildItem -LiteralPath $source -File -Filter 'gta-6-side-mission-*.html' | ForEach-Object { '/' + $_.BaseName })
    foreach ($path in $urls) {
        $url = 'https://www.openworldatlas.online' + $path
        if (-not $s.Contains($url + '</loc>')) { $s = $s.Replace('</urlset>', '  <url><loc>' + $url + '</loc></url>' + "`r`n</urlset>") }
    }
    return [regex]::Replace($s,'(?m)^\s*<url><loc>https://www\.openworldatlas\.online/missions</loc>[^\r\n]*\r?\n?','')
}

$authorName = (& git -C $source config user.name)
$authorEmail = (& git -C $source config user.email)
if (-not $authorName) { $authorName = 'OpenWorld Atlas' }
if (-not $authorEmail) { $authorEmail = 'ayanvisionai-code@users.noreply.github.com' }
Run-Git -C $clone config user.name $authorName
Run-Git -C $clone config user.email $authorEmail
Run-Git -C $clone add -- @files '*.html' 'vercel.json' 'index.html' 'guides.html' 'sitemap.xml' 'data/cheats.json' 'data/news.json'
Run-Git -C $clone diff --cached --check
& git -C $clone diff --cached --quiet
if ($LASTEXITCODE -eq 0) { Write-Host 'This release is already present on GitHub main.'; exit 0 }
if ($LASTEXITCODE -ne 1) { throw 'Could not inspect staged changes' }
Run-Git -C $clone commit -m 'Show main and side mission directories across the atlas'

$askPassScript = Join-Path $release 'askpass.ps1'
$askPassCmd = Join-Path $release 'askpass.cmd'
@'
param([string]$Prompt)
if ($Prompt -match 'Username') { Write-Output 'x-access-token'; exit 0 }
$line = Get-Content -LiteralPath $env:ATLAS_GITHUB_CREDENTIALS -Encoding UTF8 |
    Where-Object { $_ -match '^\s*personal access token\s*[:=]\s*\S+' } |
    Select-Object -First 1
if ($line -match '^\s*personal access token\s*[:=]\s*(\S+)') { Write-Output $Matches[1]; exit 0 }
exit 1
'@ | Set-Content -LiteralPath $askPassScript -Encoding UTF8
('@echo off' + "`r`n" + 'powershell -NoProfile -ExecutionPolicy Bypass -File "' + $askPassScript + '" %*') |
    Set-Content -LiteralPath $askPassCmd -Encoding Ascii
$env:ATLAS_GITHUB_CREDENTIALS = $credentialFile
$env:GIT_ASKPASS = $askPassCmd
$env:GIT_TERMINAL_PROMPT = '0'
try { Run-Git -C $clone push origin HEAD:main }
finally { Remove-Item Env:ATLAS_GITHUB_CREDENTIALS,Env:GIT_ASKPASS,Env:GIT_TERMINAL_PROMPT -ErrorAction SilentlyContinue }
Write-Host 'Push complete. GitHub main now includes the mission update.'
Write-Host ('Commit: ' + (& git -C $clone rev-parse HEAD))
