class Patient:
    def __init__(self, name, age, condition, priority):
        self.name = name
        self.age = age
        self.condition = condition
        self.priority = priority   # 1 = Emergency, 2 = Normal

    def __str__(self):
        level = "EMERGENCY" if self.priority == 1 else "Normal"
        return f"{self.name} | {self.age} | {self.condition} | {level}"
