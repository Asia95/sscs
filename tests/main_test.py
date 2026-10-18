import base64
import json
import sys
from typing import Any
from unittest.mock import patch

import pytest

import main

# A log entry shaped like the one Rekor returns]
BODY = {
    "spec": {
        "signature": {
            "content": base64.b64encode(b"signature").decode(),
            "publicKey": {"content": base64.b64encode(b"certificate").decode()},
        }
    }
}
ENTRY = {
    "body": base64.b64encode(json.dumps(BODY).encode()).decode(),
    "verification": {
        "inclusionProof": {
            "logIndex": 42,
            "treeSize": 100,
            "hashes": ["aa", "bb"],
            "rootHash": "cc",
        }
    },
}
CHECKPOINT = {"treeID": "123", "treeSize": 200, "rootHash": "latest"}


def test_validate_log_index_accepts_valid_index() -> None:
    main.validate_log_index(0)
    main.validate_log_index(126574567)


@pytest.mark.parametrize("bad", [-1, "5", 3.5, None])
def test_validate_log_index_rejects_invalid_values(bad: Any) -> None:
    with pytest.raises(ValueError):
        main.validate_log_index(bad)


@patch("main.requests.get")
def test_get_log_entry_returns_entry(mock_get):
    mock_get.return_value.json.return_value = {"some-uuid": ENTRY}

    assert main.get_log_entry(42) == ENTRY
    assert mock_get.call_args.kwargs["params"] == {"logIndex": 42}


@patch("main.requests.get")
def test_get_log_entry_rejects_negative_index(mock_get):
    with pytest.raises(ValueError):
        main.get_log_entry(-5)
    mock_get.assert_not_called()


def test_get_verification_proof_extracts_fields():
    proof = main.get_verification_proof(ENTRY)

    assert proof["leaf_hash"] == main.compute_leaf_hash(ENTRY["body"])
    assert proof["index"] == 42
    assert proof["tree_size"] == 100
    assert proof["hashes"] == ["aa", "bb"]
    assert proof["root_hash"] == "cc"


@patch("main.verify_inclusion")
@patch("main.verify_artifact_signature")
@patch("main.extract_public_key", return_value=b"public key")
@patch("main.requests.get")
def test_inclusion_success(
    mock_get, mock_extract, mock_verify_sig, mock_verify_incl, tmp_path, capsys
):
    artifact = tmp_path / "artifact.md"
    artifact.write_text("hello")
    mock_get.return_value.json.return_value = {"some-uuid": ENTRY}

    main.inclusion(42, str(artifact))

    leaf_hash = main.compute_leaf_hash(ENTRY["body"])
    mock_extract.assert_called_once_with(b"certificate")
    mock_verify_sig.assert_called_once_with(b"signature", b"public key", str(artifact))
    assert mock_verify_incl.call_args.args[1:] == (
        42,
        100,
        leaf_hash,
        ["aa", "bb"],
        "cc",
    )
    assert "Offline verification successful" in capsys.readouterr().out


@patch("main.verify_consistency")
@patch("main.requests.get")
def test_consistency_success(mock_get, mock_verify, capsys):
    mock_get.return_value.json.side_effect = [CHECKPOINT, {"hashes": ["h1", "h2"]}]
    prev = {"treeID": "123", "treeSize": 150, "rootHash": "old"}

    main.consistency(prev)

    assert mock_verify.call_args.args[1:] == (150, 200, ["h1", "h2"], "old", "latest")
    assert "Consistency verification successful" in capsys.readouterr().out


@patch("main.consistency")
@patch("main.inclusion")
@patch("main.requests.get")
def test_cli_runs_every_command(
    mock_get, mock_inclusion, mock_consistency, tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    mock_get.return_value.json.return_value = CHECKPOINT
    argv = [
        "main.py",
        "-d",
        "-c",
        "--inclusion",
        "42",
        "--artifact",
        "artifact.md",
        "--consistency",
        "--tree-id",
        "123",
        "--tree-size",
        "150",
        "--root-hash",
        "old",
    ]

    with patch.object(sys, "argv", argv):
        main.main()

    out = capsys.readouterr().out
    assert "enabled debug mode" in out
    assert json.loads((tmp_path / "checkpoint.json").read_text()) == CHECKPOINT
    mock_inclusion.assert_called_once_with(42, "artifact.md", True)
    mock_consistency.assert_called_once_with(
        {"treeID": "123", "treeSize": 150, "rootHash": "old"}, True
    )
