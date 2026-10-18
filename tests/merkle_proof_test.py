import base64
import hashlib

import pytest

from merkle_proof import (
    DefaultHasher,
    Hasher,
    RootMismatchError,
    compute_leaf_hash,
    verify_consistency,
    verify_inclusion,
)


def leaf_hashes(n):
    return [DefaultHasher.hash_leaf(f"leaf {i}".encode()) for i in range(n)]


def split_point(n):
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def tree_root(leaves):
    if len(leaves) == 1:
        return leaves[0]
    k = split_point(len(leaves))
    return DefaultHasher.hash_children(tree_root(leaves[:k]), tree_root(leaves[k:]))


def inclusion_path(index, leaves):
    if len(leaves) == 1:
        return []
    k = split_point(len(leaves))
    if index < k:
        return inclusion_path(index, leaves[:k]) + [tree_root(leaves[k:])]
    return inclusion_path(index - k, leaves[k:]) + [tree_root(leaves[:k])]


def consistency_path(m, leaves, complete=True):
    n = len(leaves)
    if m == n:
        return [] if complete else [tree_root(leaves)]
    k = split_point(n)
    if m <= k:
        return consistency_path(m, leaves[:k], complete) + [tree_root(leaves[k:])]
    return consistency_path(m - k, leaves[k:], False) + [tree_root(leaves[:k])]


def to_hex(hashes):
    return [h.hex() for h in hashes]


def test_hasher_uses_rfc6962_prefixes():
    assert DefaultHasher.size() == 32
    assert DefaultHasher.empty_root() == hashlib.sha256(b"").digest()
    assert DefaultHasher.hash_leaf(b"x") == hashlib.sha256(b"\x00x").digest()
    assert DefaultHasher.hash_children(b"a", b"b") == hashlib.sha256(b"\x01ab").digest()


def test_hasher_with_other_hash_function():
    hasher = Hasher(hashlib.sha512)
    assert hasher.size() == 64
    assert hasher.hash_leaf(b"x") == hashlib.sha512(b"\x00x").digest()


def test_compute_leaf_hash():
    body = base64.b64encode(b'{"kind": "hashedrekord"}').decode()
    expected = hashlib.sha256(b'\x00{"kind": "hashedrekord"}').hexdigest()
    assert compute_leaf_hash(body) == expected


@pytest.mark.parametrize("size", [1, 2, 3, 5, 7, 8])
def test_verify_inclusion_accepts_every_leaf(size):
    leaves = leaf_hashes(size)
    root = tree_root(leaves).hex()
    for index in range(size):
        proof = to_hex(inclusion_path(index, leaves))
        verify_inclusion(DefaultHasher, index, size, leaves[index].hex(), proof, root)


def test_verify_inclusion_rejects_wrong_root():
    leaves = leaf_hashes(5)
    proof = to_hex(inclusion_path(2, leaves))
    with pytest.raises(RootMismatchError):
        verify_inclusion(DefaultHasher, 2, 5, leaves[2].hex(), proof, "00" * 32)


def test_verify_inclusion_rejects_wrong_leaf():
    leaves = leaf_hashes(5)
    proof = to_hex(inclusion_path(2, leaves))
    root = tree_root(leaves).hex()
    with pytest.raises(RootMismatchError):
        verify_inclusion(DefaultHasher, 2, 5, leaves[3].hex(), proof, root)


@pytest.mark.parametrize("size2", [2, 3, 5, 7, 8])
def test_verify_consistency_accepts_every_older_size(size2):
    leaves = leaf_hashes(size2)
    root2 = tree_root(leaves).hex()
    for size1 in range(1, size2):
        root1 = tree_root(leaves[:size1]).hex()
        proof = to_hex(consistency_path(size1, leaves))
        verify_consistency(DefaultHasher, size1, size2, proof, root1, root2)


def test_verify_consistency_rejects_wrong_root():
    leaves = leaf_hashes(7)
    root1 = tree_root(leaves[:3]).hex()
    proof = to_hex(consistency_path(3, leaves))
    with pytest.raises(RootMismatchError):
        verify_consistency(DefaultHasher, 3, 7, proof, root1, "00" * 32)
