from database import get_connection

# ==========================================
# 1. STUDENT ADMISSION
# ==========================================
def admit_student():
    print("\n--- Student Admission ---")
    name = input("Enter Student Name: ").strip()
    if not name:
        print("Student name is required.")
        return

    course = input("Enter Course / Department (e.g., B.Tech, BCA): ").strip()
    phone = input("Enter Student Phone Number: ").strip()
    guardian_phone = input("Enter Guardian Phone Number: ").strip()

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO students (name, course, phone, guardian_phone)
            VALUES (%s, %s, %s, %s)
            RETURNING student_id
        """, (name, course, phone, guardian_phone))

        student_id = cur.fetchone()[0]
        conn.commit()
        print("Student Admitted Successfully! Student ID:", student_id)

    except Exception as e:
        conn.rollback()
        print("Error Admitting Student:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def view_students():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT s.student_id, s.name, s.course, s.phone, r.room_number, a.status
            FROM students s
            LEFT JOIN allocations a ON s.student_id = a.student_id AND a.status = 'Active'
            LEFT JOIN rooms r ON a.room_id = r.room_id
            ORDER BY s.student_id
        """)
        records = cur.fetchall()
        print("\n--- Admitted Hostel Students ---")

        if not records:
            print("No student records found.")
        else:
            for s in records:
                room_info = s[4] if s[4] else "Not Allocated"
                print(f"ID: {s[0]} | Name: {s[1]} | Course: {s[2]} | Phone: {s[3]} | Room: {room_info}")

    except Exception as e:
        print("Error Viewing Students:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 2. ROOM SETUP & ALLOCATION
# ==========================================
def add_room():
    print("\n--- Add Hostel Room ---")
    room_number = input("Enter Room Number (e.g., 101, A-202): ").strip()
    if not room_number:
        print("Room number is required.")
        return

    room_type = input("Enter Room Type (Single/Double/Triple): ").strip().capitalize()
    if not room_type:
        room_type = "Double"

    try:
        capacity = int(input("Enter Bed Capacity (e.g., 1, 2, 3): "))
        monthly_fee = float(input("Enter Monthly Room Fee: "))
        if capacity <= 0 or monthly_fee < 0:
            print("Capacity must be at least 1 and fee cannot be negative.")
            return
    except ValueError:
        print("Please enter valid numeric values.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO rooms (room_number, room_type, capacity, occupied, monthly_fee)
            VALUES (%s, %s, %s, 0, %s)
            RETURNING room_id
        """, (room_number, room_type, capacity, monthly_fee))

        room_id = cur.fetchone()[0]
        conn.commit()
        print("Hostel Room Added Successfully! Room ID:", room_id)

    except Exception as e:
        conn.rollback()
        print("Error Adding Room:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def allocate_room():
    print("\n--- Allocate Room to Student ---")
    try:
        student_id = int(input("Enter Student ID: "))
        room_id = int(input("Enter Room ID: "))
    except ValueError:
        print("Please enter valid numeric IDs.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # Verify student exists
        cur.execute("SELECT name FROM students WHERE student_id = %s", (student_id,))
        student = cur.fetchone()
        if not student:
            print("Student ID not found!")
            return

        # Check if student already has an active room
        cur.execute("""
            SELECT allocation_id FROM allocations
            WHERE student_id = %s AND status = 'Active'
        """, (student_id,))
        if cur.fetchone():
            print("This student already has an active room allocation!")
            return

        # Verify room exists and has vacant beds
        cur.execute("""
            SELECT room_number, capacity, occupied, monthly_fee
            FROM rooms
            WHERE room_id = %s
        """, (room_id,))
        room = cur.fetchone()
        if not room:
            print("Room ID not found!")
            return

        room_number, capacity, occupied, monthly_fee = room
        if occupied >= capacity:
            print(f"Room {room_number} is already full ({occupied}/{capacity})!")
            return

        # Create allocation record
        cur.execute("""
            INSERT INTO allocations (student_id, room_id, status)
            VALUES (%s, %s, 'Active')
            RETURNING allocation_id
        """, (student_id, room_id))
        allocation_id = cur.fetchone()[0]

        # Increment occupied bed count
        cur.execute("""
            UPDATE rooms
            SET occupied = occupied + 1
            WHERE room_id = %s
        """, (room_id,))

        conn.commit()
        print("----------------------------------------")
        print("Room Allocated Successfully!")
        print(f"Allocation ID : {allocation_id}")
        print(f"Student       : {student[0]}")
        print(f"Room Number   : {room_number} (Monthly Fee: {monthly_fee:.2f})")

    except Exception as e:
        conn.rollback()
        print("Error Allocating Room:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 3. HOSTEL FEE MANAGEMENT
# ==========================================
def collect_hostel_fee():
    print("\n--- Collect Hostel Fee ---")
    try:
        student_id = int(input("Enter Student ID: "))
    except ValueError:
        print("Please enter a valid numeric Student ID.")
        return

    payment_month = input("Enter Fee Month (e.g., December 2026): ").strip()
    if not payment_month:
        print("Payment month is required.")
        return

    payment_mode = input("Enter Payment Mode (Cash/UPI/Card): ").strip().capitalize()
    if not payment_mode:
        payment_mode = "Cash"

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # Fetch student's active room and monthly fee
        cur.execute("""
            SELECT s.name, r.room_id, r.room_number, r.monthly_fee
            FROM students s
            JOIN allocations a ON s.student_id = a.student_id
            JOIN rooms r ON a.room_id = r.room_id
            WHERE s.student_id = %s AND a.status = 'Active'
        """, (student_id,))

        record = cur.fetchone()
        if not record:
            print("Student not found or has no active room allocated!")
            return

        student_name, room_id, room_number, monthly_fee = record

        cur.execute("""
            INSERT INTO payments (student_id, room_id, amount_paid, payment_month, payment_mode)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING payment_id
        """, (student_id, room_id, monthly_fee, payment_month, payment_mode))

        payment_id = cur.fetchone()[0]
        conn.commit()
        print("----------------------------------------")
        print("Hostel Fee Collected Successfully! Receipt ID:", payment_id)
        print(f"Student      : {student_name}")
        print(f"Room Number  : {room_number}")
        print(f"Month        : {payment_month}")
        print(f"Amount Paid  : {monthly_fee:.2f} ({payment_mode})")

    except Exception as e:
        conn.rollback()
        print("Error Collecting Hostel Fee:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


def view_fee_payments():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.payment_id, s.name, r.room_number, p.payment_month,
                   p.amount_paid, p.payment_date, p.payment_mode
            FROM payments p
            JOIN students s ON p.student_id = s.student_id
            LEFT JOIN rooms r ON p.room_id = r.room_id
            ORDER BY p.payment_id DESC
        """)

        records = cur.fetchall()
        print("\n--- Hostel Fee Payment Records ---")
        if not records:
            print("No fee payment records found.")
        else:
            for r in records:
                print(f"Receipt: {r[0]} | Student: {r[1]} | Room: {r[2] or 'N/A'} | Month: {r[3]} | Paid: {r[4]:.2f} | Date: {r[5]} ({r[6]})")

    except Exception as e:
        print("Error Viewing Payments:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()


# ==========================================
# 4. VACANCY REPORTS
# ==========================================
def vacancy_report():
    print("\n--- Hostel Room Vacancy Report ---")
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT room_id, room_number, room_type, capacity, occupied,
                   (capacity - occupied) AS vacant_beds, monthly_fee
            FROM rooms
            ORDER BY room_number
        """)

        records = cur.fetchall()
        if not records:
            print("No rooms configured in the hostel yet.")
            return

        total_capacity = 0
        total_occupied = 0
        total_vacant = 0

        print("========================================================================")
        for r in records:
            status = "FULL" if r[5] == 0 else f"{r[5]} Vacant"
            print(f"Room ID: {r[0]} | No: {r[1]} ({r[2]}) | Occupied: {r[4]}/{r[3]} | Status: {status} | Fee: {r[6]:.2f}")
            total_capacity += r[3]
            total_occupied += r[4]
            total_vacant += r[5]

        print("========================================================================")
        print(f"Total Hostel Capacity : {total_capacity} beds")
        print(f"Total Occupied Beds   : {total_occupied} beds")
        print(f"Total Vacant Beds     : {total_vacant} beds")

    except Exception as e:
        print("Error Generating Vacancy Report:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()