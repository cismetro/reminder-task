import bcrypt
import time

password = b"123456"
hash_str = b"$2b$12$SoTNncivpBULwE0L8sk35.pSMAtVJpz/fkDSouHXcQxZRwOLkauFa"

print("Starting verification...")
start = time.time()
try:
    result = bcrypt.checkpw(password, hash_str)
    print(f"Result: {result}. Took {time.time() - start:.3f} seconds")
except Exception as e:
    print("Error:", e)
