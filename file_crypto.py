"""Small in-place file helpers using RFC 8439 ChaCha20-Poly1305.
Install the dependency with: py -m pip install cryptography
Files are stored as 12-byte nonce || ciphertext || 16-byte tag. RFC 8439
defines the cipher, not a file format; other software can interoperate by
splitting the first 12 bytes as the nonce. Keep the key safe.
Run directly or double-click to open the interactive menu.
"""

import os
import secrets
import stat
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305


class FileCryptoError(Exception):
    """Raised when a file cannot be processed or authenticated."""


def generate_key():
    """Return a new random 32-byte key. Save it somewhere secure."""
    return ChaCha20Poly1305.generate_key()

def check_key(key):
    if not isinstance(key, bytes) or len(key) != 32:
        raise ValueError("key must be exactly 32 bytes")

def replace_file(path, data, readonly=False):
    """Write beside the original, then atomically replace it."""
    directory = os.path.dirname(os.path.abspath(path))
    old_mode = stat.S_IMODE(os.stat(path).st_mode)
    new_mode = old_mode & ~0o222 if readonly else old_mode | stat.S_IWRITE
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=directory, delete=False) as temp:
            temp_path = temp.name
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
        os.chmod(temp_path, new_mode)
        # Windows cannot replace a read-only destination.
        os.chmod(path, old_mode | stat.S_IWRITE)
        os.replace(temp_path, path)
    except Exception:
        if os.path.exists(path):
            os.chmod(path, old_mode)
        if temp_path is not None and os.path.exists(temp_path):
            os.unlink(temp_path)
        raise


def encrypt_file(path, key):
    """Encrypt one file in place as nonce || ciphertext || tag."""
    check_key(key)
    with open(path, "rb") as file:
        plaintext = file.read()

    nonce = secrets.token_bytes(12)
    ciphertext_and_tag = ChaCha20Poly1305(key).encrypt(nonce, plaintext, None)
    replace_file(path, nonce + ciphertext_and_tag, readonly=True)
    return True

def decrypt_file(path, key):
    """Decrypt one nonce-prefixed file in place; invalid input raises an error."""
    check_key(key)
    with open(path, "rb") as file:
        contents = file.read()
    if len(contents) < 12 + 16:
        raise FileCryptoError("encrypted file is truncated")
    nonce = contents[:12]
    ciphertext_and_tag = contents[12:]
    try:
        plaintext = ChaCha20Poly1305(key).decrypt(nonce, ciphertext_and_tag, None)
    except InvalidTag as error:
        raise FileCryptoError("wrong key or file is damaged") from error
    replace_file(path, plaintext)
    return True


def process_path(path, action, key):
    """Process one file or all files under a directory, in place.

    Uses at most 30 worker threads. Returns (success_count, failures), where
    failures is a list of (filename, error_message) pairs. Since there is no
    marker/header, files cannot be auto-skipped.
    """
    check_key(key)
    if action not in ("encrypt", "decrypt"):
        raise ValueError('action must be "encrypt" or "decrypt"')
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    if os.path.isfile(path):
        paths = [path]
    elif os.path.isdir(path):
        paths = []
        for root, directories, filenames in os.walk(path):
            paths.extend(os.path.join(root, name) for name in filenames)
    else:
        raise ValueError("path must refer to a regular file or directory")
    operation = encrypt_file if action == "encrypt" else decrypt_file
    successes = 0
    failures = []
    if not paths:
        return successes, failures
    with ThreadPoolExecutor(max_workers=min(30, len(paths))) as executor:
        futures = {executor.submit(operation, filename, key): filename for filename in paths}
        for future in as_completed(futures):
            filename = futures[future]
            try:
                future.result()
                successes += 1
            except Exception as error:
                failures.append((filename, str(error) or type(error).__name__))
    return successes, failures


def main():
    while True:
        print("\n=== RFC 8439 ChaCha20-Poly1305 File Tool ===")
        print("1. Generate 10 random 256-bit keys")
        print("2. Encrypt a file or directory in place")
        print("3. Decrypt a file or directory in place")
        print("0. Exit")
        try:
            choice = input("Select an option: ").strip()
            if choice == "0":
                input("Press Enter to close... ")
                return
            if choice == "1":
                print("\nTen random 256-bit keys (64 hexadecimal characters each):")
                for index in range(10):
                    print(f"{index + 1:2}. {generate_key().hex()}")
                continue
            if choice not in ("2", "3"):
                print("Invalid option. Enter 0, 1, 2, or 3.")
                continue
            action = "encrypt" if choice == "2" else "decrypt"
            path = input("File or directory path: ").strip().strip('"')
            key_text = input("256-bit key (64 hexadecimal characters): ").strip()
            try:
                key = bytes.fromhex(key_text)
                check_key(key)
                successes, failures = process_path(path, action, key)
            except (OSError, ValueError) as error:
                print(f"Operation failed: {error}")
            else:
                print("Operation report:")
                print(f"  Succeeded: {successes}")
                print(f"  Failed:    {len(failures)}")
                for filename, message in failures:
                    print(f"  FAILED: {filename}")
                    print(f"    Reason: {message}")
                    if action == "decrypt":
                        print("    The failed file was not replaced; check its key, integrity, and format.")
                if failures and action == "decrypt":
                    print("  Other files in the batch may have been successfully modified.")
                if successes and action == "encrypt":
                    print("RFC 8439 ChaCha20-Poly1305 output layout (per file):")
                    print("  bytes 0-11:   12-byte nonce")
                    print("  middle bytes: ciphertext")
                    print("  last 16 bytes: Poly1305 authentication tag")
                    print("  AAD: empty")
                    print("For another compatible tool, use the first 12 bytes as the nonce")
                    print("and the remaining bytes as ciphertext || tag.")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            return

if __name__ == "__main__":
    raise SystemExit(main())
