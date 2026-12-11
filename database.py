

import sqlite3
import os
import sys
import shutil
from pathlib import Path

# ==========================================
# 1. MENENTUKAN LOKASI DATABASE
# ==========================================

if getattr(sys, "frozen", False):

    # Lokasi penyimpanan permanen Windows
    BASE_DIR = Path(
        os.environ.get("LOCALAPPDATA", Path.home())
    ) / "HYDROCORE"

    DATA_DIR = BASE_DIR / "data"

else:

    # Lokasi database saat dijalankan melalui VS Code
    BASE_DIR = Path(__file__).resolve().parent
    DATA_DIR = BASE_DIR / "data"

# Membuat folder data jika belum tersedia
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "hydrocore.db"

# Memindahkan database bawaan ke lokasi permanen
# hanya jika database permanen belum tersedia
if getattr(sys, "frozen", False) and not DB_PATH.exists():

    bundled_db = Path(sys._MEIPASS) / "data" / "hydrocore.db"

    if bundled_db.exists():
        shutil.copy2(bundled_db, DB_PATH)

DB_PATH = DATA_DIR / "hydrocore.db"


# ==========================================
# 2. MEMBUAT KONEKSI DATABASE
# ==========================================

def get_connection():
    connection = sqlite3.connect(DB_PATH)

    # Mengaktifkan pemeriksaan relasi antar-tabel
    connection.execute("PRAGMA foreign_keys = ON")

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# 3. MEMBUAT TABEL DATABASE
# ==========================================

def init_db():

    connection = get_connection()
    cursor = connection.cursor()

    # Tabel informasi sumur
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wells (

            well_id INTEGER PRIMARY KEY AUTOINCREMENT,

            well_name TEXT NOT NULL,

            location TEXT,

            elevation REAL,

            well_depth REAL,

            aquifer_thickness REAL,

            ec REAL,

            tds REAL,

            ph REAL,

            measurement_date TEXT,

            description TEXT

        )
    """)

    # Memeriksa kolom kualitas air pada tabel wells
    columns = [
        row["name"]
        for row in cursor.execute(
            "PRAGMA table_info(wells)"
        ).fetchall()
    ]

    # Menambahkan kolom EC jika belum tersedia
    if "ec" not in columns:
        cursor.execute("""
            ALTER TABLE wells
            ADD COLUMN ec REAL
        """)

    # Menambahkan kolom TDS jika belum tersedia
    if "tds" not in columns:
        cursor.execute("""
            ALTER TABLE wells
            ADD COLUMN tds REAL
        """)

    # Menambahkan kolom pH jika belum tersedia
    if "ph" not in columns:
        cursor.execute("""
            ALTER TABLE wells
            ADD COLUMN ph REAL
        """)

    # Tabel hasil pumping test
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pumping_tests (

            test_id INTEGER PRIMARY KEY AUTOINCREMENT,

            well_id INTEGER NOT NULL,

            pumping_rate REAL NOT NULL,

            test_duration REAL NOT NULL,

            observation_time REAL NOT NULL,

            drawdown REAL NOT NULL,

            measurement_date TEXT,

            FOREIGN KEY (well_id)
            REFERENCES wells (well_id)
            ON DELETE CASCADE

        )
    """)

    connection.commit()
    connection.close()


# ==========================================
# 4. MENAMBAHKAN DATA SUMUR
# ==========================================

def add_well(
    well_name,
    location,
    elevation,
    well_depth,
    aquifer_thickness,
    measurement_date,
    description,
    ec=None,
    tds=None,
    ph=None
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO wells (
            well_name,
            location,
            elevation,
            well_depth,
            aquifer_thickness,
            ec,
            tds,
            ph,
            measurement_date,
            description
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        well_name,
        location,
        elevation,
        well_depth,
        aquifer_thickness,
        ec,
        tds,
        ph,
        measurement_date,
        description
    ))

    connection.commit()
    connection.close()


# ==========================================
# 5. MENGAMBIL SELURUH DATA SUMUR
# ==========================================

def get_all_wells():

    connection = get_connection()

    data = connection.execute("""
        SELECT * FROM wells
        ORDER BY well_id DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in data]


# ==========================================
# 6. MENGHAPUS DATA SUMUR
# ==========================================

def delete_well(well_id):

    connection = get_connection()

    connection.execute("""
        PRAGMA foreign_keys = ON
    """)

    connection.execute("""
        DELETE FROM wells
        WHERE well_id = ?
    """, (well_id,))

    connection.commit()
    connection.close()



# ==========================================
# 7. MEMPERBARUI DATA SUMUR
# ==========================================

def update_well(
    well_id,
    well_name,
    location,
    elevation,
    well_depth,
    aquifer_thickness,
    measurement_date,
    description,
    ec=None,
    tds=None,
    ph=None
):

    connection = get_connection()

    connection.execute("""
        UPDATE wells

        SET
            well_name = ?,
            location = ?,
            elevation = ?,
            well_depth = ?,
            aquifer_thickness = ?,
            measurement_date = ?,
            description = ?,
            ec = ?,
            tds = ?,
            ph = ?

        WHERE well_id = ?
    """, (
        well_name,
        location,
        elevation,
        well_depth,
        aquifer_thickness,
        measurement_date,
        description,
        ec,
        tds,
        ph,
        well_id
    ))

    connection.commit()
    connection.close()

# ==========================================
# 8. MENAMBAHKAN DATA PUMPING TEST
# ==========================================

def add_pumping_test(
    well_id,
    pumping_rate,
    test_duration,
    observation_time,
    drawdown,
    measurement_date
):

    connection = get_connection()

    connection.execute("""
        INSERT INTO pumping_tests (
            well_id,
            pumping_rate,
            test_duration,
            observation_time,
            drawdown,
            measurement_date
        )

        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        well_id,
        pumping_rate,
        test_duration,
        observation_time,
        drawdown,
        measurement_date
    ))

    connection.commit()
    connection.close()


# ==========================================
# 9. MENGAMBIL DATA PUMPING TEST
# ==========================================

def get_all_pumping_tests():

    connection = get_connection()

    data = connection.execute("""
        SELECT
            pumping_tests.*,
            wells.well_name

        FROM pumping_tests

        JOIN wells
        ON pumping_tests.well_id = wells.well_id

        ORDER BY pumping_tests.test_id DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in data]

# ==========================================
# 10. MEMBUAT TABEL PUMPING TEST BARU
# ==========================================

def init_pumping_tables():

    connection = get_connection()
    cursor = connection.cursor()

    # Tabel identitas pengujian
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pumping_test_sessions (

            test_id INTEGER PRIMARY KEY AUTOINCREMENT,

            well_id INTEGER NOT NULL,

            pumping_rate REAL NOT NULL,

            test_duration REAL NOT NULL,

            measurement_date TEXT NOT NULL,

            description TEXT,

            FOREIGN KEY (well_id)
            REFERENCES wells (well_id)
            ON DELETE CASCADE

        )
    """)

        # Menambahkan kolom jarak sumur observasi jika belum tersedia
    columns = [
        row["name"]
        for row in cursor.execute(
            "PRAGMA table_info(pumping_test_sessions)"
        ).fetchall()
    ]

    if "observation_distance" not in columns:
        cursor.execute("""
            ALTER TABLE pumping_test_sessions
            ADD COLUMN observation_distance REAL
        """)

    # Tabel data pengamatan
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pumping_observations (

            observation_id INTEGER PRIMARY KEY AUTOINCREMENT,

            test_id INTEGER NOT NULL,

            observation_time REAL NOT NULL,

            drawdown REAL NOT NULL,

            FOREIGN KEY (test_id)
            REFERENCES pumping_test_sessions (test_id)
            ON DELETE CASCADE

        )
    """)
        # Memeriksa kolom debit pada data pengamatan
    observation_columns = [
        row["name"]
        for row in cursor.execute(
            "PRAGMA table_info(pumping_observations)"
        ).fetchall()
    ]

    # Menambahkan kolom pumping_rate jika belum tersedia
    if "pumping_rate" not in observation_columns:
        cursor.execute("""
            ALTER TABLE pumping_observations
            ADD COLUMN pumping_rate REAL
        """)

    connection.commit()
    connection.close()


# ==========================================
# 11. MENYIMPAN SATU PUMPING TEST
# ==========================================


def add_pumping_test_session(
    well_id,
    pumping_rate,
    test_duration,
    measurement_date,
    description,
    observations,
    observation_distance=None
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        # Simpan identitas pengujian
        cursor.execute("""
            INSERT INTO pumping_test_sessions (
                well_id,
                pumping_rate,
                test_duration,
                measurement_date,
                description,
                observation_distance
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            well_id,
            pumping_rate,
            test_duration,
            measurement_date,
            description,
            observation_distance
        ))

        # Ambil ID pengujian yang baru dibuat
        test_id = cursor.lastrowid

        # Simpan seluruh data pengamatan
        observation_data = [
            (
                test_id,
                float(row["observation_time"]),
                float(row["drawdown"]),
                (
                    float(row["pumping_rate"])
                    if row.get("pumping_rate") is not None
                    else None
                )
            )
            for row in observations
        ]

        cursor.executemany("""
            INSERT INTO pumping_observations (
                test_id,
                observation_time,
                drawdown,
                pumping_rate
            )
            VALUES (?, ?, ?, ?)
        """, observation_data)

        connection.commit()

        return test_id

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()

# ==========================================
# 12. MENGAMBIL SELURUH PUMPING TEST
# ==========================================

def get_all_pumping_test_sessions():

    connection = get_connection()

    data = connection.execute("""
        SELECT
            pumping_test_sessions.*,
            wells.well_name,
            wells.aquifer_thickness

        FROM pumping_test_sessions

        JOIN wells
        ON pumping_test_sessions.well_id = wells.well_id

        ORDER BY pumping_test_sessions.test_id DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in data]

# ==========================================
# 13. MENGAMBIL DATA PENGAMATAN
# ==========================================

def get_pumping_observations(test_id):

    connection = get_connection()

    data = connection.execute("""
        SELECT
            observation_time,
            drawdown,
            pumping_rate

        FROM pumping_observations

        WHERE test_id = ?

        ORDER BY observation_time ASC
    """, (test_id,)).fetchall()

    connection.close()

    return [dict(row) for row in data]
