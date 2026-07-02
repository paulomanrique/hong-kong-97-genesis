# build.ps1 — compila a ROM com SGDK (Windows / PowerShell).
# Uso:  .\build.ps1          (build)
#       .\build.ps1 clean    (limpa)

param([string]$target = "")

$env:GDK     = "C:/SGDK"
$env:GDK_WIN = "C:\SGDK"
$jdk = Get-ChildItem "$env:ProgramFiles\Eclipse Adoptium\jdk-21*\bin\java.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if ($jdk) { $env:JAVA_HOME = $jdk.Directory.Parent.FullName }
$env:Path = "C:\SGDK\bin;$env:JAVA_HOME\bin;" + $env:Path

& "C:\SGDK\bin\make.exe" -f "C:\SGDK\makefile.gen" $target
if ($LASTEXITCODE -eq 0 -and $target -eq "") {
    $r = Get-Item out\rom.bin
    Write-Host ("OK -> out/rom.bin ({0} KB)" -f [math]::Round($r.Length/1KB))
}
exit $LASTEXITCODE
