---
name: samuray-yayinla
description: >
  This skill should be used when the user wants to publish or schedule a finished samurai explainer: "samuray videosunu yayınla", "videoyu paylaş", "Buffer'a koy", "YouTube ve TikTok'a at", "publish the samurai video". Uploads the video to Buffer and posts to YouTube Shorts and TikTok only after the user approves.
metadata:
  version: "0.3.0"
---

# Samuray Yayınla

Needs the Buffer connector. If it is missing, say so and offer the MP4 plus the texts to post by hand.

1. **Find the channels.** Get the account, then list its channels. Use the YouTube channel "Why It Works" and the TikTok account "whyitwork5" unless the user names others. Never guess an id. Stop if a channel is disconnected.
2. **Write the texts in English.**
   - YouTube: title under 60 characters plus `#shorts`; 2-3 sentences; about 6 hashtags.
   - TikTok: a hook line, one short sentence, about 5 hashtags.
3. **Ask for approval, in Turkish.** Show the file name, both texts, the channels and the time (now, next free slot, or a given time in the account's time zone). Wait for a clear yes to this exact set. Approval of a script or an earlier video does not count. If anything changes afterwards, ask again. With nobody there to answer, save drafts instead.
4. **Upload** the MP4 to Buffer (100 MB limit) with its file upload tool, and wait until the asset is ready.
5. **Create the posts**, scheduling type `automatic`.
   - YouTube: type `short`, category `27`, `isAiGenerated: true`, `madeForKids: false`, privacy `public`.
   - TikTok: `isAiGenerated: true`.
   Keep the AI label on: the voice and pictures are generated.
6. **Report.** Read each post back and give its status and link. If one failed, report the error and do not post the other one twice.
