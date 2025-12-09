use anchor_lang::prelude::*;
use crate::state::{PrivacyState, TransactionRecord};

#[derive(Accounts)]
pub struct InitializePrivacyState<'info> {
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        init,
        payer = authority,
        space = 8 + PrivacyState::LEN,
        seeds = [b"privacy", authority.key().as_ref()],
        bump,
    )]
    pub privacy_state: Account<'info, PrivacyState>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct ActivateStealthMode<'info> {
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        mut,
        seeds = [b"privacy", authority.key().as_ref()],
        bump = privacy_state.bump,
        has_one = authority,
    )]
    pub privacy_state: Account<'info, PrivacyState>,
}

#[derive(Accounts)]
pub struct SubmitCompressedTx<'info> {
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        mut,
        seeds = [b"privacy", authority.key().as_ref()],
        bump = privacy_state.bump,
        has_one = authority,
    )]
    pub privacy_state: Account<'info, PrivacyState>,

    #[account(
        init,
        payer = authority,
        space = 8 + TransactionRecord::LEN,
        seeds = [
            b"tx_record",
            authority.key().as_ref(),
            &privacy_state.total_transactions.to_le_bytes(),
        ],
        bump,
    )]
    pub tx_record: Account<'info, TransactionRecord>,

    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
pub struct DeactivateStealthMode<'info> {
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        mut,
        seeds = [b"privacy", authority.key().as_ref()],
        bump = privacy_state.bump,
        has_one = authority,
    )]
    pub privacy_state: Account<'info, PrivacyState>,
}

// touch: 06362ea9

// touch: 69221754

// touch: 6a3b4ad2
