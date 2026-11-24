$ErrorActionPreference = 'Stop'
$taskLog = Join-Path $PSScriptRoot 'USB驱动安装结果.txt'
$taskInf = 'D:\Applications\XingYan\driver\x64\win10 64\xingyanUsb.inf'
$taskPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $taskPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Administrator authorization is required.' }
$taskOutput = & "$env:SystemRoot\System32\pnputil.exe" /add-driver $taskInf /install 2>&1
$taskExit = $LASTEXITCODE
$taskOutput | Set-Content -LiteralPath $taskLog -Encoding UTF8
"ExitCode=$taskExit" | Add-Content -LiteralPath $taskLog -Encoding UTF8
exit $taskExit
