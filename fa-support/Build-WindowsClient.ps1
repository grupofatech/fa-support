[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Output)
$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_ENVIRONMENT -ne 'github-hosted'){throw 'Use a GitHub-hosted runner only'}
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Output=[IO.Path]::GetFullPath($Output)
$lock=Get-Content (Join-Path $PSScriptRoot 'windows-build-inputs.json') -Raw|ConvertFrom-Json
if($lock.release_admission -ne $false){throw 'Release admission must be false'}
function CheckExit([string]$What){if($LASTEXITCODE -ne 0){throw "$What failed: $LASTEXITCODE"}}
function AssertSpace([long]$Bytes){
 $drive=[IO.DriveInfo]::new([IO.Path]::GetPathRoot($Output))
 Write-Host "Free bytes: $($drive.AvailableFreeSpace)"
 if($drive.AvailableFreeSpace -lt $Bytes){throw 'Insufficient free disk space for next build phase'}
}
AssertSpace 16GB
& (Join-Path $PSScriptRoot 'Prepare-WindowsBuildInputs.ps1') -Output $Output
$env:RUSTUP_HOME=Join-Path $Output 'rustup'
$env:CARGO_HOME=Join-Path $Output 'cargo'
$env:PUB_CACHE=Join-Path $Output 'pub-cache'
$env:VCPKG_ROOT=Join-Path $Output 'vcpkg'
$env:VCPKG_INSTALLED_ROOT=Join-Path $env:VCPKG_ROOT 'installed'
$env:VCPKG_DEFAULT_HOST_TRIPLET=$lock.vcpkg_triplet
$env:VCPKG_DEFAULT_TRIPLET=$lock.vcpkg_triplet
$env:VCPKG_DISABLE_METRICS='1'
$env:VCPKG_BINARY_SOURCES='clear'
$env:CARGO_NET_GIT_FETCH_WITH_CLI='true'
$env:CARGO_TARGET_DIR=Join-Path $root 'target'
$env:CARGO_BUILD_JOBS='2'
$env:CMAKE_BUILD_PARALLEL_LEVEL='2'
$env:CI='true';$env:FLUTTER_SUPPRESS_ANALYTICS='true'
$llvmArchive=Join-Path $Output 'LLVM-15.0.6-win64.exe'
if((Get-FileHash -LiteralPath $llvmArchive).Hash -ne $lock.llvm.sha256){throw 'LLVM archive changed'}
$seven=Get-Command 7z.exe -ErrorAction SilentlyContinue
$sevenPath=if($seven){$seven.Source}else{Join-Path $env:ProgramFiles '7-Zip/7z.exe'}
if(!(Test-Path -LiteralPath $sevenPath)){throw '7-Zip unavailable'}
$llvm=Join-Path $Output 'llvm'
& $sevenPath x $llvmArchive "-o$llvm" -y | Out-Host
CheckExit 'LLVM extraction'
$env:LIBCLANG_PATH=Join-Path $llvm 'bin'
$clang=Join-Path $env:LIBCLANG_PATH 'clang.exe'
if(!(Test-Path $clang) -or !(Test-Path (Join-Path $env:LIBCLANG_PATH 'libclang.dll'))){throw 'LLVM executable or library absent'}
$lv=& $clang --version
CheckExit 'Clang version'
if(($lv -join ' ') -notmatch '^clang version 15\.0\.6\b'){throw 'Clang version mismatch'}
Write-Host 'LLVM_EXTRACTION_AND_VERSION_PASS'
$env:PATH=(Join-Path $env:CARGO_HOME 'bin')+';'+(Join-Path $Output 'flutter/bin')+';'+$env:LIBCLANG_PATH+';'+$env:PATH
$vswhere=Join-Path ([Environment]::GetEnvironmentVariable('ProgramFiles(x86)')) 'Microsoft Visual Studio/Installer/vswhere.exe'
$vs=& $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
CheckExit 'Visual Studio discovery'
$vc=Join-Path $vs 'VC/Auxiliary/Build/vcvars64.bat'
if(!(Test-Path $vc)){throw 'MSVC x64 unavailable'}
$vexe=Join-Path $env:VCPKG_ROOT 'vcpkg.exe'
if((Get-FileHash -LiteralPath $vexe).Hash -ne $lock.vcpkg.sha256){throw 'vcpkg binary changed'}
Push-Location $root
try {
 AssertSpace 10GB
 & $vexe install "--triplet=$($lock.vcpkg_triplet)" "--host-triplet=$($lock.vcpkg_triplet)" "--x-install-root=$env:VCPKG_INSTALLED_ROOT" "--vcpkg-root=$env:VCPKG_ROOT" --disable-metrics --clean-buildtrees-after-build --clean-packages-after-build
 CheckExit 'Native dependency installation'
 & python (Join-Path $PSScriptRoot 'verify_native_inventory.py') $env:VCPKG_INSTALLED_ROOT
 CheckExit 'Native inventory'
 AssertSpace 8GB
 $batch=Join-Path $Output 'build-native.cmd'
 $commands=@(
 '@echo off',
 ('call "'+$vc+'"'),
 'if errorlevel 1 exit /b 11',
 'rem vcvars64 can replace VCPKG_ROOT with the bundled Visual Studio registry.',
 ('set "VCPKG_ROOT='+$env:VCPKG_ROOT+'"'),
 ('set "VCPKG_INSTALLED_ROOT='+$env:VCPKG_INSTALLED_ROOT+'"'),
 ('set "VCPKG_DEFAULT_HOST_TRIPLET='+$lock.vcpkg_triplet+'"'),
 ('set "VCPKG_DEFAULT_TRIPLET='+$lock.vcpkg_triplet+'"'),
 ('set "RUSTUP_HOME='+$env:RUSTUP_HOME+'"'),
 ('set "CARGO_HOME='+$env:CARGO_HOME+'"'),
 ('set "LIBCLANG_PATH='+$env:LIBCLANG_PATH+'"'),
 'if not exist "%VCPKG_ROOT%\installed\x64-windows-static\include\libavcodec\avcodec.h" exit /b 21',
 'if not exist "%VCPKG_ROOT%\installed\x64-windows-static\include\libavutil\attributes.h" exit /b 22',
 'if not exist "%VCPKG_ROOT%\installed\x64-windows-static\include\libavutil\opt.h" exit /b 23',
 'if not exist "%VCPKG_ROOT%\installed\x64-windows-static\lib\avcodec.lib" exit /b 24',
 'echo NATIVE_COMPILER_VCPKG_ROOT=%VCPKG_ROOT%',
 ('cd /d "'+$root+'"'),
 ('"'+(Join-Path $env:CARGO_HOME 'bin/cargo.exe')+'" build --locked --release --jobs 2 -p dylib_virtual_display'),
 'if errorlevel 1 exit /b 12',
 ('"'+(Join-Path $env:CARGO_HOME 'bin/cargo.exe')+'" build --locked --release --jobs 2 --features hwcodec,vram,flutter --lib'),
 'if errorlevel 1 exit /b 13',
 ('"'+(Join-Path $env:CARGO_HOME 'bin/cargo.exe')+'" test --locked --release --jobs 2 --lib --features hwcodec,vram,flutter platform::windows::fa_support_installer::admission::tests -- --test-threads=1'),
 'if errorlevel 1 exit /b 31',
 ('"'+(Join-Path $env:CARGO_HOME 'bin/cargo.exe')+'" test --locked --release --jobs 2 --lib --features hwcodec,vram,flutter platform::windows::installer_files::tests -- --test-threads=1'),
 'if errorlevel 1 exit /b 32',
 ('"'+(Join-Path $env:CARGO_HOME 'bin/cargo.exe')+'" test --locked --release --jobs 2 --lib --features hwcodec,vram,flutter server::connection::fa_local_approval::tests -- --test-threads=1'),
 'if errorlevel 1 exit /b 33',
 'echo NATIVE_ADMISSION_STAGING_CONSENT_TESTS_PASS'
 )
 [IO.File]::WriteAllLines($batch,$commands,[Text.Encoding]::ASCII)
 & cmd.exe /d /c $batch
 CheckExit 'Rust native build'
 $native=Join-Path $root 'target/release/librustdesk.dll'
 $aux=Join-Path $root 'target/release/dylib_virtual_display.dll'
 if(!(Test-Path $aux)){$aux=Join-Path $root 'target/release/deps/dylib_virtual_display.dll'}
 foreach($f in @($native,$aux)){if(!(Test-Path $f)){throw "Missing build output: $f"};Write-Host ("NATIVE_OUTPUT_SHA256 "+[IO.Path]::GetFileName($f)+" "+(Get-FileHash $f).Hash)}
 Write-Host 'NATIVE_RUST_BUILD_PASS'
 AssertSpace 4GB
 Push-Location (Join-Path $root 'flutter')
 try {
  $flutter=Join-Path $Output 'flutter/bin/flutter.bat'
  & $flutter --no-version-check pub get --enforce-lockfile
  CheckExit 'Flutter locked package resolution'
  & python (Join-Path $PSScriptRoot 'verify_windows_source_inputs.py')
  CheckExit 'Source integrity after Flutter resolution'
  & $flutter --no-version-check build windows --release --no-pub --dart-define=FA_SUPPORT_G3_PREVIEW=true
  CheckExit 'Flutter Windows build'
 } finally {Pop-Location}
 $release=Join-Path $root 'flutter/build/windows/x64/runner/Release'
 $exe=Join-Path $release 'FASupport.exe'
 if(!(Test-Path $exe) -or (Test-Path (Join-Path $release 'rustdesk.exe'))){throw 'Client identity mismatch'}
 if((Get-FileHash (Join-Path $release 'librustdesk.dll')).Hash -ne (Get-FileHash $native).Hash){throw 'Native output mismatch'}
 Copy-Item -LiteralPath $aux -Destination (Join-Path $release 'dylib_virtual_display.dll')
 $info=(Get-Item $exe).VersionInfo
 if($info.ProductName -ne 'F A Support' -or $info.CompanyName -ne 'F A Tecnologia' -or $info.ProductVersion -ne '0.1.0'){throw 'Release metadata mismatch'}
 $files=@(Get-ChildItem $release -File -Recurse | ForEach-Object {
  @{path=$_.FullName.Substring($release.Length+1).Replace('\','/');size=$_.Length;sha256=(Get-FileHash -LiteralPath $_.FullName).Hash}
 })
 $manifest=[ordered]@{status='HOSTED_WINDOWS_CLIENT_BUILD_PASS_NOT_ADMITTED';package_mode='BLOCKED_ENGINEERING_ONLY';source_commit=(& git rev-parse HEAD);files=$files;install_admission=$false;distribution_admission=$false}
 $manifestPath=Join-Path $Output 'client-manifest.json'
 [IO.File]::WriteAllText($manifestPath,($manifest|ConvertTo-Json -Depth 5),[Text.UTF8Encoding]::new($false))
 $manifest|ConvertTo-Json -Depth 5
 $cab=Join-Path $Output 'client-cabinet'
 & python (Join-Path $PSScriptRoot 'prepare_client_cabinet.py') $manifestPath --payload $release --output $cab
 CheckExit 'Client cabinet staging'
 Push-Location $cab
 try {
  & "$env:SystemRoot\System32\makecab.exe" /F payload.ddf | Out-File makecab.log
  if($LASTEXITCODE -ne 0 -or !(Test-Path FASupportClient.cab)){throw 'Cabinet authoring failed'}
  New-Item -ItemType Directory extracted|Out-Null
  & "$env:SystemRoot\System32\expand.exe" FASupportClient.cab '-F:*' extracted | Tee-Object -FilePath expand.log | Out-Host
  CheckExit 'Cabinet extraction'
 } finally {Pop-Location}
 & python (Join-Path $PSScriptRoot 'prepare_client_cabinet.py') (Join-Path $cab 'plan.json') --extracted (Join-Path $cab 'extracted')
 CheckExit 'Cabinet roundtrip'
 $msi=Join-Path $Output 'client-msi'
 & (Join-Path $PSScriptRoot 'Build-BlockedClientMsi.ps1') -Staged (Join-Path $cab 'files') -Manifest $manifestPath -Output $msi -VerifiedCabinet (Join-Path $cab 'FASupportClient.cab')
 CheckExit 'Blocked client MSI authoring and static verification'
 $transactional=Join-Path $Output 'transactional-msi'
 & (Join-Path $PSScriptRoot 'Build-TransactionalClientMsi.ps1') -Manifest $manifestPath -VerifiedCabinet (Join-Path $cab 'FASupportClient.cab') -Output $transactional
 CheckExit 'Blocked transactional MSI'
 $cabFile=Join-Path $cab 'FASupportClient.cab'
 $msiFile=Join-Path $msi 'FASupportClient-BLOCKED.msi'
 [ordered]@{status='HOSTED_CLIENT_MSI_PASS_NOT_ADMITTED';cabinet_sha256=(Get-FileHash $cabFile).Hash;cabinet_size=(Get-Item $cabFile).Length;msi_sha256=(Get-FileHash $msiFile).Hash;msi_size=(Get-Item $msiFile).Length;install_admission=$false;distribution_admission=$false}|ConvertTo-Json
} finally {Pop-Location}
