from priority_queue import PatientQueue

class Hospital:
    def __init__(self):
        self.patients = PatientQueue()
        self.doctors = []
        self.history = []
        self.admitted = 0

    def add_doctor(self, doctor):
        self.doctors.append(doctor)

    def add_patient(self, patient):
        self.patients.add_patient(patient)
        self.admitted += 1

    def treat_patient(self):
        if not self.doctors:
            return None

        patient = self.patients.get_next_patient()
        if not patient:
            return None

        doctor = self.doctors.pop(0)
        self.doctors.append(doctor)   # round robin

        record = {
            "patient": patient.name,
            "disease": patient.condition,
            "doctor": str(doctor)
        }

        self.history.append(record)
        return record
