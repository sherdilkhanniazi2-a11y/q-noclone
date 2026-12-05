"""Errors raised by the Q-NOCLONE library.

Every failure in the protocol is an explicit error, never a silent
``False`` that a caller might ignore.  A failed spend, a replay and a
copy attempt are all different situations, so they get different
exception types.
"""


class QnocloneError(Exception):
    """Base class for all Q-NOCLONE errors."""


class NoPairError(QnocloneError):
    """Raised when an operation needs a live entangled pair but there is none.

    Either no pair was ever created, or the last pair was already
    destroyed by a spend.
    """


class PairAlreadyUsedError(QnocloneError):
    """Raised when a pair that was already spent is used again.

    This is the replay / double-spend case: a one-time proof can only
    ever be used once, because spending destroys the pair.
    """


class ReplayError(PairAlreadyUsedError):
    """Raised when an old, already-spent proof is presented again.

    A subclass of :class:`PairAlreadyUsedError`, so catching the parent
    also catches replays.
    """


class InvalidProofError(QnocloneError):
    """Raised when a proof does not match the pair it claims to belong to.

    In the simulation this means a field of the proof was tampered
    with.  In the real protocol it would mean the measurement
    correlation does not check out.
    """


class CopyAttemptError(QnocloneError):
    """Raised when someone tries to copy the user's half of a pair.

    The quantum No-Cloning Theorem says an unknown quantum state
    cannot be copied.  The attempt always fails and the pair is left
    untouched, so the real owner can still spend afterwards.
    """
