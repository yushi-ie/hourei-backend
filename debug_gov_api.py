import requests

def debug_api():
    # 1. Get List
    print("--- Fetching Law List ---")
    url_list = "https://elaws.e-gov.go.jp/api/1/lawlists/2"
    try:
        r = requests.get(url_list)
        print(f"Status: {r.status_code}")
        print(r.text[:500]) # Print first 500 chars
    except Exception as e:
        print(e)
    
    # 2. Get Specific Law (using a known ID if possible, or picking one from list if I could parse it)
    # Let's try the Local Autonomy Act (Just a guess on ID, or use the one from previous curl attempt if it had worked)
    # Actually, let's just use a sample ID if I can find one in the list.
    pass

if __name__ == "__main__":
    debug_api()
