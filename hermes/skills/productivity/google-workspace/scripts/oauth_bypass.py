#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OAuth + Drive upload driven directly through google_auth_oauthlib.

Use when scripts/setup.py refuses to run ("Run this script in the Hermes environment") and the
hermes-agent source is not importable from this filesystem, so the PYTHONPATH workaround is not
available. Writes the token where google_api.py already looks: ~/.hermes/google_token.json.

    python3 oauth_bypass.py url                     # print consent URL, save PKCE verifier
    python3 oauth_bypass.py code '<url or code>'    # exchange -> ~/.hermes/google_token.json
    python3 oauth_bypass.py check                   # load + refresh the stored token
    python3 oauth_bypass.py doc FILE.docx --title "..."   # upload as native Google Doc, print link

Rules that matter:
  * The scope list below must match what you use later; ask only for what the job needs.
  * Flow autogenerates a PKCE challenge — the VERIFIER must be persisted between the `url` and
    `code` steps, otherwise a fresh process cannot exchange the code.
  * Client must be a Desktop-app OAuth client (Web clients break on http://localhost:1).
"""
import json
import os
import sys
from urllib.parse import urlparse, parse_qs

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow

HOME = os.path.expanduser('~/.hermes')
SECRET = os.path.join(HOME, 'google_client_secret.json')
TOKEN = os.path.join(HOME, 'google_token.json')
PENDING = os.path.join(HOME, 'g_pending.json')
REDIRECT = 'http://localhost:1'
SCOPES = ['https://www.googleapis.com/auth/drive.file',
          'https://www.googleapis.com/auth/documents']


def new_flow():
    return Flow.from_client_secrets_file(SECRET, scopes=SCOPES, redirect_uri=REDIRECT)


def cmd_url():
    flow = new_flow()
    url, state = flow.authorization_url(access_type='offline', prompt='consent',
                                        include_granted_scopes='true')
    with open(PENDING, 'w') as f:
        json.dump({'code_verifier': flow.code_verifier, 'state': state}, f)
    print(url)


def cmd_code(raw):
    code = raw.strip()
    if code.startswith('http'):
        code = parse_qs(urlparse(code).query).get('code', [''])[0]
    verifier = None
    if os.path.exists(PENDING):
        verifier = json.load(open(PENDING)).get('code_verifier')
    flow = new_flow()
    flow.fetch_token(code=code, code_verifier=verifier)
    with open(TOKEN, 'w') as f:
        f.write(flow.credentials.to_json())
    print('SAVED', TOKEN)


def creds():
    c = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if c.expired and c.refresh_token:
        c.refresh(Request())
        with open(TOKEN, 'w') as f:
            f.write(c.to_json())
    return c


def cmd_check():
    c = creds()
    print('OK', c.valid, c.scopes)


def cmd_doc(path, title):
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    svc = build('drive', 'v3', credentials=creds(), cache_discovery=False)
    media = MediaFileUpload(
        path,
        mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        resumable=False)
    f = svc.files().create(
        body={'name': title or os.path.basename(path),
              'mimeType': 'application/vnd.google-apps.document'},
        media_body=media, fields='id,name,mimeType,webViewLink').execute()
    print('ID', f['id'])
    print('LINK', f['webViewLink'])


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        sys.exit(1)
    if a[0] == 'url':
        cmd_url()
    elif a[0] == 'code':
        cmd_code(a[1])
    elif a[0] == 'check':
        cmd_check()
    elif a[0] == 'doc':
        title = None
        if '--title' in a:
            title = a[a.index('--title') + 1]
        cmd_doc(a[1], title)
    else:
        print(__doc__)
        sys.exit(1)
