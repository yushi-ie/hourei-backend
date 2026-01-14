import requests
import json

def verify():
    # 1. Fetch Law List
    print("--- Fetching Law List ---")
    try:
        r = requests.get("http://localhost:8000/api/laws?category=2")
        if r.status_code == 200:
            data = r.json()
            laws = data.get("laws", [])
            print(f"Success. Found {len(laws)} laws.")
            if laws:
                print(f"Sample Law: {laws[0]}")
                
                # 2. Fetch Law Detail (Use the first one found)
                law_id = laws[0]['LawId']
                print(f"--- Fetching Law Detail for {law_id} ---")
                r2 = requests.get(f"http://localhost:8000/api/laws/{law_id}")
                if r2.status_code == 200:
                    detail = r2.json()
                    print("Success. Law Detail structure:")
                    print(json.dumps(detail, indent=2, ensure_ascii=False)[:500] + "...")
                else:
                    print(f"Failed to fetch detail: {r2.status_code}")
        else:
            print(f"Failed to fetch list: {r.status_code}")
            
    except Exception as e:
        print(f"Verification Connection Failed: {e}")

if __name__ == "__main__":
    verify()
