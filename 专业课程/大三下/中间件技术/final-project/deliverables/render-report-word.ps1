param(
  [string]$InputDocx = (Join-Path (Join-Path (Split-Path $PSScriptRoot -Parent) "outputs") "middleware-final-project-report.docx"),
  [string]$OutputDir = (Join-Path (Split-Path $PSScriptRoot -Parent) "outputs")
)

$ErrorActionPreference = "Stop"

$pdfPath = Join-Path $OutputDir "middleware-final-project-report.preview.pdf"
$vbsPath = Join-Path $env:TEMP "render_middleware_report_pdf.vbs"
$tmpDocxPath = Join-Path $env:TEMP "middleware_final_project_report.docx"
$tmpPdfPath = Join-Path $env:TEMP "middleware_final_project_report.preview.pdf"

Copy-Item -LiteralPath $InputDocx -Destination $tmpDocxPath -Force

$vbs = @"
Const wdExportFormatPDF = 17
On Error Resume Next
Set word = CreateObject("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
Set doc = word.Documents.Open("$($tmpDocxPath.Replace('\', '\\'))")
If Err.Number <> 0 Then
  WScript.Echo "OPEN_ERROR: " & Err.Description
  word.Quit
  WScript.Quit 1
End If
Err.Clear
doc.ExportAsFixedFormat "$($tmpPdfPath.Replace('\', '\\'))", wdExportFormatPDF
If Err.Number <> 0 Then
  WScript.Echo "PDF_ERROR: " & Err.Description
  doc.Close False
  word.Quit
  WScript.Quit 1
End If
doc.Close False
word.Quit
"@

Set-Content -LiteralPath $vbsPath -Value $vbs -Encoding ASCII
$output = cscript //nologo $vbsPath
if ($LASTEXITCODE -ne 0) {
  throw "Word automation failed: $output"
}

Copy-Item -LiteralPath $tmpPdfPath -Destination $pdfPath -Force

Write-Output (@{
  docxPath = $InputDocx
  pdfPath = $pdfPath
} | ConvertTo-Json)
