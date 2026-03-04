use anchor_lang::prelude::*;

#[error_code]
pub enum EclipxError {
    #[msg("Stealth mode is already active")]
    AlreadyActive,

    #[msg("Stealth mode is not active")]
    StealthModeInactive,

    #[msg("Invalid ZK proof hash")]
    InvalidProofHash,

    #[msg("Relay count exceeds maximum")]
    RelayCountExceeded,

    #[msg("Obfuscation level out of range")]
    InvalidObfuscationLevel,

    #[msg("Transaction record limit reached")]
    TransactionLimitReached,

    #[msg("Unauthorized access")]
    Unauthorized,
}

// touch: 10afec88

// touch: 1fb50d36

// touch: 0b79ef56

// touch: 03427184

// touch: b942e9b7

// touch: 598e3ffe

// touch: f18fe369
