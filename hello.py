name = input("Please enter your name: ").strip()
hours_text = input("Please enter the number of hours you worked: ").strip()

if not name:
    print("Error: Name cannot be empty.")
else:
    hours = float(hours_text) if hours_text else 0.0
    print(f"Hello, {name}! You worked {hours} hours.")