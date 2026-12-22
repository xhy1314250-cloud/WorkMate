# WorkMate

**Windows & Lite · 0.5.0 RC · English / 简体中文** · [中文说明](README.zh-CN.md) · [Release downloads](https://github.com/xhy1314250-cloud/WorkMate/releases/tag/v0.5.0-rc)

Keep site photos, client details and job notes together. Select a profession to see relevant forms, turn a quote into an invoice, record partial payments and print a PDF in English or Simplified Chinese. Entries stay in the language you typed.

**[Licence](LICENSE)** · Personal, non-commercial use is free. Business use, internal business operations and freelance projects require a separate paid licence. Modification and redistribution require separate written permission subject to the licence. [Request commercial terms](https://github.com/xhy1314250-cloud/WorkMate/issues/new?title=Commercial%20licence%20enquiry) without sharing customer or contact details publicly.

## Choose an edition

- **Lite** — Download the standalone HTML file. Open it in Chrome or Edge. Browser data can be cleared. Export a backup before moving or updating.
- **Windows** — Install Python 3.11 or later. Extract the portable ZIP or run the unsigned per-user installer. From the extracted folder or `%LOCALAPPDATA%\Programs\WorkMate-0.5.0-rc`, run `python -m pip install -r requirements.txt` once. Run `Start-WorkMate.cmd` and keep its window open. The app listens only on 127.0.0.1 port 8876. Do not share the session URL.

## First run

Use fictional records for evaluation. Save your profile, select an industry, then choose a diary date and add photos. Select an existing job before upload if appropriate. Review the site address before filing. In Billing, review items, tax treatment and customer details before issuing an invoice. Payments are manual records. This release supports AUD with no GST or uniform 10% GST on GST-exclusive prices. It does not validate tax registration or handle mixed tax rates.

## Data and upgrades

Windows uses SQLite and photo files in `%LOCALAPPDATA%\LocalVault\WorkMate`. The live database, local history and JSON exports are unencrypted. Only optional external folder backups are encrypted. Keep originals and verify a separate backup. Lite and Windows do not synchronise. [Upgrade notes](UPGRADE.md) · [Third-party notices](THIRD-PARTY-NOTICES.md)

To remove Setup, close WorkMate and remove the versioned application folder and Start menu shortcut. Preserve your separate data directory.
