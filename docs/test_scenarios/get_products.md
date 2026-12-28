# GET /products

## Позитивные сценарии

Все 14 групп представлены в [pytest](../../tests/product/get_products/test_get_products_positive.py). Под заголовком каждой группы указаны соответствующие тесты.

### Источники и общие условия

- Контракт — локальный OpenAPI Sprint 5, операция `getProducts`, схема `ProductResponse`. OpenAPI описывает `by_brand`, `by_category`, `is_rental`, `between`, `sort` и `page`.
- [Руководство GET/QUERY](https://github.com/testsmith-io/practice-software-testing/blob/main/docs/http-query-method.md) дополнительно описывает `q`, `by_category_slug`, `eco_friendly` и `by_spec` как параметры обоих методов.
- [Критерии приёмки Product Overview, Rental Products и Category Page](https://github.com/testsmith-io/practice-software-testing/blob/main/docs/user-stories/v5.md).
- Для уточнения поведения использованы локальные исходники сервиса на коммите `c78f7ed6bb0bd30ad1b3cbd91c5193210f404d1b`, в частности `ProductService::getAllProducts`, `Product::scopeWithFilters`, `Controller::preferredFormat`, `PaginateMiddleware` и Laravel paginator. Детали, определённые только реализацией, требуют подтверждения. При автоматизации таких сценариев использовать `pytest.mark.current_behavior` вместе с позитивным маркером согласно [AGENTS.md](../../AGENTS.md).

**Статус ожиданий**

- **Контракт не определяет** — источники описывают параметр или пользовательский сценарий, но оставляют конкретное правило открытым. Ожидание основано на текущей реализации.
- **Расхождение с OpenAPI** — реализация возвращает значение, несовместимое с заявленным типом. Для пустых страниц согласована отдельная схема.
- Для отдельных проверок такого поведения использовать `current_behavior` вместе с `positive`. Правила для каталога описаны в [контексте проекта](../project_context.md).

Все JSON-сценарии выполняются гостем с `Accept: application/json`. Подготовка собственного каталога и очистка данных выполняются на изолированном локальном стенде по [контексту проекта](../project_context.md). Использовать уникальные бренды, категории, имена и описания, сессионное изображение, цену 20.00, остаток 5, CO₂ C, `is_location_offer=false` и `is_rental=false`, если конкретный сценарий не требует других значений.

В каждом запросе передавать только указанные параметры. Проверять фильтры по отдельности на собственном каталоге. Сочетания параметров проверять в сценариях 2, 4, 5, 12 и 13.

**Общий ожидаемый результат для успешной непустой страницы**

- HTTP 200, media type `application/json`, корректный JSON и соответствие схеме.
- Все метаданные пагинации — `current_page`, `per_page=9`, `total`, `last_page`, `from`, `to`. `total` учитывает все подходящие товары до пагинации. Размер страницы берётся из согласованной константы `PRODUCTS_PER_PAGE`.
- Точное соответствие всех полей каждого товара и вложенных объектов бренда, категории и изображения исходным данным, включая вычисляемые `in_stock` и `is_eco_friendly`. Проверять состав выдачи и отсутствие дублей. При явной сортировке проверять порядок, в остальных случаях сравнивать независимо от порядка.
- Ожидаемые ID и значения вычислять по данным setup. Сам GET-запрос не служит источником ожидаемых значений.

Общий teardown — `clean_test_data` очищает бизнес-таблицы и кеш API после каждого теста, включая частичный setup. Сессионные данные удаляются после завершения сессии. Этот teardown применяется ко всем сценариям.

### 1. Список без параметров

**Тесты** — [`test_get_products_without_parameters`](../../tests/product/get_products/test_get_products_positive.py#L24)

- **Setup.** На пустом каталоге создать бренд, категорию и два товара для продажи. Первый товар имеет цену 10.00, остаток 1, CO₂ A и `is_location_offer=true`, второй — цену 25.00, остаток 0, CO₂ C и `is_location_offer=false`. Использовать разные имена и описания, сессионное изображение и `is_rental=false` для обоих.
- **Execute.** `GET /products` без параметров.
- **Verify.** Ровно два подготовленных товара во всех полях. `current_page=1`, `per_page=9`, `total=2`, `last_page=1`, `from=1`, `to=2`. Для остатков 1 и 0 проверить соответственно `in_stock=true` и `in_stock=false`. Проверить экологичный и неэкологичный рейтинг, оба значения признака location offer.

Нулевой остаток влияет на признак наличия. Оба товара должны остаться в выдаче. AC13 описывает отображение отсутствия товара. **Контракт не определяет** точное вычисление полей `in_stock` и `is_eco_friendly`. Тест этой группы отмечен `current_behavior`. В модели `Product` для гостя это `stock > 0` и принадлежность рейтинга к A или B. Эти правила используются во всех группах при сверке полей.

### 2. Пагинация

**Тесты** — [`test_get_products_pagination`](../../tests/product/get_products/test_get_products_positive.py#L48), [`test_get_products_without_page_parameter`](../../tests/product/get_products/test_get_products_positive.py#L64), [`test_get_products_default_page_limit`](../../tests/product/get_products/test_get_products_positive.py#L72), [`test_get_products_unsorted_second_page`](../../tests/product/get_products/test_get_products_positive.py#L80)

- **Setup.** Для каждого размера каталога 9, 10 и 18 создать товары с общим уникальным префиксом и двузначными номерами от 01 до размера каталога. Создавать сначала чётные, затем нечётные номера по возрастанию внутри каждой группы.
- **Execute.** Для каждой страницы из таблицы выполнить отдельные запросы с `page` и `sort=name,asc` или `sort=name,desc`.
- **Verify.** Проверить точный порядок ID по номерам, `total` по размеру каталога, `current_page` по запросу, `per_page=9` и границы страницы.

| Товаров | Страница | last_page | from–to | Номера по возрастанию | Номера по убыванию |
| --- | --- | --- | --- | --- | --- |
| 9 | 1 | 1 | 1–9 | 01…09 | 09…01 |
| 10 | 1 | 2 | 1–9 | 01…09 | 10…02 |
| 10 | 2 | 2 | 10–10 | 10 | 01 |
| 18 | 1 | 2 | 1–9 | 01…09 | 18…10 |
| 18 | 2 | 2 | 10–18 | 10…18 | 09…01 |

Для 10 товаров отдельно проверить `sort=name,asc` без `page`. Ожидается первая страница из таблицы. В отдельном каталоге из 10 товаров выполнить GET без параметров. Ожидаются те же метаданные и любые девять разных ID из десяти с полным совпадением полей по ID.

На отдельном каталоге из 10 товаров выполнить `GET /products?page=2` без сортировки. Ожидается один из десяти подготовленных товаров со всеми полями, `current_page=2`, `per_page=9`, `from=10`, `to=10`, `total=10`, `last_page=2`. Для обоих запросов без сортировки использовать `allow_page_subset=True` и передать чекеру все десять товаров. Контракт не задаёт порядок без `sort`, поэтому фиксированный ID и отсутствие пересечений между несортированными страницами не требуются.

### 3. Сортировка по имени и цене

**Тесты** — [`test_get_products_sort`](../../tests/product/get_products/test_get_products_positive.py#L107)

- **Setup.** Создать три товара для продажи с именами Alpha, Bravo, Charlie (с общей уникальной меткой) и ценами 20.90, 9.99, 20.10 соответственно. Создавать товары в порядке, отличном от ожидаемой сортировки по имени и цене в обоих направлениях, а именно Bravo, Alpha, Charlie. Цена 9.99 позволяет отличить числовой порядок от строкового. Цены Alpha и Charlie различаются только дробной частью.
- **Execute.** Отдельные варианты `sort=name,asc`, `sort=name,desc`, `sort=price,asc`, `sort=price,desc`.
- **Verify.** Точный порядок ID по ожидаемым последовательностям Alpha–Bravo–Charlie, Charlie–Bravo–Alpha, Bravo–Charlie–Alpha, Alpha–Charlie–Bravo. В каждом случае `total=3` и все поля товаров.

### 4. Диапазон цен с включёнными границами

**Тесты** — [`test_get_products_price_range`](../../tests/product/get_products/test_get_products_positive.py#L128)

- **Setup.** Создать пять товаров в порядке цен 30.01, 20.00, 9.99, 30.00 и 10.00.
- **Execute.** `between=price,10,30` без других параметров. Отдельно повторить с `sort=price,asc`.
- **Verify.** В обоих ответах ровно три товара с ценами 10.00, 20.00 и 30.00, `total=3`. Только для запроса с сортировкой проверить указанный порядок.

**Контракт не определяет** включение обеих границ явно. AC11 описывает выборку внутри диапазона. Локальный фильтр `between` использует `whereBetween` и включает 10.00 и 30.00. Проверку точных границ отнести к `current_behavior`.

### 5. Фильтры по бренду и категории

**Тесты** — [`test_get_products_brand_and_category`](../../tests/product/get_products/test_get_products_positive.py#L144)

- **Setup.** Создать два бренда A и B, две категории X и Y, четыре товара для продажи — по одному для каждой комбинации A/X, A/Y, B/X, B/Y.
- **Execute.** Отдельные варианты `by_brand=A`, `by_category=X`, `by_brand=A&by_category=X`, подставляя реальные ID.
- **Verify.** Соответственно состав A/X и A/Y, A/X и B/X, только A/X. `total=2`, 2 и 1. Полностью проверить вложенные бренды и категории.

### 6. Фильтрация по slug родительской категории

**Тесты** — [`test_get_products_category_slug`](../../tests/product/get_products/test_get_products_positive.py#L206)

- **Setup.** Создать родительскую категорию P, её прямую дочернюю категорию C и независимую категорию X. Создать по одному товару для продажи в каждой категории, с общим брендом.
- **Execute.** Отдельно передать `by_category_slug` со slug родителя P и потомка C.
- **Verify.** Для P вернуть товары P и C, `total=2`. Для C вернуть только товар C, `total=1`. Проверить ID и slug категорий. Оба случая отмечены `current_behavior`. **Контракт не определяет** глубину выборки по slug. AC6 описывает выбор флажков в интерфейсе, а `ProductService::getAllProducts` выбирает саму категорию и её прямых потомков.

### 7. Фильтр по признаку аренды

**Тесты** — [`test_get_products_rental_filter`](../../tests/product/get_products/test_get_products_positive.py#L225), [`test_get_products_default_rental_filter`](../../tests/product/get_products/test_get_products_positive.py#L234)

- **Setup.** Создать один товар для продажи и один товар для аренды с общими брендом и категорией.
- **Execute.** Отдельные запросы `is_rental=true` и `is_rental=false`.
- **Verify.** Ровно соответствующий товар, `total=1`, правильное значение `is_rental`.

На таком же смешанном каталоге отдельно выполнить GET без параметров. Ожидается только товар для продажи, `total=1`. **Контракт не определяет** значение по умолчанию для `is_rental`. В `ProductService::getAllProducts` отсутствие параметра означает `0`. Этот случай отмечен `current_behavior`.

### 8. Фильтр экологичных товаров

**Тесты** — [`test_get_products_eco_friendly_filter`](../../tests/product/get_products/test_get_products_positive.py#L244), [`test_get_products_inactive_eco_filter`](../../tests/product/get_products/test_get_products_positive.py#L255)

- **Setup.** Создать по одному товару с рейтингами CO₂ A, B и C.
- **Execute.** `eco_friendly=true`.
- **Verify.** Товары A и B, `total=2`, `is_eco_friendly=true` у обоих.

**Контракт не определяет** правила фильтрации по рейтингу. Руководство GET/QUERY перечисляет `eco_friendly`. Подсказка в `sprint5/UI/src/app/admin/settings/settings.component.html` описывает значок ECO. Для API выборку A и B задают `Product::scopeWithFilters` и `Product::scopeEcoFriendly`. Вариант `true` отнести к `current_behavior`.

Отдельно проверить `eco_friendly=false` и GET без параметров. Оба запроса возвращают все три товара, `total=3`, для C признак `is_eco_friendly=false`. **Контракт не определяет** поведение при `false` и отсутствии параметра. Эти варианты отмечены `current_behavior`.

### 9. Поиск по части имени через q

**Тесты** — [`test_get_products_search_by_name`](../../tests/product/get_products/test_get_products_positive.py#L265)

- **Setup.** Создать три товара. В двух разных именах использовать общий фрагмент, используя `hammer` в `Small hammer drill` и `Sledgehammers`. Во втором имени фрагмент окружён буквами с обеих сторон. В имени третьего товара совпадения нет, а его описание содержит тот же фрагмент.
- **Execute.** `q=hammer`.
- **Verify.** Только два товара с совпадением в имени, `total=2`. Точное совпадение полей товара.

**Контракт не определяет** поля поиска и правила совпадения для `GET /products`. AC4 требует показать совпадающие товары. Описание поиска по имени в OpenAPI относится к `GET /products/search`. Для этой группы `Product::scopeWithFilters` применяет `LIKE %hammer%` только к `name`. Проверку подстроки внутри слова и исключения совпадений только в описании отнести к `current_behavior`.

### 10. Фильтр по характеристике товара

**Тесты** — [`test_get_products_specification_filter`](../../tests/product/get_products/test_get_products_positive.py#L313)

- **Setup.** Создать четыре товара для продажи. Двум добавить характеристику `Material: Steel`, третьему — обе характеристики `Material: Wood` и `Finish: Steel`, четвёртому задать только `Finish: Steel`.
- **Execute.** `by_spec=Material:Steel`.
- **Verify.** Только два товара с `Material: Steel`, `total=2`. Сопоставить выдачу с записанными при подготовке связями товара и характеристики.

**Контракт не определяет** синтаксис `имя:значение` и проверку пары в одной записи. Руководство GET/QUERY перечисляет `by_spec`. В `Product::scopeWithFilters` оба условия входят в один `whereHas` для характеристик. Третий товар проверяет, что совпадения в разных записях не объединяются. Сценарий отнести к `current_behavior`.

### 11. Пустой результат

**Тесты** — [`test_get_products_empty_catalog`](../../tests/product/get_products/test_get_products_positive.py#L358), [`test_get_products_no_matching_products`](../../tests/product/get_products/test_get_products_positive.py#L367), [`test_get_products_page_beyond_last`](../../tests/product/get_products/test_get_products_positive.py#L89)

Все варианты отмечены `current_behavior`. Проверить HTTP 200, `application/json`, корректный JSON и [схему пустой страницы](../../schemas/get_products.py). Во всех ответах ожидаются `data=[]`, `per_page=9`, `from=null`, `to=null`. **Расхождение с OpenAPI во всех четырёх вариантах.** Схема ответа `GET /products` задаёт для `from` и `to` тип `integer`, а локальный Laravel paginator возвращает `null`. **Контракт не определяет** `last_page=1` при нулевом результате и успешную выдачу за пределами каталога. Для `page=3` отдельно проверять сохранение запрошенного номера и фактического общего количества товаров.

| Setup | Execute | current_page | total | last_page |
| --- | --- | --- | --- | --- |
| Пустой каталог | GET без параметров | 1 | 0 | 1 |
| Два товара с ценами 9.99 и 30.01 без совпадений в именах | `q=no-matching-product` | 1 | 0 | 1 |
| Два товара с ценами 9.99 и 30.01 | `between=price,10,30` | 1 | 0 | 1 |
| 10 товаров | `page=3` | 3 | 10 | 2 |

### 12. Несколько брендов и категорий

**Тесты** — [`test_get_products_multiple_brands_and_categories`](../../tests/product/get_products/test_get_products_positive.py#L178)

Пользовательские критерии AC5 и AC7 описывают множественный выбор, AC8 — пересечение фильтров. Руководство GET/QUERY показывает список категорий через запятую. **Контракт не определяет** формат списка брендов. Для брендов такой же формат использует `Product::scopeWithFilters`. Проверку этого формата в запросах с `by_brand=A,B` отнести к `current_behavior`.

- **Setup.** Создать три бренда A, B, C и три категории X, Y, Z. Создать товары A/X, A/Y, A/Z, B/Y, C/X, C/Z.
- **Execute.** Отдельные запросы `by_brand=A,B`, `by_category=X,Y` и запрос с обоими наборами ID.
- **Verify.** Первый запрос возвращает A/X, A/Y, A/Z, B/Y (`total=4`), второй — A/X, A/Y, B/Y, C/X (`total=4`), третий — A/X, A/Y и B/Y (`total=3`). Проверяются объединение внутри каждого фильтра и пересечение между фильтрами.

### 13. Совместная работа фильтров, сортировки и пагинации

**Тесты** — [`test_get_products_combined_filters_sort_pagination`](../../tests/product/get_products/test_get_products_positive.py#L281)

- **Setup.** Создать 10 товаров бренда A и категории X в порядке цен 20, 19, …, 11. Затем создать два товара A/X по ценам 9.99 и 30.01, товар B/X по цене 10 и товар A/Y по цене 15.50.
- **Execute.** `by_brand=A`, `by_category=X` (подставить реальные ID), `between=price,10,30`, `sort=price,asc`, сначала `page=1`, затем `page=2`.
- **Verify.** После фильтрации `total=10`, `last_page=2`. На первой странице ожидаются ID товаров с ценами 11…19 по возрастанию, на второй — ID товара с ценой 20. Ни один неподходящий товар не влияет на состав, порядок и метаданные страниц.

### 14. Несколько значений и нескольких характеристик

**Тесты** — [`test_get_products_multiple_specifications`](../../tests/product/get_products/test_get_products_positive.py#L334)

Оба варианта отмечены `current_behavior`. **Контракт не определяет** разделители и правила объединения. В `Product::scopeWithFilters` символ `|` задаёт ИЛИ между значениями одной характеристики, запятая — И между разными характеристиками.

- **Setup.** Создать пять товаров с сочетаниями характеристик Material/Color Steel/Red, Steel/Blue, Wood/Red, Wood/Blue и Aluminum/Red.
- **Execute.** `by_spec=Material:Steel|Wood` и отдельно `by_spec=Material:Steel|Wood,Color:Red`.
- **Verify.** Первый вариант включает четыре товара Steel или Wood, `total=4`. Второй — только Steel/Red и Wood/Red, `total=2`. Точные ID определяются из setup.

Покрытие XML и ролей с разрешением `viewStock` требует отдельного согласования.
