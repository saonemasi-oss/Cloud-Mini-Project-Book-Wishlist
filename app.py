from flask import Flask, request, jsonify
from pymongo import MongoClient
import requests
from bson import ObjectId

app = Flask(__name__)

# --- CONFIGURATION ---
# TODO: Paste your MongoDB Atlas Connection String here
# It looks like: mongodb+srv://user:password@cluster...
MONGO_URI = "mongodb+srv://sawanmasih:Sawan123@cluster0.drwzd4e.mongodb.net/?appName=Cluster0"

# Connect to the Cloud Database
client = MongoClient(MONGO_URI)
db = client['book_wishlist_db'] # Name of the database
books_collection = db['my_books'] # Name of the folder (collection) inside the DB

# --- HELPER FUNCTION ---
def serialize_doc(doc):
    """
    Helper to convert MongoDB objects to JSON readable format.
    MongoDB uses 'ObjectId' which JSON doesn't understand natively.
    """
    doc['_id'] = str(doc['_id'])
    return doc

# --- ROUTES (THE REST API) ---

@app.route('/')
def home():
    return "Cloud Mini-Project: Book Wishlist API is Running!"

# 1. EXTERNAL API INTERACTION (3 Points)
# Search for a book using the OpenLibrary API (External Service)
@app.route('/search/<query>', methods=['GET'])
def search_external_api(query):
    # This calls a public external API
    url = f"https://openlibrary.org/search.json?q={query}&limit=5"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        # We simplify the data to just return title and author
        results = []
        for item in data.get('docs', []):
            results.append({
                "title": item.get('title'),
                "author": item.get('author_name', ['Unknown'])[0],
                "first_publish_year": item.get('first_publish_year')
            })
        return jsonify(results), 200
    else:
        return jsonify({"error": "Failed to fetch from external API"}), 502

# 2. CREATE (CRUD - 10 Points combined)
# Save a book to our Cloud Database
@app.route('/books', methods=['POST'])
def add_book():
    data = request.json
    
    # Simple validation
    if not data or 'title' not in data:
        return jsonify({"error": "Title is required"}), 400

    new_book = {
        "title": data['title'],
        "author": data.get('author', 'Unknown'),
        "status": "Want to Read"
    }
    
    # Insert into MongoDB (Cloud)
    result = books_collection.insert_one(new_book)
    
    return jsonify({"message": "Book saved", "id": str(result.inserted_id)}), 201

# 3. READ (CRUD)
# Get all books from our Cloud Database
@app.route('/books', methods=['GET'])
def get_books():
    books = []
    # Find all documents in the collection
    for doc in books_collection.find():
        books.append(serialize_doc(doc))
    return jsonify(books), 200

# 4. UPDATE (CRUD)
# Update the status of a book (e.g., from "Want to Read" to "Read")
@app.route('/books/<id>', methods=['PUT'])
def update_book(id):
    data = request.json
    try:
        # Update specific book by ID
        books_collection.update_one(
            {'_id': ObjectId(id)},
            {'$set': {"status": data.get("status", "Read")}}
        )
        return jsonify({"message": "Book updated"}), 200
    except:
        return jsonify({"error": "Invalid ID"}), 400

# 5. DELETE (CRUD)
# Remove a book from the database
@app.route('/books/<id>', methods=['DELETE'])
def delete_book(id):
    try:
        books_collection.delete_one({'_id': ObjectId(id)})
        return jsonify({"message": "Book deleted"}), 200
    except:
        return jsonify({"error": "Invalid ID"}), 400

if __name__ == '__main__':
    # Run the app locally on port 5000
    app.run(debug=True, port=5000)