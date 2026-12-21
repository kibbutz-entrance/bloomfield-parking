"""Keep one GitHub issue open while anything in the parking app is not working.

Checks, on every run: each schedule source loaded, every workflow job (build,
deploy, save, public check) succeeded, and the previous refresh was not more
than a day ago. The issue mentions the owner, so GitHub emails them when it
opens and whenever the list of problems changes. It closes itself once a run is
clean. The site itself is unaffected: this runs last and never blocks it.
"""
from datetime import datetime
import json
import os
from pathlib import Path
import urllib.request

TITLE = 'Parking app: something is not working'
OWNER = 'kibbutz-entrance'
API = 'https://api.github.com/repos/' + os.environ.get('GITHUB_REPOSITORY', 'kibbutz-entrance/bloomfield-parking')
GAP_HOURS = 24
JOBS = dict(build='Build (tests, source refresh, package check)', deploy='Publish to GitHub Pages',
            persist='Save the data snapshot to the repository', verify='Check the public website')


def problems(data, previous=None, jobs=None):
    """Return (key, text) pairs for everything that is wrong, sorted by key."""
    found = []
    for name, job in (jobs or {}).items():
        if job.get('result') in ('failure', 'cancelled'):
            found.append((f'job:{name}', f"**{JOBS.get(name, name)}** {job['result'].replace('failure', 'failed')}."))
    if data:
        for s in data['sources']:
            if s['status'] != 'ok':
                found.append((f"source:{s['id']}", f"**{s['label']}** (`{s['id']}`{', required' if s.get('required') else ''}) "
                              f"did not load: {s.get('error') or s['status']}. Its last good copy is from {s.get('last_success') or 'never'}."))
        if previous and previous.get('last_attempt'):
            gap = (datetime.fromisoformat(data['last_attempt']) - datetime.fromisoformat(previous['last_attempt'])).total_seconds() / 3600
            if gap > GAP_HOURS:
                found.append(('gap', f'The data was not refreshed for {gap:.0f} hours before this run '
                              f"(previous refresh {previous['last_attempt']}). GitHub skipped the scheduled runs."))
    return sorted(found)


def report(found, data):
    if not found:
        return None
    lines = [f'@{OWNER} the parking app needs attention:', ''] + ['- ' + text for _, text in found]
    if data:
        lines += ['', f"Latest refresh attempt: {data['last_attempt']}."]
    lines += [f"Run: {os.environ.get('RUN_URL', 'n/a')}", '', 'This issue closes automatically once a run is clean.']
    return '\n'.join(lines)


def call(method, path, body=None):
    request = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body else None,
                                     headers={'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'],
                                              'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read() or b'null')


def sync(found, data):
    body = report(found, data)
    open_issues = [i for i in call('GET', '/issues?state=open&per_page=100&creator=github-actions%5Bbot%5D')
                   if i['title'] == TITLE and 'pull_request' not in i]
    issue = open_issues[0] if open_issues else None
    if body is None:
        if issue:
            call('POST', f"/issues/{issue['number']}/comments", {'body': 'Everything works again.'})
            call('PATCH', f"/issues/{issue['number']}", {'state': 'closed', 'state_reason': 'completed'})
            return 'closed'
        return 'healthy'
    marker = '<!-- problems: ' + ','.join(key for key, _ in found) + ' -->'
    body += '\n\n' + marker
    if not issue:
        call('POST', '/issues', {'title': TITLE, 'body': body})
        return 'opened'
    if marker not in (issue.get('body') or ''):
        # A comment (with the mention) is what emails the owner about the change.
        call('POST', f"/issues/{issue['number']}/comments", {'body': 'The problems changed.\n\n' + body})
    call('PATCH', f"/issues/{issue['number']}", {'body': body})
    return 'updated'


def load(path):
    try:
        return json.loads(Path(path).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return None


if __name__ == '__main__':
    data = load('snapshot/games.json')
    found = problems(data, load('games.json'), json.loads(os.environ.get('NEEDS') or '{}'))
    print('Alert:', sync(found, data), [key for key, _ in found])
