# DLS Calculator for Cricket (ODI & T20)

## 🚀 Live App

**You can use the live application here:**
### [https://dls-calculator.streamlit.app/](https://dls-calculator.streamlit.app/)

---

A web application built with Streamlit that calculates revised targets and par scores for rain-affected limited-overs cricket matches using the Duckworth-Lewis-Stern (DLS) method.

This app implements the **DLS Standard Edition**, which is the public version of the algorithm. It is a powerful tool for analyzing club, domestic, and amateur matches, as well as understanding how professional scores are calculated.



## ⚠️ Important Disclaimer: Standard vs. Professional Edition

This calculator uses the publicly available **DLS Standard Edition** tables. The scores you see in professional international matches use the **DLS Professional Edition**, which is a proprietary (secret) model.

The scores from this app will **not match professional results perfectly** for three main reasons:
1.  **Secret Tables:** The ICC uses secret, non-public resource tables that are different from the public ones used here.
2.  **Secret G50 Value:** The `G50` (average score) in professional games is a dynamic value set for *each specific match* (e.g., 310 for one game, 265 for another). This app allows you to input a `G50` value, but you must find the correct one for the match you are analyzing (commentators sometimes mention it).
3.  **Ball-by-Ball:** The professional model calculates resources ball-by-ball using an exponential formula. This app uses over-by-over tables with linear interpolation for fractional overs.

---

## Features

* **Unified Interface:** A single, easy-to-use calculator for all scenarios.
* **Dual Format:** Supports both **ODI (50-over)** and **T20 (20-over)** matches.
* **Complex T1 Interruptions:** Accurately handles **multiple interruptions** during Team 1's innings, correctly calculating the total resource lost.
* **Dual Calculation Mode:**
    * **Revised Target:** Calculates the final target for Team 2 (e.g., at the start of their innings).
    * **Par Score:** Calculates the DLS par score during a stoppage in Team 2's innings to determine which team is ahead.
* **Custom G50 Input:** Allows you to override the default `G50` value for more accurate analysis of professional games (if you know the match's G50).
* **Detailed Calculation Log:** Provides a step-by-step text explanation of how the final `R1` (Team 1's resource) and the target score were calculated.
* **Resource Table Viewer:** Includes an expander to view the full DLS Standard Edition resource table being used for the calculation.

---

## File Structure

The project is split into modules for clarity and maintainability:

* `app.py`: The main Streamlit application file. This handles all UI, inputs, and layout.
* `dls_calculator.py`: Contains all the core DLS calculation functions (e.g., `calculate_t1_resource`, `calculate_par_score`).
* `dls_tables.py`: Stores the large DLS resource tables (`DLS_ODI_TABLE`, `DLS_T20_TABLE`) and their interpolation logic.
* `requirements.txt`: The list of Python dependencies needed to run the app.

---

## How to Run Locally

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/your-username/your-repo-name.git](https://github.com/your-username/your-repo-name.git)
    cd your-repo-name
    ```

2.  **Create and activate a virtual environment (Recommended):**
    ```bash
    # Windows
    python -m venv venv
    .\venv\Scripts\activate

    # macOS / Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the Streamlit app:**
    ```bash
    streamlit run dls_app.py
    ```
    Your web browser will automatically open with the app.

---

## How to Use the App

1.  **Match Setup:**
    * Select the **Match Format** (ODI or T20). This sets the correct resource tables and match length.
    * Enter the **G50 (Avg Score)**. Leave the default unless you know the specific G50 for a professional match you are analyzing.

2.  **Team 1's Innings:**
    * Enter **T1: Final Score**.
    * If Team 1's innings was *not* interrupted, do nothing else. `R1` will default to 100%.
    * If Team 1's innings *was* interrupted, click **"Add T1 Interruption"** for each stoppage.
        * **Overs Faced at Stop:** The over number when play stopped (e.g., `30.4`).
        * **Wickets Lost at Stop:** The total wickets lost at that time.
        * **New Total Overs:** The new, reduced total length of the innings (e.g., `40`). If the innings was terminated, enter the *same value* as "Overs Faced at Stop."

3.  **Team 2's Situation:**
    * Enter **T2: Total Overs Allocated**. This is the number of overs T2 will face in their chase.
    * Select the calculation mode:
        * **Revised Target:** Use this to find the target *before* T2's innings or after an interruption in their innings.
        * **Par Score:** Use this if play has stopped *during* T2's innings to see who is winning.
    * If you select "Par Score," you must also enter the overs faced, wickets lost, and current score for Team 2 at the time of the stoppage.

4.  **Read the Results:**
    * The main page will display the final **Revised Target** or the **Par Score** (and who is winning).
    * A code block below the result shows a detailed log of the calculation, including the crucial `R1` value and the DLS formula used.
    