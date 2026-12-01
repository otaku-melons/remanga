# remanga
**remanga** – это модуль системы управления парсерами [Melon](https://github.com/otaku-melons/melon), включающий поддержку источника: [ReManga](https://remanga.org).

## Коллекция
Таблица поддерживаемых ключей для `melon collect`.
| Ключ | Поддержка | Описание |
|---|---|---|
| **&#x2011;&#x2011;period** | ✅ | Период, за который нужно получить обновления (в часах). Округляется до дней в большую сторону из-за особенностей API сайта. |
| **&#x2011;&#x2011;filters** | ✅ | Строка запроса из URL каталога с параметрами фильтрации. **page** и **ordering** необходимо исключить, поскольку они зарезревированы парсером. |
| **&#x2011;&#x2011;pages** | ✅ | Количество страниц каталога, с которых нужно получить данные. |

# Дополнительные настройки
Данный раздел описывает специфичные для этого парсера настройки.
___
```JSON
"token": ""
```
Токен аккаунта [ReManga](https://remanga.org).
___
```JSON
"add_free_publication_date": false
```
Указывает, нужно ли в информацию о главе добавлять дату бесплатной публикации.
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
