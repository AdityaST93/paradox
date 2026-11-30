"""PARADOX Unit Tests - SHA-256 and Core Functionality"""
import hashlib
import struct
import time
import json

def test_sha256_test_vectors():
    """Test SHA-256 against known test vectors."""
    # Empty string
    empty_hash = hashlib.sha256(b"").hexdigest()
    assert empty_hash == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", f"Empty hash: {empty_hash}"
    # "hello"
    hello_hash = hashlib.sha256(b"hello").hexdigest()
    assert hello_hash == "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824", f"Hello hash: {hello_hash}"
    # "The quick brown fox jumps over the lazy dog"
    fox_hash = hashlib.sha256(b"The quick brown fox jumps over the lazy dog").hexdigest()
    assert fox_hash == "d7a8fbb307d7809469ca9abcb0082e4f8d5651e46d3cdb762d02d0bf37c9e592", f"Fox hash: {fox_hash}"


def test_double_sha256_bitcoin():
    """Test Bitcoin double SHA-256 hashing."""
    test_data = b"hello"
    first_hash = hashlib.sha256(test_data).digest()
    second_hash = hashlib.sha256(first_hash).digest()
    result = second_hash.hex()
    # Known Bitcoin 'hello' vector
    expected = "9595c9df90075148eb06860365df33584b75bff782a510c6cd4883a419833d50"
    assert result == expected, f"Expected {expected}, got {result}"


def test_file_integrity():
    """Test file integrity checking."""
    test_content = b"PARADOX File Integrity Test"
    file_hash = hashlib.sha256(test_content).hexdigest()
    # Verify integrity
    verified = hashlib.sha256(test_content).hexdigest().lower()
    assert verified == file_hash.lower()
    # Verify mismatch detection
    wrong_hash = "0000000000000000000000000000000000000000000000000000000000000000"
    assert file_hash != wrong_hash


def test_merkle_tree_basic():
    """Test Merkle tree construction with 4 leaves."""
    tx_hashes = [
        hashlib.sha256(b"tx1").hexdigest(),
        hashlib.sha256(b"tx2").hexdigest(),
        hashlib.sha256(b"tx3").hexdigest(),
        hashlib.sha256(b"tx4").hexdigest(),
    ]
    # Build levels
    level = tx_hashes.copy()
    levels = [level.copy()]
    while len(level) > 1:
        next_level = []
        for i in range(0, len(level), 2):
            combined = level[i] + level[i+1]
            parent = hashlib.sha256(hashlib.sha256(bytes.fromhex(combined)).digest()).hexdigest()
            next_level.append(parent)
        levels.append(next_level)
        level = next_level
    root = level[0]
    assert len(levels) == 3  # 4 leaves -> 2 -> 1 root
    assert len(root) == 64  # SHA-256 hex digest


def test_merkle_proof_generation():
    """Test Merkle proof generation."""
    tx_hashes = [
        hashlib.sha256(b"tx1").hexdigest(),
        hashlib.sha256(b"tx2").hexdigest(),
        hashlib.sha256(b"tx3").hexdigest(),
        hashlib.sha256(b"tx4").hexdigest(),
    ]
    # Build tree levels
    level = tx_hashes.copy()
    levels = [level.copy()]
    while len(level) > 1:
        next_level = []
        for i in range(0, len(level), 2):
            combined = level[i] + level[i+1]
            parent = hashlib.sha256(hashlib.sha256(bytes.fromhex(combined)).digest()).hexdigest()
            next_level.append(parent)
        levels.append(next_level)
        level = next_level
    # Generate proof for index 1 (second transaction)
    proof = []
    current_idx = 1
    for level_idx in range(len(levels) - 1):  # Exclude root
        if current_idx % 2 == 0:
            sibling_idx = current_idx + 1
        else:
            sibling_idx = current_idx - 1
        if sibling_idx < len(levels[level_idx]):
            proof.append(levels[level_idx][sibling_idx])
        current_idx //= 2
    assert len(proof) == 2  # 4 leaves -> 2 proof steps


def test_proof_of_work():
    """Test proof-of-work nonce finding."""
    target_prefix = "0000"
    data = "PARADOX"
    found = False
    for nonce in range(100000):
        text = f"{data}{nonce}"
        h = hashlib.sha256(text.encode('utf-8')).hexdigest()
        if h.startswith(target_prefix):
            found = True
            break
    assert found, "PoW not found in 100k attempts with difficulty 4"


def test_block_header_parsing():
    """Test Bitcoin block header field parsing."""
    import struct
    import time
    version_bytes = struct.pack('<I', 1)
    prev_block = b'\x00' * 32
    merkle_root = b'\x00' * 32
    timestamp_bytes = struct.pack('<I', int(time.time()))
    bits_bytes = b'\x1a\x0f\x8e\x0d'
    nonce_bytes = b'\x00' * 4
    header = version_bytes + prev_block + merkle_root + timestamp_bytes + bits_bytes + nonce_bytes
    assert len(header) == 80
    # Parse back
    parsed_version = struct.unpack('<I', header[0:4])[0]
    assert parsed_version == 1


def test_cryptography_import():
    """Test cryptography library imports work."""
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.hashes import SHA256
    assert SHA256 is not None


def test_report_generation():
    """Test JSON report generation."""
    report = {
        "platform": "PARADOX",
        "version": "1.0.0",
        "sha256_test": hashlib.sha256(b"test").hexdigest()
    }
    report_json = json.dumps(report, indent=2)
    parsed = json.loads(report_json)
    assert parsed["platform"] == "PARADOX"
    assert parsed["version"] == "1.0.0"
    assert len(parsed["sha256_test"]) == 64
