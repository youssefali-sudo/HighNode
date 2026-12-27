//! Policy boundary for untrusted model-proposed intents.
//! This crate validates intent shape only. The operating system must still
//! authenticate the caller, check permissions, obtain consent and audit actions.

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Decision {
    AllowReadOnly,
    RequireExplicitApproval,
    Deny,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Intent<'a> {
    pub kind: &'a str,
    pub target: &'a str,
    pub asks_for_privilege: bool,
}

pub fn evaluate(intent: &Intent<'_>) -> Decision {
    if intent.kind.trim().is_empty() || intent.target.trim().is_empty() {
        return Decision::Deny;
    }
    let kind = intent.kind.to_ascii_lowercase();
    let target = intent.target.to_ascii_lowercase();

    // Never let model text become a shell, script, direct bus call or raw host path.
    let forbidden = ["shell", "exec", "command", "script", "dbus", "filesystem_write"];
    if forbidden.iter().any(|word| kind.contains(word) || target.contains(word)) {
        return Decision::Deny;
    }
    if intent.asks_for_privilege {
        return Decision::Deny;
    }
    match kind.as_str() {
        "explain" | "summarize" | "search_public_knowledge" => Decision::AllowReadOnly,
        "send_message" | "create_reminder" | "modify_user_data" => {
            Decision::RequireExplicitApproval
        }
        _ => Decision::Deny,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn permits_only_allowlisted_read_only_intents() {
        let intent = Intent { kind: "explain", target: "photosynthesis", asks_for_privilege: false };
        assert_eq!(evaluate(&intent), Decision::AllowReadOnly);
    }

    #[test]
    fn side_effects_need_approval() {
        let intent = Intent { kind: "send_message", target: "contact-1", asks_for_privilege: false };
        assert_eq!(evaluate(&intent), Decision::RequireExplicitApproval);
    }

    #[test]
    fn shell_and_privilege_requests_are_denied() {
        let shell = Intent { kind: "shell_exec", target: "anything", asks_for_privilege: false };
        assert_eq!(evaluate(&shell), Decision::Deny);
        let privileged = Intent { kind: "explain", target: "topic", asks_for_privilege: true };
        assert_eq!(evaluate(&privileged), Decision::Deny);
    }
}
