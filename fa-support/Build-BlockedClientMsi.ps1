[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Staged,[Parameter(Mandatory=$true)][string]$Manifest,[Parameter(Mandatory=$true)][string]$Output,[string]$Python='python',[string]$VerifiedCabinet)
$ErrorActionPreference='Stop'
$Output=[IO.Path]::GetFullPath($Output)
if(Test-Path -LiteralPath $Output){throw 'Output must not exist'}
$m=Get-Content -LiteralPath $Manifest -Raw|ConvertFrom-Json
if($m.package_mode -ne 'BLOCKED_ENGINEERING_ONLY' -or $m.install_admission -ne $false -or $m.distribution_admission -ne $false){throw 'Engineering-only admission boundary failed'}
& $Python (Join-Path $PSScriptRoot 'generate_blocked_client_msi.py') --staged $Staged --manifest $Manifest --output $Output
if($LASTEXITCODE -ne 0){throw 'Blocked MSI table generation failed'}
Push-Location $Output
try {
 if($VerifiedCabinet){
  $source=Get-Item -LiteralPath $VerifiedCabinet
  if($source.PSIsContainer -or ($source.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Invalid verified CAB'}
  Copy-Item -LiteralPath $source.FullName -Destination FASupportClient.cab
  if((Get-FileHash -LiteralPath $source.FullName).Hash -ne (Get-FileHash -LiteralPath FASupportClient.cab).Hash){throw 'CAB copy mismatch'}
 }else{
  & "$env:SystemRoot\System32\makecab.exe" /F payload.ddf | Out-File makecab.log
  if($LASTEXITCODE -ne 0 -or !(Test-Path FASupportClient.cab)){throw 'CAB authoring failed'}
 }
 New-Item -ItemType Directory extracted|Out-Null
 & "$env:SystemRoot\System32\expand.exe" FASupportClient.cab '-F:*' extracted | Tee-Object -FilePath expand.log | Out-Host
 if($LASTEXITCODE -ne 0){throw 'MSI cabinet extraction failed'}
} finally {Pop-Location}
$plan=Get-Content (Join-Path $Output 'package-plan.json') -Raw|ConvertFrom-Json
if($plan.fixture_only -ne $true -or $plan.install_admission -ne $false -or $plan.distribution_admission -ne $false){throw 'Package plan admission mismatch'}
$msi=Join-Path $Output 'FASupportClient-BLOCKED.msi'
$wi=$db=$v=$r=$s=$null
try {
 $wi=New-Object -ComObject WindowsInstaller.Installer
 $db=$wi.OpenDatabase($msi,3)
 foreach($name in 'Property','Directory','Component','Feature','FeatureComponents','File','Media','LaunchCondition','InstallExecuteSequence'){
  $db.Import((Join-Path $Output 'tables'),"$name.idt")
 }
 $v=$db.OpenView('INSERT INTO `_Streams` (`Name`,`Data`) VALUES (?, ?)')
 $r=$wi.CreateRecord(2);$r.StringData(1)='FASupportClient.cab';$r.SetStream(2,(Join-Path $Output 'FASupportClient.cab'))
 $v.Execute($r);$v.Close()
 $s=$db.SummaryInformation(20)
 $props=@{1=1252;2='Installation Database';3=$plan.identity.ProductName+' - BLOCKED';4=$plan.identity.Manufacturer;6='Engineering only - DO NOT INSTALL';7='Intel;1033';9=$plan.package_code;14=200;15=2;19=2}
 foreach($k in $props.Keys){$s.GetType().InvokeMember('Property','SetProperty',$null,$s,@([int]$k,$props[$k]))}
 $s.Persist();$db.Commit()
} finally {foreach($o in @($s,$r,$v,$db,$wi)){if($null -ne $o){[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($o)}}}
& $Python (Join-Path $PSScriptRoot 'verify_blocked_client_msi.py') $Output $Manifest
if($LASTEXITCODE -ne 0){throw 'Read-only MSI verification failed'}
[ordered]@{status='BLOCKED_CLIENT_MSI_AUTHORED_NO_EXECUTION';sha256=(Get-FileHash -LiteralPath $msi).Hash;size=(Get-Item -LiteralPath $msi).Length;fixture_only=$true;install_admission=$false;distribution_admission=$false}|ConvertTo-Json
