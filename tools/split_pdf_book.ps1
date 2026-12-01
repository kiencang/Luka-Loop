<#
.SYNOPSIS
    Thin PowerShell wrapper forwarding smart standard-PDF book splitting to extract_assets.exe.
.DESCRIPTION
    Provides -Action InspectBook, -Action ResolveSplit, and -Action SplitBook by forwarding
    directly to tools\extract_assets\extract_assets.exe, which enforces input\ and book-split\
    path confinement, early scan rejection, multi-signal TOC alignment, and 100% page conservation.
    Compatible with Windows PowerShell 5.1 and PowerShell 7+.
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('InspectBook', 'ResolveSplit', 'SplitBook')]
    [string]$Action,

    [Parameter(Mandatory = $true)]
    [string]$PdfPath,

    [string]$SpecJson = '',
    [string]$ProbePages = '',
    [string]$PlanOut = '',
    [string]$OutDir = 'book-split',
    [ValidateRange(10, 1000)]
    [int]$MaxChapterPages = 100,
    [string]$CleanDir = ''
)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$pathGuardsScript = Join-Path $PSScriptRoot '_path_guards.ps1'
$pathGuardsItem = Get-Item -LiteralPath $pathGuardsScript -Force -ErrorAction SilentlyContinue
if (-not $pathGuardsItem -or $pathGuardsItem.PSIsContainer) {
    throw "Required helper script not found: $pathGuardsScript"
}
if ((($pathGuardsItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) -and ($pathGuardsItem.LinkType -in @('SymbolicLink', 'Junction'))) {
    throw "Refusing to dot-source symlink/junction: $pathGuardsScript"
}
. $pathGuardsScript

if (-not $PdfPath -or -not $PdfPath.Trim()) {
    throw '-PdfPath is required.'
}

if ($Action -eq 'InspectBook') {
    $exeArgs = @('--mode', 'inspect-book', "--max-chapter-pages=$MaxChapterPages")
    if ($ProbePages -and $ProbePages.Trim()) {
        $exeArgs += "--probe-pages=$ProbePages"
    }
    if ($PlanOut -and $PlanOut.Trim()) {
        $exeArgs += "--plan-out=$PlanOut"
    }
    $exeArgs += @('--', $PdfPath)
    Invoke-ExtractAssetsExe -Arguments $exeArgs
} elseif ($Action -eq 'ResolveSplit') {
    if (-not $SpecJson -or -not $SpecJson.Trim()) {
        throw '-SpecJson is required for -Action ResolveSplit'
    }
    $exeArgs = @('--mode', 'resolve-split', "--spec=$SpecJson", "--max-chapter-pages=$MaxChapterPages")
    if ($PlanOut -and $PlanOut.Trim()) {
        $exeArgs += "--plan-out=$PlanOut"
    }
    $exeArgs += @('--', $PdfPath)
    Invoke-ExtractAssetsExe -Arguments $exeArgs
} else {
    if (-not $SpecJson -or -not $SpecJson.Trim()) {
        throw '-SpecJson is required for -Action SplitBook'
    }
    $exeArgs = @(
        '--mode', 'split-book',
        "--spec=$SpecJson",
        "--out-dir=$OutDir",
        "--max-chapter-pages=$MaxChapterPages"
    )
    if ($CleanDir -and $CleanDir.Trim()) {
        $exeArgs += "--clean-dir=$CleanDir"
    }
    $exeArgs += @('--', $PdfPath)
    Invoke-ExtractAssetsExe -Arguments $exeArgs
}
