import customtkinter as ctk
from tkinter import ttk
import threading
import time
import random

# ==========================================
# MOCK CLASSES (For standalone testing)
# Replace these with your actual:
# from hospital import Hospital
# from patient import Patient
# from doctor import Doctor
# ==========================================

class Patient:
    def __init__(self, name, age, disease, priority):
        self.name = name
        self.age = age
        self.condition = disease
        self.priority = priority

class Doctor:
    def __init__(self, name, department):
        self.name = name
        self.department = department
        self.busy = False

class Hospital:
    def __init__(self):
        self.doctors = []
        self.waiting_list = [] # Mock queue
        self.history = []
        self.admitted = 0
    
    def add_doctor(self, doc):
        self.doctors.append(doc)

    def add_patient(self, patient):
        self.waiting_list.append(patient)
        self.admitted += 1

    def get_next_patient(self):
        if self.waiting_list:
            return self.waiting_list.pop(0)
        return None



ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

# Color Palette
COLOR_BG = "#1a1a1a"
COLOR_PANEL = "#2d2d2d"
COLOR_ACCENT = "#00ADB5"  # Medical Teal
COLOR_BUSY = "#E94560"    # Red
COLOR_FREE = "#4E9F3D"    # Green
COLOR_TEXT = "#EEEEEE"

class DoctorCard(ctk.CTkFrame):
    """A visual card representing a doctor"""
    def __init__(self, parent, doctor):
        super().__init__(parent, fg_color=COLOR_PANEL, corner_radius=10, border_width=1, border_color="#444")
        self.doctor = doctor
        
        self.name_lbl = ctk.CTkLabel(self, text=f"Dr. {doctor.name}", font=("Roboto Medium", 14), text_color=COLOR_ACCENT)
        self.name_lbl.pack(pady=(10, 0))
        
        self.dept_lbl = ctk.CTkLabel(self, text=doctor.department, font=("Roboto", 11), text_color="gray")
        self.dept_lbl.pack(pady=0)
        
        self.status_indicator = ctk.CTkLabel(self, text="● FREE", font=("Roboto", 12, "bold"), text_color=COLOR_FREE)
        self.status_indicator.pack(pady=(5, 10))

    def set_busy(self, is_busy):
        if is_busy:
            self.status_indicator.configure(text="● BUSY", text_color=COLOR_BUSY)
            self.configure(border_color=COLOR_BUSY)
        else:
            self.status_indicator.configure(text="● FREE", text_color=COLOR_FREE)
            self.configure(border_color="#444")

class ModernHospitalApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Setup Hospital Backend
        self.hospital = Hospital()
        self.setup_backend_data()
        self.medicines = ["Paracetamol", "Antibiotics", "Insulin", "Ibuprofen", "Amoxicillin"]
        self.doctor_widgets = {} # Map doctor name to widget

        # Window Setup
        self.geometry("1300x850")
        self.title("MediCore - Hospital Management System")
        self.configure(fg_color=COLOR_BG)

        # Layout Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.setup_ui()

    def setup_backend_data(self):
        # Initialize Doctors
        docs = [
            Doctor("Ali", "Emergency"), Doctor("Sarah", "General"),
            Doctor("Hassan", "ICU"), Doctor("Amina", "General"),
            Doctor("Omar", "Surgery")
        ]
        for d in docs:
            self.hospital.add_doctor(d)

    def setup_ui(self):
        # --- HEADER ---
        self.header = ctk.CTkFrame(self, fg_color=COLOR_PANEL, corner_radius=0, height=70)
        self.header.grid(row=0, column=0, columnspan=2, sticky="ew")
        
        title = ctk.CTkLabel(self.header, text="🏥 MediCore Control Center", font=("Montserrat", 26, "bold"), text_color=COLOR_TEXT)
        title.pack(side="left", padx=20, pady=15)

        # --- LEFT SIDEBAR (Controls) ---
        self.sidebar = ctk.CTkFrame(self, fg_color=COLOR_PANEL, width=300, corner_radius=0)
        self.sidebar.grid(row=1, column=0, sticky="nsew", padx=(0, 2), pady=0)
        
        ctk.CTkLabel(self.sidebar, text="Patient Admission", font=("Roboto Medium", 18)).pack(pady=20)

        self.name_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Full Name", height=40)
        self.name_entry.pack(fill="x", padx=20, pady=10)

        self.age_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Age", height=40)
        self.age_entry.pack(fill="x", padx=20, pady=10)

        self.disease_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Disease / Symptoms", height=40)
        self.disease_entry.pack(fill="x", padx=20, pady=10)

        self.priority_box = ctk.CTkOptionMenu(self.sidebar, values=["Normal", "Emergency"], height=40, fg_color=COLOR_ACCENT, text_color="white")
        self.priority_box.pack(fill="x", padx=20, pady=10)

        add_btn = ctk.CTkButton(self.sidebar, text="+ Admit Patient", command=self.add_patient, height=45, fg_color=COLOR_FREE, hover_color="#3D8532", font=("Roboto", 14, "bold"))
        add_btn.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkFrame(self.sidebar, height=2, fg_color="#444").pack(fill="x", padx=10, pady=10)
        
        treat_btn = ctk.CTkButton(self.sidebar, text="⚡ Treat Next Patient", command=self.treat_patient, height=45, fg_color=COLOR_BUSY, hover_color="#C73349", font=("Roboto", 14, "bold"))
        treat_btn.pack(fill="x", padx=20, pady=10)

        # --- RIGHT MAIN AREA ---
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)

        # 1. Stats Row
        self.stats_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.stats_frame.pack(fill="x", pady=(0, 20))
        
        self.stat_admitted = self.create_stat_card("Total Admitted", "0")
        self.stat_admitted.pack(side="left", padx=(0, 10), fill="x", expand=True)
        
        self.stat_treated = self.create_stat_card("Total Treated", "0")
        self.stat_treated.pack(side="left", padx=10, fill="x", expand=True)
        
        self.stat_waiting = self.create_stat_card("Waiting Queue", "0")
        self.stat_waiting.pack(side="left", padx=(10, 0), fill="x", expand=True)

        # 2. Doctors Grid
        ctk.CTkLabel(self.main_area, text="Medical Staff Status", font=("Roboto Medium", 16), anchor="w").pack(fill="x", pady=(10, 5))
        self.doctor_grid = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.doctor_grid.pack(fill="x", pady=(0, 20))
        
        for i, doc in enumerate(self.hospital.doctors):
            card = DoctorCard(self.doctor_grid, doc)
            card.grid(row=0, column=i, padx=5, sticky="ew")
            self.doctor_grid.grid_columnconfigure(i, weight=1)
            self.doctor_widgets[doc.name] = card

        # 3. Records Table (Treeview)
        ctk.CTkLabel(self.main_area, text="Treatment History", font=("Roboto Medium", 16), anchor="w").pack(fill="x", pady=(10, 5))
        
        # Style the Treeview to match dark mode
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=COLOR_PANEL, fieldbackground=COLOR_PANEL, foreground="white", rowheight=30, borderwidth=0)
        style.configure("Treeview.Heading", background="#444", foreground="white", font=("Roboto", 11, "bold"))
        style.map("Treeview", background=[('selected', COLOR_ACCENT)])

        self.tree = ttk.Treeview(self.main_area, columns=("Patient", "Disease", "Doctor", "Medicine", "Time"), show="headings", height=10)
        self.tree.heading("Patient", text="Patient Name")
        self.tree.heading("Disease", text="Disease")
        self.tree.heading("Doctor", text="Attending Doctor")
        self.tree.heading("Medicine", text="Prescribed")
        self.tree.heading("Time", text="Timestamp")
        
        self.tree.column("Patient", width=150)
        self.tree.column("Disease", width=150)
        self.tree.column("Doctor", width=150)
        self.tree.column("Medicine", width=150)
        self.tree.column("Time", width=100)
        
        self.tree.pack(fill="both", expand=True)

        # 4. Activity Log (Small)
        self.log_lbl = ctk.CTkLabel(self.main_area, text="System Ready...", text_color="gray", font=("Consolas", 12), anchor="w")
        self.log_lbl.pack(fill="x", pady=(10, 0))

    def create_stat_card(self, title, value):
        frame = ctk.CTkFrame(self.stats_frame, fg_color=COLOR_PANEL, corner_radius=10)
        ctk.CTkLabel(frame, text=title, font=("Roboto", 12), text_color="gray").pack(pady=(15, 0))
        lbl = ctk.CTkLabel(frame, text=value, font=("Roboto", 28, "bold"), text_color=COLOR_ACCENT)
        lbl.pack(pady=(0, 15))
        # Store reference to label to update it later
        frame.value_label = lbl 
        return frame

    # ---------------- LOGIC ----------------

    def log_msg(self, msg):
        self.log_lbl.configure(text=f"> {msg}")

    def update_stats_ui(self):
        self.stat_admitted.value_label.configure(text=str(self.hospital.admitted))
        self.stat_treated.value_label.configure(text=str(len(self.hospital.history)))
        # Assuming waiting_list is a list in your hospital class
        queue_len = len(self.hospital.waiting_list)
        self.stat_waiting.value_label.configure(text=str(queue_len))

    def add_patient(self):
        name = self.name_entry.get().strip()
        age = self.age_entry.get().strip()
        disease = self.disease_entry.get().strip()
        
        if not name or not age or not disease:
            self.log_msg("⚠️ Missing fields!")
            return

        priority = 1 if self.priority_box.get() == "Emergency" else 2
        p = Patient(name, age, disease, priority)
        
        self.hospital.add_patient(p)
        self.log_msg(f"Admitted {name} ({disease})")
        self.update_stats_ui()
        
        # Clear inputs
        self.name_entry.delete(0, 'end')
        self.age_entry.delete(0, 'end')
        self.disease_entry.delete(0, 'end')

    def treat_patient(self):
        # Run logic in thread to not freeze UI
        threading.Thread(target=self._treatment_logic, daemon=True).start()

    def _treatment_logic(self):
        free_doctors = [d for d in self.hospital.doctors if not d.busy]
        
        if not free_doctors:
            self.log_msg("⏳ All doctors are busy!")
            return

        patient = self.hospital.patients_queue_mock() if hasattr(self.hospital, 'patients_queue_mock') else self.hospital.get_next_patient()
        
        if not patient:
            self.log_msg("🛑 No patients in queue.")
            return

        doctor = random.choice(free_doctors)
        doctor.busy = True
        
        # UI UPDATE: Doctor is busy
        self.update_doctor_card(doctor.name, True)
        self.log_msg(f"🩺 Dr. {doctor.name} treating {patient.name}...")

        time.sleep(3) # Simulate work

        doctor.busy = False
        medicine = random.choice(self.medicines)
        
        # Add to history
        record = (patient.name, patient.condition, doctor.name, medicine, time.strftime("%H:%M:%S"))
        self.hospital.history.append(record)

        # UI UPDATE: Finished
        self.after(0, lambda: self.finish_treatment(doctor, record))

    def update_doctor_card(self, doc_name, is_busy):
        # Must be careful with threads, but CTK often handles simple configs okay. 
        # Best practice is using .after, but for simple property updates:
        self.doctor_widgets[doc_name].set_busy(is_busy)

    def finish_treatment(self, doctor, record):
        self.update_doctor_card(doctor.name, False)
        self.log_msg(f"✅ Treated {record[0]}. Prescribed: {record[3]}")
        self.tree.insert("", "0", values=record)
        self.update_stats_ui()

if __name__ == "__main__":
    app = ModernHospitalApp()
    app.mainloop()