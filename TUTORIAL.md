# Q-NOCLONE Tutorial — Build a Keyless Wallet in 10 Minutes

> **Honest note first:** this is a **classical simulation** of the
> Q-NOCLONE protocol, not real quantum computing. There is no
> entanglement in this code — hashes stand in for the correlation a
> real entangled pair would have. What the simulation *does* enforce
> are the protocol's real rules: one pair = one spend, the pair is
> destroyed by spending, old proofs are useless, and a copy attempt
> always fails. The full paper is on Zenodo:
> https://doi.org/10.5281/zenodo.24865921

## What you will build

A wallet with **no private key**. You will:

1. Create an entangled pair
2. Spend with a one-time proof
3. Watch a replay attack fail
4. Watch a copy attack fail
5. Spend again with a fresh pair

## Step 0 — What you need

- Python 3.9 or newer (`python3 --version`)
- `git` (only if you want the code from GitHub)
- No other dependencies. The library uses only Python's standard library.

## Step 1 — Get the code

```bash
git clone https://github.com/sherdilkhanniazi2-a11y/q-noclone.git
cd q-noclone
```

## Step 2 — (Recommended) Make a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

## Step 3 — Install the library

```bash
pip install -e .
```

You should see `Successfully installed qnoclone-1.0.0`.

## Step 4 — Run the demo

```bash
python3 q-noclone-demo.py
```

You will see the whole story: a wallet is created, 0.5 BTC is spent,
a replay attack is rejected, a copy attack fails, and the real owner
spends 0.25 BTC with a fresh pair.

## Step 5 — Use the library yourself

Open a Python shell (`python3`) and try this:

```python
from qnoclone import Wallet

# 1. Wallet banao — koi private key nahi banti
wallet = Wallet("Sher Dil Khan")

# 2. Entangled pair banao (Step A)
pair = wallet.create_pair()
print("Pair ready:", wallet.has_live_pair)   # True

# 3. Proof banao aur check karo (Step B)
proof = wallet.generate_proof()
print("Proof valid:", wallet.verify_proof(proof))   # True

# 4. Spend karo — pair destroy ho jata hai (Step C)
receipt = wallet.spend(0.5)
print("Spent:", receipt.amount, "BTC")
print("Pair ab live hai?", wallet.has_live_pair)   # False
```

## Step 6 — Try to break it (it should not break)

```python
from qnoclone import CopyAttemptError, PairAlreadyUsedError, Wallet

wallet = Wallet("Sher Dil Khan")
wallet.create_pair()

# Copy attack — hamesha fail hota hai
try:
    wallet.attempt_copy()
except CopyAttemptError as e:
    print("Copy failed, as it must:", e)

# Copy ke baad bhi asli malik spend kar sakta hai
wallet.spend(0.25)
print("Owner spent after the attack. Pair was untouched by the copy.")

# Replay attack — purana proof dobara istemal karo
try:
    wallet.attempt_replay()
except PairAlreadyUsedError as e:
    print("Replay rejected:", e)

# Double-spend — ek hi pair se do baar spend
try:
    wallet.spend(1.0)
except PairAlreadyUsedError as e:
    print("Double-spend rejected:", e)
```

## Step 7 — Tamper with a proof

```python
from qnoclone import create_pair, generate_proof, verify_proof
from dataclasses import replace

pair = create_pair()
proof = generate_proof(pair)
print("Real proof:", verify_proof(pair, proof))          # True

fake = replace(proof, digest="0" * 64)   # digest badal diya
print("Tampered proof:", verify_proof(pair, fake))       # False
```

Any change to any field of a proof makes verification fail.

## Step 8 — Run the tests

```bash
pip install pytest
python -m pytest -v
```

You should see **24 passed**. The tests cover:

| Test group | What it proves |
|---|---|
| Fresh-pair spend | A new pair spends successfully |
| Replay | Spending destroys the pair; a second spend fails |
| Double-spend | One pair = one spend, never two |
| Copy attack | Copying always fails, pair survives for the owner |
| Tampered proof | Changing any proof field breaks verification |
| No private key | The wallet has no `private_key` attribute at all |
| Demo script | The original demo still runs end to end |

## The public API (cheat sheet)

```python
from qnoclone import Wallet, create_pair, generate_proof, verify_proof
from qnoclone import (
    QnocloneError, NoPairError, PairAlreadyUsedError,
    ReplayError, InvalidProofError, CopyAttemptError,
)

wallet = Wallet("Your Name")
wallet.create_pair()          # Step A — fresh entangled pair
wallet.generate_proof()       # Step B — one-time proof
wallet.verify_proof(proof)    # True / False, pure check
wallet.spend(0.5)             # Step B + C — spend, destroy pair
wallet.attempt_copy()         # raises CopyAttemptError, always
wallet.attempt_replay()       # raises ReplayError after a spend
wallet.has_live_pair          # True when a fresh pair is ready
```

Errors are explicit on purpose: a failed spend raises an exception
instead of returning a silent `False` you might ignore.
`ReplayError` is a subclass of `PairAlreadyUsedError`, so catching
the parent catches replays too.

## FAQ

**Is this real quantum computing?**
No. This is a simulation of the protocol's logic, written in plain
Python. The real protocol needs a quantum network (QKD, entanglement
distribution). The simulation exists so developers can run, test and
extend the rules today.

**Where is the private key?**
There isn't one. That is the whole idea. `Wallet` has no
`private_key` attribute — the tests check this explicitly.

**Can I use this for real Bitcoin?**
No. This library does not touch the Bitcoin network, real wallets, or
real money. It is a research prototype and a teaching tool.

**What next?**
The roadmap in the paper: Phase 1 QKD for exchanges and large
holders, Phase 2 classical simulation with a Trusted Execution
Environment for normal users, Phase 3 full quantum network.

## Links

- Paper (Zenodo): https://doi.org/10.5281/zenodo.24865921
- Code (GitHub): https://github.com/sherdilkhanniazi2-a11y/q-noclone
- Video (YouTube): https://youtu.be/yJGuc3rn8aM
- Author: Sher Dil Khan — sherdilkhanniazi2@gmail.com
