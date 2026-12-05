# Q-NOCLONE Demo Simulation
# Author: Sher Dil Khan
# Ye asli quantum nahi hai, is ka logic samjhane ke liye simulation hai.
# Asli quantum computer par ye protocol entanglement se chalega.
#
# v1.0: ye demo ab qnoclone library ko istemal karta hai.
# Library: qnoclone/  |  Tests: tests/  |  Tutorial: TUTORIAL.md

import time

from qnoclone import CopyAttemptError, PairAlreadyUsedError, Wallet


def main():
    print("===== Q-NOCLONE DEMO SHURU =====")
    wallet = Wallet("Sher Dil Khan")

    print(f"\n[Wallet Bana] {wallet.owner} ka wallet ban gaya.")
    print("Is wallet me koi Private Key NAHI hai.")

    # 1. Pehla Transaction
    wallet.create_pair()
    print("\n[Step A] Entangled Pair Ban Gaya.")
    print("Dono hisse ek dusre se jude hain, lekin koi Private Key nahi bani.")
    print("\n[Step B] 0.5 BTC bhejne ki koshish...")
    print("User apna hissa COLLAPSE kar raha hai...")
    time.sleep(1)
    receipt = wallet.spend(0.5)
    print("[Verified] Network ne confirm kiya: Ye asli malik hai.")
    print(f"[Success] {receipt.amount} BTC transfer ho gaye.")
    print("[Step C] Pair DESTROY ho gaya. Agli baar naya pair banega. Purana proof bekaar hai.")

    # 2. Purana proof dobara istemal karne ki koshish (REPLAY ATTACK)
    # Pair pehle hi destroy ho chuka hai, is liye ye fail hona chahiye
    print("\n[ATTACK 1] Chor purana proof dobara istemal kar raha hai...")
    try:
        wallet.spend(1.0)
        print("[GALTI] Replay kamyab ho gaya — ye kabhi nahi hona chahiye!")
    except PairAlreadyUsedError:
        print("\n[ERROR] Pair pehle hi istemal ho chuka hai. Naya pair banao.")
        print("[REPLAY FAILED] Purana proof bekaar hai.")

    # 3. Naya pair, phir chor ki copy karne ki koshish
    wallet.create_pair()
    print("\n[Step A] Naya Entangled Pair Ban Gaya.")
    print("\n[ATTACK] Chor tumhare hisse ki COPY banane ki koshish kar raha hai...")
    time.sleep(1)
    try:
        wallet.attempt_copy()
    except CopyAttemptError:
        print("[FAILED] COPY NAHI BANI!")
        print("Wajah: Quantum No-Cloning Theorem - Kisi bhi unknown quantum state ki copy nahi ban sakti.")
        print("[ALERT] User ko alert mil gaya ke kisi ne dekhne ki koshish ki.")
        print("Is liye chori karne ke liye koi Key hi nahi hai.")

    # 4. Asli malik naya pair istemal karta hai - ye kam karta hai
    receipt = wallet.spend(0.25)
    print(f"\n[Success] Asli malik ne {receipt.amount} BTC bhej diye. Pair destroy ho gaya.")

    print("\n===== DEMO KHATAM =====")
    print("Natija: Bina Private Key ke, chori namumkin hai.")


if __name__ == "__main__":
    main()
