# Google Classroom Downloader

Download your accessible Google Classroom materials into tidy local folders with a friendly command-line interface.

The purpose of this tool is to speed up the process of downloading course files from Google Classroom. Instead of opening every post and downloading every attachment individually, you can select your courses once and let the application collect the accessible files for you. It reduces repetitive manual work; your actual network speed still depends on Google and your internet connection.

> **Your data stays yours.** Each user creates and uses their own Google OAuth credentials. The application connects directly from your computer to Google, saves files only on your computer, and has no analytics, telemetry, external server, or maintainer-operated account. Your credentials, tokens, and downloaded coursework are ignored by Git and are never sent to this project's maintainer.

This is an independent community project and is not affiliated with or endorsed by Google.

## Features

- Interactive selection of one, several, or all enrolled courses
- Published materials, assignments, and announcements
- PDFs, Office documents, images, archives, audio, video, and other accessible Drive files
- Google Docs → DOCX, Slides → PPTX, Sheets → XLSX, and Drawings → PDF
- Folders organized by course and Classroom topic
- Separate indexes for external and YouTube links
- Incremental downloads that skip unchanged Drive file IDs
- Progress display, retry handling, and clear failure summaries
- Read-only access that respects every Classroom and Drive restriction

## Platform support

Google Classroom Downloader supports **macOS and Windows**. The Python application itself is cross-platform. Earlier versions mentioned only macOS because they provided Unix shell launchers and did not fully sanitize Windows-reserved filenames; Command Prompt launchers and Windows-safe path handling are now included. Windows users do not need PowerShell.

## Before you begin

You need:

- macOS or Windows and Python 3.10 or newer
- A Google account enrolled in Google Classroom
- Permission to create a Google Cloud project, or help from your university administrator

If Python is missing or too old, download it from [python.org](https://www.python.org/downloads/). On Windows, select **Add Python to PATH** during installation.

## Quick start

### 1. Download and install

The easiest option does not require Git:

1. On GitHub, click **Code → Download ZIP**.
2. Extract the ZIP.
3. Open a terminal in the extracted folder.

**macOS:** In Finder, right-click the folder background and choose **Services → New Terminal at Folder**. Then run:

```bash
./setup.sh
```

If macOS says the script cannot be opened, run `chmod +x setup.sh run.sh` once and try again.

**Windows with Command Prompt:** In File Explorer, open the extracted folder, click the address bar, type `cmd`, and press Enter. Then run:

```bat
setup.bat
```

**Windows with VS Code:** Open the extracted folder using **File → Open Folder**. Choose **Terminal → New Terminal**. If the terminal is not Command Prompt, use the arrow beside the `+` button, choose **Select Default Profile → Command Prompt**, and open a new terminal. Run `setup.bat` there.

Developers can instead clone the repository and run the same command from the cloned folder.

The script creates an isolated `.venv` and installs everything the application needs. It does not access Google Classroom.

### 2. Create your private Google credentials

Google requires every user to create their own OAuth Desktop client. Do not use or share somebody else's credentials.

1. Open the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a project, such as **Classroom Downloader**, and select it.
3. Open **APIs & Services → Library** and enable:
   - **Google Classroom API**
   - **Google Drive API**
4. Open **Google Auth Platform → Branding**. Click **Get Started** if needed, then enter an app name, support email, and contact email.
5. Open **Audience**:
   - Choose **Internal** only if the project belongs to your university's Google Workspace organization and the university permits it.
   - Otherwise choose **External**, leave the app in testing, and add your Classroom account under **Test users**.
6. Open **Data Access** and add these read-only scopes:

   ```text
   https://www.googleapis.com/auth/classroom.courses.readonly
   https://www.googleapis.com/auth/classroom.coursework.me.readonly
   https://www.googleapis.com/auth/classroom.courseworkmaterials.readonly
   https://www.googleapis.com/auth/classroom.announcements.readonly
   https://www.googleapis.com/auth/classroom.topics.readonly
   https://www.googleapis.com/auth/drive.readonly
   ```

7. Open **Clients → Create Client**, choose **Desktop app**, and create it.
8. Download the JSON file, rename it exactly `credentials.json`, and put it in this repository's top-level folder beside the run scripts.

Google's official [Classroom Python quickstart](https://developers.google.com/workspace/classroom/quickstart/python) covers the same Cloud and Desktop OAuth setup.

### 3. Run the downloader

**macOS:**

```bash
./run.sh
```

**Windows:**

```bat
run.bat
```

The first run opens Google in your browser:

1. Sign in with the account enrolled in Classroom.
2. Review and approve the read-only permissions.
3. Return to Terminal.
4. Select courses with `1`, `1,3`, `2-5`, or `all`.

Files are saved under the local `downloads/` folder by default:

```text
downloads/
└── Design and Analysis of Algorithms 🙏/
    ├── Week 1/
    │   ├── Lecture slides.pptx
    │   └── Reading.pdf
    ├── General/
    │   └── Syllabus.docx
    └── _links/
        ├── external_links.md
        └── youtube_links.md
```

Run the same platform command again later to download only new or changed files.

## Privacy and security

- `credentials.json`, OAuth tokens, `.venv/`, and `downloads/` are excluded by `.gitignore`.
- The OAuth token is stored outside the repository in the operating system's private application-data directory. On macOS this is normally `~/Library/Application Support/Classroom Downloader/token.json`; Windows uses the current user's local application-data folder.
- The requested OAuth scopes are read-only. The application cannot edit or delete Classroom or Drive data.
- Files whose owner disabled downloading, or files your account cannot access, are reported and skipped.
- The application does not acknowledge Google's abusive-file warning and never attempts to bypass access controls.
- Downloaded coursework may be private, copyrighted, or contain personal information. Do not commit or redistribute it without permission.

Before publishing a fork, run `git status --ignored` and confirm that your credentials, token, and downloads appear only under **Ignored files**.

## Useful commands

On macOS, pass normal options after `./run.sh`:

```bash
# List courses without downloading
./run.sh --list-courses

# Download every listed course
./run.sh --all

# Download selected course IDs without an interactive prompt
./run.sh --course 123456789 --course 987654321

# Choose another output directory
./run.sh --output ~/Documents/Classroom

# Show every option
./run.sh --help
```

On Windows Command Prompt or in VS Code's Command Prompt terminal, use:

```bat
run.bat --list-courses
run.bat --all
run.bat --output "%USERPROFILE%\Documents\Classroom"
```

Advanced macOS users can activate the environment and call the installed command directly:

```bash
source .venv/bin/activate
classroom-downloader
```

On Windows Command Prompt, the equivalent commands are:

```bat
.venv\Scripts\activate.bat
classroom-downloader
```

## Updating

After pulling a new version, rerun your platform's setup script and then start normally. On macOS:

```bash
git pull
./setup.sh
./run.sh
```

On Windows:

```bat
git pull
setup.bat
run.bat
```

Your credentials, token, existing downloads, and incremental-download manifest remain local.

## Troubleshooting

- **`credentials.json` is missing:** download a **Desktop app** OAuth client and place it beside the run scripts. A web-app client will not work.
- **App blocked or `access_denied`:** ensure your account is listed as a test user. Your university administrator may need to allow third-party OAuth or the requested scopes.
- **API disabled:** enable both Classroom API and Drive API in the project that created your `credentials.json`, then wait a few minutes.
- **Courses are missing:** authorize the student account enrolled in those courses.
- **Changed scopes or wrong account:** revoke the app under your Google Account's third-party access page, remove the locally stored token, and run again.
- **403/404 for one file:** the teacher may not have shared it with your account, or its owner may have disabled downloading.
- **Interrupted download:** run the application again. Finished files are skipped, and incomplete `.part` files are not treated as complete.
- **Large Google Workspace export fails:** Google's standard Drive export endpoint has an export-size limit. Uploaded binary files are streamed in chunks.
- **Windows reports a path is too long:** choose a shorter output location, for example `run.bat --output C:\Classroom`.

Google explains Drive permission checks and export behavior in its [download and export guide](https://developers.google.com/workspace/drive/api/guides/manage-downloads).

## Development

Install development dependencies and run the offline test suite:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 -m pytest
```

Production code never uses mock course data. Tests use isolated fake API objects and do not contact Google or require live credentials. See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidance and [SECURITY.md](SECURITY.md) for reporting security issues.

Windows developers can use:

```bat
setup.bat
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest
```
