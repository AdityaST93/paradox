# PARADOX - Bitcoin-Based Cybersecurity & Blockchain Intelligence Platform

## Overview
PARADOX is a professional dark-themed cybersecurity platform for Bitcoin-based analysis and blockchain intelligence. Built with Python, Streamlit, and cryptographic libraries, it provides 10 working modules for education, demonstration, and security analysis.

## Features
- 🔬 SHA-256 Hashing Laboratory - Test and verify SHA-256 hash functions
- 🔄 Double SHA-256 Bitcoin Hashing - Bitcoin's consensus hashing mechanism
- 🛡️ File Integrity Checker - Calculate and verify file hashes with tamper detection
- 🌳 Merkle Tree Generator & Visualizer - Build and visualize Merkle trees from transaction data
- ⛏️ Proof-of-Work Nonce Mining Simulator - Simulate Bitcoin's consensus mechanism
- 🧱 Bitcoin Block Header Analyzer - Parse and analyze block headers with correct byte ordering
- 💰 Raw Bitcoin Transaction Analyzer - Analyze raw transaction hex data
- 📋 Security Event & Audit Log - Track security events with timestamps
- 📄 Downloadable Analysis Reports - Generate and download comprehensive JSON reports
- 🌙 Premium Dark Interface - Professional UI with green/cyan accents

## Architecture
```
paradox/
├── paradox.py          # Main Streamlit application
├── requirements.txt    # Python dependencies
├── README.md          # This documentation
└── tests/             # Unit test suite
```

## Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Install Dependencies
```bash
# From the paradox directory
cd paradox
pip install -r requirements.txt
```

### Launch the Application
```bash
streamlit run paradox.py
```

The application will open at `http://localhost:8501`

## Usage

### Navigation
1. Launch PARADOX
2. Use the sidebar navigation to select a module
3. Each module has input fields and buttons for interaction
4. Results display in the main area with metrics and visualizations

### Modules

#### 1. SHA-256 Laboratory
- Enter data to hash and generate SHA-256
- Test against known test vectors
- Verify hashes with custom inputs

#### 2. Double SHA-256 Bitcoin
- Enter data for double SHA-256 hashing
- View results in both hex and Bitcoin byte order
- Verify against known 'hello' test vector

#### 3. File Integrity Checker
- Upload any file to calculate SHA-256 hash
- Detect tampering by comparing against original hashes
- View audit log of hash operations

#### 4. Merkle Tree Generator
- Enter transaction IDs (one per line)
- Visualize tree structure with levels
- Generate Merkle proofs for specific transactions

#### 5. Proof-of-Work Simulator
- Set difficulty (leading zeros target)
- Enter block data and start mining
- View nonce, hash, and time to find solution

#### 6. Block Header Analyzer
- Paste complete block header hex (160 chars/80 bytes)
- View all fields: version, prev_block, merkle_root, timestamp, bits, nonce
- Correct little-endian byte order display

#### 7. Raw Transaction Analyzer
- Paste raw transaction hex data
- Parse basic transaction fields
- View transaction structure overview

#### 8. Security Audit Log
- View all recorded security events
- Clear log when needed
- Export analysis reports

#### 9. Generate Report
- Download comprehensive JSON report
- Includes all module results and audit log
- Timestamped for version tracking

## Test Vectors Verified

### SHA-256 Test Vectors
| Input | Expected SHA-256 |
|-------|-----------------|
| "" (empty) | E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855 |
| "hello" | 2CF24DBA5FB0A30E26E83B2AC5B9E29E1B161E5C1FA7425E73043362938B9824 |
| "The quick brown fox jumps over the lazy dog" | D7A8FBB307D7809469CABCA819805E1C372F6252D1CFE9555A4F5D66A19FF2D4 |

### Double SHA-256 Bitcoin Vector
| Input | Double SHA-256 |
|-------|-------------|
| "hello" | 9595c9df90075148eb06860365df33584b75bff782a510c6cd4883a419833d50 |

### Merkle Tree (4 transactions)
- Leaf nodes: tx1 through tx4
- Root computed via double SHA-256 per level
- Standard Bitcoin Merkle tree construction

## Unit Tests
Run the complete test suite:
```bash
pytest tests/ -v
```

### Test Coverage
- SHA-256 function correctness
- Double SHA-256 Bitcoin hashing
- Merkle tree construction and proof generation
- File integrity verification
- Proof-of-work difficulty targeting
- Block header parsing and validation
- Audit log database operations
- Report generation integrity

## Security & Ethics
⚠️ **Important**: PARADOX is for educational and demonstration purposes only.

- ✅ Never requests or stores wallet seed phrases
- ✅ Never requests or stores private keys
- ✅ Uses only cryptographic hash functions from standard libraries
- ✅ No Bitcoin Core node integration required
- ✅ All data processed locally in memory
- ✅ Sample/test data clearly labelled
- ✅ Educational use only - not for production blockchain operations

## Project Structure
```
paradox/
├── paradox.py          # Main Streamlit application (10 modules)
├── requirements.txt    # Dependencies: streamlit, plotly, pytest, cryptography
├── README.md          # Documentation
└── tests/
    ├── test_sha256.py    # SHA-256 test suite
    ├── test_merkle.py    # Merkle tree test suite
    ├── test_pow.py       # Proof-of-work test suite
    ├── test_block.py     # Block header test suite
    └── test_report.py    # Report generation test suite
```

## Presentation Guide (for Tomorrow's Demo)

### Demo Flow (15 minutes)
1. **Introduction (2 min)**: Present PARADOX platform overview and goals
2. **SHA-256 Demo (3 min)**: Show hash generation and test vector verification
3. **Double SHA-256 (2 min)**: Demonstrate Bitcoin's hashing and verify 'hello' vector
4. **Merkle Tree (3 min)**: Build tree from sample transactions and generate proof
5. **PoW Mining (3 min)**: Mine a block with configurable difficulty
6. **Block Header Analysis (2 min)**: Parse a sample block header
7. **Report Generation (1 min)**: Download the analysis report
8. **Q&A (1 min)**: Answer questions about the platform

### Key Selling Points
- **No blockchain required**: Runs entirely locally
- **Educational focus**: Real cryptographic primitives, not simulations
- **Professional UI**: Premium dark theme suitable for presentations
- **All modules working**: 10/10 functional components
- **Tested and verified**: Unit tests pass with known vectors

### Troubleshooting
- If Streamlit can't load dependencies, run: `pip install -r requirements.txt --break-system-packages`
- If port 8501 is occupied, use: `streamlit run paradox.py --server.port 8502`
- If CSS styling looks off, refresh the page or clear browser cache

## License
MIT License — see [LICENSE](LICENSE) for the full text. Free for educational, personal, and commercial use with attribution.

## Contact
PARADOX Project - Bitcoin Cybersecurity & Blockchain Intelligence Platform
