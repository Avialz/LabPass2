import argparse
import hashlib
import hmac
import time
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def read_data(filename):
    parts = Path(filename).read_text(encoding="utf-8").strip().split("*")
    if len(parts) != 12 or parts[:3] != ["$odf$", "1", "1"]:
        raise ValueError("Invalid ODF test data")
    if [parts[4], parts[6], parts[8], parts[10]] != ["32", "16", "16", "0"]:
        raise ValueError("Invalid parameters")
    iterations = int(parts[3])
    checksum = bytes.fromhex(parts[5])
    iv = bytes.fromhex(parts[7])
    salt = bytes.fromhex(parts[9])
    encrypted = bytes.fromhex(parts[11])
    if not 1024 <= iterations <= 999999:
        raise ValueError("Invalid iterations")
    if len(checksum) != 32 or len(iv) != 16 or len(salt) != 16:
        raise ValueError("Invalid field length")
    if len(encrypted) != 1024:
        raise ValueError("Expected 1024 bytes of encrypted test data")
    return iterations, checksum, iv, salt, encrypted


def check_password(password, data):
    iterations, checksum, iv, salt, encrypted = data

    start_key = hashlib.sha256(password.encode("utf-8")).digest()
    key = hashlib.pbkdf2_hmac("sha1", start_key, salt, iterations, dklen=32)

    decryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    decrypted = decryptor.update(encrypted) + decryptor.finalize()

    result = hashlib.sha256(decrypted).digest()
    return hmac.compare_digest(result, checksum)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data")
    parser.add_argument("passwords")
    args = parser.parse_args()

    try:
        data = read_data(args.data)
        passwords = Path(args.passwords).read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError) as error:
        parser.error(str(error))

    start = time.perf_counter()
    found = False

    for checked, password in enumerate(passwords, start=1):
        if check_password(password, data):
            print("Password found:", password)
            print("Checked:", checked)
            found = True
            break

    if not found:
        print("Password not found")
        print("Checked:", len(passwords))

    print(f"Time: {time.perf_counter() - start:.6f} s")


if __name__ == "__main__":
    main()
