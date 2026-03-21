Add-Type -AssemblyName System.IO.Compression.FileSystem
$srcDocx = 'c:\Đồ án CS1\Nhap.docx'
$workRoot = 'c:\Đồ án CS1\Đồ án KB\Đồ án KB'
$contentPath = Join-Path $workRoot 'report_assets\full_report_content_expanded.txt'
$tempDir = Join-Path $workRoot 'report_assets\expanded_report_build'
$outDocx = Join-Path $workRoot 'BAO_CAO_DO_AN_SAU_RANG_CHI_TIET.docx'
$copyDocx = Join-Path $workRoot 'report_assets\Nhap_report_copy_expanded.docx'
if (Test-Path $tempDir) { Remove-Item -Recurse -Force $tempDir }
if (Test-Path $outDocx) { Remove-Item -Force $outDocx }
if (Test-Path $copyDocx) { Remove-Item -Force $copyDocx }
Copy-Item $srcDocx $copyDocx -Force
[System.IO.Compression.ZipFile]::ExtractToDirectory($copyDocx, $tempDir)
function Escape-Xml([string]$text) { [System.Security.SecurityElement]::Escape($text) }
function New-Para([string]$text, [string]$type='TEXT') {
 $escaped = Escape-Xml $text
 switch ($type) {
  'CHAPTERNO' { "<w:p><w:pPr><w:spacing w:before='120' w:after='30'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:b/><w:bCs/><w:sz w:val='32'/><w:szCs w:val='32'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>" }
  'CHAPTERTITLE' { "<w:p><w:pPr><w:spacing w:after='90'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:b/><w:bCs/><w:sz w:val='30'/><w:szCs w:val='30'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>" }
  'HEADING' { "<w:p><w:pPr><w:spacing w:before='90' w:after='24'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:b/><w:bCs/><w:sz w:val='28'/><w:szCs w:val='28'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>" }
  'SUBHEADING' { "<w:p><w:pPr><w:spacing w:before='70' w:after='18'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:b/><w:bCs/><w:sz w:val='26'/><w:szCs w:val='26'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>" }
  default { "<w:p><w:pPr><w:spacing w:before='24' w:after='24'/><w:jc w:val='both'/></w:pPr><w:r><w:rPr><w:rFonts w:ascii='Times New Roman' w:hAnsi='Times New Roman' w:cs='Times New Roman'/><w:sz w:val='26'/><w:szCs w:val='26'/></w:rPr><w:t>$escaped</w:t></w:r></w:p>" }
 }
}
$bodyParts = New-Object System.Collections.Generic.List[string]
Get-Content $contentPath | ForEach-Object {
 if ($_ -match '^(CHAPTERNO|CHAPTERTITLE|HEADING|SUBHEADING|TEXT)\|(.*)$') {
  $null = $bodyParts.Add((New-Para $Matches[2] $Matches[1]))
 }
}
$body = $bodyParts -join "`r`n"
$sect = "<w:sectPr><w:pgSz w:w='11906' w:h='16838'/><w:pgMar w:top='1440' w:right='1440' w:bottom='1440' w:left='1440' w:header='708' w:footer='708' w:gutter='0'/><w:cols w:space='708'/><w:docGrid w:linePitch='360'/></w:sectPr>"
$xml = "<?xml version='1.0' encoding='UTF-8' standalone='yes'?><w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'><w:body>$body$sect</w:body></w:document>"
[System.IO.File]::WriteAllText((Join-Path $tempDir 'word\document.xml'), $xml, [System.Text.UTF8Encoding]::new($false))
$zipPath = Join-Path $workRoot 'report_assets\BAO_CAO_DO_AN_SAU_RANG_CHI_TIET.zip'
if (Test-Path $zipPath) { Remove-Item -Force $zipPath }
[System.IO.Compression.ZipFile]::CreateFromDirectory($tempDir, $zipPath)
Move-Item -Force $zipPath $outDocx
Remove-Item -Recurse -Force $tempDir
Write-Output $outDocx
