import sys
import uuid
import random

def generate_mock_fir():
    districts = ["Bengaluru Urban", "Mysuru", "Mangaluru", "Hubballi-Dharwad", "Belagavi"]
    acts = ["IPC 302", "IPC 420", "IPC 395", "BNSS 111", "NDPS Act"]
    
    fir_id = str(uuid.uuid4())
    fir_num = f"FIR-{random.randint(10000, 99999)}/2026"
    district = random.choice(districts)
    act = random.choice(acts)
    
    print(f"[SEED] Created FIR: {fir_num} | District: {district} | Act: {act}")
    return fir_id

if __name__ == "__main__":
    print("Initializing Karnataka Police Mock Data Generator...")
    for _ in range(10):
        generate_mock_fir()
    print("✅ Mock Data Seeding Complete. 10 Synthetic FIRs generated.")
