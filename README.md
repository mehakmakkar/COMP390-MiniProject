# Live TCP AIMD Simulation

A real-time, interactive simulation of the TCP AIMD (Additive Increase Multiplicative Decrease) congestion control algorithm, built with Python and Matplotlib.

## Features
- **Live Visualization**: Watch the Congestion Window (`cwnd`) evolve in real-time.
- **AIMD Logic**: Simulates Slow Start (exponential growth) and Congestion Avoidance (linear growth).
- **Packet Loss**: Random packet loss events (1% probability) trigger window halving.
- **Interactive Controls**:
    - **Speed Slider**: Adjust simulation speed on the fly.
    - **Pause/Resume**: Press `Spacebar` to freeze the simulation.
    - **Auto-Pause**: Automatically pauses for 3 seconds on packet loss to highlight the event.
- **Data Export**: Saves simulation data to `tcp_simulation_data.csv` and a plot image to `tcp_cwnd.png` upon completion.

## Setup Instructions

1.  **Prerequisites**: Ensure you have Python 3 installed.

2.  **Create a Virtual Environment** (Recommended):
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## How to Run

1.  **Start the Simulation**:
    ```bash
    python tcp_sim.py
    ```
    *Note: If using the virtual environment created above, ensure it is activated or run directly via `./venv/bin/python tcp_sim.py`.*

2.  **Controls**:
    - **Spacebar**: Pause/Resume.
    - **Slider**: Drag to change speed.
    - **Close Window**: Stops the simulation and saves data.

## Output
- **Graph**: A live window showing the simulation.
- **CSV**: `tcp_simulation_data.csv` (Time, Cwnd, Phase).
- **Image**: `tcp_cwnd.png` (Final state of the graph).
