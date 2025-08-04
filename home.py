import tkinter as tk
from tkinter import ttk, messagebox
import os
import subprocess
import glob
import signal

class SimulationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulation Launcher")
        self.root.geometry("400x200")

        ttk.Label(root, text="Select a Simulation", font=("Arial", 14)).pack(pady=10)

        self.sim_folders = self.get_simulation_folders()
        self.selected_sim = tk.StringVar()
        self.combo = ttk.Combobox(root, textvariable=self.selected_sim, values=self.sim_folders, state="readonly", font=("Arial", 12))
        self.combo.pack(pady=10)

        self.btn = ttk.Button(root, text="Enter", command=self.launch_simulation_window)
        self.btn.pack(pady=10)

        self.root.bind('<Return>', self.launch_simulation_window)

    def get_simulation_folders(self):
        return [f for f in os.listdir('.') if os.path.isdir(f)]

    def get_python_file(self, folder):
        py_files = os.path.join(folder, "simulator.py")
        return py_files if os.path.isfile(py_files)  else None
    def launch_simulation_window(self, event=None):
        sim = self.selected_sim.get()
        if not sim:
            messagebox.showwarning("No Selection", "Please select a simulation.")
            return

        py_file = self.get_python_file(sim)
        if not py_file:
            messagebox.showerror("Error", f"No 'simulator.py' file found in '{sim}'")
            return

        # Create a new Toplevel window for the simulation
        win = tk.Toplevel(self.root)
        win.title(f"Simulation: {sim}")
        win.geometry("300x100")

        lbl = ttk.Label(win, text=f"Running: {py_file}")
        lbl.pack(pady=10)

        # Start the subprocess with new process group
        process = subprocess.Popen(["python", py_file], creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)

        # Handler to close process manually
        def on_close():
            if process.poll() is None:  # Still running
                try:
                    process.send_signal(signal.CTRL_BREAK_EVENT)
                    process.wait(timeout=2)
                except Exception as e:
                    print(f"Error stopping process: {e}")
            win.destroy()

        # Automatically stop the simulation after 60 seconds
        def auto_terminate():
            if process.poll() is None:  # Still running
                try:
                    print(f"Auto-stopping simulation: {sim}")
                    process.send_signal(signal.CTRL_BREAK_EVENT)
                    process.wait(timeout=2)
                except Exception as e:
                    print(f"Auto-stop error: {e}")
                if win.winfo_exists():
                    win.destroy()

        # Bind close action
        win.protocol("WM_DELETE_WINDOW", on_close)

        # Schedule auto-terminate after 60,000 milliseconds
        win.after(30000, auto_terminate)

# Start the app
if __name__ == "__main__":
    root = tk.Tk()
    app = SimulationApp(root)
    root.mainloop()
