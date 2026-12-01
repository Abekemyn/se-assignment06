#!/usr/bin/env python3
"""Build lowcode/flows.json from function.js (keeps the function source readable/reviewable).

Flow: [http in POST /api/appointment] -> [function validate+decide] -> [http response]
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
func = open(os.path.join(HERE, "function.js"), encoding="utf-8").read()

flow = [
    {"id": "a6tab", "type": "tab", "label": "Appointment Validator", "disabled": False, "info":
     "Assignment #06 low-code: one validate+decide function, same rules as the Python code."},
    {"id": "a6_in", "type": "http in", "z": "a6tab", "name": "POST /api/appointment",
     "url": "/api/appointment", "method": "post", "upload": False, "swaggerDoc": "",
     "x": 180, "y": 120, "wires": [["a6_fn"]]},
    {"id": "a6_fn", "type": "function", "z": "a6tab", "name": "validate + decide",
     "func": func, "outputs": 1, "timeout": 0, "noerr": 0, "initialize": "", "finalize": "",
     "libs": [], "x": 430, "y": 120, "wires": [["a6_resp"]]},
    {"id": "a6_resp", "type": "http response", "z": "a6tab", "name": "respond",
     "statusCode": "", "headers": {"Content-Type": "application/json; charset=utf-8",
                                   "X-Content-Type-Options": "nosniff"},
     "x": 680, "y": 120, "wires": []},
]

out = os.path.join(HERE, "flows.json")
json.dump(flow, open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("wrote", out, "nodes:", len(flow))
