# <img src="assets/youce.webp" width="36" alt=""> 游册 · Youce

[简体中文](README.md) · [Library API](#library-api) · [All releases](https://github.com/kalenty/novel-reader-packages/releases) · [CNB mirror](https://cnb.cool/7abb8ef3/youce-packages)

Read TXT and EPUB books in your browser with a library stored on your device. Select a missed heading to create a chapter, jump within a chapter or the whole book, and choose whether to show EPUB illustrations.

<p align="center"><img src="assets/library.png" width="24%" alt="书架 · Library"> <img src="assets/reading.png" width="24%" alt="正文 · Reading"> <img src="assets/progress.png" width="24%" alt="进度 · Progress"> <img src="assets/layout.png" width="24%" alt="排版 · Layout"></p>

## Desktop downloads

<!-- downloads:start -->

**[0.19.0-rc14 · Preview](https://github.com/kalenty/novel-reader-packages/releases/tag/testing-0.19.0-rc14-a19db0d57e39)**

| Platform | Download | Start |
| --- | --- | --- |
| Windows x64 | [youce-windows-amd64.zip](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc14-a19db0d57e39/youce-windows-amd64.zip) | `Youce.cmd` |
| Linux x64 | [youce-linux-amd64.tar.gz](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc14-a19db0d57e39/youce-linux-amd64.tar.gz) | `./youce` |
| Linux ARM64 | [youce-linux-arm64.tar.gz](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc14-a19db0d57e39/youce-linux-arm64.tar.gz) | `./youce` |

[SHA256SUMS](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc14-a19db0d57e39/SHA256SUMS) · [SHA256SUMS.asc](https://github.com/kalenty/novel-reader-packages/releases/download/testing-0.19.0-rc14-a19db0d57e39/SHA256SUMS.asc)

<!-- downloads:end -->

**Windows x64** — Extract the entire ZIP and double-click `Youce.cmd`. Keep the console open. Your library lives in `%LOCALAPPDATA%\Youce\data`. This preview has no Windows Authenticode signature.

**Windows x64 · Scoop**

```powershell
scoop bucket add youce https://github.com/kalenty/novel-reader-packages
scoop install youce/youce
youce
```

Run `youce` to start. Stop the server and back up your library before running `scoop update youce`. Do not run the ZIP and Scoop copies at the same time. They share a library.

**Linux x64 and ARM64** — In an empty folder, run the following commands. Replace `amd64` with `arm64` on ARM64. Builds are tested on Ubuntu 24.04 and require a compatible glibc.

```sh
tar -xzf youce-linux-amd64.tar.gz
./youce
```

Linux stores your library in `$XDG_DATA_HOME/youce` or `~/.local/share/youce` by default.

Open [your local library](http://127.0.0.1:8080/?lang=en) and create an administrator account on first use. English interface coverage is partial.

### Updates and rollback

Starting with 0.19.0-rc5, local administrators using a portable launcher can install signed updates in Settings → Version and changelog. The new version takes effect the next time you start the launcher manually. Scoop installations stay managed by Scoop.

Press **Ctrl+C**, back up the entire data directory and keep the old version. Extract the new version into a separate folder and use the same launcher to reopen your library. Running the executable directly may select a different data directory. To roll back, stop the server and restore the backup matching the previous version.

### Verify downloads

Download both checksum files from the same release and the [public key](https://kalenty.github.io/novel-reader-packages/novel-reader.gpg). Check the primary fingerprint against `4A5257DA36C1DD201DD5725A7D02DF8EE817027D` before importing.

```sh
gpg --show-keys --fingerprint novel-reader.gpg
gpg --import novel-reader.gpg
gpg --verify SHA256SUMS.asc SHA256SUMS
```

In PowerShell compare `Get-FileHash .\youce-windows-amd64.zip -Algorithm SHA256` with the matching entry. On Linux run `sha256sum --ignore-missing -c SHA256SUMS`. Stop if verification fails.

## Termux on Android ARM64

On 0.19.0-rc5 or newer, a local administrator can select Settings → Version and changelog → Update and restart. Finish edits and imports first. Keep Termux open while the updater checks the signed package, stops the server, backs up your library, installs and restarts. Refresh the page after reconnection. If interrupted, check `novel-reader status` and `~/.local/share/novel-reader-installer/update.log`. For initial installation or older versions use the command below.

Run this command to install or update from the signed repository.

```sh
(command -v curl >/dev/null || pkg install -y curl) && curl -fsSL https://raw.githubusercontent.com/kalenty/novel-reader-packages/bdaebda381cc96b083d5e9453f5dba9ba9e5df1f/install.sh | bash
```

The installer verifies the repository key, uses testing by default, preserves an existing channel and starts the server. It keeps the two most recent installer backups in `~/.local/share/novel-reader-installer/`. Full device upgrade and rollback acceptance is pending.

<!-- library-api:start -->
## Library API

Create a token per agent in **Settings → Library access tokens**. Each token is read-only by default and limited to its account. It is shown once and can be revoked in Settings. Inject `YOUCE_TOKEN` from a secret manager. Keep it out of URLs, code and logs. Use HTTPS across devices.

This Bash example queries the local library with `Authorization: Bearer <token>`. No cookies are required.

```bash
youce_api() {
  printf 'Authorization: Bearer %s\n' "${YOUCE_TOKEN:?Set YOUCE_TOKEN}" |
    curl -fsS -H @- "http://127.0.0.1:8080/api/$1" "${@:2}"
}
youce_api 'books?page=1'
youce_api books -G --data-urlencode 'tag=Travel'
```

| Action | Endpoint under `/api/` | Input or result |
| --- | --- | --- |
| Search | `GET books` | Search with `q` and optional `field` of `title`, `author` or `tag`. Returns `books`, `total` and `page`, starting at page 1 with 24 books per page |
| Details | `GET books/{id}` | Includes title, author, tag names in `tags` and `version` |
| Read | `GET books/{id}/chapters`, `GET books/{id}/chapter/{chapterId}` | Get chapter IDs, then fetch paragraphs by chapter ID |
| Import | `POST books` | Send one TXT or EPUB up to 50 MiB as multipart field `file`. Use the returned `job` to poll `GET jobs?id={job}`. In the result array, `book` is the book ID when `status=done` |
| Update | `PATCH books/{id}` | JSON such as `{"title":"Example","author":"Example author"}`. Omit `tags` to keep existing tags |
| Edit text | `POST books/{id}/edit` | JSON such as `{"op":"save-paragraph","version":1,"chapter":"chapter-id","paragraph":"paragraph-id","text":"Example"}`. Use the latest version and IDs |
| Delete | `DELETE books/{id}` | Deletes the entire book. Check the ID and title first |

Imports and edits require **Allow imports and edits**. Deletion separately requires **Allow book deletion**.

**Tags on one book** · Repeat `tag` for exact matches. All must match by default. Use `match=any` for alternatives. Read the book first, add, rename or remove names locally, then PATCH the **entire array**, e.g. `{"tags":["Travel","Essays"]}`. Sending `{"tags":[]}` clears that book’s tags. Avoid concurrent edits and read back the result.

**Account tag catalog (rc10 and later)** · All tokens can list tags. Creating, renaming and deleting tags require the separate **Manage personal tags** permission. Existing tokens gain no write access. Assigning tags to one book still requires **Allow imports and edits**. These endpoints return 403 for Bearer tokens in rc9.

| Method | Endpoint | Request or result |
| --- | --- | --- |
| GET | `/api/tags` | Returns `[{"id":"example-id","name":"Travel"}]` |
| POST | `/api/tags` | `{"name":"Travel"}`. List tags again to get the ID |
| PUT | `/api/tags` | `{"id":"example-id","name":"Trips"}`. Updates the tag on linked books |
| DELETE | `/api/tags` | `{"id":"example-id"}`. Removes the tag from linked books and keeps the books |

Errors include `error`. Check the token for `401`, permissions and HTTPS for `403`, account and ID for `404`. On `409`, read again and resolve the conflict.
<!-- library-api:end -->

## Publication and limits

A successful CI run for the exact source commit triggers candidate construction and audit, then isolated signing. The signed bundle is sent through a data-only `apt-incoming` branch using a repository-scoped SSH deploy key. That generated queue branch is replaced with a lease check; application/main history is not rewritten. Reviewed bundles are retained as Release assets. Pages verifies the pinned fingerprint, bundle hash, repository signature, index hashes and package checksum before deployment. The trusted-main promotion workflow has no signing secret or cross-repository write token. It verifies the incoming signature before any write permission is used, rejects downgrades and same-version replacement, preserves the other channel, and supports idempotent recovery.

Release metadata expires after 90 days. Expired or invalid metadata must fail closed; contact the maintainer to renew it. Expired metadata retained from another channel remains rejected by clients; it cannot authorize new package content. Old release assets remain available for diagnosis and deliberate rollback. Third-party licenses are included inside each package. Go/JavaScript security scanners do not prove absence of C/C++ or unknown vulnerabilities.

No application source archive, account credentials, cookies, private books or build logs are published here. Frontend JavaScript and binary dependency metadata remain inspectable as with any distributed Web application.
