"""Q-NOCLONE — a keyless Bitcoin protocol (classical simulation).

Ownership is proven by a one-time quantum entanglement proof that
cannot be copied (No-Cloning Theorem).  There is no private key:
nothing to steal, lose, or leak.

IMPORTANT: this package is a classical SIMULATION of the protocol's
logic, not real quantum computing.  The real protocol needs a quantum
network; the simulation lets developers run, test and extend the
rules today.  See the full paper on Zenodo:
https://doi.org/10.5281/zenodo.24865921
"""

from .errors import (
    CopyAttemptError,
    InvalidProofError,
    NoPairError,
    PairAlreadyUsedError,
    QnocloneError,
    ReplayError,
)
from .proof import EntangledPair, Proof, create_pair, generate_proof, verify_proof
from .wallet import SpendReceipt, Wallet

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "Wallet",
    "SpendReceipt",
    "EntangledPair",
    "Proof",
    "create_pair",
    "generate_proof",
    "verify_proof",
    "QnocloneError",
    "NoPairError",
    "PairAlreadyUsedError",
    "ReplayError",
    "InvalidProofError",
    "CopyAttemptError",
]
