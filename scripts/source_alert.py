"""Keep one GitHub issue open while any schedule source is failing.

GitHub emails the repository owner when the issue opens and when the list of
failing sources changes, and the issue closes itself once every source works.
The site itself is unaffected: this runs after publication and never blocks it.
"""
import json
import os
from pathlib import Path
import urllib.request

TITLE = 'Parking data: a schedule source is failing'
API = 'https://api.github.com/repos/' + os.environ.get('GITHUB_REPOSITORY', 'kibbutz-entrance/bloomfield-parking')


def report(data):
    """Return the issue text for failing sources, or None when all are healthy."""
    failing = [s for s in data['sources'] if s['status'] != 'ok']
    if not failing:
        return None
    lines = ['The parking site is still published. These sources did not load on the latest refresh, '
             'so their last good copy is used instead:', '']
    for s in failing:
        since = s.get('last_success') or 'never'
        lines.append(f"- **{s['label']}** (`{s['id']}`{', required' if s.get('required') else ''}): "
                     f"{s.get('error') or s['status']}. Last good copy: {since}.")
    lines += ['', f"Latest refresh attempt: {data['last_attempt']}.",
              'This issue closes automatically once every source loads again.']
    return '\n'.join(lines)


def signature(data):
    return sorted(s['id'] for s in data['sources'] if s['status'] != 'ok')


def call(method, path, body=None):
    request = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body else None,
                                     headers={'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'],
                                              'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read() or b'null')


def sync(data):
    body = report(data)
    marker = '<!-- failing: ' + ','.join(signature(data)) + ' -->'
    open_issues = [i for i in call('GET', '/issues?state=open&per_page=100&creator=github-actions%5Bbot%5D')
                   if i['title'] == TITLE and 'pull_request' not in i]
    issue = open_issues[0] if open_issues else None
    if body is None:
        if issue:
            call('POST', f"/issues/{issue['number']}/comments", {'body': 'All sources load again.'})
            call('PATCH', f"/issues/{issue['number']}", {'state': 'closed', 'state_reason': 'completed'})
            return 'closed'
        return 'healthy'
    body += '\n\n' + marker
    if not issue:
        call('POST', '/issues', {'title': TITLE, 'body': body})
        return 'opened'
    if marker not in (issue.get('body') or ''):
        call('POST', f"/issues/{issue['number']}/comments", {'body': 'The failing sources changed:\n\n' + body})
    call('PATCH', f"/issues/{issue['number']}", {'body': body})
    return 'updated'


if __name__ == '__main__':
    print('Source alert:', sync(json.loads(Path('games.json').read_text())))
