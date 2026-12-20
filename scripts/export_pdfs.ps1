param([string[]]$Dirs)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
  foreach ($d in $Dirs) {
    Get-ChildItem -Path $d -Filter *.docx | ForEach-Object {
      $pdf = [IO.Path]::ChangeExtension($_.FullName, '.pdf')
      $doc = $word.Documents.Open($_.FullName, $false, $true)
      $pages = $doc.ComputeStatistics(2)
      $doc.SaveAs([ref]$pdf, [ref]17)
      $doc.Close([ref]0)
      "{0}`t{1} page(s)" -f $_.Name, $pages
    }
  }
} finally { $word.Quit() }
