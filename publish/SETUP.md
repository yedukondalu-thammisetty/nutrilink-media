# Free direct publishing — one-time setup

After this setup, every day's post goes straight to Instagram and YouTube from this GitHub repository
(file `.github/workflows/publish.yml`), with no Metricool and no monthly limit.

- 07:00 IST — YouTube Short + Instagram carousel
- 19:00 IST — Instagram Reel

You only need a browser. You will save **5 secrets** in GitHub at the end:
`IG_USER_ID`, `IG_ACCESS_TOKEN`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
Never paste these values in a chat or an email.

Until a platform's secrets are saved, the daily task keeps using Metricool for that platform.

---

## Part A — Instagram (about 20 minutes)

### A1. Check the Instagram account
1. In the Instagram app: **Settings → Account type and tools** → it must be a **Professional account** (Business or Creator).
2. Link it to a **Facebook Page** (Instagram: *Settings → Accounts Center* or Facebook Page → *Settings → Linked accounts → Instagram*).
   If you have no Page, create a free one named "NutriLink By NutriiGlow".

### A2. Create a free Meta developer app
1. Go to **developers.facebook.com** → log in with the Facebook account that manages the Page → **My Apps → Create App**.
2. Use case: **"Manage messaging & content on Instagram"** (or "Other" → type **Business**). Name: `NutriLink Publisher`.
3. In the app, add the product **Instagram** → choose **"API setup with Facebook login"**.
4. The app can stay in **Development mode**: it only posts to your own account, which is allowed.

### A3. Get a Page access token that never expires
1. Open **developers.facebook.com/tools/explorer** (Graph API Explorer).
2. Top right: **Meta App** = `NutriLink Publisher`. **User or Page** = *Get User Access Token*.
3. Tick these permissions: `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`,
   `pages_show_list`, `pages_read_engagement`, `business_management` → **Generate Access Token** → allow everything for your Page and Instagram account.
4. Click the small **ⓘ** next to the token → **Open in Access Token Tool** → **Extend Access Token** → copy the new long-lived token.
5. Back in the Explorer, paste the long-lived token into the token box and run:
   `me/accounts?fields=name,access_token,instagram_business_account`
6. In the result, find your Page. Copy:
   - its `access_token` → this is **IG_ACCESS_TOKEN** (a Page token made from a long-lived token does not expire);
   - `instagram_business_account.id` → this is **IG_USER_ID** (a long number).
7. Check in the **Access Token Debugger** (developers.facebook.com/tools/debug/accesstoken): paste IG_ACCESS_TOKEN → "Expires" should say **Never**.

---

## Part B — YouTube (about 20 minutes)

### B1. Google Cloud project
1. Go to **console.cloud.google.com** with the Google account that owns the YouTube channel → **New project** → `NutriLink Publisher`.
2. **APIs & Services → Library** → search **YouTube Data API v3** → **Enable**.

### B2. OAuth consent screen
1. **APIs & Services → OAuth consent screen** (Google Auth Platform) → **External** → app name `NutriLink Publisher`, your email.
2. **Data access / Scopes** → add `https://www.googleapis.com/auth/youtube.upload`.
3. **Audience** → add your own Gmail as a test user, then click **Publish app** (status "In production").
   Important: if it stays in "Testing", the token stops working after 7 days. "Unverified" is fine for your own channel.

### B3. OAuth client
1. **APIs & Services → Credentials → Create credentials → OAuth client ID** → type **Web application**.
2. **Authorized redirect URIs** → add exactly `https://developers.google.com/oauthplayground` → **Create**.
3. Copy the **Client ID** → **YT_CLIENT_ID**, and the **Client secret** → **YT_CLIENT_SECRET**.

### B4. Refresh token (OAuth Playground)
1. Open **developers.google.com/oauthplayground** → ⚙️ (top right) → tick **Use your own OAuth credentials** → paste the Client ID and secret.
2. Left box "Input your own scopes": `https://www.googleapis.com/auth/youtube.upload` → **Authorize APIs** → choose the channel's Google account
   (and the **NutriLink channel** if asked) → on the "Google hasn't verified this app" screen click **Advanced → Go to NutriLink Publisher** → Allow.
3. Click **Exchange authorization code for tokens** → copy the **Refresh token** → **YT_REFRESH_TOKEN**.

### B5. Note about public videos
YouTube may keep videos uploaded by a new, unaudited Google Cloud project as **Private**. After the first test,
check the Short on YouTube Studio. If it is Private, fill in YouTube's free
**API Services audit form** (support.google.com/youtube/contact/yt_api_form) for the project; until it is approved the daily
task keeps using Metricool for YouTube (or you can switch the video to Public by hand in YouTube Studio).

---

## Part C — Save the secrets in GitHub (5 minutes)
1. Open **github.com/yedukondalu-thammisetty/nutrilink-media → Settings → Secrets and variables → Actions → New repository secret**.
2. Add the five secrets with exactly these names: `IG_USER_ID`, `IG_ACCESS_TOKEN`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

## Part D — Test
1. **Actions** tab → **Publish daily post** → **Run workflow** → slot **check** → Run.
2. The log should show `Instagram OK: <your username>` and `YouTube OK`. Nothing is posted in "check".
3. If something fails, GitHub emails you and the log shows the reason.
