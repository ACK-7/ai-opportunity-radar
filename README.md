# Daily AI & Opportunity Radar

This GitHub Actions job reads three RSS feeds, asks Gemini for a short digest, and sends it to one Telegram chat at 08:00 East Africa Time (05:00 UTC). You can also run it manually from the Actions tab.

## Telegram setup

1. In Telegram, open [@BotFather](https://t.me/BotFather), send `/newbot`, and follow its prompts. Keep the bot token private.
2. Open your new bot and send it `/start`. A bot cannot start a private conversation until you message it.
3. Get your chat ID. In a private browser window, open `https://api.telegram.org/bot<TOKEN>/getUpdates`, replacing `<TOKEN>` locally. Look for `message.chat.id` in the JSON. Treat that URL and its response as private: the URL contains your bot token. If `result` is empty, send the bot another message and reload. Do not commit the token or paste it into a public tool.
4. In the GitHub repository, go to **Settings → Secrets and variables → Actions** and create these repository secrets:

   - `TELEGRAM_BOT_TOKEN`: the token from BotFather
   - `TELEGRAM_CHAT_ID`: the `message.chat.id` value
   - `GEMINI_API_KEY`: your key from [Google AI Studio](https://aistudio.google.com/apikey)

   Optional repository variable: `GEMINI_MODEL` (defaults to `gemini-3.5-flash-lite`). The script uses Gemini's OpenAI-compatible chat completions endpoint; no extra SDK is needed.

5. Use **Actions → Daily AI & Opportunity Radar → Run workflow** for the first delivery. Check the workflow log and your Telegram chat.

## Run locally

Install dependencies with `python -m pip install -r requirements.txt`, set the same environment variables in your shell, and run `python radar.py`. To run tests without credentials or network access, use `python -m unittest discover -s tests`.

The current feeds focus on AI and developer news. Add relevant jobs, fellowships, and grant feeds to `RSS_FEEDS` in `radar.py` if you want the digest to cover those opportunities consistently.
