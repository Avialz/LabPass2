import argparse
import hashlib
import os
import random
import string
import zlib

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def generate(password, iterations):
    salt = os.urandom(16)
    iv = os.urandom(16)

    # Искусственный XML, достаточно большой после сжатия
    text = "".join(random.Random(42).choices(string.ascii_letters, k=4000))
    content = ("<content>" + text + "</content>").encode("utf-8")
    compressor = zlib.compressobj(wbits=-15)
    compressed = compressor.compress(content) + compressor.flush()

    # Для SHA-256/1K используем ток  первый килобайт сжатых данных
    block = compressed[:1024]
    checksum = hashlib.sha256(block).digest()

    start_key = hashlib.sha256(password.encode("utf-8")).digest()
    key = hashlib.pbkdf2_hmac("sha1", start_key, salt, iterations, dklen=32)

    # Шифруем только первые 1024 байта (целое число блоков AES)
    encryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
    encrypted = encryptor.update(block) + encryptor.finalize()

    return (f"$odf$*1*1*{iterations}*32*{checksum.hex()}"
            f"*16*{iv.hex()}*16*{salt.hex()}*0*{encrypted.hex()}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-p", "--password", required=True)
    parser.add_argument("-i", "--iterations", type=int, default=10000)
    args = parser.parse_args()
    if not 1024 <= args.iterations <= 999999:
        parser.error("Iterations must be between 1024 and 999999")

    print(generate(args.password, args.iterations))


if __name__ == "__main__":
    main()
