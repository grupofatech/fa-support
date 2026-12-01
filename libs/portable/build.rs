fn main() {
    #[cfg(windows)]
    {
        use std::io::Write;
        const IDENTITY: &str = include_str!("../../fa-support/windows-release.h");
        fn field(name: &str) -> &'static str {
            let prefix = format!("#define {} ", name);
            let mut matches = IDENTITY.lines().filter_map(|line| line.strip_prefix(&prefix));
            let value = matches.next().expect("Missing F A Support release identity field");
            assert!(matches.next().is_none(), "Duplicate release identity field");
            value
        }
        fn string_field(name: &str) -> &'static str {
            field(name).strip_prefix('"').and_then(|s| s.strip_suffix('"'))
                .expect("Malformed release identity string")
        }
        let major: u64 = field("FA_SUPPORT_VERSION_MAJOR").parse().expect("Invalid major");
        let minor: u64 = field("FA_SUPPORT_VERSION_MINOR").parse().expect("Invalid minor");
        let patch: u64 = field("FA_SUPPORT_VERSION_PATCH").parse().expect("Invalid patch");
        assert!(major <= 255 && minor <= 255 && patch <= 65535, "MSI version range");
        let version = string_field("FA_SUPPORT_VERSION_STRING");
        assert_eq!(version, format!("{}.{}.{}", major, minor, patch));
        let number = (major << 48) | (minor << 32) | (patch << 16);
        println!("cargo:rerun-if-changed=../../fa-support/windows-release.h");
        let mut res = winres::WindowsResource::new();
        res.set("CompanyName", string_field("FA_SUPPORT_COMPANY"))
            .set("ProductName", string_field("FA_SUPPORT_PRODUCT"))
            .set("FileVersion", version)
            .set("ProductVersion", version)
            .set_version_info(winres::VersionInfo::FILEVERSION, number)
            .set_version_info(winres::VersionInfo::PRODUCTVERSION, number);
        res.set_icon("../../flutter/windows/runner/resources/app_icon.ico")
            .set_language(winapi::um::winnt::MAKELANGID(
                winapi::um::winnt::LANG_ENGLISH,
                winapi::um::winnt::SUBLANG_ENGLISH_US,
            ))
            .set_manifest_file("../../res/manifest.xml");
        match res.compile() {
            Err(e) => {
                write!(std::io::stderr(), "{}", e).unwrap();
                std::process::exit(1);
            }
            Ok(_) => {}
        }
    }
}
