import serial
import time
import tkinter as tk
from tkinter import messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from typing import Optional
from matplotlib.animation import FuncAnimation

# Configuration
COM_PORT = 'COM12'
BAUD_RATE = 9600
MAX_DATA_POINTS = 50
UPDATE_INTERVAL_MS = 20

# Global dependencies
ser: Optional[serial.Serial] = None
NPLC_SETTING = 1
voltage_data = []
time_data = []
start_time = time.time()
is_running = True


# Initializing connection to COM port
def init_serial():
    global ser
    try:
        ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=0.1)
        time.sleep(2)
        print(f"Successfully connected to {COM_PORT}")
        return True
    except serial.SerialException as e:
        messagebox.showerror("COM port error",
                             f"Unable to connect to {COM_PORT}. "
                             f"Check the port and power/simulation of the Arduino.\nError: {e}")
        return False


# Closing COM port connection
def close_serial():
    global ser
    global is_running
    is_running = False
    if ser and ser.is_open:
        ser.close()
        print("\nConnection closed.")

# Sending NPLC value to arduino, updating voltage value and graphics
def read_and_update(main_window):

    global ser, NPLC_SETTING, voltage_data, time_data, start_time

    if ser and ser.is_open:
        try:
            # Sending command to COM-port
            command = f"READ_NPLC,{NPLC_SETTING}\n"
            ser.write(command.encode('utf-8'))
            # Reading response from COM-port
            response = ser.readline().decode('utf-8').strip()

            # Checks if the correct response was received from arduino
            if response.startswith("V="):
                # Updating data for graphics
                voltage = float(response.split("=")[1])
                current_time = time.time() - start_time
                voltage_data.append(voltage)
                time_data.append(current_time)

                if len(voltage_data) > MAX_DATA_POINTS:
                    voltage_data.pop(0)
                    time_data.pop(0)

                graph_label.config(text=f"Voltage ({NPLC_SETTING} NPLC): {voltage:.4f} V")

        except Exception as e:
            print(f"Reading/parsing error: {e}")

    if is_running:
        main_window.after(UPDATE_INTERVAL_MS, read_and_update, main_window)

# Updating the voltage vs time graph
def update_plot(_, *__):

    ax.clear()
    line, = ax.plot(time_data, voltage_data, color='blue')
    ax.set_title(f"Voltage measurement (NPLC={NPLC_SETTING})")
    ax.set_xlabel("Time, sec")
    ax.set_ylabel("Voltage, V")
    ax.grid(True)
    ax.set_ylim(0, 3.5)

    return line,

# Changing value of NPLC_SETTING and changing style for pressed buttons
def change_nplc(value):
    global NPLC_SETTING
    NPLC_SETTING = value
    print(f"NPLC mode changed to: {NPLC_SETTING}")
    buttons = [btn_1, btn_5, btn_10]
    for btn in buttons:
        btn.config(relief=tk.RAISED, bg='SystemButtonFace')
    if value == 1:
        btn_1.config(relief=tk.SUNKEN, bg='lightblue')
    elif value == 5:
        btn_5.config(relief=tk.SUNKEN, bg='lightblue')
    elif value == 10:
        btn_10.config(relief=tk.SUNKEN, bg='lightblue')

# Exit menu
def on_closing():
    if messagebox.askokcancel("Exit", "Are you sure you want to close?"):
        close_serial()
        root.destroy()

if __name__ == "__main__":
    # Initialize and checking connection with COM-port
    if not init_serial():
        exit()

    # Creating program window
    root = tk.Tk()
    root.title("Python DMM Simulator")
    root.protocol("WM_DELETE_WINDOW", on_closing)
    fig, ax = plt.subplots(figsize=(8, 4))
    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas_widget = canvas.get_tk_widget()
    button_frame = tk.Frame(master=root)

    # Creating buttons for changing NPLC value and exiting from program
    btn_1 = tk.Button(button_frame, text="NPLC 1", command=lambda: change_nplc(1))
    btn_5 = tk.Button(button_frame, text="NPLC 5", command=lambda: change_nplc(5))
    btn_10 = tk.Button(button_frame, text="NPLC 10", command=lambda: change_nplc(10))
    btn_exit = tk.Button(button_frame, text="Exit", command=on_closing, bg='red', fg='white')

    # Label for showing current voltage value
    graph_label = tk.Label(master=root, text=f"Voltage ({NPLC_SETTING} NPLC): 0.0000 V", font=("Arial", 14, "bold"))

    # Setting styles for window elements
    graph_label.pack(pady=5)
    canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=1)
    button_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
    btn_1.pack(side=tk.LEFT, padx=5, expand=True)
    btn_5.pack(side=tk.LEFT, padx=5, expand=True)
    btn_10.pack(side=tk.LEFT, padx=5, expand=True)
    btn_exit.pack(side=tk.RIGHT, padx=20)

    # Setting the initial value for NPLC
    change_nplc(1)
    # Calling the data read function(read_and_update) to start a cyclic polling of the COM port.
    root.after(UPDATE_INTERVAL_MS, read_and_update, root)
    # Initializes animation loop, which constantly calls update_plot to redraw the plot.
    ani = FuncAnimation(fig, update_plot, interval=UPDATE_INTERVAL_MS, cache_frame_data=False)
    # Starts the event processing loop
    root.mainloop()