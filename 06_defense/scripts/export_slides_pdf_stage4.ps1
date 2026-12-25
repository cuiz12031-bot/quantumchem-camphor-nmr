param(
    [string]$RepositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
)

$ErrorActionPreference = "Stop"
$DefenseDirectory = Join-Path $RepositoryRoot "06_defense"
$Input = Join-Path $DefenseDirectory "slides_stage4_v1.pptx"
$Output = Join-Path $DefenseDirectory "slides_preview_stage4_v1.pdf"

if (-not (Test-Path -LiteralPath $Input)) {
    throw "Missing presentation input: $Input"
}
if (Test-Path -LiteralPath $Output) {
    Remove-Item -LiteralPath $Output -Force
}

$powerPoint = New-Object -ComObject PowerPoint.Application
try {
    $presentation = $powerPoint.Presentations.Open($Input, $true, $false, $false)
    try {
        $presentation.SaveAs($Output, 32)
    }
    finally {
        $presentation.Close()
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($presentation)
    }
}
finally {
    $powerPoint.Quit()
    [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($powerPoint)
}

if (-not (Test-Path -LiteralPath $Output)) {
    throw "PowerPoint did not create PDF: $Output"
}
Write-Output "Exported: $Output"
