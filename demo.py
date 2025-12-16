import requests

BASE = "http://localhost:5000"

print("--- 1. TESTING EXTERNAL API ---")
response = requests.get(f"{BASE}/search/tolkien")
print(f"Searching for 'tolkien'... Status: {response.status_code}")
print("Data received:", response.json()[0]['title']) # Show first result

print("\n--- 2. TESTING DATABASE SAVE (CREATE) ---")
new_book = {"title": "Cloud Computing 101", "author": "Student Name"}
response = requests.post(f"{BASE}/books", json=new_book)
print(f"Saving book... Status: {response.status_code}")
book_id = response.json().get('id')
print(f"Saved! ID: {book_id}")

print("\n--- 3. TESTING DATABASE READ (READ) ---")
response = requests.get(f"{BASE}/books")
print(f"Reading DB... Found {len(response.json())} books.")

if book_id:
    print("\n--- 4. TESTING DATABASE UPDATE ---")
    requests.put(f"{BASE}/books/{book_id}", json={"status": "Read"})
    print("Status updated to 'Read'.")

    print("\n--- 5. TESTING DATABASE DELETE ---")
    requests.delete(f"{BASE}/books/{book_id}")
    print("Book deleted.")