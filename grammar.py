class Grammar:
    def __init__(self, filename):
        self.productions = {}
        self.start_symbol = None
        self.non_terminals = set()
        self.terminals = set()
        self.filename = filename

        # citim gramatica si o procesam
        self.read_grammar(filename)
        # imbogatim gramatica cu  s' -> s pentru a avea un singur punct de acceptare
        self.augment_grammar()

    # citim gramatica din fisier
    def read_grammar(self, filename):
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                # ignoram liniile goale sau comentariile
                if not line or line.startswith('#'):
                    continue

                if '->' not in line:
                    continue

                # despartim in stanga si dreapta
                lhs, rhs = line.split('->')
                lhs = lhs.strip()
                # spargem partea dreapta in simboluri individuale
                rhs_symbols = [s.strip() for s in rhs.strip().split()]
                # primul simbol intalnit e considerat start
                if self.start_symbol is None:
                    self.start_symbol = lhs

                self.non_terminals.add(lhs)

                if lhs not in self.productions:
                    self.productions[lhs] = []
                self.productions[lhs].append(rhs_symbols)

        # terminalii sunt toate simbolurile care nu apar in stanga regulilor
        for lhs in self.productions:
            for rhs in self.productions[lhs]:
                for symbol in rhs:
                    if symbol != 'epsilon':
                        self.terminals.add(symbol)

        # scadem neterminalii din multimea totala
        self.terminals = self.terminals - self.non_terminals

    def augment_grammar(self):
        # imbogatim gramatica cu  s' -> s pentru a avea un singur punct de acceptare
        augmented_start = self.start_symbol + "'"
        if augmented_start in self.productions:
            return
        
        self.productions[augmented_start] = [[self.start_symbol]]
        self.start_symbol = augmented_start
        self.non_terminals.add(augmented_start)

    def is_non_terminal(self, symbol):
        return symbol in self.non_terminals