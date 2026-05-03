from flask import Flask, request, jsonify
import mysql.connector
import os
import time

app = Flask(__name__)

def get_db():
    return mysql.connector.connect(
        host=os.environ.get("MYSQL_HOST", "localhost"),
        user=os.environ.get("MYSQL_USER", "root"),
        password=os.environ.get("MYSQL_PASSWORD", ""),
        database=os.environ.get("MYSQL_DATABASE", "notesdb")
    )

def init_db():
    retries = 10
    while retries > 0:
        try:
            db = get_db()
            cursor = db.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            db.commit()
            cursor.close()
            db.close()
            print("DB initialized")
            return
        except Exception as e:
            print(f"DB not ready, retrying... ({e})")
            retries -= 1
            time.sleep(5)
    raise Exception("Could not connect to MySQL after retries")

@app.route("/api/notes", methods=["GET"])
def get_notes():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM notes ORDER BY created_at DESC")
    notes = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify(notes)

@app.route("/api/notes", methods=["POST"])
def create_note():
    data = request.get_json()
    content = data.get("content", "").strip()
    if not content:
        return jsonify({"error": "content required"}), 400
    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO notes (content) VALUES (%s)", (content,))
    db.commit()
    cursor.close()
    db.close()
    return jsonify({"message": "Note created"}), 201

@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM notes WHERE id = %s", (note_id,))
    db.commit()
    cursor.close()
    db.close()
    return jsonify({"message": "Note deleted"})

@app.route("/health")
def health():
    return "ok\n"

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)