# Project Implementation Description

## 1. Working Solution
The developed solution is a **Live TCP AIMD (Additive Increase Multiplicative Decrease) Simulation**. It provides a real-time, interactive visualization of how the Transmission Control Protocol (TCP) manages network congestion.

**Key Functionalities:**
*   **Real-time Visualization:** Displays a dynamic graph of the Congestion Window (`cwnd`) size over time (measured in simulation steps/RTTs).
*   **AIMD Logic Simulation:** Accurately models the two primary phases of TCP congestion control:
    *   **Slow Start:** Exponential growth of the window size (`cwnd` doubles per RTT).
    *   **Congestion Avoidance:** Linear growth of the window size (`cwnd` increases by 1 MSS per RTT).
*   **Packet Loss Simulation:** Introduces random packet loss events (probabilistic model) to trigger congestion control responses.
*   **Interactive Controls:**
    *   **Speed Slider:** Allows the user to adjust the simulation speed in real-time.
    *   **Pause/Freeze:** Users can pause the simulation to analyze specific events.
    *   **Automated Pause on Loss:** The system automatically pauses for 3 seconds upon detecting a packet loss to highlight the event.
*   **Data Export:** Automatically saves simulation data to `.csv` for analysis and captures the final plot as a high-resolution `.png` image.

## 2. Implementation Methods and Tools
The project was implemented using **Python**, leveraging its robust ecosystem for scientific computing and visualization.

**Core Libraries:**
*   **Matplotlib:** Used for the graphical user interface and rendering.
    *   `matplotlib.animation.FuncAnimation`: Drives the simulation loop, updating the graph frame-by-frame to create the "live" effect.
    *   `matplotlib.widgets.Slider`: Implements the interactive speed control.
*   **Standard Libraries:** `random` (for probabilistic packet loss), `time` (for timing controls), and `csv` (for data logging).

**Architecture:**
The code follows a **Model-View-Controller (MVC)** inspired pattern to ensure modularity:
1.  **The Logic Class (`TCPModel`):** Acts as the "Brain". It maintains the protocol state (`cwnd`, `ssthresh`, `phase`) and implements the AIMD algorithms. It is purely mathematical and decoupled from the visualization.
2.  **The Simulation Generator:** A Python generator function that yields simulation steps one by one. This allows the animation engine to consume data on-demand, enabling infinite or long-running simulations without memory issues.
3.  **The Visualizer (`Visualizer`):** Handles the rendering. It updates the plot lines, manages the scrolling x-axis (keeping the latest data in view), and updates dynamic text annotations (current phase, window size, status alerts).

**Algorithmic Details:**
*   **Slow Start:** Implemented as `cwnd += 1` per ACK event (simulating exponential growth over an RTT).
*   **Congestion Avoidance:** Implemented as `cwnd += 1/cwnd` per ACK event (simulating linear growth over an RTT).
*   **Packet Loss Response:** Upon a loss event (1% probability), the system sets `ssthresh = cwnd / 2` and resets `cwnd` to `ssthresh` (simulating TCP NewReno Fast Recovery).

## 3. Results
The simulation produces a graph plotting **Window Size (MSS)** against **Time (Steps)**.

**Observed Behaviors:**
*   **The "Sawtooth" Pattern:** The graph clearly demonstrates the characteristic TCP sawtooth wave. The window size ramps up until a packet loss occurs, drops sharply (multiplicative decrease), and then ramps up again.
*   **Phase Transitions:**
    *   **Initial Rise:** A steep, exponential curve representing the initial **Slow Start** phase.
    *   **Knee Point:** The transition to a shallower, linear slope indicates the switch to **Congestion Avoidance** when `cwnd` exceeds `ssthresh`.
    *   **Drop:** Vertical drops represent packet loss events where the window is halved.
*   **Stability:** The system demonstrates stability over time, oscillating around the network's available bandwidth capacity as determined by the loss probability.

**Output Files:**
*   `tcp_simulation_data.csv`: Contains the raw numerical history of the simulation.
*   `tcp_cwnd.png`: A static image of the final simulation state.
