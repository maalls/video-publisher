# TikTok Content Posting API - Direct Post audit (Shiro Kuro)

Materials for the audit application (portal > Products > Content Posting API > Apply).
`publish-page-mockup.html` is the compliant posting page (`?mock=1` runs it offline with
sample data; live mode expects `GET /api/tiktok/creator-info` and `POST /api/tiktok/direct-post`).

## App description (for the form)

Shiro Kuro Studio is a small creative studio that produces original animated video tales
(illustrated folk tales narrated in French) and publishes them to its own TikTok channel,
@les.1001.contes. The app lets a studio member review a finished video, fill in the title,
choose the audience and interaction settings, and post it to the connected TikTok account.

## Usage estimates (for the form)

- Creator accounts: 1 (the studio's own channel, @les.1001.contes)
- Posts: about 1 video per day, never more than 3 per 24 h (well under the posting cap)
- Video length: typically 2-4 minutes, always under the account's max_video_post_duration_sec
- Content: original illustrated narrated tales, AI-assisted visuals (labeled is_aigc)

## Demo video scenario (what the screencast must show, ~60-90 s)

1. Log in to the Shiro Kuro app with TikTok (Login Kit consent screen visible, scopes listed).
2. Open the "Post to TikTok" page: the connected creator's nickname and avatar are displayed
   (fresh creator_info call), and the selected video is shown with its duration checked
   against max_video_post_duration_sec.
3. Type a title for the video.
4. Manually pick the privacy level (show that nothing is pre-selected; for the demo pick
   "Only me" / SELF_ONLY so the demo does not publish publicly).
5. Toggle comments/duet/stitch and the AI-generated label.
6. Click Post, show the success state, then open the TikTok app and show the video present
   on the account (private tab), proving end-to-end delivery.

## Known risk

TikTok's guidelines say API clients should serve a wide audience and not be internal tools
posting to the operator's own accounts. This app posts to the studio's own channel; a
rejection on that ground is possible and would need the framing decision to be revisited.
