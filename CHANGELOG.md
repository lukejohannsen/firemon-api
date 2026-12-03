# Changelog

Notable changes to `firemon-api`, newest first. Changes that are merged and not yet
released are listed under `## Unreleased`.

Releases up to 0.3.12 were made before this file existed.

## Unreleased

## 0.3.14

- **0.3.14 is the code the 0.3.13 section below describes.** Two different builds were
  published as 0.3.13. The one on PyPI was made from earlier code: it has user tags but
  none of the other changes listed under 0.3.13 (the upload fixes, request timeouts,
  retrying only a `get`, and keeping credentials out of the debug log). Nothing else
  changes. Install 0.3.14 to be sure of getting every change below.

## 0.3.13

- **File uploads now send a valid multipart header.** A call that posted files set
  `Content-Type: multipart/form-data` by hand, without the boundary, and the server
  answered 403. The header is now left to `requests`.
- **`sm.dp.upload` sends the jar in the part the server reads.** The part was named
  `devicepack.jar`, and the server answered 400 "Required part 'file' is not present".
  It is now `file`, with a jar filename and content type. Not yet checked on older
  FireMon versions.
- **User tags are new, under `sm.usertags`.** `UserTags` gets, filters and creates the tags
  Security Manager attaches to rules, objects, reviews and tickets; `associate()` sets the
  tags on one object, removing any not named; and a `UserTag` can be changed and saved.
  `UserTagsError` is raised for its failures.
- **Every request now has a timeout.** `FiremonAPI` always took a `timeout` (20 seconds by
  default) but no call used it, so a server that accepted a connection and never answered
  held the caller for ever. A call the server takes longer than that to start answering now
  raises a timeout. The limit is on connecting and on each wait for data, not on the whole
  call. Pass `timeout=None` for the old behaviour.
- **Only a `get` is retried.** Every call used to be tried up to five times, so a `post`,
  `put` or `delete` whose connection dropped after the server applied it could be applied
  twice. Any other call now raises on the first failure and leaves repeating it to the
  caller.
- **Credentials a request sends no longer reach the debug log.** With the `firemon_api` logger at `DEBUG`, a
  failed request logged the headers and body it sent, a failed login's password among them.
  Authenticating header values are now replaced, the sent body is reduced to its size, and
  the Control Panel login reply is not logged. The body of the reply to a
  failed request is still logged in full.
