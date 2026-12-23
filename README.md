# VoiceBridge — Russian ↔ Hebrew translation prototype

An experimental, local browser-room application for bilingual service conversations. This is an early prototype, **not** a telephone-call integration or a commercial-ready service.

## What works

- Two independently tokenized room roles; Russian and Hebrew.
- Local CPU-based text translation with pinned Helsinki-NLP MarianMT models.
- Original, translation and back-translation preview; numeric mismatch warning and explicit send.
- Browser speech recognition and synthesis where supported. Browser speech features may involve the browser vendor's remote services.
- In-memory message history, room expiration and explicit close/delete.

## Run on Windows

Requires Python 3.12 x64, sufficient memory and disk space, and internet access for initial installation/model downloads. No paid API keys or phone numbers are required.

```powershell
.\setup.ps1
.\start.ps1
```

Open http://127.0.0.1:8765, create a room and open the two invitations in separate tabs. Use fictional messages for testing. Do not publish the server to the internet or share invitation tokens.

The application defaults to localhost; using separate devices requires a trusted HTTPS setup. Read [README.ru.md](README.ru.md) for detailed instructions.

## Verification

Run dependency-free API contract checks (these do not validate language quality):

```powershell
py -3.12 -m unittest -v test_app.Contract.test_cross_room_and_invalid test_app.Contract.test_digit_guard_and_back_translation test_app.Contract.test_static_pages
```

After installing models, run `python test_app.py` in the setup environment. The retained [test_results.txt](test_results.txt) contains the previous four-test Linux run with synthetic messages and actual models. Browser automation, microphone, speech synthesis, real two-device use and end-to-end call latency have not been validated. The initial model sometimes loses meaning; back-translation and numeric checks are safeguards, not guarantees.

## Scope and next steps

Improve translation quality; validate the browser user experience; measure latency and reliability; evaluate consent-aware streaming speech and telephony integration. Do not use this prototype for consequential medical, financial or legal conversations.

## Dependencies & rights

The model downloader uses fixed model revisions and SHA-256 checks. Model weights are not included.
The third-party model cards are [RU→HE](https://huggingface.co/Helsinki-NLP/opus-mt-ru-he) and [HE→RU](https://huggingface.co/Helsinki-NLP/opus-mt-he-ru), labeled Apache-2.0; their license does not imply licensing of this application.

This package is prepared for the owner's review. No public source-code license or distribution permission is asserted.
