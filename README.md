# Q-NOCLONE: A Keyless Bitcoin Protocol Resistant to Quantum Attacks

**Author:** Sher Dil Khan
**Date:** 5 December 2026
**Status:** Draft Proposal — for Bitcoin Security Consortium / BIP Discussion

Bitcoin currently depends on ECDSA over secp256k1. Shor's Algorithm on a
sufficiently large quantum computer can solve the Discrete Logarithm Problem
and derive a Private Key from a Public Key.

Q-NOCLONE removes the Private Key itself. Ownership is proven not by a
mathematical secret, but by a one-time quantum entanglement proof that
cannot be copied, due to the No-Cloning Theorem of physics.

> **Mathematics can be broken. Physics cannot be copied.**

## The Protocol — 3 Steps

- **Step A — Entangled Pair Creation:** When a wallet is created, an
  entangled pair is created. One part stays with the user, one part is
  registered with the network. No Private Key is generated or stored.
- **Step B — One-Time Proof:** To spend coins, the user measures /
  collapses his part. The network part collapses instantly. The network
  verifies the correlation. This proves ownership without revealing any secret.
- **Step C — Destruction and Renewal:** After one use, the pair is
  destroyed. A new pair is created for the next transaction. An old proof
  is useless.

## Why It Is Different

1. **No-Cloning Protection:** An unknown quantum state cannot be copied.
   An attacker cannot copy the user's part to steal it. If he tries to
   observe it, the state collapses and the user is alerted.
2. **No Long-Term Secret:** There is no Private Key stored on a phone,
   paper, or server to be hacked.
3. **Forward Security:** Each transaction uses a new pair. Breaking one
   transaction gives zero access to future funds.

## Hybrid Deployment Plan

- **Phase 1:** For exchanges, banks, and large holders — QKD via
  satellite / fiber (as already demonstrated by the Micius Satellite).
- **Phase 2:** For normal users — a classical simulation of the protocol
  with a Trusted Execution Environment, until the Quantum Internet is available.
- **Phase 3:** Full migration to the quantum network.

## Library v1.0 — `qnoclone` (NEW)

The demo is now a proper tested Python library. Install it:

```bash
pip install -e .
```

Quickstart:

```python
from qnoclone import Wallet

wallet = Wallet("Sher Dil Khan")
wallet.create_pair()        # Step A — fresh entangled pair
proof = wallet.generate_proof()   # Step B — one-time proof
wallet.verify_proof(proof)  # True
wallet.spend(0.5)           # Step B + C — spend, pair destroyed
wallet.attempt_replay()     # raises ReplayError — old proof is useless
wallet.attempt_copy()       # raises CopyAttemptError — no-cloning
```

- **Package:** `qnoclone/` — `wallet.py`, `proof.py`, `errors.py`
- **Tests:** `tests/` — 24 pytest tests, all passing (`python -m pytest`)
- **Tutorial:** [`TUTORIAL.md`](TUTORIAL.md) — step-by-step, beginner friendly
- **Demo:** `q-noclone-demo.py` — same demo as before, now a thin wrapper over the library

> **Honest note:** the library is a **classical simulation** of the
> protocol's logic, not real quantum computing. It enforces the
> protocol's rules (one pair = one spend, pair destroyed on spend,
> replay and copy attacks fail) so developers can run, test and extend
> them today. The real protocol needs a quantum network.

## Demo Simulation (original)

`q-noclone-demo.py` is a **simulation** of the protocol's logic — not real
quantum computing. It shows:

1. A wallet with **no private key**
2. A successful spend via one-time entanglement proof
3. A **replay attack failing** (old proof reused = rejected)
4. A **copy attack failing** (No-Cloning Theorem)
5. A legitimate spend with a fresh pair succeeding

Run it:

```bash
python3 q-noclone-demo.py
```

## Full Paper

The full draft paper (PDF) is published on Zenodo:

- **DOI:** [10.5281/zenodo.24865921](https://doi.org/10.5281/zenodo.24865921)
- **Record:** https://zenodo.org/records/24865921
- Published 5 December 2026, Preprint, Open Access (CC BY 4.0)

## Video

Grant proposal video (37 seconds): https://youtu.be/yJGuc3rn8aM

## Contact

- WhatsApp: +92 329 0489599
- Email: sherdilkhanniazi2@gmail.com
