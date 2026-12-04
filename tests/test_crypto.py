import unittest

from hacker_notes.crypto import (
    CryptoError,
    decrypt_text,
    encrypt_text,
    is_encrypted,
)


class CryptoTest(unittest.TestCase):
    def test_roundtrip(self):
        plaintext = "linha um\nlinha dois\n\nacentuação: ção, ã, é, 日本語"
        envelope = encrypt_text(plaintext, "chave-secreta")
        self.assertTrue(is_encrypted(envelope))
        self.assertNotIn(plaintext, envelope)
        self.assertEqual(decrypt_text(envelope, "chave-secreta"), plaintext)

    def test_empty_text(self):
        envelope = encrypt_text("", "chave")
        self.assertEqual(decrypt_text(envelope, "chave"), "")

    def test_wrong_passphrase(self):
        envelope = encrypt_text("segredo", "correta")
        with self.assertRaises(CryptoError):
            decrypt_text(envelope, "errada")

    def test_tamper_detected(self):
        envelope = encrypt_text("segredo", "chave")
        lines = envelope.splitlines()
        body = lines[1]
        changed = body[:10] + ("A" if body[10] != "A" else "B") + body[11:]
        tampered = "\n".join([lines[0], changed]) + "\n"
        with self.assertRaises(CryptoError):
            decrypt_text(tampered, "chave")

    def test_not_encrypted(self):
        self.assertFalse(is_encrypted("nota normal"))
        with self.assertRaises(CryptoError):
            decrypt_text("nota normal", "chave")

    def test_empty_passphrase(self):
        with self.assertRaises(CryptoError):
            encrypt_text("texto", "")
        envelope = encrypt_text("texto", "chave")
        with self.assertRaises(CryptoError):
            decrypt_text(envelope, "")


if __name__ == "__main__":
    unittest.main()
