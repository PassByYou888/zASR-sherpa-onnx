# Sample Audio

The `samples/` directory contains two small audio clips used by the demos, command examples, documentation screenshots, and the batch demo evidence.

- `en.mp3`: 57,441 bytes, 7.18 seconds, 48 kHz mono MP3. English clip. SenseVoice int8 transcribed it as `The tribal chieftain called for the boy and presented him with 50 pieces of code.` (English output with punctuation and ITN enabled; the final word is the model's own recognition output).
- `zh.mp3`: 44,973 bytes, 5.622 seconds, 48 kHz mono MP3. Chinese clip. SenseVoice int8 transcribed it as `开放时间早上9点至下午5点。` (Simplified Chinese with punctuation and ITN-normalized numbers).

Both clips are included as demo inputs for this project. The committed evidence transcribes these two files; the batch report records 2/2 succeeded with 12.80 seconds total audio.

For licensing notes about demo audio, see `THIRD_PARTY_NOTICES.md`.