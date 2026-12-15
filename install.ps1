<#
.SYNOPSIS
One-line AI-KIT installer for Windows PowerShell:
  irm https://raw.githubusercontent.com/spagonic/harnkit/main/install.ps1 | iex
#>
$ErrorActionPreference = 'Stop'

$Repo = if ($env:AI_KIT_REPO) { $env:AI_KIT_REPO } else { 'spagonic/harnkit' }
$Branch = if ($env:AI_KIT_BRANCH) { $env:AI_KIT_BRANCH } else { 'main' }
$ZipUrl = "https://github.com/$Repo/raw/$Branch/dist/ai-kit.zip"
$SkillsRoot = Join-Path $env:USERPROFILE '.agents\skills'

$Py = Get-Command python -ErrorAction SilentlyContinue
if (-not $Py) { $Py = Get-Command python3 -ErrorAction SilentlyContinue }
if (-not $Py) {
    Write-Error 'Python 3.10+ is required. Install Python from https://www.python.org/downloads/ first.'
    exit 1
}

$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("ai-kit-install-" + [System.Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $TmpDir -Force | Out-Null
try {
    $ZipPath = Join-Path $TmpDir 'ai-kit.zip'
    $ExtractDir = Join-Path $TmpDir 'extracted'
    Write-Host "[INFO] Downloading AI-KIT from $ZipUrl..."
    Invoke-WebRequest -Uri $ZipUrl -OutFile $ZipPath -UseBasicParsing

    Expand-Archive -Path $ZipPath -DestinationPath $ExtractDir -Force
    New-Item -ItemType Directory -Path $SkillsRoot -Force | Out-Null

    foreach ($pkg in @('ai-kit', 'caveman', 'team-memory-mcp')) {
        $src = Join-Path $ExtractDir $pkg
        if (Test-Path $src) {
            $dst = Join-Path $SkillsRoot $pkg
            if (Test-Path $dst) { Remove-Item -Path $dst -Recurse -Force }
            Copy-Item -Path $src -Destination $dst -Recurse -Force
        }
    }

    Write-Host "[OK] Installed skills to $SkillsRoot"
    $AiKitPy = Join-Path $SkillsRoot 'ai-kit\scripts\ai_kit.py'
    & $Py.Source $AiKitPy install-cli
    & $Py.Source $AiKitPy prereqs
    Write-Host '[OK] AI-KIT ready. Restart PowerShell or run: ai-kit help'
}
finally {
    if (Test-Path $TmpDir) { Remove-Item -Path $TmpDir -Recurse -Force -ErrorAction SilentlyContinue }
}
