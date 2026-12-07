# Security Policy

## Protecting local data

This application handles OAuth credentials and downloaded course materials on the user's computer. Never include real `credentials.json` files, OAuth tokens, downloaded coursework, or personal Classroom information in an issue, pull request, screenshot, or diagnostic log.

The project has no backend service and the maintainer cannot access, recover, or revoke a user's credentials. Users control access through their own Google Cloud project and Google Account.

If credentials are accidentally published, remove them from Git history, delete or rotate the OAuth client in Google Cloud Console, and revoke the application's Google Account access immediately.

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting feature if it is enabled for the repository. Otherwise, contact the repository owner privately rather than opening a public issue containing exploit details or sensitive data.

Include the affected version, impact, reproduction steps using non-sensitive test data, and any suggested mitigation. Do not test against accounts, courses, or files you do not own or have permission to access.
