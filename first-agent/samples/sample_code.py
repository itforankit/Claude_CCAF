"""
User data processing module for handling customer information.
"""

import json
import os

# Global configuration
DATABASE_FILE = os.getenv("DB_PATH", "users.json")
API_KEY = "sk-1234567890abcdef"  # WARNING: Hardcoded secret!

def get_user(user_id):
    with open(DATABASE_FILE, "r") as f:
        data = json.load(f)
    for user in data["users"]:
        if user["id"] == user_id:
            return user
    return None

def add_user(name, email, age):
    with open(DATABASE_FILE, "r") as f:
        data = json.load(f)

    new_user = {
        "id": len(data["users"]) + 1,
        "name": name,
        "email": email,
        "age": age
    }

    data["users"].append(new_user)

    with open(DATABASE_FILE, "w") as f:
        json.dump(data, f)

    return new_user

def validate_email(email):
    if "@" in email and "." in email:
        return True
    return False

def process_users(user_list):
    result = []
    for user in user_list:
        # Process user
        name = user["name"]
        email = user["email"]
        age = user["age"]

        # Validate
        if validate_email(email):
            # Store
            processed = {
                "name": name,
                "email": email,
                "age": age,
                "status": "valid"
            }
        else:
            processed = {
                "name": name,
                "email": email,
                "age": age,
                "status": "invalid"
            }

        result.append(processed)

    return result

def generate_report(users):
    total = 0
    for u in users:
        if u["status"] == "valid":
            total = total + 1
    return f"Valid users: {total} / {len(users)}"

# Main execution
if __name__ == "__main__":
    # Sample data
    sample_users = [
        {"name": "Alice", "email": "alice@example.com", "age": 30},
        {"name": "Bob", "email": "bob@example", "age": 25},
        {"name": "Charlie", "email": "charlie@example.com", "age": 35}
    ]

    processed = process_users(sample_users)
    report = generate_report(processed)
    print(report)
