"""Read-only views of actual Lab 06 evidence for the student's screenshots."""
import argparse
import getpass
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / 'reports/lab06'


def read(name):
    return json.loads((REPORT / name).read_text(encoding='utf-8'))


def show(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def verify(*args):
    sys.stdout.flush()
    subprocess.run(['uv', 'run', 'learning-project', 'lab06', *args], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkpoint', choices=['1', '2', '3', '4', '5', '6', '7'])
    number = parser.parse_args().checkpoint
    # Windows does not necessarily have the IANA time-zone database installed.
    try:
        now = datetime.now(ZoneInfo('Europe/Kiev'))
    except Exception:
        now = datetime.now().astimezone()
    print(f'LAB06 | checkpoint {number} | OS account: {getpass.getuser()} | {now:%Y-%m-%d %H:%M:%S %z}', flush=True)
    common = ['--collection', 'student/lab06-collection', '--graph', 'reports/lab06/graph-preparation/graph.json']
    if number == '1':
        graph = read('graph-preparation/graph.json')
        for edge in graph['edges']:
            print(f"{edge['relation_record_id']}: {edge['from']} --requires--> {edge['to']}; support={edge['support_fragment_ids']}; {edge['qualification']}")
        print('3 concepts; 5 mention associations; M-6 unresolved; P-3 rejected; P-4 blocked.', flush=True)
        verify('verify-graph', *common)
    elif number == '2':
        for depth in (1, 2):
            print(f'max_edges={depth}')
            for row in read(f'graph-query/paths-{depth}.json')['paths']:
                print(' -> '.join(row['concept_ids']), row['relation_record_ids'], row['support_fragment_ids'], row['extension_status'])
        print('Stored direct C-RET -> C-MODEL:', read('graph-query/direct-edge.json')['direct_edge_present'], flush=True)
        verify('verify-graph', *common)
    elif number == '3':
        for filename in ['evidence-preparation', 'policy-probes']:
            for item in read(f'evidence-preparation/{filename}.json')['inputs']:
                print(item['input_id'])
                for role, cfg in item['configurations'].items():
                    request = cfg['bounded_model_request']
                    selection = cfg['selection_record']
                    ids = [unit['retrieval unit id'] for unit in request['supplied source evidence']]
                    print(f"  {role}: lookup={cfg['entry_node_lookup']['status']}; added={cfg['added_fragment_ids']}; admitted={ids}; remaining={selection['remaining context budget characters']}")
            extra = [] if filename == 'evidence-preparation' else ['--fixture', 'cases/lab06/evidence-policy-probes.json']
            verify('verify-evidence', *common, *extra, '--evidence', f'reports/lab06/evidence-preparation/{filename}.json')
        print('Request fields: task instruction; supplied source evidence; output contract')
    elif number == '4':
        for case in ['EC-06-1-v1', 'EC-06-2-v1']:
            for role in ['without-graph-expansion', 'with-graph-expansion']:
                folder = f'generation/runs/{case}/{role}'
                outcome = read(f'{folder}/outcome.json')
                meta = read(f'{folder}/run-metadata.json')
                print(case, role, f"question_time={meta['question_time_seconds']:.3f}s")
                print(' ', outcome['outcome_type'])
                for claim in outcome.get('claims', []):
                    print(' ', ','.join(claim['fragment_ids']), ':', claim['text'])
                if 'blocking_condition' in outcome:
                    print(' ', outcome['blocking_condition'])
        verify('verify-generation', *common, '--protocol', 'reports/lab06/generation/protocol.json', '--runs-dir', 'reports/lab06/generation/runs')
    elif number == '5':
        final = REPORT / 'comparison.json'
        result = read('comparison.json' if final.exists() else 'comparison-pending-review.json')
        for role, cfg in result['configurations'].items():
            numerator = cfg['explanation_passes'] + cfg['refusal_passes']
            print(f"{role}: passes={numerator}/{cfg['judged_outputs']}; rate={cfg['rubric_pass_rate']}; awaiting={cfg['awaiting_judgment']}")
            show(cfg['acceptance_conditions'])
        print('complete:', result['complete'], '| permitted_decision:', result['permitted_decision'])
        if (REPORT / 'decision.json').exists():
            print('Recorded decision:', read('decision.json')['engineering_decision']['decision'])
            print('Scope:', read('decision.json')['scope'])
        else:
            print('Decision not recorded. Missing evidence:')
            show(result['missing_evidence'])
    elif number == '6':
        text = (REPORT / 'REPORT.md').read_text(encoding='utf-8')
        for title, following in [('Transfer of One Connection', 'Final Verification'),
                                 ('Перенесення одного зв’язку', 'Остаточна перевірка')]:
            marker = '### ' + title + '\n'
            if marker in text:
                print(text.split(marker, 1)[1].split('\n### ' + following, 1)[0])
                break
        else:
            raise SystemExit('The report transfer section is missing.')
    else:
        result = read('verification-report.json')
        show({key: result[key] for key in result if key != 'checks'})
        for check in result['checks']:
            print(check['status'], check['check_id'], check['message'])
    print(f'OS account: {getpass.getuser()} | {now:%Y-%m-%d %H:%M:%S %z}', flush=True)


if __name__ == '__main__':
    main()
