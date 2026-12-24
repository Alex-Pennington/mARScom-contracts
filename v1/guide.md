# Guide pages in two languages

`guide_get`, `guide_help`, `guide_start` and `guide_list` say which language they served. [core-api.json](core-api.json) declares the members and [guide-vectors.json](guide-vectors.json) gives the cases a server must answer. Every member is optional, so a client or server without them stays valid.

## Request

`language` is `en` or `ste`. Without it, the language is the part after the colon of the `screen-profile` setting: `new:ste` gives `ste`, any other value gives `en`. A server refuses any other `language` value (`ok` false).

The language never changes which page answers. The English pages decide the page id and `found`, and a page changed on the box comes before the built-in one. An STE card gives the title, help, keys, text and example of the page with the same id. An STE card with no English page is never served.

## Reply

| Member | Meaning |
| --- | --- |
| `language` | `ste` when the words of the page come from its STE card. `en` in all other cases. It is the language served, not the language asked for. |
| `fallback` | `true` when `ste` was asked for and the page is English. `false` in all other cases. |
| `stale` | `true` when `ste` was asked for, an STE card exists for the page, and the card was not written from the English page the server would serve. The reply is then English and `fallback` is `true`. `false` in all other cases. |

A server that has these members sends all three with every page, never some of them.

The members are top-level members of the `guide_get`, `guide_help` and `guide_start` replies and describe `page`. A reply with no `page` has none. When `found` is false they describe the MAIN page that comes back. In `guide_list`, each row of `pages` has its own three members. They describe the row's title and the page that `guide_get` serves for that id.

They do not describe the other words in a reply. The `type` page of `guide_help` is a generated page. The `title`, `how` and `next_title` of the `guide_start` steps are built into the server in English.

## When the members are absent

The server is older than these members and serves English. Read `language` as `en` and `stale` as `false`. Read `fallback` as `true` when the client asked for `ste`, by the request or by the profile, and as `false` when it did not.

## Who decides `stale`

The first line of an STE card is the mark:

    ; EN_SHA256 <64 lowercase hexadecimal digits>

It is the SHA-256 of the bytes of the English page file that the card was written from. Tutorials owns the card sources. It writes the mark when a person writes or reviews a card, and its generator copies the card unchanged. A server never writes a mark.

A server compares the mark with the SHA-256 of the English page it would serve. A card is stale when the two differ or when the first line is not a mark. For built-in pages both sides are fixed when the program is built, so the server can compare them then. A page changed on the box with `guide_page_put` changes the English and makes its STE card stale. It is current again when the English has the marked bytes again, as after `guide_page_reset`.

An STE card with a current mark that the server cannot parse is not served: `language` is `en`, `fallback` is `true` and `stale` is `false`. A page with no STE card gets the same answer. `stale` does not say that a person reviewed the STE card. Tutorials keeps the review record.

## Generated pages

`FORM-` and `TYPE-` pages are made from a form or a message type. They have no STE card. Asked for in `ste`, they answer `language` `en`, `fallback` `true` and `stale` `false`. The reader asked for Simplified Technical English and gets text that nobody wrote or checked as STE, so the reply does not claim it.

## Page source

`guide_page_get`, `guide_page_put` and `guide_page_reset` work on the English page only. They take no `language` and do not follow the profile, and their replies have none of the three members. `guide_page_put` has no language, so a source read in STE would come back as the English page.

## The STE card set

The STE cards go in `guide/ste/<ID>.page` in Apps, and their copies go in `src/core/core-guide/ste/<ID>.page` in Web. `v1/guide-ste.sha256` pins them in the format of [guide.sha256](guide.sha256). The file is not here yet, because Apps has no STE cards. It lands with [mARScom-apps#13](https://github.com/Alex-Pennington/mARScom-apps/issues/13). Until then [the gate](../check.py) refuses STE cards in either tree, and with the file it requires both trees to match it.
