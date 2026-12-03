"""Offline tests for the zero-token auto-fix and lint layer. No model requests.

Some tests run PySpice/ngspice locally through the real worker with a fake
transport (default-off byte-identity, replay fixture); they take a few seconds.
"""
import ast
import glob
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from baselines.analogcoder_pro import compare_runs, replay_autofix, run_local
from baselines.analogcoder_pro.instrumentation import instrument_source
from context_engineering import build_context
from context_engineering.state import CLASS_INSTRUCTION, classify
from harness_fixes import runtime as harness_runtime
from harness_fixes.autofix import autofix
from harness_fixes.extract import upstream_extract
from harness_fixes.lint import library_subcircuits, lint
from harness_fixes.patch import patch_source, sha256
from harness_fixes.units import CASE_FIXES, rejected_entries, unit_fixes, valid_units
from usage_accounting.recorder import Recorder, call_context

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "baselines/analogcoder_pro/upstream"
LIBRARIES = library_subcircuits([UPSTREAM / "opamp.py"])
# The rules introspect the installed PySpice (valid units, element prefixes,
# Circuit methods), and the end-to-end tests run ngspice. Without PySpice those
# tests are skipped, not failed; run the suite with the project venv.
HAS_PYSPICE = importlib.util.find_spec("PySpice") is not None
needs_pyspice = unittest.skipUnless(HAS_PYSPICE, "PySpice is not installed in this interpreter; use .venv/bin/python")
HEADER = "from PySpice.Spice.Netlist import Circuit\nfrom PySpice.Unit import *\ncircuit = Circuit('t')\n"
FIXTURE = ROOT / "tests/fixtures/replay/run_unit_slip"


def rules(findings):
    return [f.rule for f in findings]


@needs_pyspice
class UnitTableTests(unittest.TestCase):
    def test_every_table_target_is_a_real_pyspice_unit(self):
        self.assertEqual(rejected_entries(), {})
        self.assertTrue(set(unit_fixes().values()) <= valid_units())

    def test_case_ambiguous_names_are_not_in_the_table(self):
        lower = {}
        for unit in valid_units():
            lower.setdefault(unit.lower(), []).append(unit)
        ambiguous = {name for name, units in lower.items() if len(units) > 1}
        self.assertFalse(ambiguous & set(CASE_FIXES))
        self.assertNotIn("u_mf", unit_fixes())  # u_MF or u_mF?


@needs_pyspice
class AutofixUnitTests(unittest.TestCase):
    def fix(self, body):
        return autofix(HEADER + body)

    def test_unit_after_at_and_unit_calls_are_rewritten(self):
        result = self.fix("circuit.V('1', 'a', circuit.gnd, 5@volt)\ncircuit.C('1', 'a', 'b', 1@u_pf)\n"
                          "circuit.R('1', 'a', 'b', u_kohm(10))\ncircuit.R('2', 'b', 'c', 1@TeraOhm)\n")
        self.assertEqual([(r.rule, r.line, r.before, r.after) for r in result.rewrites],
                         [("AF-UNIT", 4, "volt", "u_V"), ("AF-UNIT", 5, "u_pf", "u_pF"),
                          ("AF-UNIT", 6, "u_kohm", "u_kOhm"), ("AF-UNIT", 7, "TeraOhm", "u_TOhm")])
        self.assertIn("5@u_V)", result.code)
        self.assertIn("u_kOhm(10)", result.code)
        self.assertEqual(result.rewrites[0].col, len("circuit.V('1', 'a', circuit.gnd, 5@"))
        ast.parse(result.code)

    def test_strings_comments_and_valid_units_are_left_alone(self):
        body = ("circuit.C('1', 'a', 'b', 1@u_pF)  # 10 pf and volt here\n"
                "label = 'pf volt u_kohm'\ncircuit.R('1', 'a', 'b', 1@u_kΩ)\n")
        result = self.fix(body)
        self.assertEqual(result.rewrites, [])
        self.assertEqual(result.code, HEADER + body)

    def test_user_defined_names_are_left_alone(self):
        result = self.fix("volt = 1\ncircuit.V('1', 'a', circuit.gnd, 5@volt)\n")
        self.assertEqual(result.rewrites, [])
        result = self.fix("from mylib import pF\ncircuit.C('1', 'a', 'b', 1@pF)\n")
        self.assertEqual(result.rewrites, [])

    def test_positions_other_than_at_call_or_times_are_not_rewritten(self):
        for body in ("x = units.volt\n", "x = 5@u_pf.value\n", "@volt\ndef f():\n    pass\n", "f(*u_V)\n",
                     "y = u_V * 5\n", "z = 3*u_kOhm(2)\n", "t = 2*u_V**2\n"):
            self.assertEqual(self.fix(body).rewrites, [], body)

    def test_times_with_a_unit_becomes_at(self):
        # PySpice 1.5 raises TypeError for `<number> * u_X`; `@` is the working form.
        cases = {"circuit.C('1', 'a', 'b', 2.53*u_uF)\n": ("2.53@u_uF", ["AF-MULUNIT"]),
                 "Vdd = 5.0 * volt\n": ("5.0 @ u_V", ["AF-MULUNIT", "AF-UNIT"]),
                 "circuit.L('1', 'a', 'b', 10*mH)\n": ("10@u_mH", ["AF-MULUNIT", "AF-UNIT"]),
                 "c = (1/(2*3.14*1e3*1e3))*u_F\n": ("(1/(2*3.14*1e3*1e3))@u_F", ["AF-MULUNIT"])}
        for body, (expected, rules) in cases.items():
            result = self.fix(body)
            self.assertIn(expected, result.code, body)
            self.assertEqual([r.rule for r in result.rewrites], rules, body)
            ast.parse(result.code)
        # A name the code defines is ordinary arithmetic.
        self.assertEqual(self.fix("mH = 1e-3\nx = 10*mH\n").rewrites, [])

    def test_si_suffix_glued_to_a_number(self):
        cases = {"circuit.R('l', 'a', circuit.gnd, 10k@u_Ω)\n": "10@u_kΩ",
                 "circuit.R('l', 'a', circuit.gnd, 1k@u_ohm)\n": "1@u_kOhm",
                 "circuit.C('c', 'a', 'b', 10pF)\n": "10@u_pF",
                 "circuit.MOSFET('1', 'd', 'g', 's', 's', model='n', w=2.53u, l=1u)\n": "w=2.53e-6, l=1e-6",
                 "x = 5meg\n": "x = 5e6", "x = 3m\n": "x = 3e-3"}
        for body, expected in cases.items():
            result = self.fix(body)
            self.assertIn(expected, result.code, body)
            self.assertTrue(result.rewrites and all(r.rule == "AF-SINUMBER" for r in result.rewrites), body)
            ast.parse(result.code)
        # Ambiguous or already valid forms are left alone.
        for body in ("y = 10M@u_Ω\n", "x = 1e3k\n", "q = 10j\n", "h = 0x1f\n", "r = 10 k\n", "s = '10k'  # 10k\n"):
            self.assertEqual(self.fix(body).rewrites, [], body)

    def test_ambiguous_names_and_unknown_star_imports_are_left_alone(self):
        self.assertEqual(self.fix("circuit.C('1', 'a', 'b', 1@u_mf)\n").rewrites, [])
        self.assertEqual(self.fix("circuit.C('1', 'a', 'b', 1@PF)\n").rewrites, [])
        self.assertEqual(autofix("from p_lib import *\n" + HEADER + "circuit.C('1','a','b',1@pf)\n").rewrites, [])

    def test_untokenizable_code_is_returned_unchanged(self):
        code = HEADER + "x = '''never closed\n"
        result = autofix(code)
        self.assertEqual((result.code, result.rewrites), (code, []))
        self.assertIsNotNone(result.error)


@needs_pyspice
class AutofixKeywordTests(unittest.TestCase):
    def test_keyword_parameters_become_upper_case_and_code_then_parses(self):
        code = HEADER + "circuit.model('dm', 'D', n=1.0, is=1e-14, rs=1@u_Ω)\ncircuit.model('nm', 'nmos', lambda=0.02)\n"
        with self.assertRaises(SyntaxError):
            ast.parse(code)  # the slip is a SyntaxError, so only a token-level fix can work
        result = autofix(code)
        self.assertEqual([(r.rule, r.before, r.after) for r in result.rewrites],
                         [("AF-KWPARAM", "is", "IS"), ("AF-KWPARAM", "lambda", "LAMBDA")])
        self.assertIn("IS=1e-14", result.code)
        self.assertIn("LAMBDA=0.02", result.code)
        ast.parse(result.code)

    def test_keywords_used_as_keywords_are_left_alone(self):
        for body in ("f(lambda x: x)\n", "y = a if a is b else c\n", "d = {'is': 1}\n", "s = 'is=1'\n",
                     "if (a is b):\n    pass\n"):
            self.assertEqual(autofix(HEADER + body).rewrites, [], body)


@needs_pyspice
class LintTests(unittest.TestCase):
    def test_syntax_error_with_keyword_hint(self):
        findings = lint(HEADER + "circuit.model('dm', 'D', is=1e-14)\n")
        self.assertEqual(rules(findings), ["LINT-SYNTAX"])
        self.assertEqual(findings[0].line, 4)
        self.assertIn("IS=", findings[0].message)
        self.assertNotIn("keyword", lint(HEADER + "circuit.C('1', 'a', 'b', 2e-12 F)\n")[0].message)

    def test_duplicate_elements_use_pyspice_prefixes(self):
        findings = lint(HEADER + "circuit.R('1', 'a', 'b', 1)\ncircuit.MOSFET('M1', 'd', 'g', 's', 'b', model='n')\n"
                                 "circuit.R(1, 'a', 'c', 2)\ncircuit.MOSFET('M1', 'd', 'g', 's', 'b', model='n')\n")
        self.assertEqual([(f.rule, f.line) for f in findings], [("LINT-DUP-ELEMENT", 6), ("LINT-DUP-ELEMENT", 7)])
        self.assertIn("element R1 is defined again (first defined at line 4)", findings[0].message)
        self.assertIn("element MM1", findings[1].message)

    def test_duplicates_are_not_reported_when_they_are_legal(self):
        clean = [
            HEADER + "circuit.R('1', 'a', 'b', 1)\nother = Circuit('o')\nother.R('1', 'a', 'b', 1)\n",
            HEADER + "circuit.V('in', 'Vin', circuit.gnd, 1)\ncircuit.element('Vin').detach()\ncircuit.V('in', 'Vin', circuit.gnd, 2)\n",
            HEADER + "if True:\n    circuit.R('1', 'a', 'b', 1)\nelse:\n    circuit.R('1', 'a', 'c', 1)\n",
            HEADER + "for i in range(2):\n    circuit.R(i, 'a', 'b', 1)\n",
        ]
        for code in clean:
            self.assertEqual(lint(code), [], code)

    def test_unknown_circuit_methods(self):
        findings = lint(HEADER + "circuit.connect('a', 'b')\ncircuit.element('R1')\nsimulator = circuit.simulator()\n")
        self.assertEqual([(f.rule, f.line) for f in findings], [("LINT-UNKNOWN-API", 4)])
        self.assertIn("a node is just a name string", findings[0].message)
        hints = {"circuit.RESISTOR('1', 'a', 'b', 1)\n": "did you mean `Resistor`?",
                 "circuit.new_node('n1')\n": "no node objects", "circuit.NODE('n1')\n": "no node objects",
                 "circuit.remove('R1')\n": "cannot be removed", "circuit.frobnicate()\n": None}
        for body, expected in hints.items():
            message = lint(HEADER + body)[0].message
            if expected:
                self.assertIn(expected, message, body)
            else:
                self.assertTrue(message.endswith("has no method `frobnicate`"), message)

    def test_unit_multiplied_with_times(self):
        findings = lint(HEADER + "y = u_V * 5\nz = 5 * u_kOhm\nok = 5 @ u_V\n")
        self.assertEqual([(f.rule, f.line) for f in findings], [("LINT-MUL-UNIT", 4), ("LINT-MUL-UNIT", 5)])
        self.assertEqual(lint(HEADER + "u_V = 2\nx = u_V * 5\n"), [])

    def test_undefined_units(self):
        findings = lint(HEADER + "Vdd = 5.0 * volt\nc = 1@u_mf\n")
        self.assertEqual(rules(findings), ["LINT-UNDEFINED-UNIT", "LINT-UNDEFINED-UNIT"])
        self.assertIn("u_V", findings[0].message)
        self.assertIn("u_MF or u_mF", findings[1].message)
        self.assertEqual(lint(HEADER + "volt = 1\nVdd = 5.0 * volt\n"), [])

    def test_subcircuit_registration(self):
        missing = HEADER + "from opamp import *\ncircuit.X('1', 'Opamp', 'a', 'b', 'c')\n"
        findings = lint(missing, LIBRARIES)
        self.assertEqual(rules(findings), ["LINT-SUBCIRCUIT"])
        self.assertIn("circuit.subcircuit(Opamp())", findings[0].message)
        registered = HEADER + "from opamp import *\ncircuit.subcircuit(Opamp())\ncircuit.X('1', 'opamp', 'a', 'b', 'c')\n"
        self.assertEqual(lint(registered, LIBRARIES), [])  # ngspice is case-insensitive
        local = HEADER + ("from PySpice.Spice.Netlist import SubCircuitFactory\nclass Amp(SubCircuitFactory):\n"
                          "    NAME = 'amp'\n    NODES = ('a', 'b')\ncircuit.subcircuit(Amp())\ncircuit.X('1', 'amp', 'a', 'b')\n")
        self.assertEqual(lint(local, LIBRARIES), [])
        unresolved = HEADER + "from p_lib import *\ncircuit.subcircuit(make_amp())\ncircuit.X('1', 'Amp', 'a', 'b')\n"
        self.assertEqual(lint(unresolved, LIBRARIES), [])


@needs_pyspice
class FalsePositiveControlTests(unittest.TestCase):
    def test_known_good_designs_get_no_rewrites_and_no_error_findings(self):
        files = (sorted(glob.glob(str(ROOT / "sample_design/p*.py")))
                 + sorted(glob.glob(str(ROOT / "sample_design/subcircuits/*.py")))
                 + sorted(glob.glob(str(UPSTREAM / "sample_design/p*/p*.py"))))
        self.assertGreaterEqual(len(files), 60)
        problems = []
        for path in files:
            text = Path(path).read_text()
            for label, code in (("full", text), ("extracted", upstream_extract("```python\n" + text + "\n```")[1])):
                result = autofix(code)
                errors = [f for f in lint(result.code, LIBRARIES) if f.severity == "error"]
                if result.rewrites or errors or result.error:
                    problems.append((path, label, result.rewrites, [f.render() for f in errors]))
        self.assertEqual(problems, [])


class ExtractReplicaTests(unittest.TestCase):
    def test_replica_matches_upstream_extract_code(self):
        source = (UPSTREAM / "run.py").read_text()
        node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "extract_code")
        namespace = {"re": re, "args": SimpleNamespace(ngspice=False)}
        exec(ast.get_source_segment(source, node), namespace)
        samples = ["no code here", "```python\nx = 1\n\n\ncircuit.simulator()\nafter = 2\n```",
                   "a\n```\nfrom PySpice.Unit import *\nfrom PySpice.Spice.Netlist import Circuit\nc=1\n```\n```py\nsecond = 1\n```",
                   "```python\nprint('x')\n"]
        for sample in samples:
            self.assertEqual(upstream_extract(sample), namespace["extract_code"](sample), sample)


@needs_pyspice
class RuntimeHookTests(unittest.TestCase):
    def tearDown(self):
        harness_runtime.configure()

    def test_disabled_hook_passes_through(self):
        harness_runtime.configure()
        extract = harness_runtime.wrap_extract(lambda answer: (0, "x = 5@volt\n"))
        run = harness_runtime.wrap_run_code(lambda path: ("ran", path))
        self.assertEqual(extract("a"), (0, "x = 5@volt\n"))
        self.assertEqual(run("f.py"), ("ran", "f.py"))
        self.assertEqual(harness_runtime.generations(), [])

    def test_autofix_lint_gate_and_records(self):
        with tempfile.TemporaryDirectory() as temporary:
            harness_runtime.configure(autofix="on", lint="gate", record_dir=temporary, libraries=LIBRARIES)
            raw = HEADER + "circuit.R('1', 'a', 'b', 1@u_kohm)\ncircuit.R('1', 'a', 'c', 1@u_kOhm)\n"
            extract = harness_runtime.wrap_extract(lambda answer: (0, raw))
            calls = []
            run = harness_runtime.wrap_run_code(lambda path: calls.append(path) or (0, 0, "", ""))
            empty, executed = extract("answer")
            self.assertIn("1@u_kOhm)\ncircuit.R('1', 'a', 'c'", executed)
            result = run("first.py")
            self.assertEqual(calls, [])  # simulation skipped
            self.assertEqual(result[:2], (1, 0))
            self.assertIn("[LINT-DUP-ELEMENT] line 5", result[2])
            self.assertEqual(run("second.py"), (0, 0, "", ""))  # gate applies once per generation
            record = json.loads((Path(temporary) / "gen_0.json").read_text())
            self.assertEqual(record["raw_code"], raw)
            self.assertEqual(record["executed_code"], executed)
            self.assertEqual(record["rewrites"][0]["rule"], "AF-UNIT")
            self.assertTrue(record["lint_gated"])
            self.assertEqual(classify(run_local_feedback(result[2]))[0], "DUPLICATE_ELEMENT")

    def test_report_mode_never_skips_simulation(self):
        harness_runtime.configure(lint="report")
        harness_runtime.wrap_extract(lambda answer: (0, HEADER + "circuit.connect('a','b')\n"))("answer")
        run = harness_runtime.wrap_run_code(lambda path: "simulated")
        self.assertEqual(run("f.py"), "simulated")
        self.assertEqual(harness_runtime.generations()[0]["lint_findings"][0]["rule"], "LINT-UNKNOWN-API")


def run_local_feedback(message):
    """The upstream execution-error template wrapped around a gate message."""
    template = (UPSTREAM / "execution_error.md").read_text()
    return "\n" + template.replace("[ERROR]", message)


class PatchTests(unittest.TestCase):
    def test_patch_is_guarded_and_compiles(self):
        runtime, provenance = instrument_source((UPSTREAM / "run.py").read_text())
        patched, info = patch_source(runtime, provenance["runtime_sha256"])
        self.assertIn("extract_code = _harness_wrap_extract(extract_code)", patched)
        self.assertTrue(patched.endswith('if __name__ == "__main__":\n    main()\n'))
        self.assertEqual(info["runtime_sha256"], sha256(patched))
        with self.assertRaises(RuntimeError):
            patch_source(runtime + "\n", provenance["runtime_sha256"])

    def test_flags_off_leave_the_runtime_copy_untouched(self):
        runtime, provenance = instrument_source((UPSTREAM / "run.py").read_text())
        with tempfile.TemporaryDirectory() as temporary:
            (Path(temporary) / "run.py").write_text(runtime)
            for config in ({}, {"autofix": "off", "lint": "off"}):
                self.assertIsNone(run_local.prepare_harness_runtime(temporary, config, provenance["runtime_sha256"]))
                self.assertEqual((Path(temporary) / "run.py").read_text(), runtime)
            self.assertEqual(run_local.harness_result_fields(temporary, 1, 0, "x_0_success.py", {}), {})


def _request_payloads(directory):
    payloads = []
    for path in sorted(Path(directory, "api_calls").rglob("call_*.json")):
        payloads.append(json.loads(path.read_text())["request"])
    return payloads


def _work_files(directory, task):
    files = {}
    for path in sorted(Path(directory, "work").glob(f"*/p{task}/**/*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix in (".py", ".txt", ".sp"):
            files[str(path.relative_to(Path(directory, "work")))] = path.read_text()
    return files


@needs_pyspice
class DefaultOffEndToEndTests(unittest.TestCase):
    """Real worker + unchanged upstream checker, fake transport; runs ngspice."""

    @classmethod
    def setUpClass(cls):
        call = json.loads((FIXTURE / "api_calls/task_6/trial_0/call_001.json").read_text())
        cls.content = call["response"]["message"]["content"]  # NMOS inverter with `1@u_kohm`
        cls.temporary = tempfile.mkdtemp(prefix="harness-e2e-")
        cls.results = {}
        for label, flags in (("absent", (None, None)), ("off", ("off", "off")), ("on", ("on", "report"))):
            directory = Path(cls.temporary) / label
            replay_autofix.evaluation_workspace(directory, 6, cls.content, autofix_mode=flags[0], lint_mode=flags[1])
            passed, log = replay_autofix.run_evaluation(directory, 6, timeout=300)
            cls.results[label] = (directory, passed, log)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temporary, ignore_errors=True)

    def test_flags_off_are_byte_identical_to_flags_absent(self):
        absent, off = self.results["absent"][0], self.results["off"][0]
        self.assertEqual((absent / "work/run.py").read_bytes(), (off / "work/run.py").read_bytes())
        self.assertEqual(_request_payloads(absent), _request_payloads(off))
        self.assertEqual(_work_files(absent, 6), _work_files(off, 6))
        self.assertEqual(self.results["absent"][1], self.results["off"][1])
        self.assertFalse((off / "harness").exists())
        self.assertNotIn("harness_fixes", json.loads((off / "manifest.json").read_text()))

    def test_raw_slip_fails_and_autofix_passes(self):
        self.assertFalse(self.results["off"][1])
        self.assertIn("u_kohm", self.results["off"][2])  # NameError on the slip
        directory, passed, _ = self.results["on"]
        self.assertTrue(passed, self.results["on"][2][-2000:])
        record = json.loads((directory / "harness/task_6/trial_0/gen_0.json").read_text())
        self.assertEqual(record["rewrites"][0]["before"], "u_kohm")
        self.assertNotEqual(record["raw_code"], record["executed_code"])
        success = next(directory.glob("work/*/p6/0/*_success.py")).read_text()
        self.assertIn("u_kOhm", success)
        manifest = json.loads((directory / "manifest.json").read_text())
        self.assertEqual(manifest["harness_fixes"]["autofix"], "on")
        self.assertEqual(set(manifest["harness_fixes"]["module_sha256"]),
                         {"autofix.py", "lint.py", "units.py", "runtime.py", "patch.py"})
        fields = run_local.harness_result_fields(directory, 6, 0, str(next(directory.glob("work/*/p6/0/*_success.py"))),
                                                 manifest["config"])
        self.assertEqual(fields, {"autofix_applied": True, "passed_with_raw_code": False})


@needs_pyspice
class GateEndToEndTests(unittest.TestCase):
    """--lint gate in the real worker: no simulation, lint findings become the feedback."""

    def test_gate_skips_simulation_and_feeds_back_findings(self):
        good = (UPSTREAM / "sample_design/p6/p6.py").read_text().split("simulator = circuit.simulator()")[0]
        duplicated = good + "circuit.R('load', 'Vdd', 'Vout', 50@u_kΩ)\nsimulator = circuit.simulator()\n"
        content = "Plan.\n```python\n" + duplicated + "```"
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            replay_autofix.evaluation_workspace(directory, 6, content, autofix_mode="off", lint_mode="gate")
            manifest = json.loads((directory / "manifest.json").read_text())
            manifest["config"]["max_generations"] = 2  # one repair request carries the gate feedback
            (directory / "manifest.json").write_text(json.dumps(manifest))
            passed, log = replay_autofix.run_evaluation(directory, 6, timeout=300)
            self.assertFalse(passed)
            requests = _request_payloads(directory)
            self.assertEqual(len(requests), 2)
            feedback = requests[1]["messages"][-1]["content"]
            self.assertIn("was not simulated", feedback)
            self.assertIn("[LINT-DUP-ELEMENT]", feedback)
            self.assertEqual(classify(feedback)[0], "DUPLICATE_ELEMENT")
            record = json.loads((directory / "harness/task_6/trial_0/gen_0.json").read_text())
            self.assertTrue(record["lint_gated"])
            self.assertFalse(list(directory.glob("work/*/p6/0/*_0_op.txt")))  # operating point never written


@needs_pyspice
class OpenRouterWorkerTests(unittest.TestCase):
    def test_remote_reply_uses_the_real_gate_repair_and_checker(self):
        fixture = json.loads((FIXTURE / "api_calls/task_6/trial_0/call_001.json").read_text())
        candidate = fixture["response"]["message"]["content"]
        code = upstream_extract(candidate)[1]
        broken = code.replace("simulator = circuit.simulator()",
                              "circuit.R('load', 'Vdd', 'Vout', 50@u_kOhm)\nsimulator = circuit.simulator()")
        self.assertNotEqual(broken, code)
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "run"
            replay_autofix.evaluation_workspace(directory, 6, candidate, "on", "gate", model="openrouter/free")
            manifest_path = directory / "manifest.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["config"].update(backend="openrouter", max_generations=2, context_mode="structured_state")
            manifest_path.write_text(json.dumps(manifest))
            replies = ["```python\n" + broken + "\n```", candidate]
            stub = """
import json
import os
from pathlib import Path
import sys
from baselines.analogcoder_pro import run_local

replies = iter(json.loads(sys.argv[2]))
def fake_api(endpoint, route, payload, timeout, *, api_key):
    assert route == "/chat/completions" and api_key == "test-openrouter-key"
    assert "OPENROUTER_API_KEY" not in os.environ
    return {"id": "gen-fake", "model": "provider/resolved-model:free",
            "choices": [{"message": {"content": next(replies)}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 20, "completion_tokens": 30, "cost": 0}}

run_local.api = fake_api
run_local.worker(Path(sys.argv[1]), 6, 0)
"""
            env = dict(run_local.child_environment(), OPENROUTER_API_KEY="test-openrouter-key",
                       MPLCONFIGDIR=str(directory / "matplotlib"))
            result = subprocess.run([sys.executable, "-c", stub, str(directory), json.dumps(replies)],
                                    env=env, cwd=ROOT, capture_output=True, text=True, timeout=90)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            requests = _request_payloads(directory)
            self.assertIn("LINT-DUP-ELEMENT", requests[1]["messages"][-1]["content"])
            record = json.loads((directory / "harness/task_6/trial_0/gen_0.json").read_text())
            self.assertTrue(record["lint_gated"])
            success = next(directory.glob("work/*/p6/0/*_1_success.py"))
            self.assertIn("u_kOhm", success.read_text())
            fields = run_local.harness_result_fields(directory, 6, 0, str(success), manifest["config"])
            self.assertFalse(fields["passed_with_raw_code"])
            calls = run_local.load_calls(directory)
            self.assertEqual([c["phase"] for c in calls], ["initial_generation", "repair_generation"])
            self.assertTrue(all(c["returned_model"] == "provider/resolved-model:free" for c in calls))
            self.assertEqual(sum(c["usage"]["input_tokens"] for c in calls), 40)
            cost = run_local.export_run(directory)["costs"]["api"]
            self.assertEqual(cost["known_subtotal"], "0")
            self.assertTrue(cost["complete"])
            self.assertFalse(any("test-openrouter-key" in p.read_text() for p in directory.rglob("*.json")))


@needs_pyspice
class TransportCandidateTests(unittest.TestCase):
    """After a rewrite, repair prompts show the executed code."""

    def tearDown(self):
        harness_runtime.configure()

    def send_repair(self, config, raw):
        answer = "Plan.\n```python\n" + raw + "```"
        messages = [{"role": "system", "content": "s"}, {"role": "user", "content": "TASK PROMPT"},
                    {"role": "assistant", "content": answer},
                    {"role": "user", "content": "\nThere is no complete code in your reply. Please generate a complete code."}]
        sent = []
        response = {"message": {"content": "r"}, "prompt_eval_count": 1, "eval_count": 1, "done_reason": "stop"}
        with tempfile.TemporaryDirectory() as temporary:
            completions = run_local.OllamaCompletions(
                dict(config, thinking=False, context=8192, max_tokens=64, endpoint="http://127.0.0.1:1",
                     request_timeout=1, max_generations=3), Path(temporary), 42)
            with patch.object(run_local, "api", side_effect=lambda e, r, payload, t: sent.append(payload) or response):
                with call_context("repair_generation", generation_index=1):
                    completions.create(model="m", messages=messages, temperature=.5)
        return messages, sent[0]["messages"]

    def test_structured_candidate_is_executed_code_and_note_is_added(self):
        raw = HEADER + "circuit.C('1', 'a', 'b', 1@u_pf)\n"
        harness_runtime.configure(autofix="on")
        harness_runtime.process(raw, 0)
        original, sent = self.send_repair({"context_mode": "structured_state", "autofix": "on"}, raw)
        text = sent[-1]["content"]
        self.assertIn("1@u_pF", text.split("## Repair state")[1].split("FAILURE")[0])
        self.assertIn("Note from the harness", text)
        self.assertIn("`u_pf` -> `u_pF` (AF-UNIT)", text)
        self.assertIn("1@u_pf", original[2]["content"])  # upstream conversation not mutated

    def test_flags_off_send_the_baseline_payload(self):
        raw = HEADER + "circuit.C('1', 'a', 'b', 1@u_pf)\n"
        _, baseline = self.send_repair({"context_mode": "structured_state"}, raw)
        _, off = self.send_repair({"context_mode": "structured_state", "autofix": "off", "lint": "off"}, raw)
        self.assertEqual(baseline, off)
        self.assertNotIn("Note from the harness", off[-1]["content"])

    def test_build_context_executed_codes(self):
        raw = HEADER + "x = 1@u_pf\n"
        messages = [{"role": "user", "content": "T"}, {"role": "assistant", "content": "```python\n" + raw + "```"},
                    {"role": "user", "content": "There is no complete code in your reply. Please generate a complete code."}]
        sent, meta = build_context("structured_state", messages, executed_codes={0: raw.replace("u_pf", "u_pF")})
        self.assertIn("1@u_pF", sent[-1]["content"])
        self.assertEqual(meta["executed_code_attempts"], [0])


class FinerClassTests(unittest.TestCase):
    EXEC = ("\nI am encountering an error when running the PySpice code. Below is the error message:\n{}\n\n"
            "Identify any structural errors in this circuit's topology (e.g., missing components, incorrect connections) "
            "and rewrite the complete corrected code from scratch, with each modification clearly marked and explained in comments.")

    def tb(self, last, code_line="x = 1"):
        return self.EXEC.format(f'Traceback (most recent call last):\n  File "/tmp/p.py", line 3, in <module>\n    {code_line}\n{last}\n')

    def test_traceback_patterns(self):
        cases = {
            self.tb("NameError: name 'pF' is not defined"): "UNIT_NAME",
            self.tb("NameError: name 'u_kohm' is not defined"): "UNIT_NAME",
            self.tb("NameError: Element name Xop is already defined"): "DUPLICATE_ELEMENT",
            self.tb("AttributeError: connect"): "UNKNOWN_API",
            self.tb("TypeError: unsupported operand type(s) for *: 'float' and 'UnitValueShorcut'"): "UNIT_NAME",
            self.tb("NameError: name 'v_name' is not defined", "circuit.element(v_name).detach()"): "CHECKER_CONTRACT",
            self.EXEC.format('  File "/tmp/p.py", line 10\n    circuit.model(\'d\', \'D\', is=1e-14)\n          ^^\nSyntaxError: invalid syntax'): "PYTHON_KEYWORD_PARAM",
            self.EXEC.format("Baseline output: 2.5 V\nCould not find Vin1 source to modify"): "CHECKER_CONTRACT",
        }
        for feedback, expected in cases.items():
            self.assertEqual(classify(feedback)[0], expected, feedback[-120:])

    def test_lint_tags_take_priority(self):
        gate = lambda body: self.EXEC.format("The code was checked before simulation and was not simulated, because of "
                                             "these problems:\n" + body + "\nFix these lines and rewrite the complete code.")
        self.assertEqual(classify(gate("- [LINT-UNDEFINED-UNIT] line 4: `volt` is not defined; use u_V"))[0], "UNIT_NAME")
        self.assertEqual(classify(gate("- [LINT-UNKNOWN-API] line 9: no method `connect`\n"
                                       "- [LINT-DUP-ELEMENT] line 12: element R1 is defined again"))[0], "DUPLICATE_ELEMENT")
        self.assertEqual(classify(gate("- [LINT-SYNTAX] line 3: syntax error: `is` is a Python keyword and cannot be a "
                                       "parameter name"))[0], "PYTHON_KEYWORD_PARAM")
        self.assertEqual(classify(gate("- [LINT-SYNTAX] line 3: syntax error: invalid syntax"))[0], "PYTHON_ERROR")
        self.assertEqual(classify(gate("- [LINT-SUBCIRCUIT] line 7: X element 1 uses subcircuit `Opamp`"))[0],
                         "SIMULATION_FAILURE")

    def test_unaffected_feedback_keeps_its_class(self):
        cases = {
            self.tb("NameError: name 'R_val' is not defined"): "PYTHON_ERROR",
            self.tb("TypeError: unsupported operand"): "PYTHON_ERROR",
            self.EXEC.format('  File "/tmp/p.py", line 35\n    circuit.C(\'Cc\', \'a\', \'b\', 2e-12 F)\nSyntaxError: invalid syntax'): "PYTHON_ERROR",
            self.EXEC.format("Analysis failed due to an error:\nFatal error: instance v1 is a shorted VSRC"): "SIMULATION_FAILURE",
            self.EXEC.format("Maximum gain: -0.00 dB\nFAIL: This is NOT a band-pass filter."): "FUNCTION_CHECK",
            "There is no complete code in your reply. Please generate a complete code.": "NO_CODE",
            ("The circuit design has one floating node: n1, causing an error in simulation.\n"): "FLOATING_NODE",
        }
        for feedback, expected in cases.items():
            self.assertEqual(classify(feedback)[0], expected, feedback[-120:])

    def test_each_new_class_has_its_own_instruction(self):
        self.assertEqual(set(CLASS_INSTRUCTION), {"UNIT_NAME", "DUPLICATE_ELEMENT", "UNKNOWN_API",
                                                  "PYTHON_KEYWORD_PARAM", "CHECKER_CONTRACT"})
        messages = [{"role": "user", "content": "T"}, {"role": "assistant", "content": "```python\nx = 1\n```"},
                    {"role": "user", "content": self.tb("AttributeError: connect")}]
        sent, meta = build_context("structured_state", messages)
        self.assertEqual(meta["state"]["error_class"], "UNKNOWN_API")
        self.assertIn(CLASS_INSTRUCTION["UNKNOWN_API"], sent[-1]["content"])


@needs_pyspice
class ReplayTests(unittest.TestCase):
    def test_fixture_turns_fail_into_pass(self):
        rows = replay_autofix.replay(FIXTURE, progress=None)
        self.assertEqual([(r["generation"], r["call_file"].split("/")[-1]) for r in rows],
                         [(0, "call_001.json"), (1, "call_003.json")])  # waveform and summary calls skipped
        first, second = rows
        self.assertEqual(first["rewrites"][0]["rule"], "AF-UNIT")
        self.assertEqual((first["raw_pass"], first["fixed_pass"], first["fail_to_pass"]), (False, True, True))
        self.assertFalse(second["evaluated"])  # no rewrite, so the result cannot change
        summary = replay_autofix.summarize(rows)
        self.assertEqual((summary["fail_to_pass"], summary["pass_to_fail"]), (1, 0))

    def test_missing_run_directory_is_handled(self):
        with tempfile.TemporaryDirectory() as temporary:
            self.assertEqual(replay_autofix.main([str(Path(temporary) / "missing")]), 2)
            self.assertEqual(replay_autofix.main([temporary]), 2)


class CompareRunsTests(unittest.TestCase):
    def make_run(self, root, name, harness):
        directory = Path(root) / name
        (directory / "work/m/p6/0").mkdir(parents=True)
        config = {"max_tokens": 4096, "context_mode": "structured_state"}
        manifest = {"config": config, "model": {"digest": "abcdef0123456789"}}
        if harness:
            config.update(autofix="on", lint="report")
            manifest["harness_fixes"] = {"autofix": "on", "lint": "report", "ruleset_version": "harness-fixes-v1"}
        (directory / "manifest.json").write_text(json.dumps(manifest))
        row = {"task_id": 6, "trial": 0, "status": "passed", "wall_seconds": 60.0,
               "success_file": "work/m/p6/0/p6_0_1_success.py"}
        if harness:
            row.update(autofix_applied=True, passed_with_raw_code=False)
        (directory / "results.json").write_text(json.dumps({"finished_attempts": 1, "planned_attempts": 1,
                                                            "passed_attempts": 1, "runner_errors": 0, "results": [row]}))
        (directory / "work/m/p6/p6_0_input.txt").write_text(
            "prompt\n----------\nThere is no complete code in your reply. Please generate a complete code.")
        recorder = Recorder(directory, "ollama", run_id=name, task_id=6, trial_id=0)
        for phase, generation, tokens in (("initial_generation", 0, (100, 4096)), ("repair_generation", 1, (300, 50))):
            with call_context(phase, generation_index=generation):
                record = recorder.start({"model": "m", "messages": [{"role": "user", "content": "x"}]})
            recorder.finish(record, response={"prompt_eval_count": tokens[0], "eval_count": tokens[1],
                                              "prompt_eval_cached_count": 0}, wall_seconds=1.0)
        call = directory / "api_calls/task_6/trial_0/call_001.json"
        call.parent.mkdir(parents=True)
        call.write_text(json.dumps({"request": {}, "response": {"message": {"content": "first"}}}))
        if harness:
            records = directory / "harness/task_6/trial_0"
            records.mkdir(parents=True)
            for index, rewrites in ((0, []), (1, [{"rule": "AF-UNIT"}])):
                (records / f"gen_{index}.json").write_text(json.dumps({
                    "generation_index": index, "rewrites": rewrites, "lint_gated": False,
                    "lint_findings": [{"rule": "LINT-DUP-ELEMENT"}] if index == 0 else []}))
        return directory

    def test_analyse_and_tables(self):
        with tempfile.TemporaryDirectory() as temporary:
            plain = compare_runs.analyse(self.make_run(temporary, "plain", harness=False))
            fixed = compare_runs.analyse(self.make_run(temporary, "fixed", harness=True))
        self.assertEqual((plain["passed"], plain["repair_pass"], plain["total"]["calls"]), (1, 1, 2))
        self.assertEqual(plain["total_tokens"], 100 + 4096 + 300 + 50)
        self.assertEqual(plain["total"]["truncated"], 1)
        self.assertEqual(plain["repair_input_mean"], 300)
        self.assertIsNone(plain["harness"])
        self.assertEqual(fixed["harness"]["passes_after_autofix"], 1)
        self.assertEqual(fixed["harness"]["rewrites_by_rule"], {"AF-UNIT": 1})
        self.assertEqual(fixed["harness"]["lint_findings_by_rule"], {"LINT-DUP-ELEMENT": 1})
        self.assertIn("+autofix=on lint=report", fixed["label"])
        self.assertIn("| `structured_state` | 1/1 |", compare_runs.table([plain]))
        self.assertEqual(compare_runs.harness_table([plain]), "")
        self.assertIn("AF-UNIT 1", compare_runs.harness_table([plain, fixed]))

    def test_table_without_repairs(self):
        run = {"label": "x", "passed": 0, "finished": 1, "first_pass": 0, "repair_pass": 0, "total_tokens": 10,
               "repair_input_mean": None, "tokens_per_pass": None,
               "total": {"calls": 1, "input_tokens": 5, "cached_input_tokens": 0, "output_tokens": 5, "truncated": 0}}
        self.assertIn("| - | 0 | - |", compare_runs.table([run]))


if __name__ == "__main__":
    unittest.main()
