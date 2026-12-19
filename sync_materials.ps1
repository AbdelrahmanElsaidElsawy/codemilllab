<#
    Copies the published course files out of the authoring folder and into materials/.

    Run from anywhere:
        powershell -ExecutionPolicy Bypass -File sync_materials.ps1
    Pass -Source or -Dest to override the default folders.

    Files are renamed on the way in so the public URLs stay short and ASCII even though
    the authoring names change over time. Student photographs (rukayyah\) and account
    files are never part of this list on purpose: this site is public.
#>
[CmdletBinding()]
param(
    [string]$Source = 'I:\Personal\Teaching courses\Arduino',
    # Empty means "materials/ next to this script"; resolved in the body because
    # Windows PowerShell 5.1 leaves $PSScriptRoot empty in a parameter default.
    [string]$Dest = ''
)

$ErrorActionPreference = 'Stop'

if (-not $Dest) {
    if (-not $PSScriptRoot) {
        Write-Error 'Cannot locate the script folder; pass -Dest explicitly.'
    }
    $Dest = Join-Path $PSScriptRoot 'materials'
}

$map = [ordered]@{
    'arduino-course-3-lectures.html' = 'slides.html'
    'exercises-part1.html'           = 'assignment-1.html'
    'exercises-part2a.html'          = 'assignment-2a.html'
    'exercises-part2b.html'          = 'assignment-2b.html'
    'exercises-part1.png'            = 'previews/assignment-1.png'
    'exercises-part2a.png'           = 'previews/assignment-2a.png'
    'exercises-part2b.png'           = 'previews/assignment-2b.png'
}
# Not published on purpose: exercises-part2.html and its screenshot are the combined
# Assignment 2 that 2A and 2B replaced, the *_old* copies, and student photographs.

if (-not (Test-Path -LiteralPath $Source)) {
    Write-Warning "Authoring folder not found: $Source"
    Write-Warning 'Pass -Source "path\to\Arduino" on this machine, or edit the slides in materials/ directly.'
    exit 1
}

$changed = 0
foreach ($srcName in $map.Keys) {
    $src = Join-Path $Source $srcName
    if (-not (Test-Path -LiteralPath $src)) {
        Write-Warning "Missing in source, skipped: $srcName"
        continue
    }
    $dst = Join-Path $Dest ($map[$srcName] -replace '/', '\')
    $dstDir = Split-Path -Parent $dst
    if (-not (Test-Path -LiteralPath $dstDir)) {
        New-Item -ItemType Directory -Path $dstDir -Force | Out-Null
    }

    $srcItem = Get-Item -LiteralPath $src
    $same = (Test-Path -LiteralPath $dst) -and
            ((Get-Item -LiteralPath $dst).Length -eq $srcItem.Length)
    if ($same) {
        Write-Host ("  same   {0}" -f $map[$srcName])
        continue
    }

    Copy-Item -LiteralPath $src -Destination $dst -Force
    $changed++
    Write-Host ("  copied {0}  <-  {1}" -f $map[$srcName], $srcName)
}

Write-Host ''
if ($changed -eq 0) {
    Write-Host 'materials/ already matches the authoring folder (by file size).'
} else {
    Write-Host "$changed file(s) refreshed. Review, then commit and push."
}
