//! F A Support G4 candidate: per-connection local approval, bound to scope.
//! No password, cached session or trusted device can set this state.
#[derive(Default)]
pub(crate) struct LocalApproval {
    pending: Option<[u8; 32]>,
    granted: bool,
}

impl LocalApproval {
    pub(crate) fn offer(&mut self, scope: [u8; 32]) -> bool {
        match self.pending {
            None => {
                self.pending = Some(scope);
                true
            }
            Some(previous) => previous == scope,
        }
    }

    pub(crate) fn grant(&mut self, scope: Option<[u8; 32]>) -> bool {
        if scope.is_some() && self.pending == scope && !self.granted {
            self.granted = true;
            true
        } else {
            false
        }
    }

    pub(crate) fn consume(&mut self, scope: Option<[u8; 32]>) -> bool {
        if self.granted && scope.is_some() && self.pending == scope {
            self.granted = false;
            self.pending = None;
            true
        } else {
            false
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const A: [u8; 32] = [1; 32];
    const B: [u8; 32] = [2; 32];

    #[test]
    fn no_request_cannot_authorize() {
        let mut s = LocalApproval::default();
        assert!(!s.grant(Some(A)));
        assert!(!s.consume(Some(A)));
    }
    #[test]
    fn request_alone_is_insufficient() {
        let mut s = LocalApproval::default();
        assert!(s.offer(A));
        assert!(!s.consume(Some(A)));
    }
    #[test]
    fn approval_is_one_use() {
        let mut s = LocalApproval::default();
        assert!(s.offer(A));
        assert!(s.grant(Some(A)));
        assert!(!s.grant(Some(A)));
        assert!(s.consume(Some(A)));
        assert!(!s.consume(Some(A)));
    }
    #[test]
    fn different_scope_is_rejected() {
        let mut s = LocalApproval::default();
        assert!(s.offer(A));
        assert!(!s.offer(B));
        assert!(!s.grant(Some(B)));
        assert!(s.grant(Some(A)));
        assert!(!s.consume(Some(B)));
    }
    #[test]
    fn another_connection_never_inherits_approval() {
        let mut first = LocalApproval::default();
        let mut second = LocalApproval::default();
        assert!(first.offer(A));
        assert!(first.grant(Some(A)));
        assert!(second.offer(A));
        assert!(!second.consume(Some(A)));
    }
}
