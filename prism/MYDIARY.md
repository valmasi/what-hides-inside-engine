# Connect My Diary once on Windows

This is for the owner of @mydiary9184. It does not post or change existing videos. The daily process holds reviewed releases until Google grants upload and read access to this channel.

1. Use a machine with [Python 3.10+](https://www.python.org/downloads/windows/) and the [GitHub CLI](https://cli.github.com/). Sign in to GitHub with `gh auth login` as a repository admin if needed.
2. Use the YouTube-enabled Google Cloud project for your existing uploader. In [Google Auth Platform clients](https://console.cloud.google.com/auth/clients), use a Desktop app OAuth client for this project. Save its JSON locally as `client.json` in a private folder. Keep that file off GitHub and out of chat. The YouTube Data API v3 must be enabled. For a testing app, add the Google account as a test user. Testing tokens may require reauthorisation. Google may restrict public uploads for unaudited projects.
3. Use the download raw file button on [connect_diary.py](https://github.com/valmasi/what-hides-inside-engine/blob/main/prism/connect_diary.py) and save beside the JSON. Open PowerShell in that folder and run

```powershell
py .\connect_diary.py .\client.json
```

4. Choose **My Diary @mydiary9184** and approve read and upload access in the Google window. The script checks the channel ID and handle before sending the OAuth credentials over standard input to GitHub CLI. It sets only MYDIARY_OAUTH in the existing publish environment. People who can modify the publishing workflow could misuse those credentials. Never share them. The script does not read, replace or revoke the earlier channel's secret.
5. Look for the verified confirmation in PowerShell. The next reviewed daily release uses the new credential. If a release was held because access was missing, check the date and Studio for a duplicate before re-running it. An expired release stays unpublished.
