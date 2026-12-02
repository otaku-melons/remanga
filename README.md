# remanga
Parser module for [Melon](https://github.com/otaku-melons/melon) management system that provides support of [ReManga](https://remanga.org) source.

## Collections
Table of available keys for `melon collect` command.
| Key | Available | Description |
|---|---|---|
| **&#x2011;&#x2011;period** | ✅ | Number of hours until the current moment, which constitutes the data parsing period. |
| **&#x2011;&#x2011;filters** | ✅ | Filtering query string. `page` and `orgering` keys reserved. |
| **&#x2011;&#x2011;pages** | ✅ | Number of requested catalog pages. |

## Custom settings
Parser settings can be changed by editing file `remanga.json` in parser configuration directory.
___
```JSON
"token": ""
```
Account access token [ReManga](https://remanga.org).
___
```JSON
"add_free_publication_date": false
```
Add free publication date in chapter extra data.
___
```JSON
"only_best_cover": false
```
Save in title data only cover image with best resolution. Also enable only best cover image saving in `covers` extension.
___
```JSON
"not_authorize_images_domains": []
```
Before request slides from this domains list authorization will be temporary disabled. Can fixes some issues with access to free content.
___
```JSON
"exmanga": {
    "email": "",
    "password": "",
    "domain": "exmanga.org"
}
```
This block allows to receive slides images from [ExManga](https://exmanga.org) service, which require authorization.
