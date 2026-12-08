<#
.SYNOPSIS
AI-KIT external backup script (stored outside Git).

.DESCRIPTION
Creates timestamped project backups outside the Git repository
(default: $env:USERPROFILE\.ai-kit-backups\<project>-<hash>\<yyyyMMdd-HHmmss>),
checks for backups older than RetentionDays (default: 7), and prunes them on request.

.EXAMPLE
pwsh -NoProfile -File scripts/backup.ps1 -Reason "before refactor"
pwsh -NoProfile -File scripts/backup.ps1 -CheckOld -RetentionDays 7
pwsh -NoProfile -File scripts/backup.ps1 -Prune -RetentionDays 7
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$ProjectPath = "",
    [string]$BackupRoot = "",
    [string]$Reason = "",
    [string[]]$Files = @(),
    [int]$RetentionDays = 7,
    [switch]$List,
    [switch]$CheckOld,
    [switch]$Prune
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Resolve-ProjectRoot([string]$PathArg) {
    if ($PathArg -and $PathArg.Trim().Length -gt 0) {
        return (Resolve-Path -LiteralPath $PathArg).Path
    }
    $scriptDir = Split-Path -Parent $PSCommandPath
    $parentDir = Split-Path -Parent $scriptDir
    if ((Split-Path -Leaf $scriptDir) -eq "scripts" -and (Test-Path $parentDir)) {
        return (Resolve-Path -LiteralPath $parentDir).Path
    }
    return (Get-Location).Path
}

function Get-ShortHash([string]$Text) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [System.Text.Encoding]::UTF8.GetBytes($Text.ToLowerInvariant())
        $hashBytes = $sha.ComputeHash($bytes)
        return ([BitConverter]::ToString($hashBytes) -replace "-", "").Substring(0, 8).ToLowerInvariant()
    }
    finally {
        $sha.Dispose()
    }
}

function Get-BackupContainer([string]$ProjectRoot, [string]$CustomRoot) {
    $base = $CustomRoot
    if (-not $base -or $base.Trim().Length -eq 0) {
        $homeDir = $env:USERPROFILE
        if (-not $homeDir) { $homeDir = $env:HOME }
        if (-not $homeDir) { $homeDir = [Environment]::GetFolderPath("UserProfile") }
        $base = Join-Path $homeDir ".ai-kit-backups"
    }
    $projName = (Split-Path -Leaf $ProjectRoot) -replace '[^a-zA-Z0-9._-]', '_'
    $shortId = Get-ShortHash $ProjectRoot
    return (Join-Path $base "$projName-$shortId")
}

function Parse-BackupTimestamp([string]$DirName, [datetime]$FallbackTime) {
    $parsed = [datetime]::MinValue
    $culture = [System.Globalization.CultureInfo]::InvariantCulture
    if ([datetime]::TryParseExact($DirName, "yyyyMMdd-HHmmss", $culture, [System.Globalization.DateTimeStyles]::None, [ref]$parsed)) {
        return $parsed
    }
    if ([datetime]::TryParseExact($DirName, "yyyyMMdd-HHmmss-fff", $culture, [System.Globalization.DateTimeStyles]::None, [ref]$parsed)) {
        return $parsed
    }
    return $FallbackTime
}

function Get-BackupEntries([string]$Container, [int]$Days) {
    if (-not (Test-Path -LiteralPath $Container)) {
        return @()
    }
    $now = Get-Date
    $cutoff = $now.AddDays(-$Days)
    $dirs = Get-ChildItem -LiteralPath $Container -Directory | Sort-Object Name
    $items = @()
    foreach ($d in $dirs) {
        $ts = Parse-BackupTimestamp $d.Name $d.CreationTime
        $ageDays = [Math]::Round(($now - $ts).TotalDays, 2)
        $items += [pscustomobject]@{
            name         = $d.Name
            path         = $d.FullName
            created_at   = $ts.ToString("yyyy-MM-ddTHH:mm:ss")
            age_days     = $ageDays
            older_than_7 = ($ts -lt $cutoff)
        }
    }
    return $items
}

$projectRoot = Resolve-ProjectRoot $ProjectPath
$container = Get-BackupContainer $projectRoot $BackupRoot

if ($List) {
    $entries = @(Get-BackupEntries $container $RetentionDays)
    [pscustomobject]@{
        action         = "list"
        project        = $projectRoot
        backup_root    = $container
        retention_days = $RetentionDays
        count          = $entries.Count
        backups        = $entries
    } | ConvertTo-Json -Depth 5
    exit 0
}

if ($CheckOld) {
    $entries = @(Get-BackupEntries $container $RetentionDays)
    $old = @($entries | Where-Object { $_.older_than_7 })
    [pscustomobject]@{
        action         = "check_old"
        project        = $projectRoot
        backup_root    = $container
        retention_days = $RetentionDays
        total_backups  = $entries.Count
        old_count      = $old.Count
        old_backups    = $old
    } | ConvertTo-Json -Depth 5
    exit 0
}

if ($Prune) {
    $entries = @(Get-BackupEntries $container $RetentionDays)
    $old = @($entries | Where-Object { $_.older_than_7 })
    $removed = @()
    foreach ($item in $old) {
        if ($PSCmdlet.ShouldProcess($item.path, "Remove backup older than $RetentionDays days")) {
            Remove-Item -LiteralPath $item.path -Recurse -Force
            $removed += $item.name
        }
    }
    [pscustomobject]@{
        action         = "prune"
        project        = $projectRoot
        backup_root    = $container
        retention_days = $RetentionDays
        removed_count  = $removed.Count
        removed        = $removed
    } | ConvertTo-Json -Depth 5
    exit 0
}

# Default action: create backup outside Git
if (-not (Test-Path -LiteralPath $container)) {
    New-Item -ItemType Directory -Path $container -Force | Out-Null
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$targetDir = Join-Path $container $stamp
$suffix = 2
while (Test-Path -LiteralPath $targetDir) {
    $targetDir = Join-Path $container "$stamp-$suffix"
    $suffix++
}
New-Item -ItemType Directory -Path $targetDir -Force | Out-Null

$excludedDirs = @(
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    ".next",
    "dist",
    "build",
    "coverage",
    ".ai-kit-backup"
)

$excludedRelPrefixes = @(
    "ltm/runtime",
    "ltm/reports",
    "ltm/snapshots"
)

$copiedCount = 0

if ($Files -and $Files.Count -gt 0) {
    foreach ($f in $Files) {
        $full = if ([System.IO.Path]::IsPathRooted($f)) { $f } else { Join-Path $projectRoot $f }
        if (Test-Path -LiteralPath $full -PathType Leaf) {
            $rel = $full.Substring($projectRoot.Length).TrimStart('\', '/')
            $dest = Join-Path $targetDir $rel
            $destParent = Split-Path -Parent $dest
            if (-not (Test-Path -LiteralPath $destParent)) {
                New-Item -ItemType Directory -Path $destParent -Force | Out-Null
            }
            Copy-Item -LiteralPath $full -Destination $dest -Force
            $copiedCount++
        }
    }
}
else {
    $allFiles = Get-ChildItem -LiteralPath $projectRoot -Recurse -File -Force
    foreach ($file in $allFiles) {
        $rel = $file.FullName.Substring($projectRoot.Length).TrimStart('\', '/')
        $relNorm = $rel -replace '\\', '/'
        $segments = $relNorm.Split('/')

        $skip = $false
        foreach ($seg in $segments) {
            if ($excludedDirs -contains $seg) {
                $skip = $true
                break
            }
        }
        if (-not $skip) {
            foreach ($pref in $excludedRelPrefixes) {
                if ($relNorm.StartsWith("$pref/")) {
                    $skip = $true
                    break
                }
            }
        }
        if ($skip) { continue }

        $dest = Join-Path $targetDir $rel
        $destParent = Split-Path -Parent $dest
        if (-not (Test-Path -LiteralPath $destParent)) {
            New-Item -ItemType Directory -Path $destParent -Force | Out-Null
        }
        Copy-Item -LiteralPath $file.FullName -Destination $dest -Force
        $copiedCount++
    }
}

$meta = [pscustomobject]@{
    created_at  = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ssK")
    project     = $projectRoot
    reason      = $Reason
    files_count = $copiedCount
}
$metaPath = Join-Path $targetDir ".backup-meta.json"
$meta | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $metaPath -Encoding UTF8

[pscustomobject]@{
    action      = "backup"
    project     = $projectRoot
    backup_path = $targetDir
    reason      = $Reason
    files_count = $copiedCount
} | ConvertTo-Json -Depth 4
