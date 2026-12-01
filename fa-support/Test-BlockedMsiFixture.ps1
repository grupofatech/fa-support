[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Output,[string]$Python='python')
$ErrorActionPreference='Stop'
$Output=[IO.Path]::GetFullPath($Output)
if(Test-Path -LiteralPath $Output){throw 'Output must not exist'}
$payload=Join-Path $Output 'payload'
New-Item -ItemType Directory (Join-Path $payload 'docs') -Force | Out-Null
$utf8=[Text.UTF8Encoding]::new($false)
[IO.File]::WriteAllText((Join-Path $payload 'hello.txt'),'Synthetic fixture one',$utf8)
[IO.File]::WriteAllText((Join-Path $payload 'docs\readme.txt'),'Synthetic fixture two',$utf8)
$files=@(Get-ChildItem -LiteralPath $payload -File -Recurse | ForEach-Object {
 @{path=$_.FullName.Substring($payload.Length+1).Replace('\','/');size=$_.Length;sha256=(Get-FileHash -LiteralPath $_.FullName).Hash}
})
$manifest=Join-Path $Output 'manifest.json'
@{fixture_only=$true;install_admission=$false;files=$files} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $manifest -Encoding UTF8
$built=Join-Path $Output 'built'
& (Join-Path $PSScriptRoot 'Build-BlockedMsiFixture.ps1') -Payload $payload -Manifest $manifest -Output $built -Python $Python
& $Python (Join-Path $PSScriptRoot 'verify_blocked_msi_fixture.py') $built
if($LASTEXITCODE -ne 0){throw 'Read-only MSI fixture verification failed'}
