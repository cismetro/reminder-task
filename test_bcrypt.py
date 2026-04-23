import bcrypt

# Let's test the hash logic directly
# intranetsaudemarcio hash from before: $2y$10$D4i/kNdH... we don't know the rest.
# Let's generate a hash in PHP $2y$ format to test.
pass_str = "123456" # we'll use a known string
hash_2b = bcrypt.hashpw(pass_str.encode(), bcrypt.gensalt())
hash_2y = hash_2b.decode().replace("$2b$", "$2y$")

print("Generated dummy $2y$ hash:", hash_2y)

# Now test our logic:
stored_hash = hash_2y
password = "123456"

if stored_hash.startswith("$2y$"):
    check_hash = stored_hash.replace("$2y$", "$2b$", 1)
    print("Executing checkpw with check_hash:", check_hash)
    if bcrypt.checkpw(password.encode(), check_hash.encode()):
        print("SUCCESS! $2y$ workaround logic works.")
    else:
        print("FAILED checkpw!")
else:
    print("Hash didn't start with $2y$")
