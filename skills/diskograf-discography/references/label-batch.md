# Old label catalogue batches

Use this for a label's 1990s and 2000s albums that a distributor uploaded to the stores, such as Pony Canyon Malaysia. Tested on 2026-12-25 with about 20 albums.

## Choose the next album

- Search YouTube for the distributor line, such as "Provided to YouTube by Cool Records Sdn Bhd". Count the Topic channels. Each channel is a candidate artist.
- The public API lists artists that have songs but no album: `/v1/artists?role=lead&has_album=false&sort=total_songs&limit=40`.
- Prefer an artist that is already in the catalogue with an incomplete album.
- Check `search_albums` and the artist's songs first. All ten songs can exist while the album does not.

## Collect one album

1. Get the `OLAK5uy_` id: run yt-dlp with `--flat-playlist` on `https://music.youtube.com/search?q=<artist+album>#albums`. Then read the first browse URL.
2. Get the Apple album id from the iTunes Search API with `country=my&entity=album`. Get the Spotify album id from a Spotify search.
3. Run `scripts/album_prep.py`. It lines up the YouTube, Spotify and Apple track ids, and prints the credits.
4. View the cover. Read the label logo on it.
5. Match each writer against the catalogue, including aliases.

## Traps

- **Label:** the ℗ line in a Topic description names the music publisher of the song. The label is the logo on the cover. Without a logo, use the album copyright line on Apple Music.
- **Pony Canyon and InterGlobal:** InterGlobal Music (Malaysia) is the later name of Pony Canyon Malaysia. An old album with the Pony Canyon logo gets label 692.
- **Dates:** a store date of `YYYY-12-31` is a placeholder. Save `YYYY-01-01` with `data.dateType: "YEAR"`.
- **Fan uploads:** a song with only a fan upload stays out, even with a full CD tracklist. The channel of a band member or of the composer is acceptable. Say so in the log.
- **Old songs with the wrong cover:** two albums by one artist get mixed. Check the date and cover of every existing song by that artist.
- **Wrong store links:** `applemusic_id_taken` and `spotify_id_taken` can mean that the other song holds a wrong link. Read that song before you skip.
- **Stores can mislabel a track.** When the duration or lyrics look wrong, compare the audio.
- **"Anonymous" writers:** the song is often a cover. Search the title. Compare the lyrics or the writers with the older song. Then copy the writers and add the version link.
- **Single names:** a new writer such as "Lim" needs a disambiguator with the role and a song.
- **Same-name writers:** never create an artist whose exact name exists, not even with a disambiguator. Leave the credit out and ask the user.
- **Same-name acts:** a Topic channel can mix acts, such as Kobra and Cobra. Compare the era, language and label.
- **Topic channel names:** the channel name can be wrong as an artist, such as "Release - Topic". Use the name on the cover.
- **Reissues:** a store year can be the reissue year. Check it before you save the date.
- **Two uploads disagree on a writer:** leave that credit out and log it.

## Write

- Dry run each song, then confirm it. The dry run finds taken links and similar songs.
- Create a new writer once with `create_artist` when several songs use the name.
- Credits with `order: null` sort before numbered credits. Give an order to every credit when you add one to an old song.
- No store cover: create the album from existing songs, run `set_artwork`, then use its `dkg-b2.b-cdn.net` URL as the song artwork.
- After you change the cover of an old song, run `refresh_artwork_colors`.
- Log each batch in Notion before you start the next one.
- The public API accepts a `limit` of at most 40 songs. Pause between calls.
- Discogs pages have a bot check. Do not bypass it.

## Run many albums in parallel

Use this only when the user approved delegation and bulk publishing.

- Write one shared brief file: steps, rules, role and genre ids, and the report format. Each agent prompt then holds only the brief path and its scope.
- Give each agent one artist or one or two albums. Two agents must not edit the same artist.
- Use at most six agents. Six Sonnet 5.6 agents at medium effort added 92 songs in one batch.
- Read back each album from the public API: track count, artist, date and artwork. Do not rely on the agent report alone.
- The main agent writes the Notion log and collects the open questions.
