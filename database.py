import psycopg2

def get_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="hostel_db",
            user="postgres",
            password="Tanvi2005",  # Replace with your actual PostgreSQL password
            port="5432"
        )
        return conn
    except psycopg2.Error as e:
        print("Database Connection Error:", e)
        return None

def create_tables():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # 1. Students Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                course VARCHAR(100),
                phone VARCHAR(20),
                guardian_phone VARCHAR(20),
                admission_date DATE DEFAULT CURRENT_DATE
            )
        """)

        # 2. Rooms Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                room_id SERIAL PRIMARY KEY,
                room_number VARCHAR(20) UNIQUE NOT NULL,
                room_type VARCHAR(30) NOT NULL,
                capacity INT NOT NULL,
                occupied INT DEFAULT 0,
                monthly_fee NUMERIC(10, 2) NOT NULL
            )
        """)

        # 3. Allocations Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS allocations (
                allocation_id SERIAL PRIMARY KEY,
                student_id INT REFERENCES students(student_id) ON DELETE CASCADE,
                room_id INT REFERENCES rooms(room_id) ON DELETE CASCADE,
                check_in_date DATE DEFAULT CURRENT_DATE,
                status VARCHAR(20) DEFAULT 'Active'
            )
        """)

        # 4. Payments Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                payment_id SERIAL PRIMARY KEY,
                student_id INT REFERENCES students(student_id) ON DELETE CASCADE,
                room_id INT REFERENCES rooms(room_id) ON DELETE SET NULL,
                amount_paid NUMERIC(10, 2) NOT NULL,
                payment_month VARCHAR(30) NOT NULL,
                payment_date DATE DEFAULT CURRENT_DATE,
                payment_mode VARCHAR(30)
            )
        """)

        conn.commit()
        print("All hostel tables are ready.")

    except psycopg2.Error as e:
        conn.rollback()
        print("Table Creation Error:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()