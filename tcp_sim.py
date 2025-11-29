import random
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Slider
import csv
import time

# --- Phase 1: Configuration & Constants ---
class TCPConfig:
    INITIAL_SSTHRESH = 64.0
    INITIAL_CWND = 1.0
    PROB_LOSS = 0.01  # 1% chance of packet loss per step
    MAX_STEPS = 1000  # Safety limit (optional, can run forever)
    UPDATE_INTERVAL = 100  # ms

# --- Phase 2: The Logic Class (TCPModel) ---
class TCPModel:
    def __init__(self):
        self.cwnd = TCPConfig.INITIAL_CWND
        self.ssthresh = TCPConfig.INITIAL_SSTHRESH
        self.time_step = 0
        self.history = []  # List of (time, cwnd, phase)
        self.phase = "Slow Start"

    def detect_phase(self):
        if self.cwnd < self.ssthresh:
            self.phase = "Slow Start"
        else:
            self.phase = "Congestion Avoidance"
        return self.phase

    def on_ack_received(self):
        """
        Update cwnd on a successful ACK.
        We use standard per-ACK TCP formulas:

        - Slow Start: cwnd += 1 MSS per ACK (which leads to exponential growth per RTT).
        - Congestion Avoidance: cwnd += 1/cwnd MSS per ACK (≈ +1 MSS per RTT).

        Each simulation step corresponds to one ACK event.
        """
        self.detect_phase()
        if self.phase == "Slow Start":
            self.cwnd += 1.0
        else:
            self.cwnd += (1.0 / self.cwnd)
        self.cwnd = max(1.0, self.cwnd)

    def on_packet_loss(self):
        # Logic: ssthresh = cwnd / 2
        self.ssthresh = max(1.0, self.cwnd / 2.0)
        # Logic: cwnd = ssthresh (NewReno)
        self.cwnd = self.ssthresh
        self.phase = "Congestion Avoidance" # Usually we enter CA after Fast Recovery

# --- Phase 3: The Simulation Generator ---
def run_simulation_step(model):
    while model.time_step < TCPConfig.MAX_STEPS:
        # 1. DECIDE: Is there a packet loss?
        is_loss = random.random() < TCPConfig.PROB_LOSS
        event = "ack"
        
        # 2. ACT
        if is_loss:
            model.on_packet_loss()
            event = "loss"
        else:
            model.on_ack_received()
            
        model.time_step += 1
        
        # 3. RECORD
        model.history.append((model.time_step, model.cwnd, model.phase))
        
        # 4. YIELD
        yield model.time_step, model.cwnd, model.phase, event


# --- Phase 4: Visualization & Main ---
class Visualizer:
    def __init__(self, model):
        self.model = model
        self.generator = run_simulation_step(model)
        self.paused = False
        
        # Adjust figure layout to make room for slider
        self.fig, self.ax = plt.subplots(figsize=(12, 7))
        self.fig.subplots_adjust(top=0.9, bottom=0.25, left=0.1, right=0.95)
        
        self.ax.set_title("Live TCP AIMD Simulation", fontsize=14, pad=20)
        self.ax.set_xlabel("Time (Step)", fontsize=12)
        self.ax.set_ylabel("Window Size (cwnd)", fontsize=12)
        self.ax.set_ylim(0, TCPConfig.INITIAL_SSTHRESH * 1.5)
        
        self.x_data = []
        self.y_data = []
        
        self.line, = self.ax.plot([], [], lw=2, label="cwnd")
        self.ax.legend(loc='upper right')
        
        # Position text
        self.text_info = self.ax.text(
            0.02, 0.90, "", 
            transform=self.ax.transAxes, 
            verticalalignment='top',
            bbox=dict(boxstyle="round,pad=0.5", fc="white", ec="gray", alpha=0.9)
        )
        
        # Status text
        self.status_text = self.fig.text(
            0.5, 0.15, "Initializing...", 
            ha='center', va='bottom', fontsize=12, color='blue', fontweight='bold'
        )
        
        # Speed Slider
        ax_slider = self.fig.add_axes([0.2, 0.05, 0.6, 0.03])
        self.slider = Slider(
            ax=ax_slider,
            label='Speed (ms)',
            valmin=10,
            valmax=500,
            valinit=TCPConfig.UPDATE_INTERVAL,
            valstep=10
        )
        self.slider.on_changed(self.update_speed)
        
        # Event handling
        self.fig.canvas.mpl_connect('key_press_event', self.on_key)
        
        self.loss_pause_end_time = 0 # Initialize loss_pause_end_time
        self.ani = animation.FuncAnimation(
            self.fig, self.update, interval=TCPConfig.UPDATE_INTERVAL, save_count=200
        )

    def update_speed(self, val):
        self.ani.event_source.interval = val

    def on_key(self, event):
        if event.key == ' ':
            self.paused = not self.paused

    def update(self, frame):
        current_time = time.time()
        
        if self.paused:
            self.status_text.set_text("Status: PAUSED")
            return self.line, self.text_info, self.status_text
            
        if current_time < self.loss_pause_end_time:
            remaining = int(self.loss_pause_end_time - current_time) + 1
            self.status_text.set_text(f"Status: PACKET LOSS! Pausing for {remaining}s...")
            self.status_text.set_color('red')
            return self.line, self.text_info, self.status_text
            
        try:
            t, cwnd, phase, event = next(self.generator)
            self.x_data.append(t)
            self.y_data.append(cwnd)
            
            # Scrolling effect
            if len(self.x_data) > 100:
                self.ax.set_xlim(t - 100, t)
            else:
                self.ax.set_xlim(0, max(100, t))
                
            # Dynamic Y-axis
            if cwnd > self.ax.get_ylim()[1]:
                self.ax.set_ylim(0, cwnd * 1.2)
                
            self.line.set_data(self.x_data, self.y_data)
            self.text_info.set_text(f"Phase: {phase}\ncwnd: {cwnd:.2f}\nssthresh: {self.model.ssthresh:.2f}")
            
            # Update status text with description
            if event == "loss":
                desc = "Status: PACKET LOSS DETECTED! (Halving Window)"
                self.status_text.set_color('red')
                # Trigger 3 second pause
                self.loss_pause_end_time = time.time() + 3.0
            elif phase == "Slow Start":
                desc = "Status: Slow Start (Exponential Growth)"
                self.status_text.set_color('green')
            else:
                desc = "Status: Congestion Avoidance (Linear Growth)"
            
            self.status_text.set_text(desc)
            
        except StopIteration:
            pass
            
        return self.line, self.text_info, self.status_text

    def save_csv(self):
        filename = "tcp_simulation_data.csv"
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Time", "Cwnd", "Phase"])
            writer.writerows(self.model.history)
        print(f"Data saved to {filename}")

        # Optional: save the final figure as well
        self.fig.savefig("tcp_cwnd.png", dpi=300)
        print("Figure saved to tcp_cwnd.png")

def main():
    random.seed(42)  # Ensure reproducible runs
    model = TCPModel()
    viz = Visualizer(model)
    
    try:
        plt.show()
    except KeyboardInterrupt:
        pass
    finally:
        viz.save_csv()

if __name__ == "__main__":
    main()
