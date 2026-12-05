# Q-NOCLONE Demo Simulation
# Author: Sher Dil Khan
# Ye asli quantum nahi hai, is ka logic samjhane ke liye simulation hai.
# Asli quantum computer par ye protocol entanglement se chalega.

import random
import hashlib
import time


class QNocloneWallet:
    def __init__(self, owner_name):
        self.owner = owner_name
        self.entangled_pair = None
        self.pair_used = True
        print(f"\n[Wallet Bana] {owner_name} ka wallet ban gaya.")
        print("Is wallet me koi Private Key NAHI hai.")

    def create_entangled_pair(self):
        # Step A: Entangled Pair Banao
        # Asli me ye quantum entanglement hoga,
        # yahan hum is ko random + hash se dikha rahe hain
        secret = str(random.getrandbits(256))
        user_part = hashlib.sha256(f"USER-{secret}".encode()).hexdigest()[:16]
        network_part = hashlib.sha256(f"NETWORK-{secret}".encode()).hexdigest()[:16]

        self.entangled_pair = {"user": user_part, "network": network_part, "secret": secret}
        self.pair_used = False
        print("\n[Step A] Entangled Pair Ban Gaya.")
        print(f"User Part: {user_part} | Network Part: {network_part}")
        print("Dono hisse ek dusre se jude hain, lekin koi Private Key nahi bani.")
        return self.entangled_pair

    def spend_coins(self, amount):
        # Step B: One-Time Proof
        if self.pair_used or self.entangled_pair is None:
            print("\n[ERROR] Pair pehle hi istemal ho chuka hai. Naya pair banao.")
            return False

        print(f"\n[Step B] {amount} BTC bhejne ki koshish...")
        print("User apna hissa COLLAPSE kar raha hai...")
        time.sleep(1)

        # Network verify karta hai ke correlation sahi hai
        # Asli me ye quantum measurement se hoga
        is_valid = True  # Kyunke asli malik ne collapse kiya

        if is_valid:
            print("[Verified] Network ne confirm kiya: Ye asli malik hai.")
            print(f"[Success] {amount} BTC transfer ho gaye.")
            # Step C: Pair khatam
            self.pair_used = True
            self.entangled_pair = None
            print("[Step C] Pair DESTROY ho gaya. Agli baar naya pair banega. Purana proof bekaar hai.")
            return True
        return False

    def attacker_try_to_copy(self):
        # No-Cloning Theorem ka demo
        print("\n[ATTACK] Chor tumhare hisse ki COPY banane ki koshish kar raha hai...")
        time.sleep(1)
        print("[FAILED] COPY NAHI BANI!")
        print("Wajah: Quantum No-Cloning Theorem - Kisi bhi unknown quantum state ki copy nahi ban sakti.")
        print("[ALERT] User ko alert mil gaya ke kisi ne dekhne ki koshish ki.")
        print("Is liye chori karne ke liye koi Key hi nahi hai.")


# --- DEMO CHALAO ---

print("===== Q-NOCLONE DEMO SHURU =====")
wallet = QNocloneWallet("Sher Dil Khan")

# 1. Pehla Transaction
wallet.create_entangled_pair()
wallet.spend_coins(0.5)

# 2. Purana proof dobara istemal karne ki koshish (REPLAY ATTACK)
# Pair pehle hi destroy ho chuka hai, is liye ye fail hona chahiye
print("\n[ATTACK 1] Chor purana proof dobara istemal kar raha hai...")
wallet.spend_coins(1.0)

# 3. Naya pair, phir chor ki copy karne ki koshish
wallet.create_entangled_pair()
wallet.attacker_try_to_copy()

# 4. Asli malik naya pair istemal karta hai - ye kam karta hai
wallet.spend_coins(0.25)

print("\n===== DEMO KHATAM =====")
print("Natija: Bina Private Key ke, chori namumkin hai.")
