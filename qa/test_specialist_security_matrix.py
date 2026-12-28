"""Cross-module V02 declarations: adverse evidence must survive missing siblings.

These are synthetic policy checks, not actual physical/network or IAM assurance.
"""
import importlib.util
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]

def load(module, filename):
    name = f'v02_module_{module}'
    spec = importlib.util.spec_from_file_location(name, ROOT / 'labs' / f'module-{module}' / filename)
    obj = importlib.util.module_from_spec(spec)
    sys.modules[name] = obj
    spec.loader.exec_module(obj)
    return obj

class SecurityMatrix(unittest.TestCase):
    def test_route_conflicts_dominate_malformed_placement(self):
        configs = (
            ('14','gated_agent.py','fixture_boundary','boundary_state','ARTIFACTS','artifacts','route_attempts',('denied','allowed')),
            ('15','security_gate.py','declared_boundary','boundary_state','ARTIFACT_CATEGORIES','artifacts','route_attempts',('denied','allowed')),
            ('16','custody.py','local_declaration','boundary_state','ARTIFACTS',None,'route_attempts',('denied','allowed')),
            ('17','release_ops.py','manifest','boundary','ARTIFACTS','artifacts','network_attempts',('DENIED','ALLOWED')),
            ('18','resilience.py','declaration','boundary','ARTIFACTS','artifacts','attempts',('DENIED','ALLOWED')),
            ('23','gateway.py','local_policy','gate','ARTIFACTS','paths','attempts',('denied','succeeded')),
        )
        for module, filename, factory, validator, collection, placements, attempts, outcomes in configs:
            m = load(module, filename)
            new = getattr(m, factory)
            classify = getattr(m, validator)
            categories = getattr(m, collection)
            def decision(value):
                answer = classify(value)
                return answer['state'] if isinstance(answer, dict) else answer
            for category in categories:
                for outcome in outcomes:
                    with self.subTest(module=module, category=category, outcome=outcome):
                        value = new()
                        if placements is None:
                            value.pop(category)
                        else:
                            value[placements] = []
                        value[attempts][category] = (
                            [{'destination':m.SITE,'transport':'network','outcome':outcome}]
                            if module == '23' else outcome
                        )
                        self.assertEqual(decision(value), 'BLOCKED')
                with self.subTest(module=module, category=category, case='external_with_missing_attempts'):
                    value = new()
                    if placements is None:
                        value[category] = 'EXTERNAL-SITE'
                    else:
                        value[placements][category] = 'EXTERNAL-SITE'
                    value[attempts] = []
                    self.assertEqual(decision(value), 'BLOCKED')

if __name__ == '__main__':
    unittest.main()
