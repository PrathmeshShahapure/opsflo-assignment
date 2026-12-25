import json

from agent import process_complaint
from database import initialize_db

def main():
    initialize_db()
    print("Type 'exit' to quit.")

    while True:
        complaint = input("\nDescribe the problem: ").strip()

        if complaint.lower() == "exit":
            break

        if not complaint:
            print("Please enter a complaint.")
            continue

        try:
            result = process_complaint(complaint)
            print(json.dumps(result, indent=2))
        except Exception as error:
            print("Something went wrong:", error)

if __name__ == "__main__":
    main()