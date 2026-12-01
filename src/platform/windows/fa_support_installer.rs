// Dedicated F A Support installer entry. No upstream installer or updater.
mod admission;

use super::{
    installer_files::ProtectedInstallFile,
    installer_handoff::{run_cmds, InstallCommands},
    installer_shell::{get_known_folder, get_system_executable, path_for_cmd_environment},
    is_installed, RegKey, HKEY_LOCAL_MACHINE, ResultType,
};
use hbb_common::{anyhow::anyhow, bail};
use std::{
    fs, io, os::windows::fs::MetadataExt, path::Path,
    sync::atomic::{AtomicBool, Ordering},
};
use windows::Win32::UI::Shell::FOLDERID_ProgramFiles;

// Admission requires an explicit reviewed source change after signing and VM gates.
// Never pin the blocked prototype or obtain this digest from a caller or server URL.
const INSTALL_ADMITTED: bool = false;
const APPROVED_MSI_SHA256: Option<&str> = None;
const PACKAGE_NAME: &str = "FA-Support-Install.msi";
static IN_PROGRESS: AtomicBool = AtomicBool::new(false);

struct InProgress;
impl Drop for InProgress {
    fn drop(&mut self) { IN_PROGRESS.store(false, Ordering::Release); }
}

fn absent(path: &Path) -> ResultType<bool> {
    match fs::symlink_metadata(path) {
        Ok(_) => Ok(false),
        Err(e) if e.kind() == io::ErrorKind::NotFound => Ok(true),
        Err(e) => Err(e.into()),
    }
}

fn registry_absent(path: &str) -> ResultType<bool> {
    match RegKey::predef(HKEY_LOCAL_MACHINE).open_subkey(path) {
        Ok(_) => Ok(false),
        Err(e) if e.kind() == io::ErrorKind::NotFound => Ok(true),
        Err(e) => Err(e.into()),
    }
}

pub(super) fn install_from_local_ui() -> ResultType<()> {
    // Do not touch files or elevate unless the native release is admitted.
    if !INSTALL_ADMITTED {
        bail!("Instalador institucional ainda nao homologado!");
    }
    if IN_PROGRESS.swap(true, Ordering::AcqRel) {
        bail!("Instalacao ja em andamento!");
    }
    let _guard = InProgress;
    let current = std::env::current_exe()?;
    let package = current.parent().ok_or_else(|| anyhow!("No executable directory"))?.join(PACKAGE_NAME);
    let base = get_known_folder(&FOLDERID_ProgramFiles)?;
    for part in base.ancestors() {
        let m = fs::symlink_metadata(part)?;
        if !m.is_dir() || m.file_attributes() & 0x400 != 0 {
            bail!("Diretorio de destino nao confiavel!");
        }
    }
    let dest = base.join("FASupport");
    let collision = !absent(&dest)?
        || !registry_absent(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\FASupport")?
        || !registry_absent(r"SYSTEM\CurrentControlSet\Services\FASupport")?;
    let regular_package = fs::symlink_metadata(&package).map(|m| m.is_file() && m.file_attributes() & 0x400 == 0).unwrap_or(false);
    let hash = admission::admit(INSTALL_ADMITTED, &crate::get_app_name(), is_installed(), APPROVED_MSI_SHA256, regular_package, collision)
        .map_err(|e| anyhow!("Instalacao recusada: {e:?}!"))?;
    // The approved exact package is copied and verified inside protected staging.
    // No filename, options, path or digest are supplied by the caller.
    let staged = ProtectedInstallFile::copy_verified(&package, hash)?;
    let source = path_for_cmd_environment(staged.path())?;
    let dest = path_for_cmd_environment(&dest)?;
    let msiexec = get_system_executable("msiexec.exe")?;
    let msiexec = path_for_cmd_environment(&msiexec)?;
    let script = format!(
        "if exist \"{dest}\" exit /b 1603\r\n\
         copy /B /Y \"{source}\" \"%RUSTDESK_OUTPUT_DIR%\\FA-Support-Install.msi\" > nul || exit /b 1603\r\n\
         \"{msiexec}\" /i \"%RUSTDESK_OUTPUT_DIR%\\FA-Support-Install.msi\" REBOOT=ReallySuppress /norestart\r\n\
         exit /b %ERRORLEVEL%"
    );
    // Elevated runtime ownership/reparse and rollback tests remain mandatory before admission.
    run_cmds(InstallCommands { script, files: vec![staged] }, true, "F A Support installation")
}
