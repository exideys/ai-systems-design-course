"""Student review with measured reading time; never calls the model or Git."""
import argparse
import hashlib
import json
import subprocess
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / 'reports/lab06'


def read(name):
    return json.loads((REPORT / name).read_text(encoding='utf-8'))


def write(name, data):
    (REPORT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def run(*args):
    subprocess.run(['uv', 'run', 'learning-project', 'lab06', *args], cwd=ROOT, check=True)


def common():
    return ['--collection', 'student/lab06-collection', '--graph', 'reports/lab06/graph-preparation/graph.json',
            '--protocol', 'reports/lab06/generation/protocol.json', '--runs-dir', 'reports/lab06/generation/runs']


def confirm():
    if (REPORT / 'verification-report.json').exists():
        raise SystemExit('Final verification already exists. Committed evidence must not be changed.')
    for name in ['comparison.json', 'decision-input.json', 'decision.json']:
        if (REPORT / name).exists():
            raise SystemExit(f'{name} already exists. Stop: final evidence will not be overwritten.')
    data = read('judgments.json')
    print('Inspect the AI-assisted graph review. The original accepted.json and graph.json remain unchanged.')
    review = read('graph-preparation/review.json')
    for fragment in review['reviewed_input']['fragments']:
        print(fragment['id'], fragment['text'])
    for name in ['mention_reviews', 'relation_reviews']:
        print(json.dumps(review[name], ensure_ascii=False, indent=2))
    print('Separate synthetic transfer (no collection write):')
    print(json.dumps(read('transfer-review.json'), ensure_ascii=False, indent=2))
    if input('Do you confirm the concept matches, graph decisions, and synthetic transfer? Type yes: ').strip().lower() != 'yes':
        raise SystemExit('Review not confirmed. Graph files have been preserved unchanged.')
    evaluator = input('Your evaluator ID (for example, exideys): ').strip()
    if not evaluator:
        raise SystemExit('An evaluator ID is required.')
    accepted = ROOT / 'student/lab06-collection/accepted.json'
    confirmation = {'student': evaluator, 'confirmed_at': datetime.now().astimezone().isoformat(),
                    'accepted_sha256': hashlib.sha256(accepted.read_bytes()).hexdigest(),
                    'scope': 'Student confirms the exact preserved AI-assisted graph review and synthetic transfer; no accepted-state rewrite.'}
    confirmation_path = REPORT / 'student-confirmation.json'
    if confirmation_path.exists():
        previous = read('student-confirmation.json')
        if previous['student'] != evaluator or previous['accepted_sha256'] != confirmation['accepted_sha256']:
            raise SystemExit('Existing confirmation differs; stop without replacing it.')
    else:
        write('student-confirmation.json', confirmation)
    data['human_evaluator'] = evaluator + ' (AI-assisted draft personally reviewed)'
    for index, row in enumerate(data['positions'], start=1):
        if row['review_minutes'] is not None:
            print(f'Position {index} has already been reviewed; its time will not be measured again.')
            continue
        input(f'Position {index}/4. Press Enter to display the evidence and start the review timer: ')
        started = time.perf_counter()
        print(json.dumps(row, ensure_ascii=False, indent=2))
        print('Inspect each source text, the reference, the actual response, and every proposed check.')
        print('The true/false and pass/fail values above are AI-proposed judgments; confirm only if you agree.')
        answer = input('After completing your review, type yes to accept this judgment (any other answer stops): ')
        elapsed = (time.perf_counter() - started) / 60
        if answer.strip().lower() != 'yes':
            raise SystemExit('Judgment not accepted. Edit the permitted judgment fields for this position in judgments.json and run this command again.')
        row['review_minutes'] = elapsed
        write('judgments.json', data)
        print(f'Measured review time saved: {elapsed:.4f} minutes.')
    run('assess-comparison', *common(), '--judgments', 'reports/lab06/judgments.json', '--output', 'reports/lab06/comparison.json')
    result = read('comparison.json')
    if not result['complete']:
        print('The comparison is incomplete; no decision will be recorded:', result['missing_evidence'])
        return
    print('Permitted decision:', result['permitted_decision'])
    print(json.dumps(result['configurations'], ensure_ascii=False, indent=2))
    if input('As the engineering team, do you confirm this decision under the frozen conditions? Type yes: ').strip().lower() != 'yes':
        raise SystemExit('Decision not recorded. comparison.json has been preserved; no automatic retry is performed.')
    intent = {
        'engineering_team': evaluator + ' / engineering team (AI-assisted analysis)',
        'decision': result['permitted_decision'],
        'rationale': 'The student confirmed the decision after inspecting the complete comparison.json. ' +
                     json.dumps(result['configurations'], ensure_ascii=False),
        'teaching_prediction_comparison': 'For EC-06-1-v1, the baseline returned an incomplete explanation rather than a refusal and received fail. Expansion added F-2. For EC-06-2-v1, both requests and explanations are identical. Actual outputs were preserved rather than replaced by the teaching prediction.',
        'graph_preparation_trade_off': 'Expansion increased coverage only for support-addition; duplicate-only did not change the context, and budget-exclusion did not admit F-2. Graph construction, entity resolution review, human inspection, and maintenance have separate costs; their durations were not measured or included in question_time. The conclusion is limited to these two exposed development cases.'}
    write('decision-input.json', intent)
    run('record-decision', *common(), '--judgments', 'reports/lab06/judgments.json', '--assessment', 'reports/lab06/comparison.json',
        '--decision-input', 'reports/lab06/decision-input.json', '--output', 'reports/lab06/decision.json')


def replace_section(text, title, content):
    marker = '### ' + title + '\n'
    before, rest = text.split(marker, 1)
    _, separator, tail = rest.partition('\n### ')
    if not separator:
        _, separator, tail = rest.partition('\n## ')
    return before + marker + '\n' + content.strip() + '\n' + separator + tail


def finalize():
    if (REPORT / 'verification-report.json').exists():
        raise SystemExit('Final verification already exists. The source report must not be changed.')
    if '## Ідентифікація\n' in (REPORT / 'REPORT.md').read_text(encoding='utf-8'):
        raise SystemExit('The Ukrainian report is already finalized. Use validate-report, create your commit, and run verify; do not run finalize again.')
    result = read('comparison.json')
    if not (REPORT / 'student-confirmation.json').exists():
        raise SystemExit('Run review and confirm the graph review first.')
    screenshots = ['01-reviewed-graph.png', '02-bounded-paths.png', '03-evidence-preparation.png',
                   '04-observed-outcomes.png', '05-comparison-decision.png', '06-transfer-review.png']
    missing = [name for name in screenshots if not (REPORT / 'screenshots' / name).is_file()]
    if missing:
        raise SystemExit('Save the actual screenshots first: ' + ', '.join(missing))
    complete = result['complete'] and (REPORT / 'decision.json').exists()
    lines = ['The student personally reviewed the judgments drafted by Codex. Each complete review was timed interactively, excluding model waiting time. Citation support was assessed separately from evidence sufficiency.']
    for role, cfg in result['configurations'].items():
        numerator = cfg['explanation_passes'] + cfg['refusal_passes']
        lines.append(f"**{role}:** {numerator}/{cfg['judged_outputs']}; rate={cfg['rubric_pass_rate']}; awaiting review={cfg['awaiting_judgment']}; total tokens={cfg['total_reported_tokens']}. Conditions: `{json.dumps(cfg['acceptance_conditions'], ensure_ascii=False)}`.")
    for row in result['positions']:
        lines.append(f"{row['evaluation_case_id']}, {row['configuration']}: {row['judgment']}; review {row['review_minutes']:.4f} min; question time {row['question_time_seconds']:.3f} s.")
    if complete:
        intent = read('decision.json')['engineering_decision']
        lines.extend([f"Complete: true. Recorded decision: **{intent['decision']}**.", intent['teaching_prediction_comparison'], intent['graph_preparation_trade_off']])
    else:
        lines.append('The comparison is incomplete; no decision has been recorded. ' + json.dumps(result['missing_evidence'], ensure_ascii=False))
    lines.append('Evidence: `judgments.json`, `comparison.json`' + (' and `decision.json`.' if complete else '.'))
    lines.append('![Independent Judgments and Bounded Decision](screenshots/05-comparison-decision.png)')
    report_path = REPORT / 'REPORT.md'
    text = report_path.read_text(encoding='utf-8')
    text = replace_section(text, 'Independent Judgments and Bounded Decision', '\n\n'.join(lines))
    if complete:
        text = text.replace('Completion status: `honest-partial`', 'Completion status: `complete`')
        text = replace_section(text, 'Stopping Boundary', 'Not applicable to the domain workflow after personal review and the first six screenshots. The student completes commit-bound verification and the seventh screenshot as part of the submission procedure.')
        text = text.split('\n## Conclusions\n', 1)[0] + '\n## Conclusions\n\nA graph with three concepts and two connections was built and verified. Bounded queries, paired evidence preparation, and four live generations were completed. Human judgments and measured review times were recorded; the decision **' + result['permitted_decision'] + '** applies only to these two exposed development cases. Transferring one synthetic connection does not modify the collection. Deployment approval and held-out generalization are not established.\n'
        text = text.replace('human_evaluator and review_minutes remain empty until personal review.', 'Personal review and measured review times are recorded in judgments.json; graph and transfer confirmations are recorded in student-confirmation.json.')
        text = text.replace('personal student confirmation is still required.', 'personal student confirmation is recorded in student-confirmation.json.')
        text = text.replace('The student must inspect this rationale before submission.', 'The student confirmed this rationale in student-confirmation.json.')
    report_path.write_text(text, encoding='utf-8')
    run('validate-report', '--report-dir', 'reports/lab06')
    print('The source report has been updated. Follow the instructions to create your local commit, run verify, capture screenshot 07, and run prepare-report.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['review', 'finalize'])
    action = parser.parse_args().action
    confirm() if action == 'review' else finalize()
