class LR1Item:
    # [A -> α.β, u]
    def __init__(self, lhs, before_dot, after_dot, lookahead):
        # partea stanga a productiei (A)
        self.lhs = lhs
        # simbolurile dinainte de punct (a)
        self.before_dot = tuple(before_dot)
        # simbolurile de dupa punct (β)
        self.after_dot = tuple(after_dot)
        # simbolul de predictie (lookahead), u
        # SPECIFIC PENTRU LR(1)
        self.lookahead = lookahead

    def __hash__(self):
        # avem nevoie de hash pentru a pune obiectele in set-uri (multimi)
        return hash((self.lhs, self.before_dot, self.after_dot, self.lookahead))

    def __eq__(self, other):
        # verificam egalitatea a doi itemi
        if not isinstance(other, LR1Item):
            return False
        return (self.lhs == other.lhs and
                self.before_dot == other.before_dot and
                self.after_dot == other.after_dot and
                self.lookahead == other.lookahead)

    def __str__(self):
        before = " ".join(self.before_dot)
        after = " ".join(self.after_dot)
        return f"[{self.lhs} -> {before} . {after}, {self.lookahead}]"

    def __repr__(self):
        return self.__str__()