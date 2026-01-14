import requests
import json

def verify_db_api():
    base_url = "http://localhost:8000/api"

    # 1. Post a new discussion linked to a Law (e.g., Constitution Article 9)
    print("--- Creating Discussion ---")
    payload = {
        "title": "DB Test Discussion for Article 9",
        "law_id": "321CONSTITUTION",
        "law_title": "日本国憲法 第9条",
        "user_id": 1
    }
    try:
        r = requests.post(f"{base_url}/discussions", json=payload)
        if r.status_code == 200:
            print("Success:", r.json())
        else:
            print("Failed:", r.status_code, r.text)
            return
    except Exception as e:
        print(f"Connection failed: {e}")
        return

    # 2. Fetch Timeline to see if it appears
    print("\n--- Fetching Timeline ---")
    r2 = requests.get(f"{base_url}/timeline")
    print(json.dumps(r2.json(), indent=2, ensure_ascii=False))

    # 3. Fetch Law specific discussions
    print("\n--- Fetching Law Discussions ---")
    r3 = requests.get(f"{base_url}/laws/321CONSTITUTION/discussions")
    print(json.dumps(r3.json(), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    verify_db_api()
