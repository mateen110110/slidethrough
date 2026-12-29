# SlideThrough — Instagram DMs in iMessage

Read Instagram DMs in one iMessage conversation. Reply to an individual message, send a Tapback, or pin a conversation while other chats are active.

**Experimental developer preview** · One owner · Self-hosted worker · Unofficial Instagram integration

SlideThrough uses a local Matrix server and Instagram bridge. Photon provides the iMessage line and processes forwarded content. You need your own accounts and a working bridge. This repository contains the application source and synthetic tests. It does not provision those services.

## What arrives on your phone

> 👥 [Weekend plans · Alex]<br>
> Should we take the early train?

> 💬 [Sam]<br>
> Coffee tomorrow?

Use **Reply** on Alex’s bubble to answer the group even after Sam’s message arrives. Standard Tapbacks target the selected bubble. Removing one does not undo it on Instagram. Group reaction notices include the sender. Shared posts and reels use links. Supported local photos and videos up to 12 MB can arrive as attachments. Voice notes and recognized disappearing content use notices when the bridge exposes the event.

New installations start in receive-only mode. Enable two-way messaging in the local dashboard after checking the destination with a test account. **A plain reply can change destination as soon as another live DM arrives.** The 30-minute window starts with the latest eligible inbound live message. Use an inline reply or lock for sensitive conversations. A reply without a reference from Photon is handled as plain text.

| Command | Effect |
| --- | --- |
| `/recent` | Show up to 15 known chats and their generated aliases |
| `/who` | Show the default destination |
| `@alias text` | Send to an existing chat |
| `/lock alias` and `/unlock` | Pin a chat or resume automatic routing |
| `/cancel` | Clear a pending confirmation |

## Set up locally

Use a trusted Mac or Linux machine with Python 3.13, Node 22.13+ and npm. The local stack was tested on Apple Silicon. Read [Security](SECURITY.md) first. Use a private directory, keep ports 8766, 18008 and 29330 free and run only one installation per account.

### 1. Install and test

```sh
sh install.sh
```

This creates a private virtual environment, installs pinned dependencies, checks TypeScript, runs synthetic tests and creates a blank private Photon configuration. Registry access is needed unless packages are cached.

### 2. Create the local bridge

Obtain a trusted **mautrix-instagram** executable for your operating system. For a source build follow the [upstream build instructions](https://docs.mau.fi/bridges/go/setup.html?bridge=instagram) using [mautrix-meta v0.2612.0](https://github.com/mautrix/meta/releases/tag/v0.2612.0) and `./build-ig.sh`. Pass the executable path below. This step runs that binary as your user.

```sh
.relay/venv/bin/python setup_live.py /absolute/path/to/mautrix-instagram
```

Setup generates new secrets, registers the local bridge, creates a non-admin Matrix user, checks both services and shuts them down. No social login is required. It refuses to overwrite existing state. To repeat the check with the services stopped, use `.relay/venv/bin/python setup_live.py --check`. Inspect private logs locally if configuration fails. Never post them publicly.

### 3. Configure your accounts

Use a dedicated [Photon](https://photon.codes/) project with exactly one user, the project owner. Authenticate with the project-local CLI installed in step 1.

```sh
photon/node_modules/.bin/photon login
photon/node_modules/.bin/photon spectrum users list --help
```

Edit `.relay/photon.env` privately. Enter the project ID, assigned iMessage line and your own phone number. Both phones require +1 and ten digits. The adapter checks these against the authenticated CLI before forwarding.

With the worker stopped, sign in interactively. If challenged, use the official Instagram app to review the attempt.

```sh
.relay/venv/bin/python setup_live.py --check --login
```

### 4. Start SlideThrough

```sh
.relay/venv/bin/python supervisor.py
```

Open [the local dashboard](http://127.0.0.1:8766/). Verify receive-only forwarding using a new, non-sensitive DM before enabling replies. Stop the foreground supervisor with Control-C. The initial cutoff excludes historical messages. Recovery depends on what the bridge retains.

## Scope and license

The local integration check does not test live Instagram or Photon delivery. Bridge schemas and login flows can change. This project is independent of Instagram, Apple and Photon.

[MIT license](LICENSE) · [Third-party inventory](THIRD_PARTY.md) · [Privacy and safe operation](SECURITY.md)

## Optional Mac app

After setup and login, stop any foreground supervisor with Control-C. To build a local app and enable automatic startup at login, run this once from the project folder.

```sh
.relay/venv/bin/python relay_control.py install
```

Open **SlideThrough.app** and choose **Start / Restart**. Allow up to 90 seconds for Instagram and Photon to reconnect. **Dashboard** opens the local controls. Keep the app in the project folder and drag it to the Dock for quick access. Closing the app leaves the service running. Restarting preserves the forwarding mode and may interrupt in-flight sends.

To stop the background service and remove login startup, run the following commands. Your local account data stays in place.

```sh
launchctl bootout "gui/$(id -u)/local.slidethrough.worker"
mv "$HOME/Library/LaunchAgents/local.slidethrough.worker.plist" .relay/
```
