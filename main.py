"""Interactive Calculator & Unit Converter (CLI).

A beginner-friendly, menu-driven command-line application that provides:
1. Basic Calculator (addition, subtraction, multiplication, division)
2. Distance Converter (kilometers <-> miles)
3. Temperature Converter (Celsius <-> Fahrenheit)
4. Currency Converter (INR, USD, EUR, GBP) with live API lookup and a
   clearly labelled manual exchange-rate fallback.
"""

import http.client
import json
import math
import urllib.error
import urllib.request

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

LINE_WIDTH = 54

# Distance conversion factors
KM_TO_MILES_FACTOR = 0.621371
MILES_TO_KM_FACTOR = 1.609344

# Physical limits for temperature validation (absolute zero)
ABSOLUTE_ZERO_CELSIUS = -273.15
ABSOLUTE_ZERO_FAHRENHEIT = -459.67

# Supported currencies and display names
SUPPORTED_CURRENCIES = ("INR", "USD", "EUR", "GBP")
CURRENCY_NAMES = {
    "INR": "Indian Rupee",
    "USD": "US Dollar",
    "EUR": "Euro",
    "GBP": "British Pound",
}

# Free public exchange-rate API (no API key required)
EXCHANGE_RATE_API_URL = "https://open.er-api.com/v6/latest/{base}"
API_TIMEOUT_SECONDS = 5


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def print_separator(char="-"):
    """Print a horizontal separator line."""
    print(char * LINE_WIDTH)


def print_header(title):
    """Print a centered heading framed by double lines."""
    print()
    print_separator("=")
    print(title.center(LINE_WIDTH))
    print_separator("=")


def format_number(value):
    """Format a number cleanly without unnecessary trailing zeros."""
    if value == 0:
        return "0"

    if abs(value) >= 1e12 or abs(value) < 1e-6:
        return f"{value:.6g}"

    formatted = f"{value:.6f}".rstrip("0").rstrip(".")
    return "0" if formatted == "-0" else formatted


def format_rate(rate):
    """Format an exchange rate with enough precision for small rates."""
    if rate < 0.1:
        return f"{rate:.6f}"
    return f"{rate:.4f}"


def pause():
    """Wait for the user to press Enter before returning to a menu."""
    input("\nPress Enter to continue...")


# ---------------------------------------------------------------------------
# Input validation helpers
# ---------------------------------------------------------------------------

def get_menu_choice(prompt, valid_choices):
    """Prompt until the user enters one of the valid menu choices."""
    while True:
        choice = input(prompt).strip()
        if choice in valid_choices:
            return choice
        options = ", ".join(valid_choices)
        print(f"Invalid choice. Please enter one of: {options}.")


def get_yes_no(prompt):
    """Prompt until the user enters 'y'/'yes' or 'n'/'no'."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Invalid input. Please enter 'y' for yes or 'n' for no.")


def get_number(prompt, min_value=None, strictly_positive=False, limit_message=None):
    """Prompt until the user enters a valid finite number within bounds."""
    while True:
        raw_value = input(prompt).strip()
        try:
            value = float(raw_value)
        except ValueError:
            print("Invalid input. Please enter a valid number (e.g., 12 or 3.5).")
            continue

        if not math.isfinite(value):
            print("Invalid input. Please enter a finite number.")
            continue

        if strictly_positive and value <= 0:
            message = limit_message or "Value must be greater than zero."
            print(f"Invalid input. {message}")
            continue

        if min_value is not None and value < min_value:
            message = limit_message or f"Value cannot be less than {format_number(min_value)}."
            print(f"Invalid input. {message}")
            continue

        # Normalize -0.0 to 0.0 so outputs never display negative zero.
        if value == 0:
            value = 0.0

        return value


def get_currency_choice(prompt):
    """Prompt until the user selects a supported currency or chooses back.

    Accepts either the menu number (1-4) or the 3-letter currency code
    (INR, USD, EUR, GBP), or '5' / 'back' to cancel.
    Returns the currency code string, or None if the user chooses to go back.
    """
    print("\nSupported Currencies:")
    for index, code in enumerate(SUPPORTED_CURRENCIES, start=1):
        print(f"  {index}. {code} - {CURRENCY_NAMES[code]}")
    print("  5. Back")

    while True:
        raw_choice = input(prompt).strip().upper()
        if raw_choice in ("5", "BACK", "B"):
            return None

        if raw_choice in SUPPORTED_CURRENCIES:
            return raw_choice

        if raw_choice in ("1", "2", "3", "4"):
            return SUPPORTED_CURRENCIES[int(raw_choice) - 1]

        codes = ", ".join(SUPPORTED_CURRENCIES)
        print(f"Invalid currency selection. Enter 1-5 or a code ({codes}).")


# ---------------------------------------------------------------------------
# Feature 1: Basic Calculator
# ---------------------------------------------------------------------------

def add(first_number, second_number):
    """Return the sum of two numbers."""
    return first_number + second_number


def subtract(first_number, second_number):
    """Return the difference between two numbers."""
    return first_number - second_number


def multiply(first_number, second_number):
    """Return the product of two numbers."""
    return first_number * second_number


def divide(first_number, second_number):
    """Return the quotient of two numbers, raising ValueError on zero divisor."""
    if second_number == 0:
        raise ValueError("Cannot divide by zero.")
    return first_number / second_number


def run_calculator():
    """Run the Basic Calculator submenu."""
    operations = {
        "1": ("Addition", "+", add),
        "2": ("Subtraction", "-", subtract),
        "3": ("Multiplication", "*", multiply),
        "4": ("Division", "/", divide),
    }

    while True:
        print_header("BASIC CALCULATOR")
        print("  1. Addition (+)")
        print("  2. Subtraction (-)")
        print("  3. Multiplication (*)")
        print("  4. Division (/)")
        print("  5. Back to Main Menu")
        print_separator()

        choice = get_menu_choice("Select an operation (1-5): ", ("1", "2", "3", "4", "5"))
        if choice == "5":
            return

        operation_name, symbol, operation_func = operations[choice]
        print(f"\n--- {operation_name} ---")
        first_number = get_number("Enter the first number: ")
        second_number = get_number("Enter the second number: ")

        try:
            result = operation_func(first_number, second_number)
        except ValueError as error:
            print(f"\nError: {error}")
        else:
            if not math.isfinite(result):
                print("\nError: Result is too large to represent as a finite number.")
            else:
                print_separator()
                print(
                    f"Result: {format_number(first_number)} {symbol} "
                    f"{format_number(second_number)} = {format_number(result)}"
                )
                print_separator()

        pause()


# ---------------------------------------------------------------------------
# Feature 2: Distance Converter
# ---------------------------------------------------------------------------

def kilometers_to_miles(kilometers):
    """Convert kilometers to miles."""
    return kilometers * KM_TO_MILES_FACTOR


def miles_to_kilometers(miles):
    """Convert miles to kilometers."""
    return miles * MILES_TO_KM_FACTOR


def run_distance_converter():
    """Run the Distance Converter submenu."""
    while True:
        print_header("DISTANCE CONVERTER")
        print("  1. Kilometers to Miles")
        print("  2. Miles to Kilometers")
        print("  3. Back to Main Menu")
        print_separator()

        choice = get_menu_choice("Select a conversion (1-3): ", ("1", "2", "3"))
        if choice == "3":
            return

        if choice == "1":
            kilometers = get_number(
                "\nEnter distance in kilometers: ",
                min_value=0,
                limit_message="Distance cannot be negative.",
            )
            miles = kilometers_to_miles(kilometers)
            print_separator()
            print(f"Result: {format_number(kilometers)} km = {miles:.4f} miles")
            print_separator()
        elif choice == "2":
            miles = get_number(
                "\nEnter distance in miles: ",
                min_value=0,
                limit_message="Distance cannot be negative.",
            )
            kilometers = miles_to_kilometers(miles)
            print_separator()
            print(f"Result: {format_number(miles)} miles = {kilometers:.4f} km")
            print_separator()

        pause()


# ---------------------------------------------------------------------------
# Feature 3: Temperature Converter
# ---------------------------------------------------------------------------

def celsius_to_fahrenheit(celsius):
    """Convert temperature from Celsius to Fahrenheit."""
    return (celsius * 9 / 5) + 32


def fahrenheit_to_celsius(fahrenheit):
    """Convert temperature from Fahrenheit to Celsius."""
    return (fahrenheit - 32) * 5 / 9


def run_temperature_converter():
    """Run the Temperature Converter submenu."""
    while True:
        print_header("TEMPERATURE CONVERTER")
        print("  1. Celsius to Fahrenheit")
        print("  2. Fahrenheit to Celsius")
        print("  3. Back to Main Menu")
        print_separator()

        choice = get_menu_choice("Select a conversion (1-3): ", ("1", "2", "3"))
        if choice == "3":
            return

        if choice == "1":
            celsius = get_number(
                "\nEnter temperature in Celsius (°C): ",
                min_value=ABSOLUTE_ZERO_CELSIUS,
                limit_message=(
                    f"Temperature cannot be below absolute zero ({ABSOLUTE_ZERO_CELSIUS} °C)."
                ),
            )
            fahrenheit = celsius_to_fahrenheit(celsius)
            print_separator()
            print(f"Result: {celsius:.2f} °C = {fahrenheit:.2f} °F")
            print_separator()
        elif choice == "2":
            fahrenheit = get_number(
                "\nEnter temperature in Fahrenheit (°F): ",
                min_value=ABSOLUTE_ZERO_FAHRENHEIT,
                limit_message=(
                    f"Temperature cannot be below absolute zero ({ABSOLUTE_ZERO_FAHRENHEIT} °F)."
                ),
            )
            celsius = fahrenheit_to_celsius(fahrenheit)
            print_separator()
            print(f"Result: {fahrenheit:.2f} °F = {celsius:.2f} °C")
            print_separator()

        pause()


# ---------------------------------------------------------------------------
# Feature 4: Currency Converter
# ---------------------------------------------------------------------------

def convert_currency(amount, exchange_rate):
    """Return the converted amount for a given exchange rate."""
    return amount * exchange_rate


def fetch_live_exchange_rate(source_currency, target_currency):
    """Fetch a live exchange rate from the public ExchangeRate-API service.

    Returns:
        tuple: (rate, last_updated_text) if successful,
               or (None, error_message) if the API is unavailable.
    """
    url = EXCHANGE_RATE_API_URL.format(base=source_currency)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Interactive-Calculator-Unit-Converter/1.0"},
    )

    try:
        with urllib.request.urlopen(request, timeout=API_TIMEOUT_SECONDS) as response:
            raw_data = response.read().decode("utf-8")
        data = json.loads(raw_data)
    except urllib.error.HTTPError as error:
        return None, f"Exchange-rate API returned HTTP error {error.code}."
    except urllib.error.URLError as error:
        return None, f"Could not reach the exchange-rate API ({error.reason})."
    except TimeoutError:
        return None, "Request to the exchange-rate API timed out."
    except http.client.HTTPException as error:
        return None, f"Exchange-rate API returned an invalid HTTP response ({error})."
    except OSError as error:
        return None, f"Network error while contacting the exchange-rate API ({error})."
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, "Received an invalid response from the exchange-rate API."

    if not isinstance(data, dict):
        return None, "Received an unexpected JSON structure from the exchange-rate API."

    if data.get("result") != "success":
        error_type = data.get("error-type", "unknown API error")
        return None, f"Exchange-rate API reported an error ({error_type})."

    rates = data.get("rates")
    if not isinstance(rates, dict) or target_currency not in rates:
        return None, f"Rate for {target_currency} was not found in the API response."

    raw_rate = rates[target_currency]
    if isinstance(raw_rate, bool):
        return None, "Exchange-rate API returned an invalid rate."

    try:
        rate = float(raw_rate)
    except (TypeError, ValueError):
        return None, "Exchange-rate API returned a non-numeric rate."

    if not math.isfinite(rate) or rate <= 0:
        return None, "Exchange-rate API returned an invalid rate."

    last_updated = data.get("time_last_update_utc") or "Unknown update time"
    return rate, last_updated


def get_manual_exchange_rate(source_currency, target_currency):
    """Ask the user to enter a manual exchange rate clearly labelled as non-live."""
    print("\n[MANUAL EXCHANGE RATE MODE - NOT LIVE]")
    print(f"Enter how many {target_currency} equal 1 {source_currency}.")
    rate = get_number(
        f"Manual rate (1 {source_currency} = ? {target_currency}): ",
        strictly_positive=True,
        limit_message="Exchange rate must be greater than zero.",
    )
    return rate


def display_currency_result(amount, source_currency, target_currency, rate, source_label):
    """Display the formatted currency conversion result and rate source."""
    converted_amount = convert_currency(amount, rate)
    if not math.isfinite(converted_amount):
        print("\nError: Converted amount is too large to represent as a finite number.")
        return

    print_separator()
    print(f"Result: {amount:,.2f} {source_currency} = {converted_amount:,.2f} {target_currency}")
    print(f"Rate used: 1 {source_currency} = {format_rate(rate)} {target_currency}")
    print(f"Rate source: {source_label}")
    print_separator()


def run_currency_converter():
    """Run the Currency Converter submenu."""
    while True:
        print_header("CURRENCY CONVERTER")
        print("Convert between INR, USD, EUR, and GBP.")
        print("Uses a live API when available, or a manual rate you enter.")

        print("\nStep 1: Select SOURCE currency")
        source_currency = get_currency_choice("Source currency (1-5 or code): ")
        if source_currency is None:
            return

        print("\nStep 2: Select TARGET currency")
        target_currency = get_currency_choice("Target currency (1-5 or code): ")
        if target_currency is None:
            return

        amount = get_number(
            f"\nEnter amount in {source_currency}: ",
            min_value=0,
            limit_message="Amount cannot be negative.",
        )

        # If both currencies match, no API call or manual rate is needed.
        if source_currency == target_currency:
            display_currency_result(
                amount,
                source_currency,
                target_currency,
                1.0,
                "Same currency selected (no conversion needed)",
            )
            if not get_yes_no("\nPerform another currency conversion? (y/n): "):
                return
            continue

        print("\nStep 3: Choose exchange-rate source")
        print("  1. Live Exchange Rate (from open.er-api.com)")
        print("  2. Manual Exchange Rate (entered by you - NOT live)")
        print("  3. Cancel and return to Main Menu")
        print_separator()

        rate_choice = get_menu_choice("Select rate option (1-3): ", ("1", "2", "3"))
        if rate_choice == "3":
            return

        use_manual = False
        if rate_choice == "1":
            print("\nFetching live exchange rate...")
            rate, info = fetch_live_exchange_rate(source_currency, target_currency)
            if rate is not None:
                source_label = f"Live API - open.er-api.com (Updated: {info})"
                display_currency_result(
                    amount, source_currency, target_currency, rate, source_label
                )
            else:
                print(f"\nLive rate unavailable: {info}")
                print("You can enter a manual exchange rate instead (not a live rate).")
                if get_yes_no("Switch to manual exchange-rate entry? (y/n): "):
                    use_manual = True
                else:
                    print("Conversion cancelled.")
        elif rate_choice == "2":
            use_manual = True

        if use_manual:
            manual_rate = get_manual_exchange_rate(source_currency, target_currency)
            display_currency_result(
                amount,
                source_currency,
                target_currency,
                manual_rate,
                "Manual entry by user (NOT a live rate)",
            )

        if not get_yes_no("\nPerform another currency conversion? (y/n): "):
            return


# ---------------------------------------------------------------------------
# Main menu and program entry point
# ---------------------------------------------------------------------------

def display_main_menu():
    """Display the main menu options."""
    print_header("INTERACTIVE CALCULATOR & UNIT CONVERTER")
    print("  1. Basic Calculator")
    print("  2. Distance Converter")
    print("  3. Temperature Converter")
    print("  4. Currency Converter")
    print("  5. Exit")
    print_separator()


def main():
    """Run the main application loop until the user chooses Exit."""
    print("\nWelcome to the Interactive Calculator & Unit Converter!")

    while True:
        display_main_menu()
        choice = get_menu_choice("Select an option (1-5): ", ("1", "2", "3", "4", "5"))

        if choice == "1":
            run_calculator()
        elif choice == "2":
            run_distance_converter()
        elif choice == "3":
            run_temperature_converter()
        elif choice == "4":
            run_currency_converter()
        elif choice == "5":
            print("\nThank you for using Interactive Calculator & Unit Converter. Goodbye!")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\nProgram interrupted. Goodbye!")
