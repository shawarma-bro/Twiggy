from app.services.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

# 1. Test password hashing
password = "TwiggyTest123"

hashed_password = hash_password(password)

print("Password hashing:", hashed_password != password)

# 2. Test password verification
print("Correct password:", verify_password(password, hashed_password))
print("Wrong password:", verify_password("WrongPassword", hashed_password))

# 3. Test JWT generation
token = create_access_token(user_id=1)

print("JWT generated:", isinstance(token, str))

# 4. Test JWT validation
payload = decode_access_token(token)

print("JWT valid:", payload is not None)
print("User ID:", payload["sub"] if payload else None)

# 5. Test invalid token
invalid_payload = decode_access_token("invalid.token.value")

print("Invalid token rejected:", invalid_payload is None)