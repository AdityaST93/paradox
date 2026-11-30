import streamlit as st
import hashlib

st.set_page_config(page_title="PARADOX", layout="wide")

st.title("PARADOX - Bitcoin Cybersecurity Platform")

st.write("Testing basic functionality...")

test_data = "Hello PARADOX"
sha_result = hashlib.sha256(test_data.encode('utf-8')).hexdigest()
st.write(f"SHA-256 of 'Hello PARADOX': {sha_result}")

first_hash = hashlib.sha256(test_data.encode('utf-8')).digest()
second_hash = hashlib.sha256(first_hash).digest()
st.write(f"Double SHA-256: {second_hash.hex()}")

st.success("Basic functionality test passed!")
