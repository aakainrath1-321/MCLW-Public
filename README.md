# Maui County Library Workspace — public portfolio demonstration

Independent viewing copy of the original Flask application. The staff application and its authentication are unchanged. The public copy has no login requirement, private resource catalog, internal thumbnails, live institutional connections, or live AI credentials. The original design, eight branches, work-area hierarchy, navigation, structural search, favorites, Staff Board and editing interface are retained.

## Public viewing behavior

- Edit Mode works on the hub, branch and work-area pages. Additions are scoped to the current page or selected work area; they remain in browser storage, never on the server. Sample files up to 1 MiB can be retained and downloaded locally; use only non-confidential samples. Reset clears additions for the current page. Browser storage limits apply.
- Atlas is a clearly labeled read-only interface preview with a working Workspace Search shortcut. Live AI and prompt submission are disabled.
- Wailuku resource shortcuts open the relevant work areas, not internal documents.
- Feedback and Staff Board entries remain browser-local. No production account or environment variables are required.
- Four JPEGs have had nonessential metadata removed without changing decoded image pixels or color profiles.

## Deploy separately on Render

1. Extract the ZIP. Create a **new** GitHub repository, separate from the institutional application and portfolio. Upload the extracted files and folders preserving paths.
2. In Render, create a **new Web Service** linked to the new repository and branch. Select Python. Build: `pip install -r requirements.txt`. Start: `gunicorn app:app`. Alternatively use `render.yaml` as a Blueprint. Do not configure production credentials or data connections.
3. Verify the assigned public HTTPS URL, eight branch links, Wailuku work areas, search, Edit Mode and Atlas preview. Verify external model access and publication permission for photographs and branding before sharing widely.
4. Only after verification, link the new public URL from the portfolio's Workspace project. This application requires a Python web service, not GitHub Pages.

## Verification status

All 51 normal page templates, 916 local references, and 354 search destinations were checked using the real Jinja templates and application route functions with a Flask compatibility test harness. Chromium rendered representative desktop/mobile pages and exercised local edit behavior using in-memory test adapters for browser storage, location and search. Python/JavaScript syntax and ZIP integrity were checked. Full Flask/Gunicorn startup, actual browser HTTP navigation, native browser download delivery, external models, and live Render deployment remain unverified in this environment. The private original backup must not be uploaded to the public repository.
