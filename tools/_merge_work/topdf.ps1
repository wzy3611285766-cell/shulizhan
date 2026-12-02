$ErrorActionPreference = "Stop"
$docx = "e:\MovedFromC\workbuddyE\数理斩\2026-11-11\pdf-extract\outputs\方程运算表_整理版.docx"
$pdf  = "e:\MovedFromC\workbuddyE\数理斩\tools\_merge_work\preview.pdf"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Open($docx, $false, $true)
if (Test-Path $pdf) { Remove-Item $pdf -Force }
$doc.SaveAs([ref]$pdf, [ref]17)
$pages = $doc.ComputeStatistics(2)
Write-Output ("PAGES=" + $pages)
$doc.Close([ref]0)
$word.Quit()
