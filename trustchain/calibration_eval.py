"""Evaluate an immutable, held-out fixture for one bounded rule grammar."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from trustchain.audit import gate
from trustchain.policy import decide


DATASET = Path(__file__).parent / 'calibration' / 'bounded_docx_v1.json'


@lru_cache(maxsize=1)
def evaluated_record():
    raw = DATASET.read_bytes()
    data = json.loads(raw)
    cases = data['cases']
    ids = [case['id'] for case in cases]
    if (len(cases) < 20 or len(ids) != len(set(ids)) or
            set(ids) & set(data['training_case_ids']) or
            {case['expected'] for case in cases} != {'approved', 'rejected'}):
        raise ValueError('Calibration fixture does not have held-out balanced coverage')
    results = []
    for case in cases:
        rule_text = (f"Approve applications when annual income is {case['comparator']} "
                     f"{case['threshold']} USD; otherwise reject.")
        fact_text = f"Annual income: {case['value']} USD."
        graph = {
            'nodes': [
                {'id': 'policy', 'type': 'source_version'},
                {'id': 'application', 'type': 'source_version'},
                {'id': 'rule-region', 'type': 'source_region', 'source_version_id': 'policy',
                 'paragraph': 1, 'format': 'docx', 'text': rule_text},
                {'id': 'fact-region', 'type': 'source_region', 'source_version_id': 'application',
                 'paragraph': 1, 'format': 'docx', 'text': fact_text},
            ],
            'edges': [{'from': 'policy', 'to': 'rule-region', 'type': 'contains'},
                      {'from': 'application', 'to': 'fact-region', 'type': 'contains'}],
        }
        decision = gate(decide('Should this application be approved under the policy?',
                               graph, 'evaluation-' + case['id'], ['policy', 'application']))
        results.append({'case_id': case['id'], 'expected': case['expected'],
                        'observed': decision.get('outcome'), 'status': decision['status'],
                        'proof_passed': all(item['status'] == 'satisfied'
                                            for item in decision['proof_obligations'])})
    correct = sum(item['status'] == 'answered' and item['proof_passed'] and
                  item['observed'] == item['expected'] for item in results)
    count = len(results)
    eligible = [item for item in results if item['expected'] == 'approved']
    eligible_correct = sum(item['status'] == 'answered' and item['proof_passed'] and
                           item['observed'] == 'approved' for item in eligible)
    # A Beta(1,1) posterior predictive estimate avoids treating a perfect set as certainty.
    estimate = round((eligible_correct + 1) / (len(eligible) + 2), 4)
    return {'schema_version': 1, 'version': data['version'], 'scope': data['scope'],
            'provenance': data['provenance'], 'dataset_sha256': hashlib.sha256(raw).hexdigest(),
            'method': 'One-bin Beta(1,1) posterior predictive reliability estimate',
            'training_case_count': len(data['training_case_ids']),
            'held_out_case_count': count, 'held_out_correct': correct,
            'eligible_approval_case_count': len(eligible),
            'eligible_approval_correct': eligible_correct,
            'held_out_results': results, 'estimate': estimate,
            'status': 'evaluated' if correct == count and len(eligible) >= 10 else 'insufficient_accuracy',
            'assumptions': ['Held-out labels are pre-specified independently of engine output.',
                            'Evaluation cases are synthetic and separate from implementation examples and tuning.',
                            'A future decision matches the same exact grammar and value range.'],
            'limitation': 'This one-bin synthetic reliability estimate is not broad calibration. It measures rule interpretation against readable supplied passages, not document authenticity, unfamiliar language, or real-world truth.'}
