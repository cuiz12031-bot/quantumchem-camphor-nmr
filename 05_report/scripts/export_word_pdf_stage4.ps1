param(
    [string]$RepositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
)

$ErrorActionPreference = "Stop"
$ReportDirectory = Join-Path $RepositoryRoot "05_report"
$Documents = @(
    @{
        Input = Join-Path $ReportDirectory "final_draft_zh_stage4_v1.docx"
        Output = Join-Path $ReportDirectory "final_draft_zh_stage4_v1.pdf"
    },
    @{
        Input = Join-Path $ReportDirectory "final_draft_ru_stage4_v1.docx"
        Output = Join-Path $ReportDirectory "final_draft_ru_stage4_v1.pdf"
    },
    @{
        Input = Join-Path $ReportDirectory "final_draft_en_stage4_v1.docx"
        Output = Join-Path $ReportDirectory "final_draft_en_stage4_v1.pdf"
    }
)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    foreach ($item in $Documents) {
        if (-not (Test-Path -LiteralPath $item.Input)) {
            throw "Missing report input: $($item.Input)"
        }
        if (Test-Path -LiteralPath $item.Output) {
            Remove-Item -LiteralPath $item.Output -Force
        }
        $document = $word.Documents.Open($item.Input, $false, $true)
        try {
            $document.ExportAsFixedFormat($item.Output, 17)
        }
        finally {
            $document.Close($false)
            [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($document)
        }
        if (-not (Test-Path -LiteralPath $item.Output)) {
            throw "Word did not create PDF: $($item.Output)"
        }
        Write-Output "Exported: $($item.Output)"
    }
}
finally {
    $word.Quit()
    [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
}
