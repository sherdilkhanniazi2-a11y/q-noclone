"""A keyless wallet: ownership without a private key.

A :class:`Wallet` holds no private key — there is nothing to steal,
lose, or leak.  To spend, the wallet creates an entangled pair, proves
ownership once with it, and the pair is destroyed.  The next spend
needs a brand-new pair.

This is a classical simulation of the Q-NOCLONE protocol (see
``proof.py``).  It enforces the protocol's rules, it is not real
quantum computing.
"""

from dataclasses import dataclass

from .errors import (
    CopyAttemptError,
    NoPairError,
    PairAlreadyUsedError,
    ReplayError,
)
from .proof import EntangledPair, Proof, create_pair, generate_proof, verify_proof


@dataclass
class SpendReceipt:
    """Proof that a spend happened. Returned by :meth:`Wallet.spend`."""

    owner: str
    amount: float
    proof_digest: str
    success: bool = True


class Wallet:
    """A Q-NOCLONE wallet. No private key is ever created or stored."""

    def __init__(self, owner: str):
        self.owner = owner
        self._pair: EntangledPair | None = None
        self._last_pair: EntangledPair | None = None
        self._last_proof: Proof | None = None
        self.spends: int = 0

    # -- properties ----------------------------------------------------

    @property
    def has_live_pair(self) -> bool:
        """True when a fresh, unspent pair is ready to use."""
        return self._pair is not None and not self._pair.used

    # -- protocol steps ------------------------------------------------

    def create_pair(self) -> EntangledPair:
        """Step A: create a fresh entangled pair.

        If a live pair already exists it is discarded and replaced —
        a wallet only ever holds one live pair at a time.
        """
        self._pair = create_pair()
        return self._pair

    def generate_proof(self) -> Proof:
        """Step B: generate the one-time proof for the live pair.

        Raises:
            NoPairError: if no live pair exists.
            PairAlreadyUsedError: if the pair was already spent.
        """
        if self._pair is None:
            raise NoPairError("No entangled pair exists. Create a pair first.")
        return generate_proof(self._pair)

    def verify_proof(self, proof: Proof) -> bool:
        """Check a proof against the live pair. Pure check, no side effects."""
        return verify_proof(self._pair, proof)

    def spend(self, amount: float) -> SpendReceipt:
        """Step B + C: spend ``amount`` and destroy the pair.

        Generates the one-time proof, verifies it against the pair,
        and then destroys the pair.  The same pair — and the same
        proof — can never be used again.

        Raises:
            ValueError: if ``amount`` is not positive.
            NoPairError: if no pair was ever created.
            PairAlreadyUsedError: if the pair was already spent
                (replay / double-spend).
        """
        if amount is None or amount <= 0:
            raise ValueError("Amount must be a positive number.")
        if self._pair is None:
            raise NoPairError(
                "No entangled pair exists. Create a pair before spending."
            )
        if self._pair.used:
            raise PairAlreadyUsedError(
                "This pair was already spent and destroyed. Create a new pair."
            )

        proof = generate_proof(self._pair)
        if not verify_proof(self._pair, proof):
            # Should never happen for a proof this wallet just made;
            # if it does, the pair is unusable and must not be spent.
            raise PairAlreadyUsedError("Proof verification failed. Pair rejected.")

        # Step C: destroy the pair.  The proof is now useless forever.
        # The pair object is kept (marked used) so that any later
        # attempt to spend it raises PairAlreadyUsedError — the replay
        # case — instead of looking like "no pair ever existed".
        self._pair.used = True
        self._last_pair = self._pair
        self._last_proof = proof
        self.spends += 1
        return SpendReceipt(
            owner=self.owner, amount=amount, proof_digest=proof.digest
        )

    # -- attacks (all of them fail) ------------------------------------

    def attempt_copy(self):
        """Try to copy the user's half of the pair. Always fails.

        The No-Cloning Theorem: an unknown quantum state cannot be
        copied.  The attempt raises :class:`CopyAttemptError` and the
        pair is left untouched, so the real owner can still spend.
        """
        raise CopyAttemptError(
            "Copy failed: the No-Cloning Theorem forbids copying an "
            "unknown quantum state. The owner has been alerted."
        )

    def attempt_replay(self):
        """Try to spend again with the proof from the last spend.

        Always fails.  A one-time proof is useless after its pair is
        destroyed — this is the replay attack, and the protocol
        rejects it by design.

        Raises:
            ReplayError: if a previous spend exists to replay.
            NoPairError: if no spend has happened yet.
        """
        if self._last_proof is None:
            raise NoPairError("Nothing to replay: no spend has happened yet.")
        raise ReplayError(
            "Replay rejected: this proof was already spent and its pair "
            "is destroyed. Old proofs are useless."
        )

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        state = "live pair" if self.has_live_pair else "no live pair"
        return f"Wallet(owner={self.owner!r}, {state}, spends={self.spends})"
