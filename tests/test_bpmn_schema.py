"""Every exported .bpmn must pass the official OMG BPMN 2.0 schema.

Other modelers (for example Bizagi Modeler) import plain BPMN 2.0 XML, so passing the standard is what lets the
file leave Camunda. The schema files in tests/bpmn20_schema/ are the OMG originals from
https://www.omg.org/spec/BPMN/20100501/ (see THIRD_PARTY_NOTICES.md).
"""
import json
from pathlib import Path

import pytest
from lxml import etree

from bpmn_mcp.spec import build_diagram
from test_new_elements import ORDER, POOL, SUBPROCESS, el

HERE = Path(__file__).parent
SCHEMA = etree.XMLSchema(etree.parse(str(HERE / "bpmn20_schema" / "BPMN20.xsd")))

TASK_TYPES = ("user", "service", "send", "receive", "manual", "script", "task", "subprocess")
ICONS = {"title": "Icons", "pools": [POOL],
         "elements": [el("task", f"t{i}", i + 1, name=t, type=t) for i, t in enumerate(TASK_TYPES)]}
EXAMPLE = json.loads((HERE.parent / "examples" / "leave_request.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("spec", [EXAMPLE, ORDER, SUBPROCESS, ICONS],
                         ids=["leave-request", "gateways-and-tasks", "subprocess-and-errors", "every-task-type"])
def test_bpmn_passes_the_official_schema(spec):
    xml, errs = build_diagram(spec).to_bpmn()
    assert errs == []
    doc = etree.fromstring(xml.encode("utf-8"))
    assert SCHEMA.validate(doc), "\n".join(str(e) for e in SCHEMA.error_log)
