# Plan

Last updated: 2026-12-30.

## Where it stands

- Live since 2026-12-28 with three scams: police video call ("digital arrest"), fake challan file, fake customer care number.
- New look since 2026-12-30, "phone pictures"; the messages didn't change.
- Tested in desktop Chrome at five screen sizes. **Not tested:** a real phone, the share menu and its picture on a phone, very large phone text. On the smallest phones some screens leave out the footer line; the first screen always has it.
- **No reader has tried it yet.**

## Next

1. **Reader test.** The owner sends one message to one person who'd say honestly if it sounds odd, then to 4 more. Worth adding scams if 2 of the 5 forward it or ask for more.
2. Fix what the readers trip over.
3. Then new scams, one at a time.
4. **WhatsApp Channel:** the owner created it on 2026-12-30 (name "Arre Ruko", one admin only, so nobody else sees a number). Next: the photo (`docs/channel.png`, drawn by `channel_photo.py`), then **one post every Wednesday** (owner's call, 2026-12-30, said in every caption): Post 1 on 2026-12-30, challan 2027-01-06, customer care 2027-01-13. **A 4th checked scam is needed by 2027-01-20**, then one a week. Each is a picture that looks like the website (`post_images.py`) with the short caption from `CHANNEL.md` (owner's ask, 2026-12-30),  The test readers can be its first followers. Post 1 (police video call): the owner said done on 2026-12-30. Open: the owner saw two images when sharing; where the second came from isn't known yet (the button hands over one file).

## When the list grows (proposed, not yet approved)

The home screen asks what happened, not which scam it is:

1. Call aayi
2. Message ya link aaya
3. Paise ya UPI ka mamla
4. Kuch kharida ya becha
5. Job, loan ya investment

Tap one, see its scams, tap yours: two taps, no scrolling.

| Scams | What changes |
|---|---|
| Up to 4 | Today's first screen, one picture per scam |
| 5 to about 30 | The "Kya hua?" screen, up to 6 scams in each group |
| More than 30 | A search box, and near-identical scams merged |

- **Build it with the 5th scam,** together with a page of its own for each scam, so shared links show its title and search engines can find it.
- **Keep it small:** a scam goes in only if it's common, has an official source, and needs different advice from those already there.
- **Keep it true:** show the date each scam was checked and recheck every 3 months (first: 2027-03-28). No official source left: it comes off.

## Known gaps

- Shared links show the same preview for every scam, with no picture.
- The "checked" date is one line for the whole page (`UI` in `build.py`), not per scam.
- Similar tools exist. Most check a message you paste in; this one warns before the call comes.
