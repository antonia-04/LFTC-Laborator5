class FIPItem:
    def __init__(self, atom, position_in_ts, code, name=""):
        self.atom = atom
        self.position_in_ts = position_in_ts  # -1 daca nu e in ts
        self.code = code
        self.name = name

    def __str__(self):
        return f"{self.atom} | code: {self.code} | ts: {self.position_in_ts}"