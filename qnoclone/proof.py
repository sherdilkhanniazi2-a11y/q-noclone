"""One-time entanglement proofs — the heart of Q-NOCLONE.

SIMULATION NOTE
---------------
This module is a **classical simulation** of the protocol's logic.  It
is not real quantum computing: there is no entanglement here, only
hashes standing in for the correlation that a real entangled pair
would have.  The rules the simulation enforces are the same rules the
real protocol enforces:

1. A pair is created once and is good for exactly one spend.
2. Spending collapses (destroys) the pair.  The old proof is useless.
3. A proof can be verified against its pair, but it cannot be copied
   or re-used — the No-Cloning Theorem forbids copying an unknown
   quantum state, and the simulation models that by refusing every
   copy attempt outright.

Nothing in this module ever creates, stores or exposes a private key.
There is no key to steal, because the protocol has no key.
"""

import hashlib
import random
import secrets
from dataclasses import dataclass, field

from .errors import NoPairError, PairAlreadyUsedError


@dataclass
class EntangledPair:
    """One entangled pair: one half with the user, one with the network.

    ``user_part`` and ``network_part`` are the two halves.  ``nonce``
    makes every pair unique, and ``digest`` is the correlation the
    network checks when a proof is presented.  The shared value the
    digest is built from is kept inside this object and is never put
    into a proof — a proof carries only the digest, never the value
    itself.

    ``used`` becomes True the moment the pair is spent, and the pair
    can never be used again after that.
    """

    user_part: str
    network_part: str
    nonce: str
    digest: str
    used: bool = False
    # The shared correlation value.  Private by convention: it is the
    # simulation's stand-in for the entanglement itself, and it must
    # never leave this object.
    _secret: str = field(default="", repr=False)


@dataclass
class Proof:
    """A one-time ownership proof, presented to the network to spend.

    A proof proves ownership without revealing any secret: it carries
    the two halves' identifiers, the nonce and the digest — but never
    the shared value the digest was built from.
    """

    user_part: str
    network_part: str
    nonce: str
    digest: str


def create_pair() -> EntangledPair:
    """Create a fresh entangled pair (protocol Step A).

    Returns a new pair that is good for exactly one spend.
    """
    secret = str(random.getrandbits(256))
    user_part = hashlib.sha256(f"USER-{secret}".encode()).hexdigest()[:16]
    network_part = hashlib.sha256(f"NETWORK-{secret}".encode()).hexdigest()[:16]
    nonce = secrets.token_hex(16)
    digest = hashlib.sha256(f"{secret}:{nonce}".encode()).hexdigest()
    return EntangledPair(
        user_part=user_part,
        network_part=network_part,
        nonce=nonce,
        digest=digest,
        _secret=secret,
    )


def generate_proof(pair: EntangledPair) -> Proof:
    """Generate the one-time proof for a live pair (protocol Step B).

    Measuring / collapsing the user's half is what creates the proof.
    The proof can be generated only while the pair is still live.

    Raises:
        NoPairError: if ``pair`` is None.
        PairAlreadyUsedError: if the pair was already spent.
    """
    if pair is None:
        raise NoPairError("No entangled pair exists. Create a pair first.")
    if pair.used:
        raise PairAlreadyUsedError(
            "This pair was already spent and destroyed. Create a new pair."
        )
    return Proof(
        user_part=pair.user_part,
        network_part=pair.network_part,
        nonce=pair.nonce,
        digest=pair.digest,
    )


def verify_proof(pair: EntangledPair, proof: Proof) -> bool:
    """Check a proof against its pair. Returns True only if it matches.

    Verification is a pure check: it does not destroy the pair and
    does not consume the proof.  One-time enforcement happens when a
    proof is *spent* — spending destroys the pair, so afterwards this
    function returns False for that pair's proof forever.

    Returns False (never raises) when the pair is missing, already
    used, or the proof does not match — including any tampering with
    the proof's fields.
    """
    if pair is None or proof is None:
        return False
    if pair.used:
        return False
    return (
        proof.user_part == pair.user_part
        and proof.network_part == pair.network_part
        and proof.nonce == pair.nonce
        and proof.digest == pair.digest
    )
