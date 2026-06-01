
from scraper import scrape_google_maps

def test_scraper():
    print("Testing scraper...")
    results = scrape_google_maps("Bakery in Lucknow", max_results=1)
    if results:
        print("Success! Results found:")
        for r in results:
            print(f"Keys: {list(r.keys())}")
            print(f"Name: {r.get('name')}")
            print(f"Phone: {r.get('phone')}")
            print(f"Rating: {r.get('rating')}")
    else:
        print("No results found.")

if __name__ == "__main__":
    test_scraper()
