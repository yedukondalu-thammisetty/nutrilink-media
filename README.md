# nutrilink-media

Daily images and videos for NutriLink By NutriiGlow. Files here are public so Metricool can publish them to Instagram and YouTube Shorts.

- posts/YYYY-MM-DD/post.jpg  - Instagram feed image (1080x1350)
- posts/YYYY-MM-DD/short.mp4 - vertical video for YouTube Shorts (1080x1920)
- posts/YYYY-MM-DD/content.json - the text used for that day
- tools/render.py - renders both files from content.json

Public link format:
https://raw.githubusercontent.com/yedukondalu-thammisetty/nutrilink-media/main/posts/YYYY-MM-DD/post.jpg

## Brand rules (locked)
The logo (tools/brand/logo.svg), the names "NutriLink" / "By NutriiGlow", and the contact block are the same on every post. Only the background colour theme and the day's text change. Do not edit tools/brand/ or the BRAND_/CONTACT_ constants in tools/render.py.

## Conversation carousel (Instagram, from 2026-11-22)
- tools/carousel.py renders posts/YYYY-MM-DD/carousel_1.jpg ... carousel_5.jpg from the "carousel" block of content.json
  (question people ask -> my answer -> how-to steps -> one thing to remember -> DM keyword + contact card).
- It prints "CAROUSEL: PASS" only when fonts load, nothing overflows, the locked logo is the right size and the contact card is exact.
- Instagram gets the carousel; YouTube Shorts still gets short.mp4 (title_te is the same question, tips are the steps).

## Conversation video (from 2026-11-22)
- When content.json has "answer_te"/"answer_en", short.mp4 is a chat: the viewer's question bubble, the coach's answer bubble ("నా సమాధానం"), then the steps and the DM keyword + contact card, with the Telugu voice-over. The same video goes to YouTube Shorts and Instagram Reels.
- The logo always sits on the official teal-to-blue gradient (same as the app icon); the "theme" key is ignored.

## Picture-rich design (from 2026-11-25)
- tools/icons/fluent3d: 3D Fluent emoji pictures (MIT). tools/icons.py finds the picture for an emoji.
- Carousel: 7-8 slides on a warm cream background (cover with question + pictures, answer, one slide per step with title + check-list + pictures, remember, DM + contact). Schema in the docstring of tools/carousel.py.
- Video: the conversation Short shows a row of 3D pictures ("icons" in content.json) under the question and a picture on each tip (tip "icon").

## Faster pace (from 2026-11-27)
- Owner feedback: the voice-over and slide changes were too slow. tools/voice.py SPEED is now 0.95 (was 1.12; lower = faster),
  pauses between phrases and stage holds in tools/render.py are shorter, and the slide cross-fade is 0.3 s.
  A typical Short is now ~38 s instead of ~47 s. Fixed brand lines in tools/audio/voice_cache/ were re-recorded and speech-checked for the new speed.

## Free direct publishing (from 2026-12)
- publish/publish.py + .github/workflows/publish.yml post straight to Instagram (Graph API) and YouTube (Data API) at 07:00 / 19:00 IST,
  using posts/<date>/publish.json (captions, title, tags) written by the daily task. Results go to posts/<date>/published.json.
- One-time setup and the 5 GitHub secrets: publish/SETUP.md. Platforms without secrets keep using Metricool.

## Pre-made posts for 2026-12-02 … 2026-12-31 (made 2026-12-01, owner request)
- Every day from 2026-12-02 to 2026-12-31 already has a finished, validated post in posts/<date>/
  (content.json, carousel_1..8.jpg, short.mp4, publish.json; validate.py RESULT: PASS and CAROUSEL: PASS when made).
- The daily task must NOT write a new topic or overwrite these folders. On those days it only checks the media,
  then publishes that day's publish.json (GitHub Actions for platforms that are set up, otherwise Metricool).
- 2026-12-02 … 2026-12-06 were already scheduled in Metricool on 2026-12-01: do not schedule them again.
- Odd dates are nutrition topics, even dates are other wellness topics; from 2027-01-01 the daily task writes new posts again.
