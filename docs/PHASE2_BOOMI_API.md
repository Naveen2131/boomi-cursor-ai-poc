# Phase 2 — Boomi Platform API Integration

Connect this POC directly to your **Boomi AtomSphere account** to download process/component XML automatically — no manual copy-paste from Revision History.

> **Phase 1 (current default):** Manual XML export from Boomi UI — no credentials needed.  
> **Phase 2 (this guide):** Automated download via Boomi Platform API — requires API token.

---

## What Phase 2 adds

| Feature | Phase 1 | Phase 2 |
|---------|---------|---------|
| Get process XML | Manual export from Boomi UI | `fetch_boomi_component.py` |
| Credentials | None | `.env` file (local only, gitignored) |
| Analyze + document | Same scripts | Same — chain with `--analyze` |

---

## Prerequisites

1. **Boomi API Access** enabled for your user (Administrator or API Access privilege)
2. **API token** generated in Boomi
3. Your **Account ID** and **Component ID** (UUID from Revision History)

---

## Step 1: Create your API token in Boomi

1. Log in to **Boomi AtomSphere**
2. Go to **Settings** → **Account Information and Setup**
3. Open **Boomi Enterprise Platform API Tokens**
4. Click **Add API Token** and copy the token value immediately (shown once)

Official docs: [Platform API authentication](https://developer.boomi.com/docs/APIs/PlatformAPI/Introduction/Platform_API_and_Partner_API_authentication)

---

## Step 2: Find your Account ID and Component ID

### Account ID
- **Settings** → **Account Information** → copy **Account ID**

### Component ID (for a process)
1. Open the process in **Build**
2. Click **Revision History**
3. Copy the **Component ID** (UUID format, e.g. `a1b2c3d4-e5f6-7890-abcd-ef1234567890`)
4. Optionally note the **version** number if you need a specific revision

---

## Step 3: Configure `.env` (local only — never commit)

```powershell
cd boomi-cursor-ai-poc
copy .env.example .env
```

Edit `.env`:

```env
BOOMI_ACCOUNT_ID=your-account-id
BOOMI_API_USERNAME=you@yourcompany.com
BOOMI_API_TOKEN=your-api-token-here
```

### Optional settings

```env
# US (default)
BOOMI_API_BASE_URL=https://api.boomi.com/api/rest/v1

# GB region
# BOOMI_API_BASE_URL=https://api.platform.gb.boomi.com/api/rest/v1

# Download folder (gitignored)
BOOMI_EXPORT_DIR=exports
```

**Security:**
- `.env` is in `.gitignore` — it will never be pushed to GitHub
- Never paste your API token into Cursor chat, Excel, or the checklist
- Rotate the token if it is ever exposed

---

## Step 4: Install Phase 2 dependencies

```powershell
pip install -r requirements.txt
```

Adds `requests` and `python-dotenv` for API calls and `.env` loading.

---

## Step 5: Fetch a component from Boomi

### Download XML only

```powershell
python scripts/fetch_boomi_component.py YOUR-COMPONENT-UUID
```

**Output:** `exports/ProcessName__component__YOUR-COMPONENT-UUID.xml`

### Fetch a specific version

```powershell
python scripts/fetch_boomi_component.py YOUR-COMPONENT-UUID --version 47
```

### Fetch and analyze in one step

```powershell
python scripts/fetch_boomi_component.py YOUR-COMPONENT-UUID --analyze
```

This runs `analyze_process_export.py` automatically and writes `output/docs/ProcessName.md`.

---

## Step 6: Use Cursor AI (same as Phase 1)

After fetch + analyze:

1. Open Cursor Chat (`Ctrl+L`)
2. Use `prompts/process-documentation.md`
3. Attach:
   - The downloaded XML from `exports/`
   - The generated doc from `output/docs/`

---

## API details (reference)

| Item | Value |
|------|-------|
| **Endpoint** | `GET {base_url}/{accountId}/Component/{componentId}` |
| **Auth** | HTTP Basic — username `BOOMI_TOKEN.{your-email}`, password = API token |
| **Response** | `application/xml` (component configuration) |
| **US base URL** | `https://api.boomi.com/api/rest/v1` |
| **GB base URL** | `https://api.platform.gb.boomi.com/api/rest/v1` |

Equivalent curl (for testing in Postman or terminal):

```bash
curl --user "BOOMI_TOKEN.you@company.com:YOUR-API-TOKEN" \
  -H "Accept: application/xml" \
  "https://api.boomi.com/api/rest/v1/YOUR-ACCOUNT-ID/Component/YOUR-COMPONENT-ID"
```

---

## Troubleshooting

| Error | Likely cause | Fix |
|-------|--------------|-----|
| `Missing BOOMI_ACCOUNT_ID` | No `.env` file | Copy `.env.example` → `.env` and fill in values |
| `Authentication failed (401)` | Wrong token or username | Regenerate token; use your Boomi login email |
| `Access denied (403)` | No API privilege | Ask admin to enable API Access for your user |
| `Component not found (404)` | Wrong account or component ID | Verify IDs in Revision History |
| `Invalid component ID format` | Not a UUID | Copy full ID from Boomi, not the process display name |

---

## What is NOT included yet (Phase 3 ideas)

- Bulk export of all processes in a folder
- Automatic checklist sync from Boomi deployment objects
- Scheduled nightly XML backup to Git
- GitHub Actions with Boomi secrets (use repo **Settings → Secrets** if needed)

---

## File reference

| File | Purpose |
|------|---------|
| `.env.example` | Template — safe to commit |
| `.env` | Your real credentials — **never commit** |
| `scripts/boomi_api.py` | API client library |
| `scripts/fetch_boomi_component.py` | CLI to download components |
| `exports/` | Downloaded XML (gitignored) |

---

**Back to:** [USAGE_GUIDE.md](USAGE_GUIDE.md) | [README](../README.md)
