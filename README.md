# Interactive Calculator & Unit Converter

A beginner-friendly, menu-driven **Python 3 Command Line Interface (CLI)** application that combines a basic arithmetic calculator with distance, temperature, and currency converters.

---

## Features

### 1. Basic Calculator
- Addition (`+`)
- Subtraction (`-`)
- Multiplication (`*`)
- Division (`/`) with division-by-zero protection
- Numerical input validation (rejects letters, empty values, `NaN`, and `inf`)

### 2. Distance Converter
- Kilometers to Miles (`1 km = 0.621371 miles`)
- Miles to Kilometers (`1 mile = 1.609344 km`)
- Prevents negative distances
- Displays results to 4 decimal places

### 3. Temperature Converter
- Celsius to Fahrenheit: `(°C × 9/5) + 32`
- Fahrenheit to Celsius: `(°F - 32) × 5/9`
- Rejects temperatures below absolute zero (`-273.15 °C` / `-459.67 °F`)
- Displays results to 2 decimal places

### 4. Currency Converter
- Supports **INR** (Indian Rupee), **USD** (US Dollar), **EUR** (Euro), and **GBP** (British Pound)
- Select source and target currencies by menu number (`1`–`4`) or currency code (e.g., `USD`)
- **Live Exchange Rate Option:** Fetches real-time rates from the free public [ExchangeRate-API](https://open.er-api.com/) endpoint using Python's standard library (`urllib.request` and `json`) — no API key required
- **Manual Exchange Rate Option:** Clearly labelled as `[MANUAL EXCHANGE RATE MODE - NOT LIVE]` when chosen directly or when the live API is unavailable
- Never presents manual or sample rates as live rates
- Prevents negative amounts and zero/negative manual exchange rates

### 5. Input Validation & Navigation
- Rejects invalid menu selections and non-numeric inputs
- Friendly error messages with clear prompts
- Keeps returning to the main menu until the user selects **Exit**
- Handles `Ctrl+C` (`KeyboardInterrupt`) and `EOFError` gracefully

---

## Project Structure

```text
Interactive-Calculator-Unit-Converter/
    .gitignore
    main.py
    README.md
```

No `requirements.txt` is needed because the project uses only the Python standard library.

---

## Technologies Used

- **Python 3**
- Standard Library modules only:
  - `urllib.request`, `urllib.error`, and `http.client` (for live exchange-rate API requests and error handling)
  - `json` (for parsing API responses)
  - `math` (for validating finite numeric inputs and results)

---

## Installation

1. Make sure **Python 3** is installed on your computer. Check with:
   ```bash
   python --version
   ```
   (On macOS/Linux, you may need `python3 --version`.)
   If Python is not installed, download it from [python.org](https://www.python.org/downloads/).

2. Open a terminal and navigate to the project folder:
   ```bash
   cd Interactive-Calculator-Unit-Converter
   ```

3. No extra packages need to be installed.

---

## How to Run

Run the application from the `Interactive-Calculator-Unit-Converter` directory:

```bash
python main.py
```

(Or `python3 main.py` depending on your system.)

---

## Example Output

```text
Welcome to the Interactive Calculator & Unit Converter!

======================================================
       INTERACTIVE CALCULATOR & UNIT CONVERTER        
======================================================
  1. Basic Calculator
  2. Distance Converter
  3. Temperature Converter
  4. Currency Converter
  5. Exit
------------------------------------------------------
Select an option (1-5): 1

======================================================
                   BASIC CALCULATOR                   
======================================================
  1. Addition (+)
  2. Subtraction (-)
  3. Multiplication (*)
  4. Division (/)
  5. Back to Main Menu
------------------------------------------------------
Select an operation (1-5): 4

--- Division ---
Enter the first number: 15
Enter the second number: 0

Error: Cannot divide by zero.

Press Enter to continue...
```

Example currency conversion output with manual rate:

```text
------------------------------------------------------
Result: 100.00 USD = 8,350.00 INR
Rate used: 1 USD = 83.5000 INR
Rate source: Manual entry by user (NOT a live rate)
------------------------------------------------------
```

---

## Testing Information

The following scenarios cover the application's core behavior:

1. **Basic Calculator**
   - Addition, subtraction, multiplication, and division with positive, negative, and decimal numbers
   - Division by zero (should display a friendly error and not crash)
   - Non-numeric input (e.g., `abc`)
2. **Distance Converter**
   - Kilometers to Miles (e.g., `10 km = 6.2137 miles`)
   - Miles to Kilometers (e.g., `10 miles = 16.0934 km`)
   - Negative distance input (should be rejected)
3. **Temperature Converter**
   - Celsius to Fahrenheit (e.g., `0 °C = 32.00 °F`, `100 °C = 212.00 °F`)
   - Fahrenheit to Celsius (e.g., `32 °F = 0.00 °C`, `212 °F = 100.00 °C`)
   - Temperature below absolute zero (e.g., `-300 °C`, `-500 °F` — should be rejected)
4. **Currency Converter**
   - Valid conversions across `INR`, `USD`, `EUR`, and `GBP`
   - Same source and target currency
   - Live API rate option (requires internet access)
   - Manual exchange-rate option (clearly labelled as NOT live)
   - Invalid currency selection, negative amount, and zero/negative manual rate
5. **Menu & Exit**
   - Invalid menu numbers or text (e.g., `9`, `hello`)
   - Returning to the main menu from each submenu
   - Exiting cleanly with option `5`

> **Tested on:** Python 3.13.17 (Windows). All arithmetic operations, division-by-zero handling, distance and temperature conversions, currency conversions (manual rate, same-currency, live API lookup, and simulated API-outage fallback), invalid input/menu handling, and exit functionality passed.
