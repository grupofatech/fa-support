[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Output)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_ENVIRONMENT -ne 'github-hosted'){throw 'Use a GitHub-hosted runner only'}
$Output=[IO.Path]::GetFullPath($Output)
if(Test-Path -LiteralPath $Output){throw 'Output must not exist'}
$lock=Get-Content (Join-Path $PSScriptRoot 'windows-build-inputs.json') -Raw|ConvertFrom-Json
if($lock.release_admission -ne $false -or $lock.target -ne 'x86_64-pc-windows-msvc' -or $lock.engine -ne 'stock'){throw 'Invalid build contract'}
New-Item -ItemType Directory $Output|Out-Null
$env:CI='true'; $env:FLUTTER_SUPPRESS_ANALYTICS='true'
$env:VCPKG_DISABLE_METRICS='1'; $env:VCPKG_BINARY_SOURCES='clear'
$env:RUSTUP_HOME=Join-Path $Output 'rustup';$env:CARGO_HOME=Join-Path $Output 'cargo'
$env:PUB_CACHE=Join-Path $Output 'pub-cache'
function CheckExit([string]$What){if($LASTEXITCODE -ne 0){throw "$What failed: $LASTEXITCODE"}}
function FetchVerified($item,[string]$name){
 if($item.url -notmatch '^https://' -or $item.sha256 -notmatch '^[a-fA-F0-9]{64}$'){throw 'Invalid download contract'}
 $dest=Join-Path $Output $name
 & curl.exe --fail --location --retry 3 --connect-timeout 30 --max-time 1200 --silent --show-error --output $dest $item.url
 CheckExit "Download $name"
 if((Get-FileHash -LiteralPath $dest).Hash -ne $item.sha256){throw "SHA256 mismatch: $name"}
 Write-Host "SHA256 PASS $name"
 return $dest
}
Push-Location $root
try {
 & python fa-support/verify_windows_source_inputs.py
 CheckExit 'Source integrity'
 & git submodule update --init --recursive
 CheckExit 'Submodule init'
 $common=Join-Path $root 'libs/hbb_common'
 $rev=& git -C $common rev-parse HEAD
 CheckExit 'Submodule revision'
 if($rev -ne $lock.hbb_common){throw 'Unexpected hbb_common revision'}
 $patch=Join-Path $PSScriptRoot 'patches/hbb-common-app-name.patch'
 & git -C $common apply --check $patch
 CheckExit 'hbb_common patch check'
 & git -C $common apply $patch
 CheckExit 'hbb_common patch'
 $rustup=FetchVerified $lock.rustup 'rustup-init.exe'
 & $rustup -y --no-modify-path --profile minimal --component rustfmt --default-host $lock.target --default-toolchain $lock.rust
 CheckExit 'Rustup provisioning'
 $rustc=Join-Path $env:CARGO_HOME 'bin/rustc.exe'
 $cargo=Join-Path $env:CARGO_HOME 'bin/cargo.exe'
 $rv=& $rustc --version
 CheckExit 'Rust version'
 $cv=& $cargo --version
 CheckExit 'Cargo version'
 $fmt=Join-Path $env:CARGO_HOME 'bin/rustfmt.exe'
 $fm=& $fmt --version
 CheckExit 'Rustfmt version'
 if($fm -notmatch '^rustfmt 1\.7\.0-stable'){throw 'Rustfmt version mismatch'}
 Write-Host $fm
 if($rv -notmatch ('^rustc '+[regex]::Escape($lock.rust)+' ') -or $cv -notmatch ('^cargo '+[regex]::Escape($lock.rust)+' ')){throw 'Rust/Cargo version mismatch'}
 Write-Host "$rv / $cv"
 $zip=FetchVerified $lock.flutter_desktop 'flutter.zip'
 & tar.exe -xf $zip -C $Output
 CheckExit 'Flutter extraction'
 $sdk=Join-Path $Output 'flutter'
 $rev=& git -C $sdk rev-parse HEAD
 CheckExit 'Flutter revision'
 if($rev -ne $lock.flutter_desktop.revision){throw 'Flutter revision mismatch'}
 $patch=Join-Path $PSScriptRoot 'patches/flutter-3.24.5-dropdown-menu.patch'
 & git -C $sdk apply --check $patch
 CheckExit 'Flutter patch check'
 & git -C $sdk apply $patch
 CheckExit 'Flutter patch'
 $flutter=Join-Path $sdk 'bin/flutter.bat'
 $fv=& $flutter --no-version-check --version --machine
 CheckExit 'Flutter version'
 $info=($fv -join [Environment]::NewLine)|ConvertFrom-Json
 if($info.frameworkVersion -ne $lock.flutter_desktop.version -or $info.dartSdkVersion -ne $lock.flutter_desktop.dart){throw 'Flutter/Dart version mismatch'}
 Write-Host "Flutter $($info.frameworkVersion) / Dart $($info.dartSdkVersion)"
 $llvm=FetchVerified $lock.llvm 'LLVM-15.0.6-win64.exe'
 # Archive integrity only. The unsigned LLVM installer is not run here.
 $vroot=Join-Path $Output 'vcpkg'
 # The historical port versions require old Git blobs, not just the checkout.
 # Never use a shallow or partial clone for the versioned registry.
 & git clone --no-tags --no-checkout https://github.com/microsoft/vcpkg.git $vroot
 CheckExit 'vcpkg full clone'
 & git -C $vroot checkout --detach $lock.vcpkg.sourceCommit
 CheckExit 'vcpkg checkout'
 $rev=& git -C $vroot rev-parse HEAD
 CheckExit 'vcpkg revision'
 if($rev -ne $lock.vcpkg.sourceCommit){throw 'vcpkg revision mismatch'}
 if((& git -C $vroot rev-parse --is-shallow-repository) -ne 'false'){throw 'Shallow vcpkg registry forbidden'}
 $partial=& git -C $vroot config --get remote.origin.promisor
 if($LASTEXITCODE -eq 0 -and $partial -eq 'true'){throw 'Partial vcpkg registry forbidden'}
 $manifest=Get-Content (Join-Path $root 'vcpkg.json') -Raw|ConvertFrom-Json
 foreach($override in $manifest.overrides){
   $name=$override.name
   $index=Join-Path $vroot ("versions/"+$name.Substring(0,1)+"-/"+$name+".json")
   $versions=(Get-Content -LiteralPath $index -Raw|ConvertFrom-Json).versions
   $records=@($versions|Where-Object {
     ($_.version -eq $override.version -or $_.'version-string' -eq $override.version -or $_.'version-semver' -eq $override.version -or $_.'version-date' -eq $override.version) -and
     [int]$_.'port-version' -eq [int]$override.'port-version'
   })
   if($records.Count -ne 1){throw "Historical port version ambiguous: $name"}
   $tree=$records[0].'git-tree'
   if($tree -notmatch '^[0-9a-f]{40}$'){throw "Invalid Git tree: $name"}
   $entries=@(& git -C $vroot ls-tree -r $tree)
   CheckExit "Historical tree $name"
   if(!$entries.Count){throw "Empty historical tree: $name"}
   foreach($entry in $entries){
     if($entry -notmatch '^\d+ blob ([0-9a-f]{40})\s'){throw "Unexpected registry entry: $name"}
     & git -C $vroot cat-file -e $Matches[1]
     CheckExit "Historical blob $name"
   }
   Write-Host "HISTORICAL_PORT_OBJECTS_PASS $name $($override.version) $tree ($($entries.Count) blobs)"
 }
 $vexe=FetchVerified $lock.vcpkg 'vcpkg.exe'
 Copy-Item -LiteralPath $vexe -Destination (Join-Path $vroot 'vcpkg.exe')
 $vexe=Join-Path $vroot 'vcpkg.exe'
 $env:VCPKG_ROOT=$vroot
 $vv=& $vexe version --disable-metrics
 CheckExit 'vcpkg version'
 if(($vv -join ' ') -notmatch [regex]::Escape($lock.vcpkg.toolRevision)){throw 'vcpkg tool revision mismatch'}
 $vswhere=Join-Path ([Environment]::GetEnvironmentVariable('ProgramFiles(x86)')) 'Microsoft Visual Studio/Installer/vswhere.exe'
 $vs=& $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
 CheckExit 'Visual Studio discovery'
 if(!$vs -or !(Test-Path (Join-Path $vs 'VC/Auxiliary/Build/vcvars64.bat'))){throw 'MSVC x64 unavailable'}
 $install=Join-Path $Output 'vcpkg-installed'
 & $vexe install --dry-run "--triplet=$($lock.vcpkg_triplet)" "--host-triplet=$($lock.vcpkg_triplet)" "--x-install-root=$install" "--vcpkg-root=$vroot" --disable-metrics
 CheckExit 'vcpkg dependency resolution'
 [ordered]@{status='HOSTED_WINDOWS_BUILD_INPUTS_PREPARED';rust=$rv;cargo=$cv;flutter=$info.frameworkVersion;dart=$info.dartSdkVersion;vcpkg_revision=$lock.vcpkg.sourceCommit;llvm_archive_verified=$true;native_plan_only=$true;release_admission=$false}|ConvertTo-Json
} finally {Pop-Location}
