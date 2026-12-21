$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetGenericArguments().Count -eq 1
} | Select-Object -First 1
function Receive-WindowsResult($operation, [Type]$resultType) {
    $task = $asTask.MakeGenericMethod($resultType).Invoke($null, @($operation))
    $task.GetAwaiter().GetResult()
}
$engine = [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]::TryCreateFromUserProfileLanguages()
if (!$engine) { throw 'Windows OCR language unavailable' }
$inputStream = [System.IO.MemoryStream]::new([Convert]::FromBase64String([Console]::ReadLine()))
$stream = [System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($inputStream)
$decoderType = [Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$bitmapType = [Windows.Graphics.Imaging.SoftwareBitmap,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$ocrType = [Windows.Media.Ocr.OcrResult,Windows.Foundation,ContentType=WindowsRuntime]
$decoder = Receive-WindowsResult ($decoderType::CreateAsync($stream)) $decoderType
$bitmap = Receive-WindowsResult ($decoder.GetSoftwareBitmapAsync()) $bitmapType
$result = Receive-WindowsResult ($engine.RecognizeAsync($bitmap)) $ocrType
$result.Text
