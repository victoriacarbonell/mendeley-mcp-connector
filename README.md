<h1 align="center">
  <img src="docs/assets/banner.svg" alt="mendeley-mcp-connector: your Mendeley library, in Claude and other AI apps" width="100%">
</h1>

<p align="center">
  <a href="https://github.com/victoriacarbonell/mendeley-mcp-connector/actions/workflows/ci.yml"><img src="https://github.com/victoriacarbonell/mendeley-mcp-connector/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-3776AB" alt="Python 3.11 or newer">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-PolyForm%20Strict-F472B6" alt="License: PolyForm Strict 1.0.0"></a>
</p>

> **Ready to use.** Every tool has been tested with Claude Desktop on Windows with real
> Mendeley libraries. macOS and Linux pass the automated tests but have not yet been
> tried with a real account: if you use it there, feedback is very welcome. Bug reports
> and ideas go in [issues](https://github.com/victoriacarbonell/mendeley-mcp-connector/issues).

An [MCP](https://modelcontextprotocol.io) server that lets Claude (or any MCP client) work
with **your own** Mendeley reference library: search it, add references by DOI or by hand,
organise them in folders, attach PDFs and export BibTeX.

Each person uses an API application that **they** register with **their own** Mendeley
account. The project ships no shared credentials, and nothing leaves your computer except
the requests to Mendeley and what your MCP client sends to its model.

> **Unofficial project.** This project is not affiliated with, endorsed by or sponsored by
> Mendeley or Elsevier. "Mendeley" is used only to describe what the software connects to.

## Contents

- [What it can do](#what-it-can-do)
- [Requirements](#requirements)
- [1. Register your Mendeley app](#1-register-your-mendeley-app)
- [2. Install](#2-install)
- [3. Log in](#3-log-in)
- [4. Configure Claude Desktop](#4-configure-claude-desktop)
- [Tools](#tools)
- [Command-line reference](#command-line-reference)
- [Security and privacy](#security-and-privacy)
- [Known limitations](#known-limitations)
- [Development](#development)
- [Status](#status)
- [License](#license)

## What it can do

- **Search** your library by words, title, author, year range or DOI (ignoring case and
  accents).
- **Add references by DOI** using the Mendeley catalog, refusing duplicates.
- **Add references by hand** for laws, bills, court cases, reports, web pages and anything
  without a DOI.
- **Folders**: list, create (without duplicates), file documents, list contents.
- **Attach a local PDF** to a document, without uploading the same file twice.
- **Export BibTeX** for a folder or a selection, optionally to a new `.bib` file.

**Nothing can be deleted.** There are no delete, remove or trash tools, and every tool is
marked as non-destructive for the MCP client.

## Requirements

- Python **3.11 or newer**.
- A Mendeley account.
- An AI app that supports **local MCP servers**. The instructions below use
  **Claude Desktop**, the client it has been tested with; see
  [Other MCP clients](#other-mcp-clients) for the rest.

## 1. Register your Mendeley app

The connector talks to Mendeley through an "app" registered on the Mendeley Developer
Portal. You register your own, once, with your own Mendeley account: this gives you an
**application ID** and a **secret** that only you use. It takes two minutes and is free.
Do not share your app with other people; each user registers their own.

1. Go to <https://dev.mendeley.com/myapps.html> and sign in with the same account you use
   in Mendeley (Mendeley uses your Elsevier account).
2. Choose **Register a new app** and fill in:
   - **Application name**: anything you like, e.g. `My MCP connector`. Avoid using
     "Mendeley" or Elsevier trademarks in the name.
   - **Description**: e.g. `Personal MCP server for my own library`.
   - **Redirect URL**: exactly `http://localhost:8585/callback`. This is the address on
     your own computer where the browser returns after you log in; nothing is published
     on the internet.
3. Accept the terms, click **Generate secret** and submit the form.
4. Copy the **application ID** (a number) and the **secret** somewhere safe. You will
   paste them once, in [step 3](#3-log-in). Your app then appears under **My Apps**,
   where you can edit the redirect URL or generate a new secret later.

> **Keep the secret secret.** Store it in a password manager. Never put it in a file inside
> a repository, in a screenshot or in a chat. If it leaks, generate a new one on the same
> page.

If port 8585 is taken on your computer, register a different redirect URL (for example
`http://localhost:8686/callback`) and pass it at login with `--redirect-uri`. It must match
the registered URL character for character.

## 2. Install

### Before you start: Python and pipx

You need Python 3.11 or newer and [pipx](https://pipx.pypa.io), a tool that installs
Python programs in their own environment. If you already have both, skip this part.

**Windows**

1. Download Python from <https://www.python.org/downloads/> and run the installer. On the
   first screen, tick **Add python.exe to PATH**.
2. Open a new PowerShell window and run:

   ```powershell
   py --version              # should print Python 3.11 or newer
   py -m pip install --user pipx
   py -m pipx ensurepath
   ```

**macOS** (with [Homebrew](https://brew.sh)):

```bash
brew install python pipx
pipx ensurepath
```

**Linux** (Debian 12+, Ubuntu 23.04+; other distributions have a similar package):

```bash
sudo apt install pipx
pipx ensurepath
```

Then **close the terminal and open a new one**, so it finds the `pipx` command.
`pipx --version` should now print a version number.

### Install the connector

The package is distributed only through GitHub, not PyPI. Install the latest release
(v0.1.1) with pipx:

```bash
pipx install https://github.com/victoriacarbonell/mendeley-mcp-connector/archive/refs/tags/v0.1.1.zip
```

If you have [Git](https://git-scm.com) installed, this works too:

```bash
pipx install git+https://github.com/victoriacarbonell/mendeley-mcp-connector@v0.1.1
```

Or from a clone, in a virtual environment:

```bash
git clone --branch v0.1.1 https://github.com/victoriacarbonell/mendeley-mcp-connector
cd mendeley-mcp-connector
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install .
```

Check that it works:

```bash
mendeley-mcp-connector --version
```

## 3. Log in

```bash
mendeley-mcp-connector auth login
```

1. Paste your **application ID** when asked.
2. Paste your **secret** (the input is hidden).
3. Your browser opens the Mendeley login page. Sign in and allow access.
4. The browser shows a confirmation and the terminal prints `Connected`.

Credentials are stored in your system keyring (Windows Credential Manager, macOS Keychain,
or Secret Service on Linux). Access tokens last one hour and are refreshed automatically,
so you only log in once.

Then run the read-only checks:

```bash
mendeley-mcp-connector auth status
mendeley-mcp-connector doctor
```

`doctor` reports which API features work for your account. It never changes anything
and prints no personal data.

## 4. Configure Claude Desktop

1. Find the full path of the program:
   - Windows (PowerShell): `(Get-Command mendeley-mcp-connector).Source`
   - macOS/Linux: `which mendeley-mcp-connector`
2. In Claude Desktop, open **Settings → Developer → Edit Config**. This opens
   `claude_desktop_config.json`:
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
3. Add the server, using your own path:

   ```json
   {
     "mcpServers": {
       "mendeley": {
         "command": "C:\\Users\\YOUR_USER\\.local\\bin\\mendeley-mcp-connector.exe",
         "args": ["serve"]
       }
     }
   }
   ```

   On Windows, write every `\` in the path as `\\`. If the file already has other
   servers, add only the `"mendeley"` entry inside `mcpServers`.
4. Quit Claude Desktop completely (also from the system tray or menu bar) and open it
   again. The Mendeley tools appear in the tools menu.

No credentials go in this file: the server reads them from the keyring.

### Other MCP clients

MCP is an open standard, so the connector also works with other AI apps that can run
**local (stdio) MCP servers**, such as VS Code with GitHub Copilot, Cursor, LM Studio or
Gemini CLI. Each app has its own settings file, but they all need the same two things:

- **Command**: the full path from step 1 above.
- **Arguments**: `serve`

Apps that only connect to remote MCP servers over the internet cannot use it, because the
connector runs on your computer. Only Claude Desktop has been tested so far; reports from
other clients are welcome.

**To update the connector**, check the [releases](https://github.com/victoriacarbonell/mendeley-mcp-connector/releases)
and the [changelog](CHANGELOG.md), then run the `pipx install` command again with
`--force` and the new version number, for example
`pipx install --force https://github.com/victoriacarbonell/mendeley-mcp-connector/archive/refs/tags/v0.1.1.zip`
(or `git fetch --tags`, `git checkout` the new tag and `pip install .` in a clone). Then
quit Claude Desktop completely, open it again and start a **new conversation**: existing
conversations may keep the previous tool definitions.

To try unreleased changes, install from `main` instead:
`pipx install --force https://github.com/victoriacarbonell/mendeley-mcp-connector/archive/refs/heads/main.zip`

## Tools

Ask in plain language; Claude picks the tool. IDs come from earlier results, so you never
need to type them.

| Tool | What it does | Changes data? |
|---|---|---|
| `search_library` | Search your library by words, title, author, year, year range or DOI. | No |
| `get_document` | All stored details of one document, including attached files. | No |
| `add_document_by_doi` | Add a reference from the Mendeley catalog by DOI. Optional folder and document type. | Adds |
| `add_document_manual` | Add a reference from metadata typed by hand. | Adds |
| `list_folders` | List folders with their IDs and parents. | No |
| `create_folder` | Create a folder or subfolder; returns the existing one if the name is taken. | Adds |
| `add_to_folder` | File documents into a folder; skips those already in it. | Adds |
| `list_folder_documents` | List the documents in a folder. | No |
| `attach_pdf` | Upload a local PDF to a document; skips it if already attached. | Adds |
| `export_bibtex` | BibTeX for a folder or selected documents, returned or written to a new `.bib` file. | Writes a new local file only if asked |

### Examples

**Search**

> What do I have by Hinton between 2010 and 2016?

> Find the papers in my library about "transformer attention".

**Add by DOI**

> Add 10.1038/nature14539 to my Mendeley, in a folder called "Deep learning".

If a document with that DOI is already in your library, nothing is added and Claude is
told so. Pasting `https://doi.org/...` or `doi:...` also works.

**Add by hand**

> Add this law to Mendeley: "Example Act 12/2024 on fictional matters", published in the
> Official Gazette, 2024, issued by the Parliament of Exampleland.

Supported types: `journal`, `book`, `generic`, `book_section`, `conference_proceedings`,
`working_paper`, `report`, `web_page`, `thesis`, `magazine_article`, `statute`, `patent`,
`newspaper_article`, `computer_program`, `hearing`, `television_broadcast`,
`encyclopedia_article`, `case`, `film`, `bill`.

By default a document is refused if one with the same DOI, or the same title and year,
already exists. Claude can override this only by setting `allow_duplicate`, and the tool
description tells it to ask you first.

**Folders**

> Create a folder "Chapter 2" and put my 2023 papers on housing policy in it.

Filing a document in a folder never removes it from the library or from other folders.

**PDFs**

> Attach C:\Users\me\Downloads\paper.pdf to the Nature deep learning paper.

The file must be a real PDF (checked by its header) of at most 100 MB, on the computer
where the server runs. Only attach PDFs you have the right to store.

**BibTeX**

> Export the "Deep learning" folder as BibTeX to C:\Users\me\Documents\thesis.bib

> Export my "Thesis" folder, including all its subfolders, to C:\Users\me\Documents\thesis.bib

As in Mendeley, a folder's documents do not include those in its subfolders. Ask for
subfolders explicitly (`include_subfolders`) and each document is exported once, even if
it is filed in several of them.

The file must end in `.bib` and must not exist yet: existing files are never overwritten.
If there is nothing to export, no file is written and Claude is told why. Without a path,
the BibTeX is returned in the chat.

## Command-line reference

```text
mendeley-mcp-connector serve          Run the MCP server over stdio (used by your MCP client)
mendeley-mcp-connector auth login     Connect your Mendeley account
      --client-id ID                    Application ID (otherwise asked)
      --redirect-uri URL                Registered redirect URL (default http://localhost:8585/callback)
      --no-browser                      Print the login URL instead of opening the browser
mendeley-mcp-connector auth status    Show whether you are connected
mendeley-mcp-connector auth logout    Delete the stored credentials from this computer
mendeley-mcp-connector doctor         Read-only checks of which API features work
mendeley-mcp-connector --verbose ...  Debug logging (to stderr)
```

Optional environment variables:

| Variable | Purpose |
|---|---|
| `MENDELEY_CLIENT_ID` | Application ID for `auth login` |
| `MENDELEY_CLIENT_SECRET` | Secret for `auth login`. Prefer typing it at the prompt, which keeps it out of shell history. |
| `MENDELEY_REDIRECT_URI` | Redirect URL for `auth login` |
| `MENDELEY_MCP_TOKEN_BACKEND` | `auto` (default), `keyring` or `file` |
| `MENDELEY_MCP_CONFIG_DIR` | Override the configuration directory |

## Security and privacy

- **Your own app, your own credentials.** The repository contains no application ID,
  secret or token.
- **Keyring storage.** The secret, access token and refresh token are stored in the system
  keyring. Only non-secret settings (application ID, redirect URL, expiry time) go in
  `config.json` in the configuration directory:
  - Windows: `%APPDATA%\mendeley-mcp-connector`
  - macOS: `~/Library/Application Support/mendeley-mcp-connector`
  - Linux: `~/.config/mendeley-mcp-connector`
- **Fallback file.** If no keyring is available, secrets go in `secrets.json` in the same
  directory, written with owner-only permissions on macOS and Linux. On Windows the file
  relies on your user profile's permissions.
- **Login checks.** The login listens only on `127.0.0.1` and checks the OAuth `state`
  value to reject forged callbacks.
- **Credentials stay with Mendeley.** The client refuses to send them to any URL outside
  `https://api.mendeley.com`.
- **Logging out.** `auth logout` deletes everything stored locally. To revoke access
  completely, also regenerate the secret at <https://dev.mendeley.com/myapps.html>.
- **What the model sees.** The metadata returned by the tools (titles, authors, abstracts,
  folder names) is sent to your MCP client and its model, under that provider's terms. PDF
  contents are never read or sent to the model.
- **Reporting a problem.** If you find a vulnerability, report it in private, as the
  [security policy](SECURITY.md) explains, not in a public issue.

## Known limitations

- **Unofficial.** It uses the public Mendeley API, which Mendeley may change or restrict
  without notice. If something stops working, run `doctor` first.
- **Terms of use.** You are responsible for using it within the
  [Mendeley Terms of Use](https://www.mendeley.com/terms/) and Elsevier's terms. This tool
  is meant for personal research use of your own library, not for bulk or automated
  harvesting.
- **PDF rights.** Only upload files you are allowed to store.
- **No edits, no deletions.** Documents can be added, filed and exported, but not edited,
  removed from folders or deleted. Do that in Mendeley itself.
- **Search runs locally.** The `/documents` endpoint ignores its `doi` filter (confirmed
  with `doctor`), and the behaviour of the search endpoint is not documented in enough
  detail. So each search downloads your library's metadata, 500 documents per request,
  and filters it on your computer. This is reliable but slower for very large libraries.
- **Document types from the catalog.** The catalog reports some journal articles as
  `generic`. Records with a journal name are saved as `journal`, and Claude is told when
  that happens. You can also give the type explicitly.
- **One account per computer.** Logging in again replaces the stored account.
- **stdio only.** The server runs locally for desktop clients. The code is organised so
  that an HTTP transport can be added later, but there is none yet.
- **Duplicate PDF detection is by name and size.** Mendeley's `filehash` is not a hash of
  the file content, so it cannot be compared, and Mendeley rewrites names on upload
  (`my-paper.pdf` becomes `my_paper.pdf`). The check therefore ignores case, accents and
  punctuation in names. A renamed copy of an attached PDF is not detected locally;
  Mendeley then usually refuses the upload, and the tool says so.

## Development

```bash
pip install -e ".[dev]"
pytest            # all HTTP is mocked with respx; tests never contact Mendeley
ruff check .
ruff format --check .
mypy
```

CI runs lint, type checks and tests on Windows and Linux with Python 3.11 and 3.13, and on
macOS with Python 3.13. Changes that only touch documentation do not trigger it.
CodeQL scans the code, and Dependabot watches the dependencies for known vulnerabilities.
Tests use only invented data. Please keep it that way, and never commit credentials.

Project layout:

```text
src/mendeley_mcp_connector/
  auth/        OAuth login and token storage
  api/         HTTP client: refresh, retries, pagination
  services/    Library logic (documents, folders, PDFs, BibTeX)
  tools.py     MCP tool definitions
  server.py    MCP server factory
  transports/  stdio (an HTTP transport can be added here)
  cli.py       Command-line interface
  doctor.py    Read-only API checks
```

## Status

- [x] OAuth 2.0 login with keyring storage and automatic refresh
- [x] HTTP client with rate-limit retries and pagination
- [x] `doctor` command
- [x] Library tools (no deletion)
- [x] Tested with Claude Desktop on Windows with two real libraries: all 10 tools listed
      under [Tools](#tools), including duplicate refusals, subfolders, PDF upload and
      BibTeX export without overwriting
- [ ] Tested with a real account on macOS and Linux (CI only so far)

There are no plans to publish it on PyPI: releases are available only on GitHub.

See the [changelog](CHANGELOG.md) for what changed in each release.

## License

Copyright © 2026 Victoria Carbonell Sánchez.

This project is **source-available** under the
[PolyForm Strict License 1.0.0](LICENSE). In short (the [license text](LICENSE) is what
counts):

- **You may** read the code and run it, unmodified, for a noncommercial purpose, such as
  your own installation with your own Mendeley app for your own library.
- **You may not** sell it or use it commercially, share or distribute copies of it, or
  modify it or publish works based on it.

GitHub's terms let anyone view this public repository and fork it on GitHub; the
license grants nothing beyond that. It is not an open-source license. To ask for any
other use, [open an issue](https://github.com/victoriacarbonell/mendeley-mcp-connector/issues).

Version 0.1.0 was released under the PolyForm Noncommercial License 1.0.0, which still
applies to copies of that version.
