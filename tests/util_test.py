import datetime

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from util import extract_public_key, verify_artifact_signature

DATA = b"hello world\n"


def new_key():
    return ec.generate_private_key(ec.SECP256R1())


def public_pem(private_key):
    return private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )


def make_cert(private_key):
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now)
        .not_valid_after(now + datetime.timedelta(days=1))
        .sign(private_key, hashes.SHA256())
    )
    return cert.public_bytes(serialization.Encoding.PEM)


def sign(private_key, data=DATA):
    return private_key.sign(data, ec.ECDSA(hashes.SHA256()))


def write_artifact(tmp_path, data=DATA):
    path = tmp_path / "artifact.md"
    path.write_bytes(data)
    return str(path)


def test_extract_public_key_matches_certificate_key():
    key = new_key()
    result = extract_public_key(make_cert(key))

    assert result.startswith(b"-----BEGIN PUBLIC KEY-----")
    assert result == public_pem(key)


def test_extract_public_key_rejects_invalid_certificate():
    with pytest.raises(ValueError):
        extract_public_key(b"not a certificate")


def test_valid_signature_passes(tmp_path, capsys):
    key = new_key()
    public_key = extract_public_key(make_cert(key))

    verify_artifact_signature(sign(key), public_key, write_artifact(tmp_path))

    assert capsys.readouterr().out == ""


def test_tampered_artifact_is_rejected(tmp_path, capsys):
    key = new_key()
    artifact = write_artifact(tmp_path, b"different content")

    with pytest.raises(ValueError, match="Signature is invalid"):
        verify_artifact_signature(sign(key), public_pem(key), artifact)


def test_signature_from_other_key_is_rejected(tmp_path, capsys):
    signature = sign(new_key())
    other_public_key = public_pem(new_key())

    with pytest.raises(ValueError, match="Signature is invalid"):
        verify_artifact_signature(signature, other_public_key, write_artifact(tmp_path))
