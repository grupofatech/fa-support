//! Bounded validation for legacy embedded payload entries.
//! MD5 here checks the inherited format; it is not an authenticity proof.
use std::io::{self, Cursor, Read};

pub(crate) const MAX_ENTRY_BYTES: usize = 128 * 1024 * 1024;

pub(crate) fn decode_checked(
    compressed: &[u8],
    expected_md5: &[u8],
    limit: usize,
) -> io::Result<Vec<u8>> {
    if limit == 0 || limit > MAX_ENTRY_BYTES {
        return Err(io::Error::new(io::ErrorKind::InvalidInput, "invalid payload bound"));
    }
    if expected_md5.len() != 32
        || !expected_md5.iter().all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(b))
    {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "invalid legacy checksum"));
    }
    let decoder = brotli::Decompressor::new(Cursor::new(compressed), 4096);
    let mut bounded = decoder.take(limit as u64 + 1);
    let mut decoded = Vec::new();
    bounded.read_to_end(&mut decoded)?;
    if decoded.len() > limit {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "decoded payload exceeds bound"));
    }
    if format!("{:x}", md5::compute(&decoded)).as_bytes() != expected_md5 {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "decoded payload checksum mismatch"));
    }
    Ok(decoded)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Write;
    const DATA: &[u8] = b"F A Support inert engineering fixture";

    fn fixture(data: &[u8]) -> Vec<u8> {
        let mut compressed = Vec::new();
        {
            let mut writer = brotli::CompressorWriter::new(&mut compressed, 4096, 5, 22);
            writer.write_all(data).unwrap();
        }
        compressed
    }

    fn digest(data: &[u8]) -> String {
        format!("{:x}", md5::compute(data))
    }

    #[test]
    fn valid_exact_limit() {
        assert_eq!(decode_checked(&fixture(DATA), digest(DATA).as_bytes(), DATA.len()).unwrap(), DATA);
    }
    #[test]
    fn invalid_stream() {
        assert!(decode_checked(b"not a compressed stream", digest(DATA).as_bytes(), 128).is_err());
    }
    #[test]
    fn truncated_stream() {
        let data = fixture(DATA);
        assert!(decode_checked(&data[..data.len()/2], digest(DATA).as_bytes(), 128).is_err());
    }
    #[test]
    fn decoded_limit() {
        assert!(decode_checked(&fixture(DATA), digest(DATA).as_bytes(), DATA.len()-1).is_err());
    }
    #[test]
    fn same_size_wrong_checksum() {
        assert!(decode_checked(&fixture(DATA), digest(&vec![b'x';DATA.len()]).as_bytes(), 128).is_err());
    }
    #[test]
    fn malformed_checksum() {
        assert!(decode_checked(&fixture(DATA), b"invalid", 128).is_err());
    }
    #[test]
    fn invalid_limits() {
        let data = fixture(DATA);
        let md5 = digest(DATA);
        assert!(decode_checked(&data, md5.as_bytes(), 0).is_err());
        assert!(decode_checked(&data, md5.as_bytes(), MAX_ENTRY_BYTES+1).is_err());
    }
}
