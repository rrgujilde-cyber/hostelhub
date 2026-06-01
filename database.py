
import sqlite3, hashlib

DB = "hostel.db"


def get_connection() -> sqlite3.Connection:

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")   # enables concurrent reads
    conn.execute("PRAGMA foreign_keys=ON")    # enforce relational integrity
    return conn


def hash_password(plain: str) -> str:
    return hashlib.sha256(plain.encode()).hexdigest()


def execute(sql: str, params: tuple = ()) -> None:

    with get_connection() as conn:
        conn.execute(sql, params)
        conn.commit()


def query(sql: str, params: tuple = (), one: bool = False):

    with get_connection() as conn:
        cur = conn.execute(sql, params)
        return cur.fetchone() if one else cur.fetchall()


def setup_schema() -> None:

    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users(
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT    UNIQUE NOT NULL,
                password TEXT    NOT NULL,
                fullname TEXT    NOT NULL DEFAULT '',
                role     TEXT    NOT NULL DEFAULT 'staff'
            );
            CREATE TABLE IF NOT EXISTS rooms(
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                number    TEXT    UNIQUE NOT NULL,
                type      TEXT    NOT NULL,
                price     REAL    NOT NULL,
                status    TEXT    NOT NULL DEFAULT 'Available',
                location  TEXT,
                amenities TEXT
            );
            CREATE TABLE IF NOT EXISTS bookings(
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                guest     TEXT    NOT NULL,
                phone     TEXT,
                room_id   INTEGER NOT NULL REFERENCES rooms(id),
                check_in  TEXT    NOT NULL,
                check_out TEXT    NOT NULL,
                nights    INTEGER NOT NULL,
                total     REAL    NOT NULL,
                status    TEXT    NOT NULL DEFAULT 'Active',
                user_id   INTEGER REFERENCES users(id),
                created   TEXT    DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Seed admin account
        if not conn.execute("SELECT 1 FROM users WHERE username='admin'").fetchone():
            conn.execute(
                "INSERT INTO users(username,password,fullname,role) VALUES('admin',?,'Administrator','admin')",
                (hash_password("admin123"),)
            )

        # Seed sample rooms
        if not conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]:
            conn.executemany(
                "INSERT INTO rooms(number,type,price,location,amenities) VALUES(?,?,?,?,?)",
                [
                    ("D101","Dormitory",350,"Building A - Ground Floor","WiFi, Locker, Fan, Shared Bath"),
                    ("D102","Dormitory",350,"Building A - Ground Floor","WiFi, Locker, Fan, Shared Bath"),
                    ("D103","Dormitory",400,"Building A - 2nd Floor","WiFi, Locker, A/C, Shared Bath"),
                    ("P201","Private",950,"Building B - 2nd Floor","WiFi, A/C, Private Bath, TV"),
                    ("P202","Private",950,"Building B - 2nd Floor","WiFi, A/C, Private Bath, Balcony"),
                    ("P203","Private",1100,"Building B - 3rd Floor","WiFi, A/C, TV, Mini-fridge"),
                    ("S301","Suite",1800,"Building C - 3rd Floor","WiFi, A/C, Jacuzzi, TV, Mini-bar"),
                    ("S302","Suite",2200,"Building C - Penthouse","WiFi, A/C, Jacuzzi, Full Kitchen, Rooftop"),
                ]
            )
        conn.commit()
