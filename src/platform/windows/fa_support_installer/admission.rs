// Pure installer admission contract. No filesystem, process or elevation side effects.
#[derive(Debug, PartialEq, Eq)]
pub enum AdmissionError {
    Disabled,
    WrongIdentity,
    Installed,
    InvalidDigest,
    MissingPackage,
    Collision,
}

pub fn admit<'a>(
    enabled: bool,
    identity: &str,
    installed: bool,
    approved_digest: Option<&'a str>,
    package_exists: bool,
    collision: bool,
) -> Result<&'a str, AdmissionError> {
    if !enabled { return Err(AdmissionError::Disabled); }
    if identity != "FASupport" { return Err(AdmissionError::WrongIdentity); }
    if installed { return Err(AdmissionError::Installed); }
    let hash = approved_digest.filter(|v| v.len() == 64 && v.bytes().all(|b| b.is_ascii_hexdigit()) && !v.bytes().all(|b| b == b'0'))
        .ok_or(AdmissionError::InvalidDigest)?;
    if !package_exists { return Err(AdmissionError::MissingPackage); }
    if collision { return Err(AdmissionError::Collision); }
    Ok(hash)
}

#[cfg(test)]
mod tests {
    use super::*;
    const HASH: &str = "1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef";
    #[test] fn denies_default() { assert_eq!(admit(false,"FASupport",false,Some(HASH),true,false),Err(AdmissionError::Disabled)); }
    #[test] fn denies_foreign() { assert_eq!(admit(true,"RustDesk",false,Some(HASH),true,false),Err(AdmissionError::WrongIdentity)); }
    #[test] fn denies_installed() { assert_eq!(admit(true,"FASupport",true,Some(HASH),true,false),Err(AdmissionError::Installed)); }
    #[test] fn denies_invalid_digest() {
        for v in [None,Some(""),Some("bad"),Some("0000000000000000000000000000000000000000000000000000000000000000")] {
            assert_eq!(admit(true,"FASupport",false,v,true,false),Err(AdmissionError::InvalidDigest));
        }
    }
    #[test] fn denies_missing() { assert_eq!(admit(true,"FASupport",false,Some(HASH),false,false),Err(AdmissionError::MissingPackage)); }
    #[test] fn denies_collision() { assert_eq!(admit(true,"FASupport",false,Some(HASH),true,true),Err(AdmissionError::Collision)); }
    #[test] fn admits_exact_contract() { assert_eq!(admit(true,"FASupport",false,Some(HASH),true,false),Ok(HASH)); }
}
