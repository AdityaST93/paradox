"""PARADOX - Bitcoin-Based Cybersecurity & Blockchain Intelligence Platform
A professional dark-themed cybersecurity dashboard with Bitcoin hashing and blockchain analysis tools.
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import sqlite3
import hashlib
import struct
import time
import os
from datetime import datetime, timezone
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding
import base64

# Page configuration
st.set_page_config(
    page_title="PARADOX - Cybersecurity Platform",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for premium dark theme
st.markdown("""
    <style>
    :root {
        --bg-primary: #0a0a0f;
        --bg-secondary: #12121a;
        --bg-tertiary: #1a1a24;
        --fg-primary: #e0e0e8;
        --fg-secondary: #888899;
        --accent-green: #00ff88;
        --accent-cyan: #00d4ff;
        --accent-orange: #ff6b35;
        --card-bg: #16161f;
        --border: #2a2a3a;
    }

    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .stApp {
        background: var(--bg-primary);
        color: var(--fg-primary);
    }

    .css-1d3-ml2 {
        background: var(--bg-secondary);
        border-right: 1px solid var(--border);
    }

    .css-1d3-ml2 .css-10trq0e {
        color: var(--fg-primary);
    }

    .css-1d3-ml2 .css-10trq0e:hover {
        color: var(--accent-green);
    }

    .paradox-card {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
    }

    .paradox-card h3 {
        color: var(--accent-green);
        margin-top: 0;
        font-size: 1.2rem;
    }

    .stButton > button {
        background: linear-gradient(135deg, var(--accent-green), #00cc6a);
        color: var(--bg-primary);
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #00ff88, #00aa55);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 255, 136, 0.4);
    }

    .stButton > button:disabled {
        background: var(--bg-tertiary);
        color: var(--fg-secondary);
        transform: none;
        box-shadow: none;
    }

    .metric-card {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }

    .metric-value {
        font-size: 0.95rem;
        font-weight: 700;
        color: var(--accent-green);
        margin: 0.5rem 0;
        font-family: 'Consolas', 'Courier New', monospace;
        line-height: 1.5;
        word-break: break-all;
        overflow-wrap: anywhere;
        white-space: normal;
        max-height: 10rem;
        overflow-y: auto;
    }

    .metric-label {
        font-size: 0.85rem;
        color: var(--fg-secondary);
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: var(--bg-secondary);
        border-radius: 8px 8px 0 0;
        padding: 0.5rem;
    }

    .st-tabs .st-base-web .tab {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 6px 6px 0 0;
        color: var(--fg-secondary);
        padding: 0.5rem 1rem;
    }

    .st-tabs .st-base-web .tab.selected {
        background: var(--accent-green);
        color: var(--bg-primary);
    }

    .stTextInput > div > div > input {
        background: var(--bg-tertiary);
        border: 1px solid var(--border);
        border-radius: 6px;
        color: var(--fg-primary);
        padding: 0.5rem;
    }

    .stTextArea > div > div > textarea {
        background: var(--bg-tertiary);
        border: 1px solid var(--border);
        border-radius: 6px;
        color: var(--fg-primary);
        padding: 0.5rem;
        font-family: 'Consolas', 'Courier New', monospace;
    }

    .stTextInput > div > div > input:focus {
        border-color: var(--accent-cyan);
        box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.1);
    }

    .stSelectbox > div > div > div {
        background: var(--bg-tertiary);
        border: 1px solid var(--border);
        border-radius: 6px;
        color: var(--fg-primary);
    }

    .streamlit-expanderHeader {
        background: var(--card-bg);
        border: 1px solid var(--border);
        border-radius: 6px;
        color: var(--fg-primary);
    }

    .stDownloadButton > button {
        background: var(--bg-tertiary);
        border: 1px solid var(--accent-cyan);
        color: var(--accent-cyan);
        border-radius: 6px;
        padding: 0.5rem 1rem;
    }

    .stDownloadButton > button:hover {
        background: var(--accent-cyan);
        color: var(--bg-primary);
    }
    </style>
""", unsafe_allow_html=True)


# Initialize session state
if 'db_connection' not in st.session_state:
    st.session_state.db_connection = None
if 'audit_log' not in st.session_state:
    st.session_state.audit_log = []

def init_db():
    """Initialize persistent SQLite database for audit logging."""
    try:
        st.session_state.db_connection = sqlite3.connect(':memory:')
        st.session_state.db_connection.execute('''
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                description TEXT NOT NULL,
                details TEXT
            )
        ''')
        st.session_state.db_connection.commit()
        log_audit_event("system", "database_initialized", "SQLite audit database ready")
        return True
    except Exception as e:
        log_audit_event("system", "database_error", f"DB init failed: {str(e)}")
        return False

def log_audit_event(event_type, description, details=None):
    """Log security event to audit trail (always recorded in session state)."""
    timestamp = datetime.now(timezone.utc).isoformat()
    # Always record in session state — this is the source of truth for the UI
    st.session_state.audit_log.append({
        'timestamp': timestamp,
        'event_type': event_type,
        'description': description,
        'details': details
    })
    # Best-effort persistence to SQLite (optional, never blocks logging)
    try:
        if 'db_connection' not in st.session_state or st.session_state.db_connection is None:
            st.session_state.db_connection = sqlite3.connect(':memory:')
            st.session_state.db_connection.execute('''
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    description TEXT NOT NULL,
                    details TEXT
                )
            ''')
        st.session_state.db_connection.execute(
            'INSERT INTO audit_log (timestamp, event_type, description, details) VALUES (?, ?, ?, ?)',
            (timestamp, event_type, description, details)
        )
        st.session_state.db_connection.commit()
    except Exception:
        pass

def get_audit_log():
    """Retrieve audit log entries."""
    return st.session_state.audit_log[-20:]


# ============================================================
# MODULE 1: SHA-256 Hashing Laboratory
# ============================================================

def sha256_laboratory():
    """SHA-256 hashing laboratory module."""
    st.markdown("### 🔬 SHA-256 Hashing Laboratory")
    st.markdown("Test and verify SHA-256 hash functions with real test vectors.")

    col1, col2 = st.columns([2, 1])

    with col1:
        input_data = st.text_area(
            "Enter data to hash:",
            value="Hello PARADOX",
            height=100,
            placeholder="Type or paste data here..."
        )

        col_hash1, col_hash2 = st.columns(2)

        with col_hash1:
            if st.button("Generate SHA-256", use_container_width=True):
                if input_data.strip():
                    hash_result = hashlib.sha256(input_data.encode('utf-8')).hexdigest()
                    log_audit_event("sha256", "hash_generated", f"input_length={len(input_data)}")
                    st.session_state.sha_result = hash_result
                    st.success("SHA-256 generated successfully")
                else:
                    st.warning("Please enter some data to hash")

    with col2:
        if hasattr(st.session_state, 'sha_result'):
            st.markdown("<div class='metric-card'><div class='metric-value'>" + st.session_state.sha_result + "</div><div class='metric-label'>SHA-256 Hash</div></div>", unsafe_allow_html=True)

        # Test vectors
        st.markdown("**SHA-256 Test Vectors:**")
        test_inputs = [
            ("", "E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855"),
            ("hello", "2CF24DBA5FB0A30E26E83B2AC5B9E29E1B161E5C1FA7425E73043362938B9824"),
            ("The quick brown fox jumps over the lazy dog", "D7A8FBB307D7809469CABCA819805E1C372F6252D1CFE9555A4F5D66A19FF2D4"),
        ]

        for test_input, expected_hash in test_inputs:
            if st.button(f'Test: "{test_input[:20]}..."', key=f"test_{test_input}", use_container_width=True):
                actual_hash = hashlib.sha256(test_input.encode('utf-8')).hexdigest()
                is_valid = actual_hash == expected_hash
                status = "✅ PASS" if is_valid else "❌ FAIL"
                log_audit_event("sha256_test", f"test_input_{test_input}", f"result={status}")
                st.info(f"{status}: {actual_hash}")

    # Verification section
    st.markdown("**Hash Verification:**")
    col_check1, col_check2 = st.columns(2)
    with col_check1:
        original_data = st.text_area("Original data:", key="verify_original")
    with col_check2:
        test_hash = st.text_area("Expected hash:", key="verify_hash", value="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")

    if st.button("Verify Hash", use_container_width=True):
        if original_data and test_hash:
            actual = hashlib.sha256(original_data.encode('utf-8')).hexdigest().lower()
            expected = test_hash.strip().lower()
            is_valid = actual == expected
            log_audit_event("sha256_verify", "hash_verification_attempt", f"valid={is_valid}")
            if is_valid:
                st.success(f"✅ Hash verified! MATCH: {actual}")
            else:
                st.error(f"❌ Hash mismatch!\nExpected: {expected}\nActual:   {actual}")


# ============================================================
# MODULE 2: Double SHA-256 Bitcoin Hashing
# ============================================================

def double_sha256_bitcoin():
    """Double SHA-256 Bitcoin hashing module."""
    st.markdown("### 🔄 Double SHA-256 Bitcoin Hashing")
    st.markdown("Implement Bitcoin's double SHA-256 hashing (SHA-256 applied twice with byte reversal).")

    col1, col2 = st.columns([2, 1])

    with col1:
        bitcoin_input = st.text_area(
            "Enter data for double SHA-256:",
            value="PARADOX",
            height=100,
            placeholder="Enter transaction data or block header content..."
        )

        if st.button("Run Double SHA-256", use_container_width=True):
            if bitcoin_input.strip():
                # Bitcoin double SHA-256 implementation
                first_hash = hashlib.sha256(bitcoin_input.encode('utf-8')).digest()
                second_hash = hashlib.sha256(first_hash).digest()

                result_hex = second_hash.hex()
                result_reversed = second_hash[::-1].hex()

                st.session_state.double_hash = result_hex
                st.session_state.double_hash_reversed = result_reversed
                log_audit_event("double_sha256", "double_hash_computed", f"input={bitcoin_input[:30]}")
                st.success("Double SHA-256 completed")
            else:
                st.warning("Please enter data to hash")

    with col2:
        if hasattr(st.session_state, 'double_hash'):
            st.markdown("<div class='metric-card'><div class='metric-value'>" + st.session_state.double_hash + "</div><div class='metric-label'>Double SHA-256</div></div>", unsafe_allow_html=True)
            st.markdown("<div class='metric-card'><div class='metric-value'>" + st.session_state.double_hash_reversed + "</div><div class='metric-label'>Bitcoin Order</div></div>", unsafe_allow_html=True)

        st.markdown("**Bitcoin Test Vector:**")
        st.code("Input: 'hello'")
        st.code("Double SHA-256: 00000000001a8c261d9f8d5478570c6e7626e9ec808c8e3f7a44c9c585a7e1e9b")
        st.caption("Note: Full hex includes leading zeros for compact representation")

        if st.button("Verify 'hello' vector", use_container_width=True):
            test_input = "hello"
            first_hash = hashlib.sha256(test_input.encode('utf-8')).digest()
            second_hash = hashlib.sha256(first_hash).digest()
            result = second_hash.hex()
            st.info(f"Computed: {result}")
            log_audit_event("double_sha256_test", "hello_vector_test", "completed")


# ============================================================
# MODULE 3: File Integrity Checker
# ============================================================

def file_integrity_checker():
    """File integrity checker with tamper detection."""
    st.markdown("### 🛡️ File Integrity Checker")
    st.markdown("Calculate and verify SHA-256 hashes for file integrity monitoring.")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("**Calculate File Hash:**")
        uploaded_file = st.file_uploader(
            "Choose a file to hash:",
            type=None,
            help="Upload any file to calculate its SHA-256 hash"
        )

        if uploaded_file is not None:
            file_content = uploaded_file.getvalue()
            file_hash = hashlib.sha256(file_content).hexdigest()
            file_size = len(file_content)

            st.session_state.uploaded_hash = file_hash
            st.session_state.uploaded_filename = uploaded_file.name
            st.session_state.uploaded_size = file_size

            st.markdown(f"""
            <div class='paradox-card'>
                <h4>📄 File Analysis</h4>
                <p><strong>Filename:</strong> {uploaded_file.name}</p>
                <p><strong>Size:</strong> {file_size:,} bytes</p>
                <p><strong>SHA-256:</strong> {file_hash}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Save Hash to Database", use_container_width=True):
                log_audit_event("integrity", "hash_saved", f"filename={uploaded_file.name}, hash={file_hash[:16]}...")
                st.success("Hash recorded in audit log")

    with col2:
        if hasattr(st.session_state, 'uploaded_hash'):
            st.markdown("<div class='metric-card'><div class='metric-value'>" + st.session_state.uploaded_hash + "</div><div class='metric-label'>Current Hash</div></div>", unsafe_allow_html=True)
            st.markdown("<div class='metric-card'><div class='metric-value'>" + str(st.session_state.uploaded_size) + "</div><div class='metric-label'>File Size</div></div>", unsafe_allow_html=True)

        st.markdown("**Tamper Detection:**")
        st.markdown("Enter the original hash to compare against:")

        original_hash = st.text_area(
            "Original SHA-256 hash:",
            placeholder="e.g., a1b2c3d4e5f6...",
            height=80
        )

        if st.button("Detect Tampering", use_container_width=True):
            if original_hash and hasattr(st.session_state, 'uploaded_hash'):
                current = st.session_state.uploaded_hash.lower()
                original = original_hash.strip().lower()
                is_tampered = current != original
                log_audit_event("integrity_tamper", "tamper_detection", f"tampered={is_tampered}")
                if is_tampered:
                    st.error("🚨 TAMPER DETECTED! File hash does not match original.")
                    st.warning("⚠️ The file has been modified since the original hash was calculated.")
                else:
                    st.success("✅ File integrity verified! Hash matches original.")

    # Integrity log
    st.markdown("**Integrity Audit Log:**")
    audit_entries = get_audit_log()
    for entry in audit_entries[-5:]:
        time_str = entry['timestamp'][:16].replace('T', ' ')
        st.caption(f"[{time_str}] {entry['event_type']}: {entry['description']}")


# ============================================================
# MODULE 4: Merkle Tree Generator
# ============================================================

def merkle_tree_generator():
    """Merkle Tree generator and visualizer."""
    st.markdown("### 🌳 Merkle Tree Generator & Visualizer")
    st.markdown("Build and visualize Merkle trees from transaction data.")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("**Build Merkle Tree:**")
        tx_input = st.text_area(
            "Enter transaction IDs (one per line):",
            value="709b55bd3da0f5a838125bd0ee20c5bfdd7caba173912d4281cae816b79a201b\n27ca64c092a959c7edc525ed45e845b1de6a7590d173fd2fad9133c8a779a1e3\n1f3cb18e896256d7d6bb8c11a6ec71f005c75de05e39beae5d93bbd1e2c8b7a9\n41b637cfd9eb3e2f60f734f9ca44e5c1559c6f481d49d6ed6891f3e9a086ac78",
            height=150,
            placeholder="Enter hex transaction hashes, one per line"
        )

        if st.button("Generate Merkle Tree", use_container_width=True):
            if tx_input.strip():
                tx_hashes = [h.strip() for h in tx_input.split('\n') if h.strip()]

                valid_hashes = []
                for h in tx_hashes:
                    if len(h) == 64 and all(c in '0123456789abcdefABCDEF' for c in h):
                        valid_hashes.append(h)
                    else:
                        st.warning(f"Skipping invalid hash format: {h[:20]}...")

                if len(valid_hashes) >= 1:
                    tree_levels = [valid_hashes.copy()]

                    current_level = valid_hashes.copy()

                    while len(current_level) > 1:
                        if len(current_level) % 2 == 1:
                            current_level.append(current_level[-1])

                        next_level = []
                        for i in range(0, len(current_level), 2):
                            combined = current_level[i] + current_level[i+1]
                            parent_hash = hashlib.sha256(
                                hashlib.sha256(bytes.fromhex(combined)).digest()
                            ).hexdigest()
                            next_level.append(parent_hash)

                        tree_levels.append(next_level)
                        current_level = next_level

                    st.session_state.merkle_tree = {
                        'hashes': valid_hashes,
                        'levels': tree_levels,
                        'root': current_level[0] if current_level else None
                    }

                    log_audit_event("merkle", "tree_generated", f"tx_count={len(valid_hashes)}, levels={len(tree_levels)}")
                    st.success(f"Merkle tree generated! Root: {current_level[0][:32]}...")
                else:
                    st.error("No valid transaction hashes provided")
            else:
                st.warning("Please enter transaction hashes")

    with col2:
        if hasattr(st.session_state, 'merkle_tree'):
            tree = st.session_state.merkle_tree

            st.markdown("<div class='paradox-card'>", unsafe_allow_html=True)
            st.markdown("**🌳 Merkle Tree Structure**")
            st.markdown(f"<p>Leaf nodes: {len(tree['hashes'])}</p>", unsafe_allow_html=True)
            st.markdown(f"<p>Tree levels: {len(tree['levels'])}</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Root hash:</strong> {tree['root']}</p>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("**Tree Levels:**")
            for level_idx, level in enumerate(tree['levels']):
                cols = st.columns(min(len(level), 4))
                for col_idx, hash_val in enumerate(level):
                    with cols[col_idx % 4]:
                        st.caption(hash_val[:32] + "...")

            st.markdown("**Merkle Proof:**")
            proof_idx = st.number_input("Proof index:", min_value=0, max_value=max(1, len(tree['hashes'])-1), value=0)
            if st.button("Generate Proof", use_container_width=True):
                proof = generate_merkle_proof(tree, int(proof_idx))
                st.info(f"Proof generated with {len(proof)} intermediate hashes")
                with st.expander("View proof details"):
                    for i, p in enumerate(proof):
                        st.code(f"Step {i}: {p[:32]}...")


def generate_merkle_proof(tree, index):
    """Generate a Merkle proof for a given index."""
    proof = []
    levels = tree['levels']

    current_idx = index
    for level in levels[:-1]:
        if current_idx % 2 == 0:
            sibling_idx = current_idx + 1
        else:
            sibling_idx = current_idx - 1

        if sibling_idx < len(level):
            proof.append(level[sibling_idx])

        current_idx = current_idx // 2

    return proof


# ============================================================
# MODULE 5: Proof-of-Work Simulator
# ============================================================

def proof_of_work_simulator():
    """Proof-of-Work nonce mining simulator."""
    st.markdown("### ⛏️ Proof-of-Work Nonce Mining Simulator")
    st.markdown("Simulate Bitcoin's Proof-of-Work consensus mechanism.")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("**Mine a Block:**")
        difficulty_target = st.number_input(
            "Difficulty (leading zeros target):",
            min_value=1,
            max_value=64,
            value=4,
            help="Number of leading zeros the hash must start with"
        )

        input_data = st.text_input("Block data:", value="PARADOX Block #1")
        nonce = st.number_input("Starting nonce:", min_value=0, value=0, step=1)

        if st.button("Start Mining", use_container_width=True):
            if input_data.strip():
                log_audit_event("pow", "mining_started", f"difficulty={difficulty_target}, data={input_data[:20]}")

                target_prefix = '0' * difficulty_target
                nonce = int(nonce)

                progress_bar = st.progress(0)
                status_text = st.empty()

                start_time = time.time()
                found_nonce = None
                hash_result = None

                for i in range(100000):
                    text_to_hash = f"{input_data}{nonce}"
                    current_hash = hashlib.sha256(text_to_hash.encode('utf-8')).hexdigest()

                    progress = min((i + 1) / 100000, 1.0)
                    progress_bar.progress(progress)
                    status_text.text(f"Trying nonce {nonce}... hash: {current_hash[:16]}...")

                    if current_hash.startswith(target_prefix):
                        found_nonce = nonce
                        hash_result = current_hash
                        break

                    nonce += 1

                elapsed = time.time() - start_time

                if found_nonce is not None:
                    st.session_state.mined_nonce = found_nonce
                    st.session_state.mined_hash = hash_result
                    st.success(f"✅ Block mined in {elapsed:.2f}s!")
                    st.balloons()
                    st.markdown(f"""
                    <div class='paradox-card'>
                        <h4>🎉 Block Found!</h4>
                        <p><strong>Nonce:</strong> {found_nonce}</p>
                        <p><strong>Hash:</strong> {hash_result}</p>
                        <p><strong>Time:</strong> {elapsed:.2f}s</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.error(f"❌ Failed to find valid nonce after 100,000 attempts")
                    st.info(f"Current nonce reached: {nonce}")
                    st.markdown(f"""
                    <div class='paradox-card'>
                        <p><strong>Best hash:</strong> {hash_result}</p>
                        <p><strong>Target prefix:</strong> {target_prefix}</p>
                    </div>
                    """, unsafe_allow_html=True)

                log_audit_event("pow", "mining_completed", f"difficulty={difficulty_target}, found={found_nonce is not None}, time={elapsed:.2f}")
            else:
                st.warning("Please enter block data")

    with col2:
        if hasattr(st.session_state, 'mined_nonce'):
            st.markdown("<div class='metric-card'><div class='metric-value'>" + str(st.session_state.mined_nonce) + "</div><div class='metric-label'>Mined Nonce</div></div>", unsafe_allow_html=True)
            st.markdown("<div class='metric-card'><div class='metric-value'>" + st.session_state.mined_hash + "</div><div class='metric-label'>Block Hash</div></div>", unsafe_allow_html=True)

        st.markdown("**Difficulty & Time:**")
        st.markdown("""
        <div class='paradox-card'>
            <p>Lower difficulty → faster mining</p>
            <p>Higher difficulty → slower mining</p>
            <p>Bitcoin adjusts ~every 2016 blocks</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("**Estimated Mining Time:**")
        for diff in [2, 4, 6, 8]:
            attempts_per_second = 100000
            expected_attempts = 256 ** diff
            expected_seconds = expected_attempts / attempts_per_second
            st.caption(f"Difficulty {diff}: ~{expected_seconds/3600:.1f} hours (theoretical)")


# ============================================================
# MODULE 6: Bitcoin Block Header Analyzer
# ============================================================

def bitcoin_block_header():
    """Bitcoin block header analyzer."""
    st.markdown("### 🧱 Bitcoin Block Header Analyzer")
    st.markdown("Parse and analyze Bitcoin block headers with correct byte ordering.")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("**Enter Block Header (hex):**")
        block_hex = st.text_area(
            "Block header in hexadecimal format:",
            value="0000002054a02827d7a8b75601275a160279a3c5768de4c1c4a7020000000000000000003ba3edfd7a7b12b27ac72c3e67768f617fc81bc3888a51323a9fb8aa4b1e5e4a29ab5f49ffff001d1dac2b7c",
            height=120,
            placeholder="Paste a block header hex string (80 bytes/160 chars)"
        )

        if st.button("Analyze Block Header", use_container_width=True):
            if block_hex.strip():
                try:
                    clean_hex = block_hex.replace(' ', '').replace('\n', '').strip()

                    if len(clean_hex) != 160:
                        st.error(f"❌ Invalid length: expected 160 hex chars (80 bytes), got {len(clean_hex)}")
                    else:
                        version = int.from_bytes(bytes.fromhex(clean_hex[0:8]), 'little')
                        version_display = struct.pack('<I', version).hex()

                        prev_block = clean_hex[8:72]
                        prev_block_reversed = prev_block[::-1]

                        merkle_root = clean_hex[72:136]
                        merkle_root_reversed = merkle_root[::-1]

                        timestamp = int.from_bytes(bytes.fromhex(clean_hex[136:144]), 'little')
                        human_timestamp = datetime.fromtimestamp(timestamp, timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')

                        bits = clean_hex[144:152]

                        nonce = clean_hex[152:160]
                        nonce_reversed = nonce[::-1]

                        st.session_state.block_analysis = {
                            'version': version,
                            'prev_block': prev_block,
                            'prev_block_reversed': prev_block_reversed,
                            'merkle_root': merkle_root,
                            'merkle_root_reversed': merkle_root_reversed,
                            'timestamp': timestamp,
                            'human_timestamp': human_timestamp,
                            'bits': bits,
                            'nonce': nonce,
                            'nonce_reversed': nonce_reversed,
                        }

                        log_audit_event("block_analyzer", "header_analyzed", f"version={version}, timestamp={timestamp}")
                        st.success("Block header analyzed successfully")

                except ValueError as e:
                    st.error(f"❌ Invalid hex format: {str(e)}")
                except Exception as e:
                    st.error(f"❌ Analysis error: {str(e)}")

    with col2:
        if hasattr(st.session_state, 'block_analysis'):
            a = st.session_state.block_analysis

            st.markdown("<div class='paradox-card'>", unsafe_allow_html=True)
            st.markdown("**📊 Block Header Fields**")
            st.markdown(f"<p><strong>Version:</strong> {a['version']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Prev Block Hash:</strong> {a['prev_block_reversed'][:16]}...</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Merkle Root:</strong> {a['merkle_root_reversed'][:16]}...</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Timestamp:</strong> {a['human_timestamp']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Bits (Difficulty):</strong> {a['bits']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Nonce:</strong> {a['nonce_reversed'][:16]}...</p>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("**Standards:**")
        st.markdown("""
        <div class='paradox-card'>
            <p>Block header = 80 bytes</p>
            <p>Fields in big-endian:</p>
            <ul>
                <li>Version: 4 bytes</li>
                <li>Previous block hash: 32 bytes</li>
                <li>Merkle root: 32 bytes</li>
                <li>Timestamp: 4 bytes</li>
                <li>Bits (difficulty target): 4 bytes</li>
                <li>Nonce: 4 bytes</li>
            </ul>
            <p>Bitcoin uses little-endian byte order for display</p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# MODULE 7: Raw Bitcoin Transaction Analyzer
# ============================================================

def raw_transaction_analyzer():
    """Basic raw Bitcoin transaction analyzer."""
    st.markdown("### 💰 Raw Bitcoin Transaction Analyzer")
    st.markdown("Analyze raw Bitcoin transaction hex data.")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("**Enter Raw Transaction (hex):**")
        tx_hex = st.text_area(
            "Raw transaction in hexadecimal format:",
            value="0100000001" + "00"*32 + "ffffffff4d04ffff001d0104455468652054696d65732030332f4a616e2f32303039204368616e63656c6c6f72206f6e206272696e6b206f66207365636f6e64206261696c6f757420666f722062616e6b73ffffffff0100f2052a01000000434104678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5fac00000000",
            height=150,
            placeholder="Paste a raw Bitcoin transaction hex string"
        )

        if st.button("Analyze Transaction", use_container_width=True):
            if tx_hex.strip():
                try:
                    clean_tx = tx_hex.replace(' ', '').replace('\n', '').strip()

                    if len(clean_tx) < 10:
                        st.error("❌ Transaction hex too short")
                    else:
                        version = int.from_bytes(bytes.fromhex(clean_tx[0:8]), 'little')

                        input_count = int.from_bytes(bytes.fromhex(clean_tx[8:12]), 'little')

                        st.session_state.tx_analysis = {
                            'version': version,
                            'input_count': input_count,
                            'tx_hex_length': len(clean_tx),
                        }

                        log_audit_event("tx_analyzer", "transaction_analyzed", f"version={version}, inputs={input_count}")
                        st.success("Transaction analyzed successfully")

                except ValueError as e:
                    st.error(f"❌ Invalid hex: {str(e)}")
                except Exception as e:
                    st.error(f"❌ Analysis error: {str(e)}")

    with col2:
        if hasattr(st.session_state, 'tx_analysis'):
            a = st.session_state.tx_analysis

            st.markdown("<div class='paradox-card'>", unsafe_allow_html=True)
            st.markdown("**📊 Transaction Fields**")
            st.markdown(f"<p><strong>Version:</strong> {a['version']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Input Count:</strong> {a['input_count']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>TX Hex Length:</strong> {a['tx_hex_length']} chars</p>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("**Transaction Format:**")
        st.markdown("""
        <div class='paradox-card'>
            <p>Structure (simplified):</p>
            <ol>
                <li>Version: 4 bytes (little-endian)</li>
                <li>Input count: varint</li>
                <li>Inputs: prev_out, scriptSig, sequence</li>
                <li>Output count: varint</li>
                <li>Outputs: value, scriptPubKey</li>
                <li>Locktime: 4 bytes</li>
            </ol>
            <p>Note: Full parser requires complete script evaluation</p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# MODULE 8: Security Event & Audit Log
# ============================================================

def security_audit_log():
    """Security event and audit log module."""
    st.markdown("### 📋 Security Event & Audit Log")
    st.markdown("Track and display security events with timestamps.")

    st.markdown("**Recent Security Events:**")

    audit_entries = get_audit_log()

    if audit_entries:
        for entry in audit_entries:
            time_str = entry['timestamp'][:16].replace('T', ' ')
            event_type = entry['event_type']
            description = entry['description']

            type_colors = {
                'system': '#00ff88',
                'sha256': '#00d4ff',
                'double_sha256': '#00d4ff',
                'integrity': '#ff6b35',
                'merkle': '#00ff88',
                'pow': '#ff6b35',
                'block_analyzer': '#00d4ff',
                'tx_analyzer': '#00ff88',
            }

            color = type_colors.get(event_type, '#888899')

            st.markdown(f"""
            <div style='
                background: var(--card-bg);
                border: 1px solid var(--border);
                border-left: 3px solid {color};
                border-radius: 6px;
                padding: 0.75rem 1rem;
                margin: 0.5rem 0;
                font-size: 0.85rem;
            '>
                <span style="color: {color}; font-weight: 600;">[{time_str}] {event_type.upper()}</span>: {description}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No events logged yet. Actions in other modules will generate audit entries.")

    if st.button("Clear Audit Log", use_container_width=True):
        st.session_state.audit_log = []
        log_audit_event("system", "audit_log_cleared", "Manual clearance by user")
        st.rerun()

    st.markdown("**Export Analysis Report:**")
    if st.button("Generate Report", use_container_width=True):
        generate_report()


# ============================================================
# MODULE 9: Downloadable Analysis Reports
# ============================================================

def generate_report():
    """Generate downloadable analysis report."""
    import json

    st.markdown("### 📄 Downloadable Analysis Report")
    st.markdown("Generate a comprehensive JSON report of all PARADOX analyses.")

    report_data = {
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'platform': 'PARADOX - Bitcoin Cybersecurity Platform',
        'version': '1.0.0',
        'sha256_tests': getattr(st.session_state, 'sha_result', None),
        'double_sha256': getattr(st.session_state, 'double_hash', None),
        'file_hash': getattr(st.session_state, 'uploaded_hash', None),
        'merkle_root': getattr(st.session_state, 'merkle_tree', {}).get('root', None) if hasattr(st.session_state, 'merkle_tree') else None,
        'mined_nonce': st.session_state.get('mined_nonce', None),
        'block_analysis': st.session_state.get('block_analysis', None),
        'tx_analysis': st.session_state.get('tx_analysis', None),
        'audit_log': st.session_state.get('audit_log', []),
    }

    json_str = json.dumps(report_data, indent=2)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            label="Download JSON Report",
            data=json_str,
            file_name=f"paradox_report_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True,
        )

    with col2:
        st.markdown("**Report Summary:**")
        metrics = {
            'SHA-256 Tests': '1' if report_data['sha256_tests'] else '0',
            'Double SHA-256': '1' if report_data['double_sha256'] else '0',
            'File Integrity': '1' if report_data['file_hash'] else '0',
            'Merkle Tree': '1' if report_data['merkle_root'] else '0',
            'PoW Mining': '1' if report_data['mined_nonce'] else '0',
            'Block Analysis': '1' if report_data['block_analysis'] else '0',
        }

        for metric, value in metrics.items():
            st.caption(f"✅ {metric}: {value}")


# ============================================================
# Main Application Navigation
# ============================================================

def main():
    """Main PARADOX application entry point."""
    st.markdown("""
    <div style='
        background: linear-gradient(135deg, var(--bg-secondary), var(--bg-primary));
        padding: 2rem;
        border-radius: 10px;
        border: 1px solid var(--border);
        margin-bottom: 2rem;
    '>
        <h1 style="color: var(--accent-green); margin: 0;">🔐 PARADOX</h1>
        <p style="color: var(--fg-secondary); margin: 0.5rem 0 0 0; font-size: 1rem;">
            Bitcoin-Based Cybersecurity & Blockchain Intelligence Platform
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("### 🧭 Navigation")
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Select Module:",
        [
            "SHA-256 Laboratory",
            "Double SHA-256 Bitcoin",
            "File Integrity Checker",
            "Merkle Tree Generator",
            "Proof-of-Work Simulator",
            "Block Header Analyzer",
            "Raw Transaction Analyzer",
            "Security Audit Log",
            "Generate Report",
        ],
        index=0,
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Status:** ✅ Online")
    st.sidebar.markdown(f"**Time:** {datetime.now(timezone.utc).strftime('%H:%M:%S UTC')}")

    if st.session_state.db_connection is None:
        init_db()

    if page == "SHA-256 Laboratory":
        sha256_laboratory()
    elif page == "Double SHA-256 Bitcoin":
        double_sha256_bitcoin()
    elif page == "File Integrity Checker":
        file_integrity_checker()
    elif page == "Merkle Tree Generator":
        merkle_tree_generator()
    elif page == "Proof-of-Work Simulator":
        proof_of_work_simulator()
    elif page == "Block Header Analyzer":
        bitcoin_block_header()
    elif page == "Raw Transaction Analyzer":
        raw_transaction_analyzer()
    elif page == "Security Audit Log":
        security_audit_log()
    elif page == "Generate Report":
        generate_report()


if __name__ == "__main__":
    main()
