import requests

def debug_law_content():
    url = "https://elaws.e-gov.go.jp/api/1/lawdata/321CONSTITUTION"
    try:
        r = requests.get(url)
        print(f"Status: {r.status_code}")
        print(r.text[:2000]) # Print first 2000 chars to see hierarchy
    except Exception as e:
        print(e)

if __name__ == "__main__":
    debug_law_content()
