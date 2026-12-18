$entries = @(                          
   @{ File = "aghambuhay-92100741.json"; PartOfSpeech = "noun" }
     @{ File = "agsikap-92097081.json"; PartOfSpeech = "noun" }
     @{ File = "aghimuin-92359852.json"; PartOfSpeech = "adjective" }
     @{ File = "agbarog-94583702.json"; PartOfSpeech = "noun"}
     @{ File = "aghimo-92095300.json"; PartOfSpeech = "noun"}
  )
 
 $results = foreach ($entry in $entries) {
     $path = Join-Path ".\data\raw\wiktionary" $entry.File
     python .\src\parse_wiktionary.py $path $entry.PartOfSpeech | Out-Host
 
    $status = if ($LASTEXITCODE -eq 0) { "PASS" } else { "FAIL" }
     [PSCustomObject]@{ File = $entry.File; Result = $status }
 }
 
 $results | Format-Table -AutoSize