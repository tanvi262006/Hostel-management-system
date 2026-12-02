from database import create_tables
from hostel import (
    admit_student,
    view_students,
    add_room,
    allocate_room,
    collect_hostel_fee,
    view_fee_payments,
    vacancy_report
)

def main():
    create_tables()

    while True:
        print("\n========================================")
        print("       HOSTEL MANAGEMENT SYSTEM")
        print("========================================")
        print("1. Admit Student")
        print("2. View All Students")
        print("3. Add Hostel Room")
        print("4. Allocate Room to Student")
        print("5. Collect Hostel Fee")
        print("6. View Fee Payment History")
        print("7. Room Vacancy Report")
        print("8. Exit")

        choice = input("Enter Your Choice (1-8): ").strip()

        if choice == "1":
            admit_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            add_room()
        elif choice == "4":
            allocate_room()
        elif choice == "5":
            collect_hostel_fee()
        elif choice == "6":
            view_fee_payments()
        elif choice == "7":
            vacancy_report()
        elif choice == "8":
            print("Thank You for Using Hostel Management System!")
            break
        else:
            print("Invalid Choice! Please Select 1 to 8.")

if __name__ == "__main__":
    main()