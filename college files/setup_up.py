import sqlite3

# Connect to or create the database file
conn = sqlite3.connect('users.db')
cursor = conn.cursor()

# Create the admin table if it doesn't exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS admin (
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
)
""")

# Check if the admin already exists
cursor.execute("SELECT * FROM admin WHERE username = ?", ('Anuganti Nikhil',))
existing_admin = cursor.fetchone()

if existing_admin:
    print("Admin already exists in the database.")
else:
    # Insert default admin credentials
    cursor.execute("INSERT INTO admin (username, password) VALUES (?, ?)", ('Anuganti Nikhil', '8919823090'))
    print("Admin credentials added successfully.")

# Finalize changes and close connection
conn.commit()
conn.close()