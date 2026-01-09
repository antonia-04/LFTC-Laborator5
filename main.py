from grammar import Grammar
from fip import FIPItem
from lr1_parser import LR1Parser


# functie care traduce fip-ul (din analizorul lexical) in tokeni pentru parser
def translate_fip_to_terminals(fip_list):
    terminals = []
    for item in fip_list:
        atom = item.atom
        code = item.code

        # mapare manuala bazata pe atomii din limbaj
        if atom == "int main()":
            terminals.append("INT_MAIN")
        elif atom == "{":
            terminals.append("LBRACE")
        elif atom == "}":
            terminals.append("RBRACE")
        elif atom == "int":
            terminals.append("INT")
        elif atom == "float":
            terminals.append("FLOAT")
        elif atom == ";":
            terminals.append("SEMICOLON")
        elif atom == ",":
            terminals.append("COMMA")
        elif atom == "=":
            terminals.append("ASSIGN")
        elif atom == ".":
            terminals.append("DOT")
        elif atom == "+":
            terminals.append("PLUS")
        elif atom == "-":
            terminals.append("MINUS")
        elif atom == "*":
            terminals.append("MUL")
        elif atom == "/":
            terminals.append("DIV")
        elif atom == "%":
            terminals.append("MOD")
        elif atom == "cin":
            terminals.append("CIN")
        elif atom == "cout":
            terminals.append("COUT")
        elif atom == ">>":
            terminals.append("SHIFT_RIGHT")
        elif atom == "<<":
            terminals.append("SHIFT_LEFT")
        elif atom == "if":
            terminals.append("IF")
        elif atom == "else":
            terminals.append("ELSE")
        elif atom == "while":
            terminals.append("WHILE")
        elif atom == "(":
            terminals.append("LPAR")
        elif atom == ")":
            terminals.append("RPAR")
        elif atom == ">":
            terminals.append("GT")
        elif atom == "<":
            terminals.append("LT")
        elif atom == ">=":
            terminals.append("GTE")
        elif atom == "<=":
            terminals.append("LTE")
        elif atom == "==":
            terminals.append("EQ")
        elif atom == "!=":
            terminals.append("NEQ")
        elif atom == "struct":
            terminals.append("STRUCT")

        # detectie id si const bazata pe codurile din fip
        elif code == 0:
            terminals.append("ID")
        elif code == 1:
            terminals.append("CONST")
        elif "\"" in atom:
            terminals.append("CONST_STRING")
        else:
            print(f"Avertisment: atom necunoscut '{atom}', l-am ignorat.")

    return terminals


def run_part_1():
    print("\n-------- partea 1: Testare pe gramatica din curs --------")
    g = Grammar("gramatica_curs.txt")
    parser = LR1Parser(g)

    # testam secventa a x b (valida conform gramaticii cursului)
    seq = ['a', 'x', 'b']
    print(f"\nParsare secventa test: {seq}")
    result, prods = parser.parse(seq)

    if result:
        print("Rezultat: acceptat")
    else:
        print("Rezultat: respins")


def run_part_2():
    print("\n-------- partea 2: Analiza sintactica minilimbaj --------")
    g = Grammar("mlp.txt")
    parser = LR1Parser(g)

    # simulare a output-ului venit de la analizorul lexical (fip)
    # programul: int main() { int a; a = 10; }
    fip_mock = [
        FIPItem("int main()", -1, -1),
        FIPItem("{", -1, -1),
        FIPItem("int", -1, -1),
        FIPItem("a", 0, 0),  # id
        FIPItem(";", -1, -1),
        FIPItem("a", 0, 0),  # id
        FIPItem("=", -1, -1),
        FIPItem("10", -1, 1),  # const
        FIPItem(";", -1, -1),
        FIPItem("}", -1, -1)
    ]

    # transformam fip-ul in ce intelege parserul
    input_seq = translate_fip_to_terminals(fip_mock)
    print(f"\nsecventa tokeni: {input_seq}")

    result, prods = parser.parse(input_seq)

    if result:
        print("\nProgram corect sintactic!")
        # afisam productiile in ordinea aplicarii (bottom-up)
        print("\nProductiile aplicate (in ordine bottom-up):")
        for p in prods:
            print(p)
    else:
        print("\nProgramul contine erori de sintaxa.")


if __name__ == "__main__":
    run_part_1()
    run_part_2()