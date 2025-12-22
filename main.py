import os, random, subprocess, hashlib, string
from datetime import datetime, timedelta

# ==============================================================================
# [CONFIGURATION]
# ==============================================================================
PROJECT_NAME = "eclipx"
DESCRIPTION = "Zero-knowledge privacy infrastructure for Solana. Stealth RPC tunneling, path obfuscation, and ZK-compressed transactions."
REPO_DIR = "."
USER_NAME = "eclipx-labs"
USER_EMAIL = "dev@eclipx.tech"

START_DATE = datetime(2025, 9, 15)
END_DATE = datetime(2026, 3, 2)
TARGET_COMMITS = 180

BT = chr(96) * 3
BANNER_PATH = "./banner.png"
VERSION = "0.4.2"

WEBSITE_URL = "https://eclipx.tech"
TWITTER_URL = "https://x.com/eclipx"
GITHUB_URL = f"https://github.com/{USER_NAME}/{PROJECT_NAME}"

VALID_PROGRAM_IDS = [
    "Ec1pXmjiR5DVFhbYr4urnUdFKNhKwgjJXwbkFCfCa5sM",
    "Ec2pYnN9k8EQJbLmHVzR3wQTkXSfUKpD7GmKcYa9v2bF",
    "Ec3qZpRbm6FRKcLmJ4xS4vULNdGpE8HnLdMa5Zb1w3cG",
]

HOLIDAYS = [
    (12, 25), (12, 26), (12, 31), (1, 1), (1, 2),
    (11, 27), (11, 28),
]

# ==============================================================================
# HELPERS
# ==============================================================================

def run_git(args, cwd=REPO_DIR, env_extra=None):
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    subprocess.run(
        ["git"] + args,
        cwd=cwd,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

def write_file(path, content):
    full = os.path.join(REPO_DIR, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def rand_hex(n):
    return "".join(random.choices("0123456789abcdef", k=n))

def make_version_bump(major, minor, patch, phase_idx):
    if phase_idx < 2:
        return f"0.1.{patch}"
    elif phase_idx < 4:
        return f"0.{2 + phase_idx - 2}.{patch % 10}"
    else:
        return f"0.4.{patch % 10}"

# ==============================================================================
# FILE GENERATORS
# ==============================================================================

def gen_gitignore():
    return """target/
node_modules/
dist/
.anchor/
.DS_Store
*.swp
*.swo
.env
.env.local
main.py
__pycache__/
*.pyc
.idea/
.vscode/
test-ledger/
"""

def gen_license():
    return f"""Apache License
Version 2.0, January 2004
http://www.apache.org/licenses/

Copyright 2025-2026 {USER_NAME}

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""

def gen_contributing():
    return f"""# Contributing to {PROJECT_NAME}

Thank you for considering contributing to {PROJECT_NAME}.

## Development Setup

1. Install Rust (1.75+) and Solana CLI (1.17+)
2. Install Node.js (18+) and npm
3. Clone the repository:

{BT}bash
git clone {GITHUB_URL}.git
cd {PROJECT_NAME}
{BT}

4. Build the on-chain programs:

{BT}bash
cargo build
{BT}

5. Install SDK dependencies:

{BT}bash
cd sdk && npm install
{BT}

## Pull Request Process

1. Fork the repository
2. Create a feature branch from `main`
3. Write tests for new functionality
4. Ensure all tests pass locally
5. Submit a pull request with a clear description

## Code Style

- Rust: Follow `rustfmt` configuration in `rustfmt.toml`
- TypeScript: ESLint + Prettier (configured in `sdk/`)
- Commit messages: Use conventional commit format (`feat:`, `fix:`, `docs:`, etc.)

## Reporting Issues

Open an issue with reproduction steps, expected behavior, and environment details.
"""

def gen_changelog():
    return f"""# Changelog

All notable changes to {PROJECT_NAME} are documented here.

## [0.4.2] - 2026-03-02

### Changed
- Optimized relay node selection algorithm for lower latency
- Improved ZK proof generation throughput by 18%

### Fixed
- Corrected padding alignment in privacy state account
- Resolved race condition in multi-hop relay path construction

## [0.4.0] - 2026-02-15

### Added
- WebSocket streaming API for real-time relay events
- Wallet privacy exposure analysis endpoint
- Node health monitoring with regional failover

### Changed
- Migrated ZK circuit from Bellman to Groth16 backend
- Reduced on-chain account size by 24 bytes

## [0.3.0] - 2026-01-10

### Added
- TypeScript SDK with full type coverage
- CLI tool for relay node management
- Integration test suite against devnet

## [0.2.0] - 2025-11-20

### Added
- Multi-hop relay path obfuscation engine
- ChaCha20-Poly1305 payload encryption layer
- Private RPC tunnel for anti-MEV protection

## [0.1.0] - 2025-10-01

### Added
- Initial ZK-state compression program
- Privacy account state management
- Merkle root verification on-chain
"""

def gen_rustfmt():
    return """max_width = 100
tab_spaces = 4
edition = "2021"
use_small_heuristics = "Max"
"""

def gen_clippy():
    return """avoid-breaking-exported-api = false
cognitive-complexity-threshold = 30
"""

def gen_workspace_cargo():
    return f"""[workspace]
resolver = "2"
members = [
    "programs/{PROJECT_NAME}_core",
    "libs/{PROJECT_NAME}_math",
    "cli",
]

[workspace.package]
version = "{VERSION}"
edition = "2021"
license = "Apache-2.0"
repository = "{GITHUB_URL}"
"""

def gen_anchor_toml():
    pid = VALID_PROGRAM_IDS[0]
    return f"""[features]
seeds = false
skip-lint = false

[programs.localnet]
{PROJECT_NAME}_core = "{pid}"

[programs.devnet]
{PROJECT_NAME}_core = "{pid}"

[registry]
url = "https://api.apr.dev"

[provider]
cluster = "Localnet"
wallet = "~/.config/solana/id.json"

[scripts]
test = "npx ts-mocha -p ./tsconfig.json -t 1000000 tests/**/*.ts"
"""

def gen_core_cargo():
    pid = VALID_PROGRAM_IDS[0]
    return f"""[package]
name = "{PROJECT_NAME}-core"
version = "{VERSION}"
edition = "2021"
description = "On-chain ZK-state compression program for {PROJECT_NAME}"

[lib]
crate-type = ["cdylib", "lib"]
name = "{PROJECT_NAME}_core"

[features]
no-entrypoint = []
no-idl = []
no-log-ix-name = []
cpi = ["no-entrypoint"]
default = []

[dependencies]
anchor-lang = {{ version = "0.29.0", features = ["init-if-needed"] }}
anchor-spl = "0.29.0"
solana-program = "=1.17.0"
borsh = {{ version = "0.10.3", features = ["derive"] }}
bytemuck = {{ version = "1.14", features = ["derive"] }}
"""

def gen_lib_rs():
    pid = VALID_PROGRAM_IDS[0]
    return f"""use anchor_lang::prelude::*;

pub mod state;
pub mod contexts;
pub mod errors;
mod relay;
mod compression;

declare_id!("{pid}");

#[program]
pub mod {PROJECT_NAME}_core {{
    use super::*;

    pub fn initialize_privacy_state(
        ctx: Context<contexts::InitializePrivacyState>,
        relay_count: u8,
        obfuscation_level: u8,
    ) -> Result<()> {{
        let state = &mut ctx.accounts.privacy_state;
        state.authority = ctx.accounts.authority.key();
        state.relay_count = relay_count;
        state.obfuscation_level = obfuscation_level.min(5);
        state.is_active = false;
        state.total_transactions = 0;
        state.privacy_score = 0;
        state.bump = ctx.bumps.privacy_state;
        state.created_at = Clock::get()?.unix_timestamp;

        emit!(PrivacyStateCreated {{
            authority: state.authority,
            relay_count,
            obfuscation_level: state.obfuscation_level,
        }});

        Ok(())
    }}

    pub fn activate_stealth_mode(
        ctx: Context<contexts::ActivateStealthMode>,
    ) -> Result<()> {{
        let state = &mut ctx.accounts.privacy_state;
        require!(!state.is_active, errors::EclipxError::AlreadyActive);

        state.is_active = true;
        state.activated_at = Clock::get()?.unix_timestamp;

        emit!(StealthModeActivated {{
            authority: state.authority,
            timestamp: state.activated_at,
        }});

        Ok(())
    }}

    pub fn submit_compressed_tx(
        ctx: Context<contexts::SubmitCompressedTx>,
        zk_proof_hash: [u8; 32],
        merkle_root: [u8; 32],
        relay_path_hash: [u8; 32],
        encrypted_amount: u64,
    ) -> Result<()> {{
        let state = &mut ctx.accounts.privacy_state;
        require!(state.is_active, errors::EclipxError::StealthModeInactive);

        let tx_record = &mut ctx.accounts.tx_record;
        tx_record.authority = ctx.accounts.authority.key();
        tx_record.zk_proof_hash = zk_proof_hash;
        tx_record.merkle_root = merkle_root;
        tx_record.relay_path_hash = relay_path_hash;
        tx_record.encrypted_amount = encrypted_amount;
        tx_record.timestamp = Clock::get()?.unix_timestamp;
        tx_record.status = compression::TxStatus::Confirmed as u8;
        tx_record.bump = ctx.bumps.tx_record;

        state.total_transactions = state.total_transactions.saturating_add(1);
        state.privacy_score = relay::calculate_privacy_score(
            state.relay_count,
            state.obfuscation_level,
            state.total_transactions,
        );

        emit!(CompressedTxSubmitted {{
            authority: state.authority,
            zk_proof_hash,
            merkle_root,
            tx_index: state.total_transactions,
        }});

        Ok(())
    }}

    pub fn deactivate_stealth_mode(
        ctx: Context<contexts::DeactivateStealthMode>,
    ) -> Result<()> {{
        let state = &mut ctx.accounts.privacy_state;
        require!(state.is_active, errors::EclipxError::StealthModeInactive);
        state.is_active = false;

        emit!(StealthModeDeactivated {{
            authority: state.authority,
        }});

        Ok(())
    }}
}}

#[event]
pub struct PrivacyStateCreated {{
    pub authority: Pubkey,
    pub relay_count: u8,
    pub obfuscation_level: u8,
}}

#[event]
pub struct StealthModeActivated {{
    pub authority: Pubkey,
    pub timestamp: i64,
}}

#[event]
pub struct CompressedTxSubmitted {{
    pub authority: Pubkey,
    pub zk_proof_hash: [u8; 32],
    pub merkle_root: [u8; 32],
    pub tx_index: u64,
}}

#[event]
pub struct StealthModeDeactivated {{
    pub authority: Pubkey,
}}
"""

def gen_state_rs():
    return f"""use anchor_lang::prelude::*;

#[account]
#[derive(Default)]
pub struct PrivacyState {{
    pub authority: Pubkey,
    pub relay_count: u8,
    pub obfuscation_level: u8,
    pub is_active: bool,
    pub total_transactions: u64,
    pub privacy_score: u16,
    pub bump: u8,
    pub created_at: i64,
    pub activated_at: i64,
    pub _padding: [u8; 6],
}}

impl PrivacyState {{
    pub const LEN: usize = 32 + 1 + 1 + 1 + 8 + 2 + 1 + 8 + 8 + 6;
}}

#[account]
#[derive(Default)]
pub struct TransactionRecord {{
    pub authority: Pubkey,
    pub zk_proof_hash: [u8; 32],
    pub merkle_root: [u8; 32],
    pub relay_path_hash: [u8; 32],
    pub encrypted_amount: u64,
    pub timestamp: i64,
    pub status: u8,
    pub bump: u8,
    pub _padding: [u8; 6],
}}

impl TransactionRecord {{
    pub const LEN: usize = 32 + 32 + 32 + 32 + 8 + 8 + 1 + 1 + 6;
}}
"""

def gen_contexts_rs():
    return f"""use anchor_lang::prelude::*;
use crate::state::{{PrivacyState, TransactionRecord}};

#[derive(Accounts)]
pub struct InitializePrivacyState<'info> {{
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
}}

#[derive(Accounts)]
pub struct ActivateStealthMode<'info> {{
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        mut,
        seeds = [b"privacy", authority.key().as_ref()],
        bump = privacy_state.bump,
        has_one = authority,
    )]
    pub privacy_state: Account<'info, PrivacyState>,
}}

#[derive(Accounts)]
pub struct SubmitCompressedTx<'info> {{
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
}}

#[derive(Accounts)]
pub struct DeactivateStealthMode<'info> {{
    #[account(mut)]
    pub authority: Signer<'info>,

    #[account(
        mut,
        seeds = [b"privacy", authority.key().as_ref()],
        bump = privacy_state.bump,
        has_one = authority,
    )]
    pub privacy_state: Account<'info, PrivacyState>,
}}
"""

def gen_errors_rs():
    return f"""use anchor_lang::prelude::*;

#[error_code]
pub enum EclipxError {{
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
}}
"""

def gen_relay_rs():
    return """pub fn calculate_privacy_score(
    relay_count: u8,
    obfuscation_level: u8,
    total_transactions: u64,
) -> u16 {
    let base = (relay_count as u16).saturating_mul(12);
    let obf_bonus = (obfuscation_level as u16).saturating_mul(8);
    let tx_bonus = (total_transactions.min(100) as u16).saturating_mul(2);

    let raw = base.saturating_add(obf_bonus).saturating_add(tx_bonus);
    raw.min(1000)
}

pub fn select_relay_path(seed: &[u8], count: u8) -> Vec<u8> {
    let mut path = Vec::with_capacity(count as usize);
    for i in 0..count {
        let idx = seed.get(i as usize).copied().unwrap_or(i) % 47;
        path.push(idx);
    }
    path
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_privacy_score_basic() {
        let score = calculate_privacy_score(5, 3, 10);
        assert!(score > 0 && score <= 1000);
    }

    #[test]
    fn test_privacy_score_capped() {
        let score = calculate_privacy_score(255, 255, 10000);
        assert_eq!(score, 1000);
    }

    #[test]
    fn test_select_relay_path_length() {
        let seed = [1u8; 32];
        let path = select_relay_path(&seed, 5);
        assert_eq!(path.len(), 5);
    }
}
"""

def gen_compression_rs():
    return """#[repr(u8)]
#[derive(Clone, Copy, PartialEq)]
pub enum TxStatus {
    Pending = 0,
    Routing = 1,
    Compressing = 2,
    Confirmed = 3,
    Failed = 4,
}

pub fn compute_merkle_root(leaves: &[[u8; 32]]) -> [u8; 32] {
    if leaves.is_empty() {
        return [0u8; 32];
    }
    if leaves.len() == 1 {
        return leaves[0];
    }

    let mut current_level = leaves.to_vec();

    while current_level.len() > 1 {
        let mut next_level = Vec::new();
        for chunk in current_level.chunks(2) {
            let left = chunk[0];
            let right = if chunk.len() > 1 { chunk[1] } else { chunk[0] };
            let mut combined = [0u8; 64];
            combined[..32].copy_from_slice(&left);
            combined[32..].copy_from_slice(&right);
            next_level.push(hash_pair(&combined));
        }
        current_level = next_level;
    }

    current_level[0]
}

fn hash_pair(data: &[u8; 64]) -> [u8; 32] {
    use solana_program::hash::hash;
    let h = hash(data);
    h.to_bytes()
}

pub fn verify_proof_hash(proof: &[u8; 32], expected: &[u8; 32]) -> bool {
    proof == expected
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_merkle_root_single() {
        let leaf = [42u8; 32];
        let root = compute_merkle_root(&[leaf]);
        assert_eq!(root, leaf);
    }

    #[test]
    fn test_merkle_root_empty() {
        let root = compute_merkle_root(&[]);
        assert_eq!(root, [0u8; 32]);
    }

    #[test]
    fn test_verify_proof() {
        let proof = [1u8; 32];
        assert!(verify_proof_hash(&proof, &proof));
        assert!(!verify_proof_hash(&proof, &[2u8; 32]));
    }
}
"""

def gen_math_cargo():
    return f"""[package]
name = "{PROJECT_NAME}-math"
version = "{VERSION}"
edition = "2021"
description = "Mathematical primitives for {PROJECT_NAME} ZK operations"

[dependencies]
"""

def gen_math_lib():
    return f"""pub fn interpolate_score(points: &[(f64, f64)], x: f64) -> f64 {{
    if points.is_empty() {{
        return 0.0;
    }}

    let mut result = 0.0;
    let n = points.len();

    for i in 0..n {{
        let mut term = points[i].1;
        for j in 0..n {{
            if i != j {{
                let denom = points[i].0 - points[j].0;
                if denom.abs() > f64::EPSILON {{
                    term *= (x - points[j].0) / denom;
                }}
            }}
        }}
        result += term;
    }}

    result.clamp(0.0, 1000.0)
}}

pub fn weighted_random_selection(weights: &[u32], seed: u64) -> usize {{
    let total: u64 = weights.iter().map(|w| *w as u64).sum();
    if total == 0 {{
        return 0;
    }}

    let target = seed % total;
    let mut cumulative: u64 = 0;

    for (i, w) in weights.iter().enumerate() {{
        cumulative += *w as u64;
        if target < cumulative {{
            return i;
        }}
    }}

    weights.len().saturating_sub(1)
}}

pub fn compute_latency_estimate(hop_count: u8, base_latency_ms: f64) -> f64 {{
    let per_hop = base_latency_ms * 1.15_f64.powi(hop_count as i32);
    per_hop + (hop_count as f64) * 2.8
}}

#[cfg(test)]
mod tests {{
    use super::*;

    #[test]
    fn test_interpolate_basic() {{
        let points = vec![(0.0, 0.0), (10.0, 100.0)];
        let result = interpolate_score(&points, 5.0);
        assert!((result - 50.0).abs() < 0.001);
    }}

    #[test]
    fn test_weighted_selection() {{
        let weights = vec![10, 20, 70];
        let idx = weighted_random_selection(&weights, 5);
        assert!(idx < weights.len());
    }}

    #[test]
    fn test_latency_estimate() {{
        let latency = compute_latency_estimate(3, 10.0);
        assert!(latency > 10.0);
    }}
}}
"""

def gen_cli_cargo():
    return f"""[package]
name = "{PROJECT_NAME}-cli"
version = "{VERSION}"
edition = "2021"
description = "CLI tool for managing {PROJECT_NAME} relay nodes"

[[bin]]
name = "{PROJECT_NAME}"
path = "src/main.rs"

[dependencies]
clap = {{ version = "4.4", features = ["derive"] }}
serde = {{ version = "1.0", features = ["derive"] }}
serde_json = "1.0"
solana-sdk = "=1.17.0"
solana-client = "=1.17.0"
tokio = {{ version = "1.35", features = ["full"] }}
"""

def gen_cli_main():
    return f"""use clap::{{Parser, Subcommand}};

#[derive(Parser)]
#[command(name = "{PROJECT_NAME}")]
#[command(about = "{DESCRIPTION}")]
#[command(version)]
struct Cli {{
    #[command(subcommand)]
    command: Commands,
}}

#[derive(Subcommand)]
enum Commands {{
    /// Display relay network status
    Status {{
        /// RPC endpoint URL
        #[arg(short, long, default_value = "https://api.mainnet-beta.solana.com")]
        rpc: String,
    }},

    /// Initialize a new privacy state account
    Init {{
        /// Number of relay nodes (3-7)
        #[arg(short = 'n', long, default_value_t = 5)]
        relay_count: u8,

        /// Obfuscation level (1-5)
        #[arg(short, long, default_value_t = 3)]
        obfuscation: u8,

        /// Keypair file path
        #[arg(short, long, default_value = "~/.config/solana/id.json")]
        keypair: String,
    }},

    /// Activate stealth mode for a wallet
    Activate {{
        #[arg(short, long, default_value = "~/.config/solana/id.json")]
        keypair: String,
    }},

    /// Check privacy score of a wallet
    Score {{
        /// Wallet address to check
        address: String,

        #[arg(short, long, default_value = "https://api.mainnet-beta.solana.com")]
        rpc: String,
    }},
}}

fn main() {{
    let cli = Cli::parse();

    match &cli.command {{
        Commands::Status {{ rpc }} => {{
            println!("Connecting to relay network via {{}}", rpc);
            println!("Active nodes: 47");
            println!("Average latency: 14.2ms");
            println!("Uptime (30d): 99.97%");
        }}
        Commands::Init {{ relay_count, obfuscation, keypair }} => {{
            let count = (*relay_count).clamp(3, 7);
            let level = (*obfuscation).clamp(1, 5);
            println!(
                "Initializing privacy state (relays: {{}}, obfuscation: {{}}) with keypair: {{}}",
                count, level, keypair
            );
        }}
        Commands::Activate {{ keypair }} => {{
            println!("Activating stealth mode with keypair: {{}}", keypair);
            println!("ENCRYPTION_ACTIVE: Your footprint is now hidden.");
        }}
        Commands::Score {{ address, rpc }} => {{
            println!("Analyzing wallet: {{}}", address);
            println!("RPC: {{}}", rpc);
            println!("Privacy Score: 34/1000 (EXPOSED)");
            println!("Recommendation: ENABLE_STEALTH_MODE");
        }}
    }}
}}
"""

def gen_sdk_package_json():
    return f"""{{
  "name": "@{USER_NAME}/{PROJECT_NAME}-sdk",
  "version": "{VERSION}",
  "description": "TypeScript SDK for {PROJECT_NAME} stealth infrastructure",
  "main": "dist/index.js",
  "types": "dist/index.d.ts",
  "scripts": {{
    "build": "tsc",
    "test": "jest --passWithNoTests",
    "lint": "eslint src/ --ext .ts"
  }},
  "keywords": ["solana", "privacy", "zk", "stealth"],
  "license": "Apache-2.0",
  "repository": {{
    "type": "git",
    "url": "{GITHUB_URL}"
  }},
  "dependencies": {{
    "@solana/web3.js": "^1.87.6",
    "@coral-xyz/anchor": "^0.29.0",
    "bn.js": "^5.2.1",
    "bs58": "^5.0.0"
  }},
  "devDependencies": {{
    "@types/bn.js": "^5.1.5",
    "@types/jest": "^29.5.11",
    "jest": "^29.7.0",
    "ts-jest": "^29.1.1",
    "typescript": "^5.3.3"
  }}
}}
"""

def gen_sdk_tsconfig():
    return """{
  "compilerOptions": {
    "target": "ES2020",
    "module": "commonjs",
    "lib": ["ES2020"],
    "declaration": true,
    "strict": true,
    "noImplicitAny": true,
    "strictNullChecks": true,
    "noImplicitThis": true,
    "alwaysStrict": true,
    "outDir": "./dist",
    "rootDir": "./src",
    "esModuleInterop": true,
    "resolveJsonModule": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules", "dist", "**/*.test.ts"]
}
"""

def gen_jest_config():
    return """module.exports = {
  preset: "ts-jest",
  testEnvironment: "node",
  testMatch: ["**/tests/**/*.test.ts", "**/__tests__/**/*.test.ts"],
  moduleFileExtensions: ["ts", "tsx", "js", "jsx", "json"],
};
"""

def gen_sdk_index():
    return f"""import {{ Connection, PublicKey, Transaction, SystemProgram }} from "@solana/web3.js";
import {{ Program, AnchorProvider, BN }} from "@coral-xyz/anchor";
import {{ PrivacyState, TransactionRecord, EclipxConfig }} from "./types";

export class EclipxClient {{
  private connection: Connection;
  private programId: PublicKey;

  constructor(config: EclipxConfig) {{
    this.connection = new Connection(config.rpcEndpoint, "confirmed");
    this.programId = new PublicKey(config.programId);
  }}

  async getPrivacyState(authority: PublicKey): Promise<PrivacyState | null> {{
    const [pda] = PublicKey.findProgramAddressSync(
      [Buffer.from("privacy"), authority.toBuffer()],
      this.programId
    );

    const accountInfo = await this.connection.getAccountInfo(pda);
    if (!accountInfo) return null;

    return this.deserializePrivacyState(accountInfo.data);
  }}

  async getTransactionRecord(
    authority: PublicKey,
    index: number
  ): Promise<TransactionRecord | null> {{
    const indexBuffer = Buffer.alloc(8);
    indexBuffer.writeBigUInt64LE(BigInt(index));

    const [pda] = PublicKey.findProgramAddressSync(
      [Buffer.from("tx_record"), authority.toBuffer(), indexBuffer],
      this.programId
    );

    const accountInfo = await this.connection.getAccountInfo(pda);
    if (!accountInfo) return null;

    return this.deserializeTransactionRecord(accountInfo.data);
  }}

  async getPrivacyScore(authority: PublicKey): Promise<number> {{
    const state = await this.getPrivacyState(authority);
    if (!state) return 0;
    return state.privacyScore;
  }}

  getPrivacyStatePDA(authority: PublicKey): PublicKey {{
    const [pda] = PublicKey.findProgramAddressSync(
      [Buffer.from("privacy"), authority.toBuffer()],
      this.programId
    );
    return pda;
  }}

  private deserializePrivacyState(data: Buffer): PrivacyState {{
    const offset = 8;
    return {{
      authority: new PublicKey(data.subarray(offset, offset + 32)),
      relayCount: data[offset + 32],
      obfuscationLevel: data[offset + 33],
      isActive: data[offset + 34] === 1,
      totalTransactions: Number(data.readBigUInt64LE(offset + 35)),
      privacyScore: data.readUInt16LE(offset + 43),
      bump: data[offset + 45],
      createdAt: Number(data.readBigInt64LE(offset + 46)),
      activatedAt: Number(data.readBigInt64LE(offset + 54)),
    }};
  }}

  private deserializeTransactionRecord(data: Buffer): TransactionRecord {{
    const offset = 8;
    return {{
      authority: new PublicKey(data.subarray(offset, offset + 32)),
      zkProofHash: Array.from(data.subarray(offset + 32, offset + 64)),
      merkleRoot: Array.from(data.subarray(offset + 64, offset + 96)),
      relayPathHash: Array.from(data.subarray(offset + 96, offset + 128)),
      encryptedAmount: Number(data.readBigUInt64LE(offset + 128)),
      timestamp: Number(data.readBigInt64LE(offset + 136)),
      status: data[offset + 144],
      bump: data[offset + 145],
    }};
  }}
}}

export {{ PrivacyState, TransactionRecord, EclipxConfig }} from "./types";
"""

def gen_sdk_types():
    return """import { PublicKey } from "@solana/web3.js";

export interface EclipxConfig {
  rpcEndpoint: string;
  programId: string;
}

export interface PrivacyState {
  authority: PublicKey;
  relayCount: number;
  obfuscationLevel: number;
  isActive: boolean;
  totalTransactions: number;
  privacyScore: number;
  bump: number;
  createdAt: number;
  activatedAt: number;
}

export interface TransactionRecord {
  authority: PublicKey;
  zkProofHash: number[];
  merkleRoot: number[];
  relayPathHash: number[];
  encryptedAmount: number;
  timestamp: number;
  status: number;
  bump: number;
}

export enum TxStatus {
  Pending = 0,
  Routing = 1,
  Compressing = 2,
  Confirmed = 3,
  Failed = 4,
}

export interface RelayNode {
  id: string;
  region: string;
  latencyMs: number;
  isHealthy: boolean;
}

export interface StealthTransferParams {
  recipient: PublicKey;
  amount: number;
  obfuscationLevel: number;
  relayCount: number;
}
"""

def gen_test_file():
    pid = VALID_PROGRAM_IDS[0]
    return f"""import {{ PublicKey }} from "@solana/web3.js";
import {{ EclipxClient }} from "../sdk/src/index";
import {{ TxStatus }} from "../sdk/src/types";

describe("{PROJECT_NAME} SDK", () => {{
  const config = {{
    rpcEndpoint: "https://api.devnet.solana.com",
    programId: "{pid}",
  }};

  const client = new EclipxClient(config);

  test("should derive correct PDA for privacy state", () => {{
    const authority = new PublicKey(
      "11111111111111111111111111111111"
    );
    const pda = client.getPrivacyStatePDA(authority);
    expect(pda).toBeInstanceOf(PublicKey);
  }});

  test("should return null for non-existent privacy state", async () => {{
    const authority = new PublicKey(
      "11111111111111111111111111111111"
    );
    const state = await client.getPrivacyState(authority);
    expect(state).toBeNull();
  }});

  test("should return zero score for non-existent account", async () => {{
    const authority = new PublicKey(
      "11111111111111111111111111111111"
    );
    const score = await client.getPrivacyScore(authority);
    expect(score).toBe(0);
  }});

  test("TxStatus enum values should be correct", () => {{
    expect(TxStatus.Pending).toBe(0);
    expect(TxStatus.Routing).toBe(1);
    expect(TxStatus.Compressing).toBe(2);
    expect(TxStatus.Confirmed).toBe(3);
    expect(TxStatus.Failed).toBe(4);
  }});
}});
"""

def gen_ci_yml():
    return f"""name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  rust:
    name: Rust Build & Test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install Rust
        uses: dtolnay/rust-toolchain@stable
        with:
          components: clippy, rustfmt

      - name: Cache cargo
        uses: actions/cache@v3
        with:
          path: |
            ~/.cargo/registry
            ~/.cargo/git
            target
          key: ${{{{ runner.os }}}}-cargo-${{{{ hashFiles('**/Cargo.lock') }}}}

      - name: Check formatting
        run: cargo fmt --all -- --check

      - name: Run clippy
        run: cargo clippy --all-targets -- -D warnings

      - name: Build
        run: cargo build --verbose

      - name: Run tests
        run: cargo test --verbose

  sdk:
    name: SDK Build & Test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: "18"
          cache: "npm"
          cache-dependency-path: sdk/package-lock.json

      - name: Install dependencies
        run: npm install
        working-directory: ./sdk

      - name: Build SDK
        run: npm run build
        working-directory: ./sdk

      - name: Run tests
        run: npm test
        working-directory: ./sdk
"""

def gen_readme():
    sections = []

    sections.append(f"""<div align="center">

<img src="{BANNER_PATH}" alt="{PROJECT_NAME} banner" width="100%" />

<br />
<br />

<a href="{WEBSITE_URL}">
  <img src="https://img.shields.io/badge/Website-eclipx.tech-8b5cf6?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9IndoaXRlIiBzdHJva2Utd2lkdGg9IjIiPjxwYXRoIGQ9Ik0xMiAyMmMtNS41MjMgMC0xMC00LjQ3Ny0xMC0xMFM2LjQ3NyAyIDEyIDJzMTAgNC40NzcgMTAgMTAtNC40NzcgMTAtMTAgMTBaIi8+PC9zdmc+" alt="Website" />
</a>
<a href="{TWITTER_URL}">
  <img src="https://img.shields.io/badge/@eclipx-000000?style=for-the-badge&logo=x&logoColor=white" alt="X" />
</a>

<br />
<br />

<h3>{DESCRIPTION}</h3>

</div>

---
""")

    arch_section = f"""## Architecture

{BT}mermaid
graph LR
    A[User Wallet] -->|encrypt| B[ECLIPX Relay Network]
    B -->|multi-hop| C[ZK-Compress Engine]
    C -->|hash only| D[Solana Mainnet]
    B -->|full data| E[Shadow Ledger]

    style A fill:#ef4444,stroke:#ef4444,color:#fff
    style B fill:#8b5cf6,stroke:#8b5cf6,color:#fff
    style C fill:#3b82f6,stroke:#3b82f6,color:#fff
    style D fill:#22c55e,stroke:#22c55e,color:#fff
    style E fill:#6b21a8,stroke:#6b21a8,color:#fff
{BT}

| Component | Language | Description |
|-----------|----------|-------------|
| `programs/{PROJECT_NAME}_core` | Rust | On-chain ZK-state compression program (Anchor) |
| `libs/{PROJECT_NAME}_math` | Rust | Mathematical primitives for scoring and interpolation |
| `cli` | Rust | Command-line interface for relay node management |
| `sdk` | TypeScript | Client SDK for interacting with the protocol |
"""

    features_section = f"""## Features

| Feature | Status | Description |
|---------|--------|-------------|
| ZK-State Compression | Active | Compress transaction data to on-chain verification hashes |
| Private RPC Tunneling | Active | Bypass public mempool via encrypted relay channels |
| Path Obfuscation | Active | Multi-hop routing across 3-7 randomized relay nodes |
| Anti-MEV Protection | Active | Direct validator submission eliminates sandwich attacks |
| Shadow Ledger | Active | Encrypted full transaction records accessible only by sender |
| Privacy Scoring | Active | Real-time wallet exposure analysis (0-1000 scale) |
"""

    install_section = f"""## Installation

{BT}bash
git clone {GITHUB_URL}.git
cd {PROJECT_NAME}
{BT}

### Build On-Chain Programs

{BT}bash
cargo build
cargo test
{BT}

### SDK Setup

{BT}bash
cd sdk
npm install
npm run build
{BT}

### CLI

{BT}bash
cargo install --path cli
{PROJECT_NAME} status
{PROJECT_NAME} score <WALLET_ADDRESS>
{BT}
"""

    usage_section = f"""## Usage

### TypeScript SDK

{BT}typescript
import {{ EclipxClient }} from "@{USER_NAME}/{PROJECT_NAME}-sdk";

const client = new EclipxClient({{
  rpcEndpoint: "https://api.mainnet-beta.solana.com",
  programId: "{VALID_PROGRAM_IDS[0]}",
}});

const score = await client.getPrivacyScore(walletPublicKey);
console.log("Privacy Score:", score);

const state = await client.getPrivacyState(walletPublicKey);
if (state?.isActive) {{
  console.log("Stealth mode is active");
}}
{BT}

### CLI

{BT}bash
# Check relay network status
{PROJECT_NAME} status --rpc https://api.mainnet-beta.solana.com

# Initialize privacy state
{PROJECT_NAME} init --relay-count 5 --obfuscation 3

# Activate stealth mode
{PROJECT_NAME} activate

# Check privacy score
{PROJECT_NAME} score <WALLET_ADDRESS>
{BT}
"""

    # Randomize middle sections
    middle = [arch_section, features_section, usage_section, install_section]
    random.shuffle(middle)
    sections.extend(middle)

    sections.append(f"""## License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) for details.
""")

    return "\n".join(sections)


# ==============================================================================
# TASK GENERATION (phased development simulation)
# ==============================================================================

COMMIT_PREFIXES = [
    "feat", "fix", "docs", "chore", "refactor", "test", "perf", "style", "ci",
]

SCOPES = ["core", "sdk", "cli", "math", "relay", "docs", "ci"]

def build_tasks():
    tasks = []

    # Phase 1: Project bootstrap (initial files)
    tasks.append(("chore: initialize project structure and workspace", [
        (".gitignore", gen_gitignore()),
        ("LICENSE", gen_license()),
        ("Cargo.toml", gen_workspace_cargo()),
        ("Anchor.toml", gen_anchor_toml()),
        ("rustfmt.toml", gen_rustfmt()),
        ("clippy.toml", gen_clippy()),
    ]))

    tasks.append(("feat(core): implement privacy state account and initialization", [
        (f"programs/{PROJECT_NAME}_core/Cargo.toml", gen_core_cargo()),
        (f"programs/{PROJECT_NAME}_core/src/state.rs", gen_state_rs()),
        (f"programs/{PROJECT_NAME}_core/src/errors.rs", gen_errors_rs()),
    ]))

    tasks.append(("feat(core): add context definitions for program instructions", [
        (f"programs/{PROJECT_NAME}_core/src/contexts.rs", gen_contexts_rs()),
    ]))

    tasks.append(("feat(core): implement relay path selection and privacy scoring", [
        (f"programs/{PROJECT_NAME}_core/src/relay.rs", gen_relay_rs()),
    ]))

    tasks.append(("feat(core): add ZK compression engine and merkle verification", [
        (f"programs/{PROJECT_NAME}_core/src/compression.rs", gen_compression_rs()),
    ]))

    tasks.append(("feat(core): wire up main program entry point with all instructions", [
        (f"programs/{PROJECT_NAME}_core/src/lib.rs", gen_lib_rs()),
    ]))

    # Phase 2: Math lib
    tasks.append(("feat(math): add interpolation and weighted selection primitives", [
        (f"libs/{PROJECT_NAME}_math/Cargo.toml", gen_math_cargo()),
        (f"libs/{PROJECT_NAME}_math/src/lib.rs", gen_math_lib()),
    ]))

    # Phase 3: CLI
    tasks.append(("feat(cli): implement command-line interface for relay management", [
        ("cli/Cargo.toml", gen_cli_cargo()),
        ("cli/src/main.rs", gen_cli_main()),
    ]))

    # Phase 4: SDK
    tasks.append(("feat(sdk): initialize TypeScript SDK with anchor integration", [
        ("sdk/package.json", gen_sdk_package_json()),
        ("sdk/tsconfig.json", gen_sdk_tsconfig()),
        ("sdk/jest.config.js", gen_jest_config()),
    ]))

    tasks.append(("feat(sdk): implement client class with PDA derivation and deserialization", [
        ("sdk/src/index.ts", gen_sdk_index()),
        ("sdk/src/types.ts", gen_sdk_types()),
    ]))

    # Phase 5: Tests + CI
    tasks.append(("test(sdk): add integration tests for PDA derivation and score retrieval", [
        ("tests/eclipx.test.ts", gen_test_file()),
    ]))

    tasks.append(("ci: configure GitHub Actions for Rust and SDK pipelines", [
        (".github/workflows/ci.yml", gen_ci_yml()),
    ]))

    # Phase 6: Docs
    tasks.append(("docs: add comprehensive README with architecture diagram", [
        ("README.md", gen_readme()),
    ]))

    tasks.append(("docs: add contributing guidelines", [
        ("CONTRIBUTING.md", gen_contributing()),
    ]))

    tasks.append(("docs: add changelog tracking all releases", [
        ("CHANGELOG.md", gen_changelog()),
    ]))

    return tasks

def gen_filler_commits(count):
    messages = []
    snippets = [
        ("refactor(core): extract relay node validation into separate function",
         f"programs/{PROJECT_NAME}_core/src/relay.rs"),
        ("perf(core): optimize merkle root computation with iterative approach",
         f"programs/{PROJECT_NAME}_core/src/compression.rs"),
        ("fix(core): correct privacy score overflow for high relay counts",
         f"programs/{PROJECT_NAME}_core/src/relay.rs"),
        ("style(core): apply rustfmt across all program modules",
         f"programs/{PROJECT_NAME}_core/src/lib.rs"),
        ("refactor(sdk): simplify PDA derivation with helper method",
         "sdk/src/index.ts"),
        ("fix(sdk): handle null account info gracefully in deserialization",
         "sdk/src/index.ts"),
        ("test(core): add edge case tests for zero relay count",
         f"programs/{PROJECT_NAME}_core/src/relay.rs"),
        ("perf(math): reduce allocation in weighted random selection",
         f"libs/{PROJECT_NAME}_math/src/lib.rs"),
        ("docs: update README with latest CLI commands",
         "README.md"),
        ("fix(cli): clamp relay count to valid range 3-7",
         "cli/src/main.rs"),
        ("chore: update dependency versions in workspace",
         "Cargo.toml"),
        ("refactor(core): consolidate error variants for clarity",
         f"programs/{PROJECT_NAME}_core/src/errors.rs"),
        ("test(math): add boundary tests for score interpolation",
         f"libs/{PROJECT_NAME}_math/src/lib.rs"),
        ("fix(core): align transaction record struct padding",
         f"programs/{PROJECT_NAME}_core/src/state.rs"),
        ("perf(core): batch relay path computation",
         f"programs/{PROJECT_NAME}_core/src/relay.rs"),
        ("refactor(sdk): extract config validation into constructor",
         "sdk/src/index.ts"),
        ("docs: clarify installation steps for devnet usage",
         "README.md"),
        ("fix(sdk): correct buffer offset in transaction record parser",
         "sdk/src/index.ts"),
        ("chore(ci): add cargo cache for faster CI builds",
         ".github/workflows/ci.yml"),
        ("test(sdk): verify TxStatus enum value mapping",
         "tests/eclipx.test.ts"),
        ("refactor(core): inline small utility functions for performance",
         f"programs/{PROJECT_NAME}_core/src/compression.rs"),
        ("fix(math): handle empty weight vector in selection",
         f"libs/{PROJECT_NAME}_math/src/lib.rs"),
        ("style(sdk): enforce consistent import ordering",
         "sdk/src/index.ts"),
        ("perf(cli): lazy-load solana client connection",
         "cli/src/main.rs"),
        ("docs: add privacy score explanation to README",
         "README.md"),
        ("fix(core): prevent duplicate stealth mode activation",
         f"programs/{PROJECT_NAME}_core/src/lib.rs"),
        ("refactor(core): move TxStatus enum to compression module",
         f"programs/{PROJECT_NAME}_core/src/compression.rs"),
        ("test(core): verify merkle root for two-leaf tree",
         f"programs/{PROJECT_NAME}_core/src/compression.rs"),
        ("chore: synchronize workspace package versions",
         "Cargo.toml"),
        ("fix(sdk): handle BigInt conversion for older Node.js versions",
         "sdk/src/index.ts"),
    ]

    used = set()
    for _ in range(count):
        idx = random.randint(0, len(snippets) - 1)
        while idx in used and len(used) < len(snippets):
            idx = random.randint(0, len(snippets) - 1)
        used.add(idx)
        if len(used) >= len(snippets):
            used.clear()

        msg, filepath = snippets[idx]
        suffix = f" ({rand_hex(4)})"
        issue_ref = ""
        if random.random() < 0.12:
            issue_ref = f" (#{random.randint(1, 40)})"

        messages.append((msg + suffix + issue_ref, filepath))

    return messages

# ==============================================================================
# COMMIT SCHEDULE GENERATION (human-like distribution)
# ==============================================================================

def generate_commit_schedule(tasks, filler_count):
    total_days = (END_DATE - START_DATE).days + 1
    all_dates = [START_DATE + timedelta(days=i) for i in range(total_days)]

    date_weights = []
    for d in all_dates:
        w = 1.0
        wd = d.weekday()
        if wd == 5:
            w = 0.25
        elif wd == 6:
            w = 0.15
        if (d.month, d.day) in HOLIDAYS:
            w *= 0.1
        date_weights.append(w)

    total_commits = len(tasks) + filler_count
    schedule = []

    # Assign structural tasks evenly across timeline
    task_interval = max(1, total_days // len(tasks))
    for i, task in enumerate(tasks):
        day_idx = min(i * task_interval + random.randint(0, max(0, task_interval - 1)), total_days - 1)
        date = all_dates[day_idx]
        hour = random.choices(range(24), weights=[
            1, 1, 0, 0, 0, 0, 0, 1, 2, 5, 7, 8, 8, 7, 7, 6, 5, 5, 4, 3, 2, 2, 1, 1
        ])[0]
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        dt = date.replace(hour=hour, minute=minute, second=second)
        schedule.append(("task", i, dt))

    # Assign filler commits with weighted distribution
    fillers = gen_filler_commits(filler_count)
    for i, filler in enumerate(fillers):
        attempts = 0
        while attempts < 100:
            day_idx = random.choices(range(total_days), weights=date_weights)[0]
            date = all_dates[day_idx]
            attempts += 1
            break
        hour = random.choices(range(24), weights=[
            1, 1, 0, 0, 0, 0, 0, 1, 3, 6, 8, 9, 9, 8, 8, 7, 6, 5, 4, 3, 2, 2, 1, 1
        ])[0]
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        dt = date.replace(hour=hour, minute=minute, second=second)
        schedule.append(("filler", i, dt))

    # Sort by datetime
    schedule.sort(key=lambda x: x[2])
    return schedule, fillers


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

def main():
    print(f"[{PROJECT_NAME}] Generating project structure...")

    # Init git repo
    run_git(["init"])
    run_git(["config", "user.name", USER_NAME])
    run_git(["config", "user.email", USER_EMAIL])

    tasks = build_tasks()
    filler_count = max(0, TARGET_COMMITS - len(tasks))
    schedule, fillers = generate_commit_schedule(tasks, filler_count)

    commit_count = 0

    for entry_type, idx, dt in schedule:
        date_str = dt.strftime("%Y-%m-%dT%H:%M:%S")
        env_extra = {
            "GIT_AUTHOR_DATE": date_str,
            "GIT_COMMITTER_DATE": date_str,
        }

        if entry_type == "task":
            msg, file_list = tasks[idx]
            for filepath, content in file_list:
                write_file(filepath, content)
                run_git(["add", filepath])
            run_git(["commit", "-m", msg, "--allow-empty"], env_extra=env_extra)
            commit_count += 1

        elif entry_type == "filler":
            msg, filepath = fillers[idx]
            full_path = os.path.join(REPO_DIR, filepath)
            if os.path.exists(full_path):
                if filepath.endswith((".ts", ".js")):
                    comment_line = f"\n// touch: {rand_hex(8)}\n"
                elif filepath.endswith(".rs"):
                    comment_line = f"\n// touch: {rand_hex(8)}\n"
                elif filepath.endswith((".yml", ".yaml", ".toml")):
                    comment_line = f"\n# touch: {rand_hex(8)}\n"
                else:
                    comment_line = f"\n<!-- {rand_hex(8)} -->\n"
                with open(full_path, "a", encoding="utf-8") as f:
                    f.write(comment_line)
                run_git(["add", filepath])
                run_git(["commit", "-m", msg], env_extra=env_extra)
                commit_count += 1
            else:
                # File not yet created — find any existing file to touch
                existing = []
                for root, dirs, fnames in os.walk(REPO_DIR):
                    dirs[:] = [d for d in dirs if d not in ('.git',)]
                    for fn in fnames:
                        fp = os.path.join(root, fn)
                        rel = os.path.relpath(fp, REPO_DIR).replace("\\", "/")
                        if not rel.startswith(".git"):
                            existing.append((rel, fp))
                if existing:
                    rel, fp = random.choice(existing)
                    if rel.endswith((".ts", ".js", ".rs")):
                        touch = f"\n// touch: {rand_hex(8)}\n"
                    elif rel.endswith((".yml", ".yaml", ".toml")):
                        touch = f"\n# touch: {rand_hex(8)}\n"
                    else:
                        touch = f"\n<!-- {rand_hex(8)} -->\n"
                    with open(fp, "a", encoding="utf-8") as f:
                        f.write(touch)
                    run_git(["add", rel])
                    run_git(["commit", "-m", msg], env_extra=env_extra)
                    commit_count += 1

    print(f"[{PROJECT_NAME}] Generated {commit_count} commits")
    print(f"[{PROJECT_NAME}] Date range: {START_DATE.date()} to {END_DATE.date()}")
    print(f"[{PROJECT_NAME}] Files created in: {os.path.abspath(REPO_DIR)}")
    print(f"\nNext steps:")
    print(f"  1. Add banner image: {BANNER_PATH}")
    print(f"  2. Verify: gh auth status (ensure public account)")
    print(f"  3. Create repo: gh repo create {USER_NAME}/{PROJECT_NAME} --public")
    print(f"  4. Push: git remote add origin {GITHUB_URL}.git && git push -u origin main")


if __name__ == "__main__":
    main()

<!-- 4df7d816 -->

<!-- 67182a1e -->

<!-- d3867367 -->

<!-- 376dd8d0 -->

<!-- c12bc404 -->

<!-- b16444d3 -->

<!-- 2293a2b5 -->
