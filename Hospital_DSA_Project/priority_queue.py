import heapq

class PatientQueue:
    def __init__(self):
        self.queue = []

    def add_patient(self, patient):
        heapq.heappush(self.queue, (patient.priority, patient))

    def get_next_patient(self):
        if self.queue:
            return heapq.heappop(self.queue)[1]
        return None

    def get_all(self):
        return [p[1] for p in self.queue]
