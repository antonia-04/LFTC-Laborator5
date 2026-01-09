from lr1_item import LR1Item


class LR1Parser:
    def __init__(self, grammar):
        self.grammar = grammar
        self.first_sets = {}
        self.canonical_collection = []
        self.action_table = {}
        self.goto_table = {}

        # print("Multimile FIRST")
        self.compute_first()
        # print(self.first_sets)
        # print("Colectia canonica de LR(1)")
        self.construct_canonical_collection()
        # print(self.canonical_collection)
        # print("Tabelul de parsare (action si goto)")
        self.build_parsing_table()
        # print("Action Table:")
        # for key, value in self.action_table.items():
        #     print(f"  {key}: {value}")
        # print("Goto Table:")
        # for key, value in self.goto_table.items():
        #     print(f"  {key}: {value}")

    # calcul first nerecursiv
    # algoritm bazat pe iteratie pana la stabilizare (punct fix)
    # repeta pana cand mulțimile nu se mai modifica
    def compute_first(self):
        # initializam first pentru terminale cu ele insele
        for terminal in self.grammar.terminals:
            self.first_sets[terminal] = {terminal}

        self.first_sets['$'] = {'$'}
        # initializam first pentru neterminale cu multimea vida
        for nt in self.grammar.non_terminals:
            self.first_sets[nt] = set()

        changed = True
        while changed:
            changed = False
            for lhs, rules in self.grammar.productions.items():
                for rhs in rules:
                    # calculam first pentru partea dreapta a productiei
                    rhs_first = set()
                    all_have_epsilon = True

                    if rhs == ['epsilon']:
                        if 'epsilon' not in self.first_sets[lhs]:
                            self.first_sets[lhs].add('epsilon')
                            changed = True
                        continue

                    for symbol in rhs:
                        symbol_first = self.first_sets.get(symbol,
                                                           {symbol} if symbol in self.grammar.terminals else set())
                        rhs_first.update(symbol_first - {'epsilon'})
                        if 'epsilon' not in symbol_first:
                            all_have_epsilon = False
                            break

                    if all_have_epsilon:
                        rhs_first.add('epsilon')

                    # daca am gasit elemente noi, le adaugam si marcam schimbarea
                    if not rhs_first.issubset(self.first_sets[lhs]):
                        self.first_sets[lhs].update(rhs_first)
                        changed = True

    # functie auxiliara pentru a calcula first pentru o secventa de simboluri (beta a)
    def get_first_of_sequence(self, sequence):
        if not sequence:
            return {'epsilon'}

        result = set()
        all_have_epsilon = True

        for symbol in sequence:
            # luam first-ul simbolului curent
            symbol_first = self.first_sets.get(symbol, {symbol} if symbol in self.grammar.terminals else set())
            result.update(symbol_first - {'epsilon'})
            # daca simbolul nu poate fi epsilon, ne oprim (nu trecem la urmatorul)
            if 'epsilon' not in symbol_first:
                all_have_epsilon = False
                break

        if all_have_epsilon:
            result.add('epsilon')
        return result

    # functia closure
    # daca avem A -> alpha . B beta, a atunci adaugam B -> . gamma, b
    # unde b apartine first(beta a)
    # EXTINDE O STARE ADAUGAND REGULI NOI PE BAZA POZITIEI PUNCTULUI SI A LOOKAHEAD-ULUI
    def closure(self, items):
        closure_set = set(items)
        changed = True
        while changed:
            changed = False
            temp_items = list(closure_set)
            for item in temp_items:
                # daca punctul e la final, nu avem ce extinde
                if not item.after_dot:
                    continue

                # simbolul de dupa punct (B)
                B = item.after_dot[0]
                if self.grammar.is_non_terminal(B):
                    # beta este restul simbolurilor de dupa B
                    beta = item.after_dot[1:]
                    # calculam noul lookahead b din first(beta + a vechi)
                    # SPECIFIC PENTRU LR(1)
                    b_lookaheads = self.get_first_of_sequence(list(beta) + [item.lookahead])

                    for rule in self.grammar.productions[B]:
                        rhs_rule = tuple(rule) if rule != ['epsilon'] else ()

                        for b_term in b_lookaheads:
                            new_item = LR1Item(B, (), rhs_rule, b_term)
                            if new_item not in closure_set:
                                closure_set.add(new_item)
                                changed = True
        return closure_set

    # functia goto
    # muta punctul peste un simbol si face closure pe noua stare
    def goto(self, items, symbol):
        moved_items = set()
        for item in items:
            if item.after_dot and item.after_dot[0] == symbol:
                new_before = item.before_dot + (symbol,)
                new_after = item.after_dot[1:]
                moved_items.add(LR1Item(item.lhs, new_before, new_after, item.lookahead))
        return self.closure(moved_items)

    # constructia colectiei canonice
    # genereaza graful starilor automatului
    def construct_canonical_collection(self):
        start_prod = self.grammar.productions[self.grammar.start_symbol][0]
        # starea initiala: [S' -> . S, $]
        initial_item = LR1Item(self.grammar.start_symbol, (), tuple(start_prod), '$')

        # print(f"\n[DEBUG] Simbol start augmentat: '{self.grammar.start_symbol}'")
        # print(f"[DEBUG] Item initial: {initial_item}")

        initial_state = self.closure({initial_item})

        # print(f"[DEBUG] Marime stare 0 dupa closure: {len(initial_state)}")

        self.canonical_collection = [initial_state]

        idx = 0
        while idx < len(self.canonical_collection):
            state = self.canonical_collection[idx]
            # gasim toate simbolurile peste care putem sari
            symbols_after_dot = set()
            for item in state:
                if item.after_dot:
                    symbols_after_dot.add(item.after_dot[0])

            for symbol in symbols_after_dot:
                next_state = self.goto(state, symbol)
                if not next_state:
                    continue

                # daca starea e noua, o adaugam in lista
                if next_state not in self.canonical_collection:
                    self.canonical_collection.append(next_state)
            idx += 1

    # construirea tabelului de parsare
    # completeaza actiunile shift, reduce, accept sau goto
    def build_parsing_table(self):
        for i, state in enumerate(self.canonical_collection):
            for item in state:
                # cazul 1: shift (punctul nu e la final)
                if item.after_dot:
                    symbol = item.after_dot[0]
                    if not self.grammar.is_non_terminal(symbol):
                        next_state = self.goto(state, symbol)
                        try:
                            j = self.canonical_collection.index(next_state)
                            action_key = (i, symbol)
                            # verificare conflicte shift-reduce
                            if action_key in self.action_table and self.action_table[action_key] != ('shift', j):
                                print(f"conflict la starea {i} simbol {symbol}")
                            self.action_table[(i, symbol)] = ('shift', j)
                        except ValueError:
                            pass
                # cazul 2: reduce sau accept (punctul e la final)
                else:
                    if item.lhs == self.grammar.start_symbol and item.lookahead == '$':
                        self.action_table[(i, '$')] = ('accept', '')
                    else:
                        # reducere pe lookahead-ul curent
                        # SPECIFIC PENTRU LR(1)
                        # face reduce DOAR daca simbolul de predictie se potriveste cu lookahead-ul item-ului
                        action_key = (i, item.lookahead)
                        if action_key in self.action_table:
                            # pass
                            print(f"CONFLICT REDUCE/REDUCE la starea {i} simbol {item.lookahead}")
                        self.action_table[action_key] = ('reduce', item.lhs, len(item.before_dot))

            # completare tabel goto pentru neterminale
            for symbol in self.grammar.non_terminals:
                next_state = self.goto(state, symbol)
                if next_state in self.canonical_collection:
                    j = self.canonical_collection.index(next_state)
                    self.goto_table[(i, symbol)] = j

    # algoritmul de parsare propriu-zisa
    # foloseste o stiva de stari si consuma input-ul
    def parse(self, input_sequence):
        work_sequence = list(input_sequence)
        work_sequence.append('$')  # adaugam terminatorul

        stack = [0]  # stiva incepe cu starea 0
        output_productions = []
        input_idx = 0

        print(f"\nIncepere parsare: ")

        while True:
            current_state = stack[-1]
            current_symbol = work_sequence[input_idx]

            # cautam actiunea in tabel
            action = self.action_table.get((current_state, current_symbol))

            if action is None:
                print(f"Eroare sintactica la simbolul '{current_symbol}' (pozitie {input_idx})")
                print(f"Asteptam unul din: {[k[1] for k in self.action_table.keys() if k[0] == current_state]}")
                return False, []

            act_type = action[0]

            if act_type == 'shift':

                next_state = action[1]
                stack.append(current_symbol)
                stack.append(next_state)
                input_idx += 1
                print(f"SHIFT: {current_symbol} -> starea {action[1]}")

            elif act_type == 'reduce':

                lhs = action[1]
                rhs_len = action[2]
                print(f"REDUCE: {lhs} -> {rhs_len} elemente")

                # scoatem de pe stiva 2 * lungimea partii drepte (simbol + stare)
                for _ in range(2 * rhs_len):
                    stack.pop()

                previous_state = stack[-1]
                goto_state = self.goto_table.get((previous_state, lhs))

                if goto_state is None:
                    return False, []

                stack.append(lhs)
                stack.append(goto_state)

                # salvam productia folosita
                # output_productions.append(f"{lhs} -> ... (len {rhs_len})")
                output_productions.append(f"{lhs} ->  (len {rhs_len})")


            elif act_type == 'accept':
                print("Secventa acceptata cu succes!")
                return True, output_productions
