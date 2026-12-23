
import math


def calculate_bmi(weight, height):
    if not math.isfinite(weight) or not math.isfinite(height):
        raise ValueError("Enter finite numeric values.")

    if weight <= 0 or height <= 0:
        raise ValueError("Weight and height must be greater than zero.")

    return weight / (height ** 2)


def classify_bmi(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal Weight"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def main():
    print("=" * 40)
    print("       BMI CALCULATOR")
    print("=" * 40)

    while True:
        try:
            name = input("Enter your name: ").strip()

            if not name:
                raise ValueError("Name cannot be empty.")

            weight = float(input("Enter weight in kg: "))
            height = float(input("Enter height in meters: "))

            bmi = calculate_bmi(weight, height)
            category = classify_bmi(bmi)

            print("\n---------- BMI RESULT ----------")
            print("Name:", name)
            print("Weight:", weight, "kg")
            print("Height:", height, "m")
            print(f"BMI: {bmi:.2f}")
            print("Category:", category)
            print("--------------------------------")

        except (ValueError, OverflowError, ZeroDivisionError) as error:
            print("\nInvalid input:", error)

        choice = input("\nCalculate again? (yes/no): ").strip().lower()

        if choice != "yes":
            print("Thank you for using BMI Calculator!")
            break


if __name__ == "__main__":
    main()
