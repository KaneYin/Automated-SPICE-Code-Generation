"""Offline checks for the harness lookup (grep + exact symbol match). No model requests."""
import unittest

from context_engineering.api_lookup import api_card, contract_card, generated_frames, lookup

HEAD = ("I am encountering an error when running the PySpice code. Below is the error message:\n"
        "Traceback (most recent call last):\n")


def frame(path, line, source):
    return f'  File "{path}", line {line}, in <module>\n    {source}\n'


FILTER_CODE = "circuit = Circuit('lp')\ncircuit.V('bias', 'Vdd', circuit.gnd, 5)\ncircuit.R(1, 'Vin', 'Vout', 1000)\n"
AC_VALUE = (HEAD + frame("/x/work/m/p10/0/p10_0_1.py", 23, "circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)")
            + frame("/x/.venv/lib/python3.10/site-packages/PySpice/Spice/Netlist.py", 526,
                    "raise ValueError('Unknown argument {}={}'.format(key, value))")
            + "ValueError: Unknown argument ac_value=1\n")


class ContractLookup(unittest.TestCase):
    def test_checker_line_is_found_by_grep(self):
        card = lookup(AC_VALUE, FILTER_CODE, prefer="LowPass")
        self.assertEqual(card.kind, "CONTRACT")
        self.assertEqual(card.target, "LowPass.py:9")
        self.assertEqual(card.error_class, "CHECKER_CONTRACT")
        self.assertIn('if "vin" in element.name.lower():', card.text)
        self.assertIn("<-- raised the error", card.text)

    def test_v2_says_the_checker_line_is_invalid(self):
        v1 = lookup(AC_VALUE, FILTER_CODE, prefer="LowPass")
        v2 = lookup(AC_VALUE, FILTER_CODE, prefer="LowPass", version=2)
        self.assertNotIn("itself not valid PySpice", v1.text)
        self.assertIn("itself not valid PySpice", v2.text)
        self.assertIn("`ac_value` is not an argument of circuit.V", v2.text)
        self.assertTrue(v2.text.startswith(v1.text))

    def test_v2_adds_nothing_for_a_valid_checker_line(self):
        feedback = (HEAD + frame("/x/work/m/p19/0/p19_0_0.py", 40, "circuit.element(source).detach()")
                    + "KeyError: 'Vrfp'\n")
        self.assertEqual(lookup(feedback, "c = 1\n", prefer="Mixer", version=2).text,
                         lookup(feedback, "c = 1\n", prefer="Mixer").text)

    def test_same_line_in_own_code_is_not_a_contract(self):
        code = FILTER_CODE + "circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)\n"
        self.assertIsNone(contract_card(AC_VALUE, code))
        card = lookup(AC_VALUE, code)
        self.assertEqual(card.kind, "API")
        self.assertIn("circuit.V(name, plus, minus, dc_value)", card.text)
        self.assertTrue(any("ac_magnitude" in s for s in card.suggestions))

    def test_checker_variable_note(self):
        feedback = (HEAD + frame("/x/work/m/p26/0/p26_0_0_check.py", 40, "simulator = circuit.simulator()")
                    + "NameError: name 'circuit' is not defined. Did you mean: 'Circuit'?\n")
        card = lookup(feedback, "c = Circuit('adder')\n", prefer="Adder")
        self.assertEqual(card.kind, "CONTRACT")
        self.assertIn("reads the variable `circuit`", card.text)

    def test_only_generated_file_frames_count(self):
        frames = generated_frames(AC_VALUE)
        self.assertEqual(frames, [(23, "circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)")])


class ApiLookup(unittest.TestCase):
    def test_lint_unknown_api_acronym(self):
        feedback = ("- [LINT-UNKNOWN-API] line 30: `circuit.IC(...)`: PySpice Circuit has no method `IC`\n"
                    "Fix these lines and rewrite the complete code.")
        card = api_card(feedback, "circuit.IC(v1=0)\n")
        self.assertIn("simulator.initial_condition", card.text)

    def test_short_name_without_match_says_so(self):
        feedback = "- [LINT-UNKNOWN-API] line 3: `circuit.G(...)`: PySpice Circuit has no method `G`\n"
        card = api_card(feedback, "circuit.G(1)\n")
        self.assertIn("No circuit attribute has a similar name", card.text)

    def test_signature_from_type_error(self):
        feedback = HEAD + "TypeError: Netlist.model() takes 3 positional arguments but 4 were given\n"
        card = api_card(feedback, "circuit.model('n', 'nmos', 'x', 1)\n")
        self.assertIn("circuit.model(name, modele_type, **parameters)", card.text)

    def test_gate_closed_for_runtime_key_error(self):
        feedback = (HEAD + frame("/x/work/m/p3/0/p3_0_0.py", 30, "v = analysis['n1']")
                    + "KeyError: 'n1'\n")
        self.assertIsNone(lookup(feedback, "v = analysis['n1']\n"))


if __name__ == "__main__":
    unittest.main()
