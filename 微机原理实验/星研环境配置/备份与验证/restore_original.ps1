$ErrorActionPreference = 'Stop'
$taskRoot = 'D:\Applications\XingYan\dosbox'
$taskEngine = Join-Path $taskRoot 'dosbox-engine.exe'
$taskExpected = '969a8ed80c1a577b81bde7e7f2f3b4a9a0085ee307074a265d411997d3a003fa'
$taskRunning = Get-Process -Name ice18,dosbox,dosbox-engine -ErrorAction SilentlyContinue
if ($taskRunning) { throw 'Close XingYan and its compiler before restoring.' }
if ((Get-FileHash -LiteralPath $taskEngine -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskExpected) { throw 'Original engine hash mismatch.' }
Copy-Item -LiteralPath $taskEngine -Destination (Join-Path $taskRoot 'dosbox.exe') -Force
Write-Output 'Original DOSBox restored. USB driver and 8086 settings are retained.'
