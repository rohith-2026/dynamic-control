param([Parameter(Mandatory=$true)][string]$WavePath,[switch]$WakeOnly)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $WavePath -PathType Leaf)) { throw 'Audio file missing' }
if ((Get-Item -LiteralPath $WavePath).Length -gt 480000) { throw 'Audio exceeds limit' }
Add-Type -AssemblyName System.Speech
$engine = New-Object System.Speech.Recognition.SpeechRecognitionEngine
try {
    if ($WakeOnly) {
        $phrase = [System.Speech.Recognition.GrammarBuilder]::new()
        $phrase.Culture = $engine.RecognizerInfo.Culture
        $phrase.Append('Hey Jarvis')
        $engine.LoadGrammar([System.Speech.Recognition.Grammar]::new($phrase))
        $phrase.Append('analyze this')
        $engine.LoadGrammar([System.Speech.Recognition.Grammar]::new($phrase))
        foreach ($command in @('activate free fall','deactivate free fall','stop free fall')) {
            $activation = [System.Speech.Recognition.GrammarBuilder]::new()
            $activation.Culture = $engine.RecognizerInfo.Culture
            $activation.Append($command)
            $engine.LoadGrammar([System.Speech.Recognition.Grammar]::new($activation))
        }
    } else {
        $engine.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
    }
    $engine.SetInputToWaveFile($WavePath)
    $result = $engine.Recognize([TimeSpan]::FromSeconds(18))
    $text = if ($null -eq $result -or ($WakeOnly -and $result.Confidence -lt 0.7)) { '' } else { $result.Text }
    @{text=$text;culture=$engine.RecognizerInfo.Culture.Name} | ConvertTo-Json -Compress
} finally {
    $engine.Dispose()
}
