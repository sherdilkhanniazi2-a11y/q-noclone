"""Unit tests for the Q-NOCLONE library v1.0.

These tests pin down the protocol's promises:

* a fresh pair spends exactly once, and the spend succeeds;
* a destroyed pair can never be spent again (replay / double-spend);
* a copy attempt always fails — and leaves the pair usable;
* a tampered proof is rejected by verification;
* the wallet never has a private key.

Run with:  python -m pytest
"""

import subprocess
import sys
from pathlib import Path

import pytest

from qnoclone import (
    CopyAttemptError,
    NoPairError,
    PairAlreadyUsedError,
    Proof,
    ReplayError,
    Wallet,
    create_pair,
    generate_proof,
    verify_proof,
)


# ----------------------------------------------------------------------
# Happy path
# ----------------------------------------------------------------------


def test_fresh_pair_spend_succeeds():
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    receipt = wallet.spend(0.5)
    assert receipt.success is True
    assert receipt.amount == 0.5
    assert receipt.owner == "Sher Dil Khan"
    assert receipt.proof_digest  # a digest was recorded
    assert wallet.spends == 1
    assert wallet.has_live_pair is False


def test_valid_proof_verifies():
    pair = create_pair()
    proof = generate_proof(pair)
    assert verify_proof(pair, proof) is True


def test_wallet_proof_round_trip():
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    proof = wallet.generate_proof()
    assert wallet.verify_proof(proof) is True


def test_new_pair_after_spend_works():
    """After a spend destroys the pair, a fresh pair spends fine."""
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    wallet.spend(0.5)
    wallet.create_pair()
    receipt = wallet.spend(0.25)
    assert receipt.success is True
    assert wallet.spends == 2


# ----------------------------------------------------------------------
# Replay and double-spend — must FAIL
# ----------------------------------------------------------------------


def test_replay_of_destroyed_pair_fails():
    """The original PDF demo had a bug here: the replay SUCCEEDED.
    It must fail.  Spending destroys the pair, so a second spend on
    the same pair is impossible.
    """
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    wallet.spend(0.5)
    with pytest.raises(PairAlreadyUsedError):
        wallet.spend(1.0)


def test_attempt_replay_raises_replay_error():
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    wallet.spend(0.5)
    with pytest.raises(ReplayError):
        wallet.attempt_replay()


def test_double_spend_fails():
    """Two spends on one pair: the first succeeds, the second fails."""
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    assert wallet.spend(0.5).success is True
    with pytest.raises(PairAlreadyUsedError):
        wallet.spend(0.5)
    assert wallet.spends == 1  # only one spend ever counted


def test_old_proof_no_longer_verifies_after_spend():
    """After the pair is destroyed, its old proof is useless."""
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    proof = wallet.generate_proof()
    assert wallet.verify_proof(proof) is True
    wallet.spend(0.5)
    assert wallet.verify_proof(proof) is False


def test_attempt_replay_with_no_spend_raises():
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    with pytest.raises(NoPairError):
        wallet.attempt_replay()


def test_spend_without_pair_raises():
    wallet = Wallet("Sher Dil Khan")
    with pytest.raises(NoPairError):
        wallet.spend(0.5)


def test_generate_proof_without_pair_raises():
    wallet = Wallet("Sher Dil Khan")
    with pytest.raises(NoPairError):
        wallet.generate_proof()


# ----------------------------------------------------------------------
# Copy attack — must FAIL, and must not break the pair
# ----------------------------------------------------------------------


def test_copy_attack_fails():
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    with pytest.raises(CopyAttemptError):
        wallet.attempt_copy()


def test_copy_attack_leaves_pair_usable():
    """The No-Cloning Theorem stops the copy — the owner can still spend."""
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    with pytest.raises(CopyAttemptError):
        wallet.attempt_copy()
    assert wallet.has_live_pair is True
    assert wallet.spend(0.25).success is True


# ----------------------------------------------------------------------
# Tampered proofs — verification must reject them
# ----------------------------------------------------------------------


def _tampered(proof: Proof, **changes) -> Proof:
    fields = {
        "user_part": proof.user_part,
        "network_part": proof.network_part,
        "nonce": proof.nonce,
        "digest": proof.digest,
    }
    fields.update(changes)
    return Proof(**fields)


def test_tampered_digest_rejected():
    pair = create_pair()
    proof = generate_proof(pair)
    bad = _tampered(proof, digest="0" * 64)
    assert verify_proof(pair, bad) is False


def test_tampered_user_part_rejected():
    pair = create_pair()
    proof = generate_proof(pair)
    bad = _tampered(proof, user_part="deadbeefdeadbeef")
    assert verify_proof(pair, bad) is False


def test_tampered_network_part_rejected():
    pair = create_pair()
    proof = generate_proof(pair)
    bad = _tampered(proof, network_part="deadbeefdeadbeef")
    assert verify_proof(pair, bad) is False


def test_tampered_nonce_rejected():
    pair = create_pair()
    proof = generate_proof(pair)
    bad = _tampered(proof, nonce="00" * 16)
    assert verify_proof(pair, bad) is False


def test_proof_from_another_pair_rejected():
    """A proof made for pair A does not verify against pair B."""
    pair_a = create_pair()
    pair_b = create_pair()
    proof_a = generate_proof(pair_a)
    assert verify_proof(pair_b, proof_a) is False


def test_verify_with_no_pair_returns_false():
    proof = generate_proof(create_pair())
    assert verify_proof(None, proof) is False
    assert verify_proof(create_pair(), None) is False


# ----------------------------------------------------------------------
# Input validation and keyless honesty
# ----------------------------------------------------------------------


def test_spend_invalid_amount_rejected():
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    with pytest.raises(ValueError):
        wallet.spend(0)
    with pytest.raises(ValueError):
        wallet.spend(-1.0)


def test_wallet_has_no_private_key():
    """The whole point of Q-NOCLONE: there is no private key anywhere."""
    wallet = Wallet("Sher Dil Khan")
    assert not hasattr(wallet, "private_key")
    assert not hasattr(wallet, "secret")
    assert not hasattr(wallet, "seed")
    assert "private_key" not in dir(wallet)


def test_proof_carries_no_secret():
    """A proof must never contain the shared value it was built from."""
    pair = create_pair()
    proof = generate_proof(pair)
    assert not hasattr(proof, "secret")
    assert not hasattr(proof, "_secret")
    assert pair._secret not in (
        proof.user_part,
        proof.network_part,
        proof.nonce,
        proof.digest,
    )


def test_new_pair_replaces_old_live_pair():
    """Creating a second pair discards the first — one live pair only."""
    wallet = Wallet("Sher Dil Khan")
    wallet.create_pair()
    old_proof = wallet.generate_proof()
    wallet.create_pair()
    assert wallet.verify_proof(old_proof) is False
    assert wallet.spend(0.1).success is True


# ----------------------------------------------------------------------
# The original demo script still runs end-to-end
# ----------------------------------------------------------------------


def test_demo_script_runs():
    demo = Path(__file__).resolve().parent.parent / "q-noclone-demo.py"
    result = subprocess.run(
        [sys.executable, str(demo)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert "DEMO KHATAM" in result.stdout
    assert "FAILED" in result.stdout  # the copy attack fails, as it must
    assert "ERROR" in result.stdout  # the replay attack is rejected
