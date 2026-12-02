[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Manifest,[Parameter(Mandatory=$true)][string]$VerifiedCabinet,[Parameter(Mandatory=$true)][string]$Output)
$ErrorActionPreference='Stop'
$Output=[IO.Path]::GetFullPath($Output)
if(Test-Path -LiteralPath $Output){throw 'Output exists'}
$source=Get-Item -LiteralPath $VerifiedCabinet
if($source.PSIsContainer -or ($source.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Invalid CAB'}
$m=Get-Content -LiteralPath $Manifest -Raw|ConvertFrom-Json
if($m.package_mode -ne 'BLOCKED_ENGINEERING_ONLY' -or $m.install_admission -ne $false -or $m.distribution_admission -ne $false){throw 'Admission must remain closed'}
New-Item -ItemType Directory $Output|Out-Null
$cab=Join-Path $Output 'FASupportClient.cab'
Copy-Item -LiteralPath $source.FullName -Destination $cab
if((Get-FileHash -LiteralPath $source.FullName).Hash -ne (Get-FileHash -LiteralPath $cab).Hash){throw 'CAB copy mismatch'}
$extracted=Join-Path $Output 'extracted'
New-Item -ItemType Directory $extracted|Out-Null
& "$env:SystemRoot\System32\expand.exe" $cab '-F:*' $extracted | Out-File (Join-Path $Output 'expand.log')
if($LASTEXITCODE -ne 0){throw 'CAB extraction failed'}
$planDir=Join-Path $Output 'authoring'
& python (Join-Path $PSScriptRoot 'generate_transactional_client_msi.py') --manifest $Manifest --extracted $extracted --output $planDir
if($LASTEXITCODE -ne 0){throw 'Transactional table generation failed'}
Copy-Item (Join-Path $planDir 'package-plan.json') (Join-Path $Output 'package-plan.json')
$plan=Get-Content (Join-Path $Output 'package-plan.json') -Raw|ConvertFrom-Json
if($plan.status -ne 'TRANSACTIONAL_MSI_PLAN_BLOCKED' -or $plan.install_admission -ne $false -or $plan.distribution_admission -ne $false){throw 'Invalid plan'}
$msi=Join-Path $Output 'FASupportTransactional-BLOCKED.msi'
$wi=$db=$v=$r=$s=$null
try {
 $wi=New-Object -ComObject WindowsInstaller.Installer
 $db=$wi.OpenDatabase($msi,3)
 foreach($name in 'Property','Directory','Component','Feature','FeatureComponents','File','Media','Registry','ServiceInstall','ServiceControl','Signature','RegLocator','AppSearch','LaunchCondition','InstallExecuteSequence'){
  $db.Import((Join-Path $planDir 'tables'),"$name.idt")
 }
 $v=$db.OpenView('INSERT INTO `_Streams` (`Name`,`Data`) VALUES (?, ?)')
 $r=$wi.CreateRecord(2);$r.StringData(1)='FASupportClient.cab';$r.SetStream(2,$cab)
 $v.Execute($r);$v.Close()
 $s=$db.SummaryInformation(20)
 $props=@{1=1252;2='Installation Database';3='F A Support - BLOCKED Transactional Candidate';4=$plan.identity.Manufacturer;6='Engineering only - DO NOT INSTALL';7='x64;1033';9=$plan.package_code;14=200;15=2;19=2}
 foreach($k in $props.Keys){$s.GetType().InvokeMember('Property','SetProperty',$null,$s,@([int]$k,$props[$k]))}
 $s.Persist();$db.Commit()
} finally {foreach($o in @($s,$r,$v,$db,$wi)){if($null -ne $o){[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($o)}}}
& python (Join-Path $PSScriptRoot 'verify_transactional_client_msi.py') $Output $Manifest
if($LASTEXITCODE -ne 0){throw 'Transactional MSI static verification failed'}
