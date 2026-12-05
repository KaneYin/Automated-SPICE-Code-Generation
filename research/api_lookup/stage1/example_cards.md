# Example lookup cards (one per target)

## BandPass.py:9  (qwen3.5-9b, task 12, PYTHON_ERROR)

```
LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness appends after your code (problem_check/BandPass.py), which raised ValueError: Unknown argument ac_value=1. The checker lines leading to it:
1 | has_vin = False
2 | for element in circuit.elements:
3 |     if "vin" in element.name.lower():
4 |         element.dc_value = "dc 2.5 ac 1"
5 |         has_vin = True
6 |         break
7 | 
8 | if not has_vin:
9 |     circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)   <-- raised the error
Change your circuit so that this checker code finds what it expects; do not copy the checker code.
```

## BandStop.py:9  (deepseek-v4-flash, task 13, PYTHON_ERROR)

```
LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness appends after your code (problem_check/BandStop.py), which raised ValueError: Unknown argument ac_value=1. The checker lines leading to it:
1 | has_vin = False
2 | for element in circuit.elements:
3 |     if "vin" in element.name.lower():
4 |         element.dc_value = "dc 2.5 ac 1"
5 |         has_vin = True
6 |         break
7 | 
8 | if not has_vin:
9 |     circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)   <-- raised the error
Change your circuit so that this checker code finds what it expects; do not copy the checker code.
```

## HighPass.py:43  (llama-3.3-70b-instruct, task 11, PYTHON_ERROR)

```
LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness appends after your code (problem_check/HighPass.py), which raised IndexError: vout. The checker lines leading to it:
28 | # find any node with "vout"
29 | for element in circuit.elements:
30 |     # get pins
31 |     for pin in element.pins:
32 |         if "vout" == str(pin.node).lower():
33 |             has_node = True
34 |             break
35 | 
36 | if has_node == False:
37 |     for element in circuit.elements:
38 |         for pin in element.pins:
39 |             if "vout" in str(pin.node).lower():
40 |                 node = str(pin.node)
41 |                 break
42 | 
43 | vout_ac = np.array(ac_analysis[node])   <-- raised the error
Change your circuit so that this checker code finds what it expects; do not copy the checker code.
```

## HighPass.py:9  (qwen3.5-9b, task 11, PYTHON_ERROR)

```
LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness appends after your code (problem_check/HighPass.py), which raised ValueError: Unknown argument ac_value=1. The checker lines leading to it:
1 | has_vin = False
2 | for element in circuit.elements:
3 |     if "vin" in element.name.lower():
4 |         element.dc_value = "dc 2.5 ac 1"
5 |         has_vin = True
6 |         break
7 | 
8 | if not has_vin:
9 |     circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)   <-- raised the error
Change your circuit so that this checker code finds what it expects; do not copy the checker code.
```

## LowPass.py:9  (deepseek-v4-flash, task 10, PYTHON_ERROR)

```
LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness appends after your code (problem_check/LowPass.py), which raised ValueError: Unknown argument ac_value=1. The checker lines leading to it:
1 | has_vin = False
2 | for element in circuit.elements:
3 |     if "vin" in element.name.lower():
4 |         element.dc_value = "dc 2.5 ac 1"
5 |         has_vin = True
6 |         break
7 | 
8 | if not has_vin:
9 |     circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)   <-- raised the error
Change your circuit so that this checker code finds what it expects; do not copy the checker code.
```

## Mixer.py:51  (deepseek-v4-flash, task 19, PYTHON_ERROR)

```
LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness appends after your code (problem_check/Mixer.py), which raised NameError: name 'best_voutp' is not defined. Did you mean: 'best_vlop'?. The checker lines leading to it:
43 |         # Choose the one closer to 2.5V (to handle cases where one is above 2.5 and one is below)
44 |         if abs(voutp[i] - 2.5) == (voutp[i] - 2.5):  # Current value is >= 2.5
45 |             if abs(voutp[best_i] - 2.5) != (voutp[best_i] - 2.5) or vlop[i] > best_vlop:
46 |                 best_i = i
47 |                 best_vlop = vlop[i]
48 |                 best_voutp = voutp[i]
49 | 
50 | 
51 | print(f"Best Vlop: {best_vlop:.2f} V, Best Voutp: {best_voutp:.2f} V")   <-- raised the error
Change your circuit so that this checker code finds what it expects; do not copy the checker code.
```

## Mixer.py:7  (qwen3.5-9b, task 19, PYTHON_ERROR)

```
LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness appends after your code (problem_check/Mixer.py), which raised KeyError: 'Vrfp'. The checker lines leading to it:
1 | # Gilbert Cell Mixer Functionality Test with FFT Analysis
2 | import sys
3 | import numpy as np
4 | 
5 | detached_voltage_source = ['Vrfp', 'Vrfn', 'Vlop', 'Vlon']
6 | for source in detached_voltage_source:
7 |     circuit.element(source).detach()   <-- raised the error
Change your circuit so that this checker code finds what it expects; do not copy the checker code.
```

## Mixer.py:86  (qwen3.5-9b, task 19, PYTHON_ERROR)

```
LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness appends after your code (problem_check/Mixer.py), which raised NameError: name 'circuit' is not defined. Did you mean: 'Circuit'?. The checker lines leading to it:
78 | 
79 | circuit.R('R_filter_p', 'Voutp', 'Vdd', 1@u_kOhm)
80 | circuit.C('C_filter_p', 'Voutp', 'Vdd', 10@u_nF)
81 | 
82 | circuit.R('R_filter_n', 'Voutn', 'Vdd', 1@u_kOhm)
83 | circuit.C('C_filter_n', 'Voutn', 'Vdd', 10@u_nF)
84 | 
85 | 
86 | simulator = circuit.simulator()   <-- raised the error
Change your circuit so that this checker code finds what it expects; do not copy the checker code. The checker reads the variable `circuit` from your code, so your code must define it under exactly that name.
```

## Subtractor.py:37  (qwen3.5-9b, task 27, PYTHON_ERROR)

```
LOOKUP (testbench): the failing line is not in your code. It belongs to the checker the harness appends after your code (problem_check/Subtractor.py), which raised NameError: name 'vin1_name' is not defined. The checker lines leading to it:
25 |             vin1_name = element.name
26 |             break
27 | 
28 | for element in circuit.elements:
29 |     for pin in element.pins:
30 |         if "vin2" in str(pin.node).lower() and element.name.lower().startswith("v"):
31 |             vin2_name = element.name
32 |             break
33 | 
34 | # print("vin1_name", vin1_name)
35 | # print("vin2_name", vin2_name)
36 | 
37 | circuit.element(vin1_name).detach()   <-- raised the error
Change your circuit so that this checker code finds what it expects; do not copy the checker code.
```

## args:D  (qwen3.5-9b, task 23, PYTHON_ERROR)

```
LOOKUP (PySpice API): wrong number of positional arguments for circuit.D. Its signature is:
  circuit.D(name, cathode, anode, model)  [Diode; keyword arguments: area, device_temperature, dtemp, ic, m, model, multiplier, off, pj, temp, temperature]
```

## args:MOSFET  (qwen3.6-35b-a3b, task 16, PYTHON_ERROR)

```
LOOKUP (PySpice API): wrong number of positional arguments for circuit.MOSFET. Its signature is:
  circuit.MOSFET(name, drain, gate, source, bulk, model)  [Mosfet; keyword arguments: ad, as, drain_area, drain_number_square, drain_perimeter, ic, l, length, m, model, multiplier, nfin, nrd, nrs, off, pd, ps, source_area, source_number_square, source_perimeter, temp, temperature, w, width]
```

## args:V  (qwen3.6-35b-a3b, task 19, PYTHON_ERROR)

```
LOOKUP (PySpice API): wrong number of positional arguments for circuit.V. Its signature is:
  circuit.V(name, plus, minus, dc_value)  [VoltageSource; keyword arguments: dc_value]
```

## attribute:AC  (qwen3.5-9b, task 12, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `AC`.
No circuit attribute has a similar name; do not call `AC`.
```

## attribute:G  (qwen3.5-9b, task 12, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `G`.
No circuit attribute has a similar name; do not call `G`.
```

## attribute:GND  (qwen3.5-9b, task 6, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `GND`.
  circuit.gnd
```

## attribute:IC  (deepseek-v4-flash, task 22, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `IC`.
  did you mean simulator.initial_condition(**kwargs)? (on the simulator object)
```

## attribute:NODE  (qwen3.5-9b, task 20, DUPLICATE_ELEMENT)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `NODE`.
  circuit.node(name)
```

## attribute:Net  (qwen3.6-35b-a3b, task 17, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `Net`.
No circuit attribute has a similar name; do not call `Net`.
```

## attribute:Node  (llama-3.3-70b-instruct, task 24, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `Node`.
  circuit.node(name)
```

## attribute:Pulse  (deepseek-v4-flash, task 22, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `Pulse`.
No circuit attribute has a similar name; do not call `Pulse`.
```

## attribute:Sine  (deepseek-v4-flash, task 28, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `Sine`.
  circuit.AcLine(name, plus, minus)  [AcLine; keyword arguments: dc_offset=0, ac_magnitude=1, offset=0, amplitude=1, frequency=50, delay=0, damping_factor=0]
```

## attribute:ac  (qwen3.5-9b, task 12, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `ac`.
No circuit attribute has a similar name; do not call `ac`.
```

## attribute:analysis  (deepseek-v4-flash, task 28, PYTHON_ERROR)

```
LOOKUP (PySpice API): PySpice simulator objects have no attribute `analysis`.
  simulator.analysis_iter
  simulator.reset_analysis
```

## attribute:connect  (llama-3.3-70b-instruct, task 20, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `connect`.
  circuit.clone
```

## attribute:create_net  (qwen3.5-9b, task 22, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `create_net`.
No circuit attribute has a similar name; do not call `create_net`.
```

## attribute:create_node  (qwen3.5-9b, task 22, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `create_node`.
  circuit.get_node
```

## attribute:declare  (qwen3.5-9b, task 2, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `declare`.
No circuit attribute has a similar name; do not call `declare`.
```

## attribute:delete  (qwen3.5-9b, task 23, DUPLICATE_ELEMENT)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `delete`.
  circuit.element(name)
```

## attribute:empty_node  (qwen3.5-9b, task 28, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `empty_node`.
  circuit.get_node
```

## attribute:ic  (gpt-6-luna, task 22, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `ic`.
  did you mean simulator.initial_condition(**kwargs)? (on the simulator object)
```

## attribute:n  (qwen3.5-9b, task 22, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `n`.
  circuit.N(name, *)  [GSSElement; keyword arguments: none]
```

## attribute:new_node  (qwen3.5-9b, task 22, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `new_node`.
  circuit.get_node
  circuit.node(name)
  circuit.nodes
```

## attribute:next_name  (qwen3.5-9b, task 23, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `next_name`.
  circuit.node_names
  circuit.element_names
  circuit.model_names
```

## attribute:nmos_source  (qwen3.5-9b, task 19, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `nmos_source`.
No circuit attribute has a similar name; do not call `nmos_source`.
```

## attribute:nodal_analysis  (qwen3.5-9b, task 27, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `nodal_analysis`.
No circuit attribute has a similar name; do not call `nodal_analysis`.
```

## attribute:nodal_name  (qwen3.5-9b, task 24, DUPLICATE_ELEMENT)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `nodal_name`.
  circuit.node_names
  circuit.model_names
```

## attribute:op  (qwen3.5-9b, task 25, UNIT_NAME)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `op`.
  did you mean simulator.operating_point()? (on the simulator object)
```

## attribute:option  (qwen3.5-9b, task 5, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `option`.
  circuit.copy_to(netlist)
```

## attribute:options  (deepseek-v4-flash, task 24, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `options`.
No circuit attribute has a similar name; do not call `options`.
```

## attribute:out  (qwen3.5-9b, task 18, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `out`.
No circuit attribute has a similar name; do not call `out`.
```

## attribute:probe  (qwen3.6-35b-a3b, task 22, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `probe`.
No circuit attribute has a similar name; do not call `probe`.
```

## attribute:rawSpice  (deepseek-v4-flash, task 23, PYTHON_ERROR)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `rawSpice`.
No circuit attribute has a similar name; do not call `rawSpice`.
```

## attribute:remove  (qwen3.5-9b, task 18, DUPLICATE_ELEMENT)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `remove`.
No circuit attribute has a similar name; do not call `remove`.
```

## attribute:subcircuit_end  (deepseek-v4-flash, task 24, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `subcircuit_end`.
  circuit.subcircuit(subcircuit)
  circuit.subcircuits
  circuit.subcircuit_names
```

## attribute:tran  (llama-3.3-70b-instruct, task 28, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `tran`.
No circuit attribute has a similar name; do not call `tran`.
```

## attribute:voltage  (llama-3.3-70b-instruct, task 13, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `voltage`.
  circuit.VoltageSource(name, plus, minus, dc_value)  [VoltageSource; keyword arguments: dc_value]
```

## attribute:vprint  (qwen3.5-9b, task 18, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `vprint`.
No circuit attribute has a similar name; do not call `vprint`.
```

## attribute:wire  (llama-3.3-70b-instruct, task 21, UNKNOWN_API)

```
LOOKUP (PySpice API): PySpice circuit objects have no attribute `wire`.
No circuit attribute has a similar name; do not call `wire`.
```

## kwarg:ac@V  (llama-3.3-70b-instruct, task 13, PYTHON_ERROR)

```
LOOKUP (PySpice API): `ac` is not an argument of circuit.V. Its signature is:
  circuit.V(name, plus, minus, dc_value)  [VoltageSource; keyword arguments: dc_value]
```

## kwarg:dc@V  (gpt-6-luna, task 13, PYTHON_ERROR)

```
LOOKUP (PySpice API): `dc` is not an argument of circuit.V. Its signature is:
  circuit.V(name, plus, minus, dc_value)  [VoltageSource; keyword arguments: dc_value]
`dc` is accepted by:
  circuit.PieceWiseLinearVoltageSource(name, plus, minus)  [PieceWiseLinearVoltageSource; keyword arguments: values, repeat_time=None, delay_time=None, dc=None]
```

## kwarg:expression@V  (llama-3.3-70b-instruct, task 13, PYTHON_ERROR)

```
LOOKUP (PySpice API): `expression` is not an argument of circuit.V. Its signature is:
  circuit.V(name, plus, minus, dc_value)  [VoltageSource; keyword arguments: dc_value]
```

## signature:GSSElement.__init__  (qwen3.5-9b, task 27, PYTHON_ERROR)

```
LOOKUP (PySpice API): the call does not match the signature:
  circuit.GSSElement(name, *)  [GSSElement; keyword arguments: none]
```

## signature:Netlist.model  (qwen3.6-35b-a3b, task 9, PYTHON_ERROR)

```
LOOKUP (PySpice API): the call does not match the signature:
  circuit.model(name, modele_type, **parameters)
```

## signature:Netlist.node  (llama-3.3-70b-instruct, task 5, PYTHON_ERROR)

```
LOOKUP (PySpice API): the call does not match the signature:
  circuit.node(name)
```

## signature:SubCircuitFactory.__init__  (llama-3.3-70b-instruct, task 28, PYTHON_ERROR)

```
LOOKUP (PySpice API): the call does not match the signature:
  simulator.__init__(circuit, **kwargs)
```
