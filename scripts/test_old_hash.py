import bcrypt

def test_hash():
    old_hash = '$2b$12$pRA89trJAK1cli0oiYikjOpEsKVulR5dXswjZmhpbgjGOXpzLKfzW'
    password = 'User@123'
    
    match = bcrypt.checkpw(password.encode('utf-8'), old_hash.encode('utf-8'))
    print(f"Match for 'User@123': {match}")

if __name__ == "__main__":
    test_hash()
