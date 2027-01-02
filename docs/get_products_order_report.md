# Порядок товаров в GET /products без sort

Локальный Toolshop Sprint 5, 30 декабря 2026 года. Основная серия охватила все 31 оставшийся вариант без sort. Ранее исследованный test_get_products_price_range исключён. На четырёх раскладках сравнили базовый каталог и каталог с 64 дополнительными товарами, исключёнными условиями запроса. Сценарий пустого каталога во всех восьми запусках выполнялся на пустой таблице. У каждого запуска собственные данные, фактический URL проверен на отсутствие sort. Штатный чекер ответа выполнялся без изменений.

Менялись цены и ранги ID диагностических товаров. Для сценария без совпадений сохранили цены за пределами диапазона. Для пагинации каждую кандидатную последовательность вычисляли на всех подходящих товарах, затем брали запрошенную страницу. Для двух товаров возможны только две перестановки, поэтому совпадения с разными критериями проверяли на нескольких раскладках.

## Основная серия

229 из 248 проверок прошли. Все 19 падений — ProductOrderMismatchError. Состав, поля товаров и метаданные в этих ответах совпали с ожиданиями.

В каждой числовой колонке указаны два результата из четырёх: базовый каталог / каталог с фоновыми товарами. Считается точное совпадение последовательности ID всей страницы. Один ответ может совпасть с несколькими критериями. Прочерк означает, что на странице меньше двух товаров.

| Вариант | Товаров на странице | По ID ↑ | По цене ↑ | По вставке | Тест прошёл |
|---|---:|---:|---:|---:|---:|
| `test_get_products_without_parameters` | 2 | 4 / 4 | 3 / 3 | 2 / 2 | 4 / 4 |
| `test_get_products_pagination[9-products-page-1]` | 9 | 4 / 4 | 1 / 1 | 0 / 0 | 4 / 4 |
| `test_get_products_pagination[10-products-page-1]` | 9 | 4 / 4 | 1 / 1 | 0 / 0 | 4 / 4 |
| `test_get_products_pagination[10-products-page-2]` | 1 | — | — | — | 4 / 4 |
| `test_get_products_pagination[18-products-page-1]` | 9 | 4 / 4 | 1 / 1 | 0 / 0 | 4 / 4 |
| `test_get_products_pagination[18-products-page-2]` | 9 | 4 / 4 | 1 / 1 | 0 / 0 | 4 / 4 |
| `test_get_products_without_page_parameter[omitted]` | 9 | 4 / 4 | 1 / 1 | 0 / 0 | 4 / 4 |
| `test_get_products_without_page_parameter[page-1]` | 9 | 4 / 4 | 1 / 1 | 0 / 0 | 4 / 4 |
| `test_get_products_default_page_limit` | 9 | 4 / 4 | 1 / 1 | 0 / 0 | 4 / 4 |
| `test_get_products_page_beyond_last` | 0 | — | — | — | 4 / 4 |
| `test_get_products_brand_and_category[brand]` | 2 | 4 / 4 | 3 / 3 | 2 / 2 | 4 / 4 |
| `test_get_products_brand_and_category[category]` | 2 | 4 / 4 | 1 / 1 | 2 / 2 | 4 / 4 |
| `test_get_products_brand_and_category[combined]` | 1 | — | — | — | 4 / 4 |
| `test_get_products_multiple_brands_and_categories[brands]` | 4 | 4 / 0 | 1 / 0 | 0 / 1 | 4 / 0 |
| `test_get_products_multiple_brands_and_categories[categories]` | 4 | 4 / 0 | 1 / 0 | 1 / 0 | 4 / 0 |
| `test_get_products_multiple_brands_and_categories[combined]` | 3 | 4 / 1 | 1 / 1 | 1 / 1 | 4 / 1 |
| `test_get_products_category_slug[parent]` | 2 | 3 / 3 | 3 / 3 | 0 / 0 | 4 / 4 |
| `test_get_products_category_slug[child]` | 1 | — | — | — | 4 / 4 |
| `test_get_products_rental_filter[rental]` | 1 | — | — | — | 4 / 4 |
| `test_get_products_rental_filter[sale]` | 1 | — | — | — | 4 / 4 |
| `test_get_products_default_rental_filter` | 1 | — | — | — | 4 / 4 |
| `test_get_products_eco_friendly_filter` | 2 | 4 / 2 | 3 / 1 | 2 / 0 | 2 / 4 |
| `test_get_products_inactive_eco_filter[false]` | 3 | 4 / 4 | 1 / 1 | 1 / 1 | 4 / 4 |
| `test_get_products_inactive_eco_filter[omitted]` | 3 | 4 / 4 | 1 / 1 | 1 / 1 | 4 / 4 |
| `test_get_products_search_by_name` | 2 | 4 / 4 | 3 / 3 | 2 / 2 | 4 / 4 |
| `test_get_products_specification_filter` | 2 | 4 / 3 | 3 / 2 | 2 / 3 | 4 / 3 |
| `test_get_products_multiple_specifications[multiple-values]` | 4 | 4 / 1 | 1 / 1 | 0 / 2 | 4 / 1 |
| `test_get_products_multiple_specifications[multiple-specifications]` | 2 | 4 / 2 | 1 / 1 | 2 / 4 | 4 / 2 |
| `test_get_products_empty_catalog` | 0 | — | — | — | 4 / 4 |
| `test_get_products_no_matching_products[name]` | 0 | — | — | — | 4 / 4 |
| `test_get_products_no_matching_products[price-range]` | 0 | — | — | — | 4 / 4 |

## Составные ключи и фильтры

При выборе нескольких брендов на расширенном каталоге все четыре ответа совпали с порядком по ID бренда, затем по ID товара. Для выбора нескольких категорий и для пересечения брендов и категорий все четыре ответа в каждом случае совпали с порядком по ID категории, затем по ID товара. На базовом каталоге все три варианта совпали с возрастанием ID товара.

Для slug родителя все восемь ответов совпали с возрастанием ID категории. Активный экофильтр дал порядок по ID товара в четырёх базовых каталогах и порядок A, B во всех четырёх расширенных. В двух базовых каталогах оба критерия совпали.

## Контрольная серия для характеристик

Ещё 24 независимых запроса, 16 проверок прошли и 8 завершились ProductOrderMismatchError. Все 12 ответов на базовом каталоге совпали с возрастанием ID товара. Все 12 на расширенном совпали с возрастанием ID подходящих записей Material в product_specs. На этих данных тот же порядок получался и по значению характеристики с разрешением равенства по ID записи. Фиксированный вторичный ключ из этого наблюдения не следует.

EXPLAIN эквивалентной выборки на тех же данных начинался с products на базовом каталоге. На расширенном первым читался материализованный подзапрос по характеристикам, а products присоединялась по PRIMARY. Это подтверждение по эквивалентному SQL, а не трассировка соединения API.

## Ответы каждого прогона основной серии

Номера в последовательностях — позиции исходных товаров в порядке их вставки, начиная с 1, без фоновых товаров. Поэтому номера остаются сопоставимыми при изменении случайных ULID. Все три кандидатные колонки учитывают фильтрацию и пагинацию.

| Вариант | Раскладка | Фон | По ID ↑ | По цене ↑ | По вставке | Ответ API |
|---|---:|---:|---|---|---|---|
| `test_get_products_without_parameters` | 1 | 0 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_without_parameters` | 1 | 64 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_without_parameters` | 2 | 0 | 2, 1 | 2, 1 | 1, 2 | 2, 1 |
| `test_get_products_without_parameters` | 2 | 64 | 2, 1 | 2, 1 | 1, 2 | 2, 1 |
| `test_get_products_without_parameters` | 3 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_without_parameters` | 3 | 64 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_without_parameters` | 4 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_without_parameters` | 4 | 64 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_pagination[9-products-page-1]` | 1 | 0 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 9, 8, 7, 6, 5, 4, 3, 2, 1 |
| `test_get_products_pagination[10-products-page-1]` | 1 | 0 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 10, 9, 8, 7, 6, 5, 4, 3, 2 |
| `test_get_products_pagination[10-products-page-2]` | 1 | 0 | 1 | 10 | 10 | 1 |
| `test_get_products_pagination[18-products-page-1]` | 1 | 0 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_pagination[18-products-page-2]` | 1 | 0 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 9, 8, 7, 6, 5, 4, 3, 2, 1 |
| `test_get_products_pagination[9-products-page-1]` | 1 | 64 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 9, 8, 7, 6, 5, 4, 3, 2, 1 |
| `test_get_products_pagination[10-products-page-1]` | 1 | 64 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 10, 9, 8, 7, 6, 5, 4, 3, 2 |
| `test_get_products_pagination[10-products-page-2]` | 1 | 64 | 1 | 10 | 10 | 1 |
| `test_get_products_pagination[18-products-page-1]` | 1 | 64 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_pagination[18-products-page-2]` | 1 | 64 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 9, 8, 7, 6, 5, 4, 3, 2, 1 |
| `test_get_products_pagination[9-products-page-1]` | 2 | 0 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 9, 8, 7, 6, 5, 4, 3, 2, 1 |
| `test_get_products_pagination[10-products-page-1]` | 2 | 0 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 10, 9, 8, 7, 6, 5, 4, 3, 2 |
| `test_get_products_pagination[10-products-page-2]` | 2 | 0 | 1 | 1 | 10 | 1 |
| `test_get_products_pagination[18-products-page-1]` | 2 | 0 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_pagination[18-products-page-2]` | 2 | 0 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 9, 8, 7, 6, 5, 4, 3, 2, 1 |
| `test_get_products_pagination[9-products-page-1]` | 2 | 64 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 9, 8, 7, 6, 5, 4, 3, 2, 1 |
| `test_get_products_pagination[10-products-page-1]` | 2 | 64 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 10, 9, 8, 7, 6, 5, 4, 3, 2 |
| `test_get_products_pagination[10-products-page-2]` | 2 | 64 | 1 | 1 | 10 | 1 |
| `test_get_products_pagination[18-products-page-1]` | 2 | 64 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_pagination[18-products-page-2]` | 2 | 64 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 9, 8, 7, 6, 5, 4, 3, 2, 1 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 9, 8, 7, 6, 5, 4, 3, 2, 1 |
| `test_get_products_pagination[9-products-page-1]` | 3 | 0 | 7, 9, 4, 1, 8, 5, 3, 2, 6 | 5, 3, 8, 1, 6, 4, 9, 2, 7 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 7, 9, 4, 1, 8, 5, 3, 2, 6 |
| `test_get_products_pagination[10-products-page-1]` | 3 | 0 | 7, 9, 4, 1, 8, 5, 3, 2, 10 | 5, 10, 3, 8, 1, 6, 4, 9, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 7, 9, 4, 1, 8, 5, 3, 2, 10 |
| `test_get_products_pagination[10-products-page-2]` | 3 | 0 | 6 | 7 | 10 | 6 |
| `test_get_products_pagination[18-products-page-1]` | 3 | 0 | 18, 14, 7, 12, 16, 11, 13, 15, 9 | 5, 10, 15, 3, 8, 13, 1, 18, 6 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 14, 7, 12, 16, 11, 13, 15, 9 |
| `test_get_products_pagination[18-products-page-2]` | 3 | 0 | 17, 4, 1, 8, 5, 3, 2, 10, 6 | 11, 16, 4, 9, 14, 2, 7, 12, 17 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 17, 4, 1, 8, 5, 3, 2, 10, 6 |
| `test_get_products_pagination[9-products-page-1]` | 3 | 64 | 7, 9, 4, 1, 8, 5, 3, 2, 6 | 5, 3, 8, 1, 6, 4, 9, 2, 7 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 7, 9, 4, 1, 8, 5, 3, 2, 6 |
| `test_get_products_pagination[10-products-page-1]` | 3 | 64 | 7, 9, 4, 1, 8, 5, 3, 2, 10 | 5, 10, 3, 8, 1, 6, 4, 9, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 7, 9, 4, 1, 8, 5, 3, 2, 10 |
| `test_get_products_pagination[10-products-page-2]` | 3 | 64 | 6 | 7 | 10 | 6 |
| `test_get_products_pagination[18-products-page-1]` | 3 | 64 | 18, 14, 7, 12, 16, 11, 13, 15, 9 | 5, 10, 15, 3, 8, 13, 1, 18, 6 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 14, 7, 12, 16, 11, 13, 15, 9 |
| `test_get_products_pagination[18-products-page-2]` | 3 | 64 | 17, 4, 1, 8, 5, 3, 2, 10, 6 | 11, 16, 4, 9, 14, 2, 7, 12, 17 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 17, 4, 1, 8, 5, 3, 2, 10, 6 |
| `test_get_products_pagination[9-products-page-1]` | 4 | 0 | 8, 7, 1, 2, 9, 4, 6, 3, 5 | 7, 5, 3, 8, 1, 6, 4, 9, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 7, 1, 2, 9, 4, 6, 3, 5 |
| `test_get_products_pagination[10-products-page-1]` | 4 | 0 | 8, 10, 7, 1, 2, 9, 4, 6, 3 | 7, 5, 10, 3, 8, 1, 6, 4, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 7, 1, 2, 9, 4, 6, 3 |
| `test_get_products_pagination[10-products-page-2]` | 4 | 0 | 5 | 2 | 10 | 5 |
| `test_get_products_pagination[18-products-page-1]` | 4 | 0 | 8, 10, 13, 7, 1, 2, 9, 12, 11 | 7, 12, 17, 5, 10, 15, 3, 8, 13 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 13, 7, 1, 2, 9, 12, 11 |
| `test_get_products_pagination[18-products-page-2]` | 4 | 0 | 17, 4, 14, 6, 15, 3, 18, 16, 5 | 1, 18, 6, 11, 16, 4, 9, 14, 2 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 17, 4, 14, 6, 15, 3, 18, 16, 5 |
| `test_get_products_pagination[9-products-page-1]` | 4 | 64 | 8, 7, 1, 2, 9, 4, 6, 3, 5 | 7, 5, 3, 8, 1, 6, 4, 9, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 7, 1, 2, 9, 4, 6, 3, 5 |
| `test_get_products_pagination[10-products-page-1]` | 4 | 64 | 8, 10, 7, 1, 2, 9, 4, 6, 3 | 7, 5, 10, 3, 8, 1, 6, 4, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 7, 1, 2, 9, 4, 6, 3 |
| `test_get_products_pagination[10-products-page-2]` | 4 | 64 | 5 | 2 | 10 | 5 |
| `test_get_products_pagination[18-products-page-1]` | 4 | 64 | 8, 10, 13, 7, 1, 2, 9, 12, 11 | 7, 12, 17, 5, 10, 15, 3, 8, 13 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 13, 7, 1, 2, 9, 12, 11 |
| `test_get_products_pagination[18-products-page-2]` | 4 | 64 | 17, 4, 14, 6, 15, 3, 18, 16, 5 | 1, 18, 6, 11, 16, 4, 9, 14, 2 | 10, 11, 12, 13, 14, 15, 16, 17, 18 | 17, 4, 14, 6, 15, 3, 18, 16, 5 |
| `test_get_products_without_page_parameter[omitted]` | 1 | 0 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_without_page_parameter[page-1]` | 1 | 0 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_without_page_parameter[omitted]` | 1 | 64 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_without_page_parameter[page-1]` | 1 | 64 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_without_page_parameter[omitted]` | 2 | 0 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_without_page_parameter[page-1]` | 2 | 0 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_without_page_parameter[omitted]` | 2 | 64 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_without_page_parameter[page-1]` | 2 | 64 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 18, 17, 16, 15, 14, 13, 12, 11, 10 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 17, 16, 15, 14, 13, 12, 11, 10 |
| `test_get_products_without_page_parameter[omitted]` | 3 | 0 | 18, 14, 7, 12, 16, 11, 13, 15, 9 | 5, 10, 15, 3, 8, 13, 1, 18, 6 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 14, 7, 12, 16, 11, 13, 15, 9 |
| `test_get_products_without_page_parameter[page-1]` | 3 | 0 | 18, 14, 7, 12, 16, 11, 13, 15, 9 | 5, 10, 15, 3, 8, 13, 1, 18, 6 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 14, 7, 12, 16, 11, 13, 15, 9 |
| `test_get_products_without_page_parameter[omitted]` | 3 | 64 | 18, 14, 7, 12, 16, 11, 13, 15, 9 | 5, 10, 15, 3, 8, 13, 1, 18, 6 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 14, 7, 12, 16, 11, 13, 15, 9 |
| `test_get_products_without_page_parameter[page-1]` | 3 | 64 | 18, 14, 7, 12, 16, 11, 13, 15, 9 | 5, 10, 15, 3, 8, 13, 1, 18, 6 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 18, 14, 7, 12, 16, 11, 13, 15, 9 |
| `test_get_products_without_page_parameter[omitted]` | 4 | 0 | 8, 10, 13, 7, 1, 2, 9, 12, 11 | 7, 12, 17, 5, 10, 15, 3, 8, 13 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 13, 7, 1, 2, 9, 12, 11 |
| `test_get_products_without_page_parameter[page-1]` | 4 | 0 | 8, 10, 13, 7, 1, 2, 9, 12, 11 | 7, 12, 17, 5, 10, 15, 3, 8, 13 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 13, 7, 1, 2, 9, 12, 11 |
| `test_get_products_without_page_parameter[omitted]` | 4 | 64 | 8, 10, 13, 7, 1, 2, 9, 12, 11 | 7, 12, 17, 5, 10, 15, 3, 8, 13 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 13, 7, 1, 2, 9, 12, 11 |
| `test_get_products_without_page_parameter[page-1]` | 4 | 64 | 8, 10, 13, 7, 1, 2, 9, 12, 11 | 7, 12, 17, 5, 10, 15, 3, 8, 13 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 13, 7, 1, 2, 9, 12, 11 |
| `test_get_products_default_page_limit` | 1 | 0 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 10, 9, 8, 7, 6, 5, 4, 3, 2 |
| `test_get_products_default_page_limit` | 1 | 64 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 10, 9, 8, 7, 6, 5, 4, 3, 2 |
| `test_get_products_default_page_limit` | 2 | 0 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 10, 9, 8, 7, 6, 5, 4, 3, 2 |
| `test_get_products_default_page_limit` | 2 | 64 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 10, 9, 8, 7, 6, 5, 4, 3, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 10, 9, 8, 7, 6, 5, 4, 3, 2 |
| `test_get_products_default_page_limit` | 3 | 0 | 7, 9, 4, 1, 8, 5, 3, 2, 10 | 5, 10, 3, 8, 1, 6, 4, 9, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 7, 9, 4, 1, 8, 5, 3, 2, 10 |
| `test_get_products_default_page_limit` | 3 | 64 | 7, 9, 4, 1, 8, 5, 3, 2, 10 | 5, 10, 3, 8, 1, 6, 4, 9, 2 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 7, 9, 4, 1, 8, 5, 3, 2, 10 |
| `test_get_products_default_page_limit` | 4 | 0 | 8, 10, 7, 1, 2, 9, 4, 6, 3 | 7, 5, 10, 3, 8, 1, 6, 4, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 7, 1, 2, 9, 4, 6, 3 |
| `test_get_products_default_page_limit` | 4 | 64 | 8, 10, 7, 1, 2, 9, 4, 6, 3 | 7, 5, 10, 3, 8, 1, 6, 4, 9 | 1, 2, 3, 4, 5, 6, 7, 8, 9 | 8, 10, 7, 1, 2, 9, 4, 6, 3 |
| `test_get_products_page_beyond_last` | 1 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_page_beyond_last` | 1 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_page_beyond_last` | 2 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_page_beyond_last` | 2 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_page_beyond_last` | 3 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_page_beyond_last` | 3 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_page_beyond_last` | 4 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_page_beyond_last` | 4 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_brand_and_category[brand]` | 1 | 0 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_brand_and_category[category]` | 1 | 0 | 3, 1 | 1, 3 | 1, 3 | 3, 1 |
| `test_get_products_brand_and_category[combined]` | 1 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_brand_and_category[brand]` | 1 | 64 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_brand_and_category[category]` | 1 | 64 | 3, 1 | 1, 3 | 1, 3 | 3, 1 |
| `test_get_products_brand_and_category[combined]` | 1 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_brand_and_category[brand]` | 2 | 0 | 2, 1 | 2, 1 | 1, 2 | 2, 1 |
| `test_get_products_brand_and_category[category]` | 2 | 0 | 3, 1 | 3, 1 | 1, 3 | 3, 1 |
| `test_get_products_brand_and_category[combined]` | 2 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_brand_and_category[brand]` | 2 | 64 | 2, 1 | 2, 1 | 1, 2 | 2, 1 |
| `test_get_products_brand_and_category[category]` | 2 | 64 | 3, 1 | 3, 1 | 1, 3 | 3, 1 |
| `test_get_products_brand_and_category[combined]` | 2 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_brand_and_category[brand]` | 3 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_brand_and_category[category]` | 3 | 0 | 1, 3 | 3, 1 | 1, 3 | 1, 3 |
| `test_get_products_brand_and_category[combined]` | 3 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_brand_and_category[brand]` | 3 | 64 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_brand_and_category[category]` | 3 | 64 | 1, 3 | 3, 1 | 1, 3 | 1, 3 |
| `test_get_products_brand_and_category[combined]` | 3 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_brand_and_category[brand]` | 4 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_brand_and_category[category]` | 4 | 0 | 1, 3 | 3, 1 | 1, 3 | 1, 3 |
| `test_get_products_brand_and_category[combined]` | 4 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_brand_and_category[brand]` | 4 | 64 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_brand_and_category[category]` | 4 | 64 | 1, 3 | 3, 1 | 1, 3 | 1, 3 |
| `test_get_products_brand_and_category[combined]` | 4 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_multiple_brands_and_categories[brands]` | 1 | 0 | 4, 3, 2, 1 | 1, 2, 3, 4 | 1, 2, 3, 4 | 4, 3, 2, 1 |
| `test_get_products_multiple_brands_and_categories[categories]` | 1 | 0 | 5, 4, 2, 1 | 1, 2, 4, 5 | 1, 2, 4, 5 | 5, 4, 2, 1 |
| `test_get_products_multiple_brands_and_categories[combined]` | 1 | 0 | 4, 2, 1 | 1, 2, 4 | 1, 2, 4 | 4, 2, 1 |
| `test_get_products_multiple_brands_and_categories[brands]` | 1 | 64 | 4, 3, 2, 1 | 1, 2, 3, 4 | 1, 2, 3, 4 | 3, 2, 1, 4 |
| `test_get_products_multiple_brands_and_categories[categories]` | 1 | 64 | 5, 4, 2, 1 | 1, 2, 4, 5 | 1, 2, 4, 5 | 5, 1, 4, 2 |
| `test_get_products_multiple_brands_and_categories[combined]` | 1 | 64 | 4, 2, 1 | 1, 2, 4 | 1, 2, 4 | 1, 4, 2 |
| `test_get_products_multiple_brands_and_categories[brands]` | 2 | 0 | 4, 3, 2, 1 | 4, 3, 2, 1 | 1, 2, 3, 4 | 4, 3, 2, 1 |
| `test_get_products_multiple_brands_and_categories[categories]` | 2 | 0 | 5, 4, 2, 1 | 5, 4, 2, 1 | 1, 2, 4, 5 | 5, 4, 2, 1 |
| `test_get_products_multiple_brands_and_categories[combined]` | 2 | 0 | 4, 2, 1 | 4, 2, 1 | 1, 2, 4 | 4, 2, 1 |
| `test_get_products_multiple_brands_and_categories[brands]` | 2 | 64 | 4, 3, 2, 1 | 4, 3, 2, 1 | 1, 2, 3, 4 | 3, 2, 1, 4 |
| `test_get_products_multiple_brands_and_categories[categories]` | 2 | 64 | 5, 4, 2, 1 | 5, 4, 2, 1 | 1, 2, 4, 5 | 5, 1, 4, 2 |
| `test_get_products_multiple_brands_and_categories[combined]` | 2 | 64 | 4, 2, 1 | 4, 2, 1 | 1, 2, 4 | 1, 4, 2 |
| `test_get_products_multiple_brands_and_categories[brands]` | 3 | 0 | 4, 1, 3, 2 | 3, 1, 4, 2 | 1, 2, 3, 4 | 4, 1, 3, 2 |
| `test_get_products_multiple_brands_and_categories[categories]` | 3 | 0 | 4, 1, 5, 2 | 5, 1, 4, 2 | 1, 2, 4, 5 | 4, 1, 5, 2 |
| `test_get_products_multiple_brands_and_categories[combined]` | 3 | 0 | 4, 1, 2 | 1, 4, 2 | 1, 2, 4 | 4, 1, 2 |
| `test_get_products_multiple_brands_and_categories[brands]` | 3 | 64 | 4, 1, 3, 2 | 3, 1, 4, 2 | 1, 2, 3, 4 | 1, 3, 2, 4 |
| `test_get_products_multiple_brands_and_categories[categories]` | 3 | 64 | 4, 1, 5, 2 | 5, 1, 4, 2 | 1, 2, 4, 5 | 1, 5, 4, 2 |
| `test_get_products_multiple_brands_and_categories[combined]` | 3 | 64 | 4, 1, 2 | 1, 4, 2 | 1, 2, 4 | 1, 4, 2 |
| `test_get_products_multiple_brands_and_categories[brands]` | 4 | 0 | 1, 2, 4, 3 | 3, 1, 4, 2 | 1, 2, 3, 4 | 1, 2, 4, 3 |
| `test_get_products_multiple_brands_and_categories[categories]` | 4 | 0 | 1, 2, 4, 5 | 5, 1, 4, 2 | 1, 2, 4, 5 | 1, 2, 4, 5 |
| `test_get_products_multiple_brands_and_categories[combined]` | 4 | 0 | 1, 2, 4 | 1, 4, 2 | 1, 2, 4 | 1, 2, 4 |
| `test_get_products_multiple_brands_and_categories[brands]` | 4 | 64 | 1, 2, 4, 3 | 3, 1, 4, 2 | 1, 2, 3, 4 | 1, 2, 3, 4 |
| `test_get_products_multiple_brands_and_categories[categories]` | 4 | 64 | 1, 2, 4, 5 | 5, 1, 4, 2 | 1, 2, 4, 5 | 1, 5, 2, 4 |
| `test_get_products_multiple_brands_and_categories[combined]` | 4 | 64 | 1, 2, 4 | 1, 4, 2 | 1, 2, 4 | 1, 2, 4 |
| `test_get_products_category_slug[parent]` | 1 | 0 | 3, 1 | 1, 3 | 1, 3 | 3, 1 |
| `test_get_products_category_slug[child]` | 1 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_category_slug[parent]` | 1 | 64 | 3, 1 | 1, 3 | 1, 3 | 3, 1 |
| `test_get_products_category_slug[child]` | 1 | 64 | 2 | 2 | 2 | 2 |
| `test_get_products_category_slug[parent]` | 2 | 0 | 3, 1 | 3, 1 | 1, 3 | 3, 1 |
| `test_get_products_category_slug[child]` | 2 | 0 | 3 | 3 | 3 | 3 |
| `test_get_products_category_slug[parent]` | 2 | 64 | 3, 2 | 3, 2 | 2, 3 | 3, 2 |
| `test_get_products_category_slug[child]` | 2 | 64 | 2 | 2 | 2 | 2 |
| `test_get_products_category_slug[parent]` | 3 | 0 | 3, 2 | 3, 2 | 2, 3 | 3, 2 |
| `test_get_products_category_slug[child]` | 3 | 0 | 3 | 3 | 3 | 3 |
| `test_get_products_category_slug[parent]` | 3 | 64 | 3, 2 | 3, 2 | 2, 3 | 3, 2 |
| `test_get_products_category_slug[child]` | 3 | 64 | 2 | 2 | 2 | 2 |
| `test_get_products_category_slug[parent]` | 4 | 0 | 2, 3 | 3, 2 | 2, 3 | 3, 2 |
| `test_get_products_category_slug[child]` | 4 | 0 | 2 | 2 | 2 | 2 |
| `test_get_products_category_slug[parent]` | 4 | 64 | 2, 3 | 3, 2 | 2, 3 | 3, 2 |
| `test_get_products_category_slug[child]` | 4 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_rental_filter[rental]` | 1 | 0 | 2 | 2 | 2 | 2 |
| `test_get_products_rental_filter[sale]` | 1 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_rental_filter[rental]` | 1 | 64 | 2 | 2 | 2 | 2 |
| `test_get_products_rental_filter[sale]` | 1 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_rental_filter[rental]` | 2 | 0 | 2 | 2 | 2 | 2 |
| `test_get_products_rental_filter[sale]` | 2 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_rental_filter[rental]` | 2 | 64 | 2 | 2 | 2 | 2 |
| `test_get_products_rental_filter[sale]` | 2 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_rental_filter[rental]` | 3 | 0 | 2 | 2 | 2 | 2 |
| `test_get_products_rental_filter[sale]` | 3 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_rental_filter[rental]` | 3 | 64 | 2 | 2 | 2 | 2 |
| `test_get_products_rental_filter[sale]` | 3 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_rental_filter[rental]` | 4 | 0 | 2 | 2 | 2 | 2 |
| `test_get_products_rental_filter[sale]` | 4 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_rental_filter[rental]` | 4 | 64 | 2 | 2 | 2 | 2 |
| `test_get_products_rental_filter[sale]` | 4 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_default_rental_filter` | 1 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_default_rental_filter` | 1 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_default_rental_filter` | 2 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_default_rental_filter` | 2 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_default_rental_filter` | 3 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_default_rental_filter` | 3 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_default_rental_filter` | 4 | 0 | 1 | 1 | 1 | 1 |
| `test_get_products_default_rental_filter` | 4 | 64 | 1 | 1 | 1 | 1 |
| `test_get_products_eco_friendly_filter` | 1 | 0 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_eco_friendly_filter` | 1 | 64 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_eco_friendly_filter` | 2 | 0 | 2, 1 | 2, 1 | 1, 2 | 2, 1 |
| `test_get_products_eco_friendly_filter` | 2 | 64 | 2, 1 | 2, 1 | 1, 2 | 2, 1 |
| `test_get_products_eco_friendly_filter` | 3 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_eco_friendly_filter` | 3 | 64 | 1, 2 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_eco_friendly_filter` | 4 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_eco_friendly_filter` | 4 | 64 | 1, 2 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_inactive_eco_filter[false]` | 1 | 0 | 3, 2, 1 | 1, 2, 3 | 1, 2, 3 | 3, 2, 1 |
| `test_get_products_inactive_eco_filter[omitted]` | 1 | 0 | 3, 2, 1 | 1, 2, 3 | 1, 2, 3 | 3, 2, 1 |
| `test_get_products_inactive_eco_filter[false]` | 1 | 64 | 3, 2, 1 | 1, 2, 3 | 1, 2, 3 | 3, 2, 1 |
| `test_get_products_inactive_eco_filter[omitted]` | 1 | 64 | 3, 2, 1 | 1, 2, 3 | 1, 2, 3 | 3, 2, 1 |
| `test_get_products_inactive_eco_filter[false]` | 2 | 0 | 3, 2, 1 | 3, 2, 1 | 1, 2, 3 | 3, 2, 1 |
| `test_get_products_inactive_eco_filter[omitted]` | 2 | 0 | 3, 2, 1 | 3, 2, 1 | 1, 2, 3 | 3, 2, 1 |
| `test_get_products_inactive_eco_filter[false]` | 2 | 64 | 3, 2, 1 | 3, 2, 1 | 1, 2, 3 | 3, 2, 1 |
| `test_get_products_inactive_eco_filter[omitted]` | 2 | 64 | 3, 2, 1 | 3, 2, 1 | 1, 2, 3 | 3, 2, 1 |
| `test_get_products_inactive_eco_filter[false]` | 3 | 0 | 1, 3, 2 | 3, 1, 2 | 1, 2, 3 | 1, 3, 2 |
| `test_get_products_inactive_eco_filter[omitted]` | 3 | 0 | 1, 3, 2 | 3, 1, 2 | 1, 2, 3 | 1, 3, 2 |
| `test_get_products_inactive_eco_filter[false]` | 3 | 64 | 1, 3, 2 | 3, 1, 2 | 1, 2, 3 | 1, 3, 2 |
| `test_get_products_inactive_eco_filter[omitted]` | 3 | 64 | 1, 3, 2 | 3, 1, 2 | 1, 2, 3 | 1, 3, 2 |
| `test_get_products_inactive_eco_filter[false]` | 4 | 0 | 1, 2, 3 | 3, 1, 2 | 1, 2, 3 | 1, 2, 3 |
| `test_get_products_inactive_eco_filter[omitted]` | 4 | 0 | 1, 2, 3 | 3, 1, 2 | 1, 2, 3 | 1, 2, 3 |
| `test_get_products_inactive_eco_filter[false]` | 4 | 64 | 1, 2, 3 | 3, 1, 2 | 1, 2, 3 | 1, 2, 3 |
| `test_get_products_inactive_eco_filter[omitted]` | 4 | 64 | 1, 2, 3 | 3, 1, 2 | 1, 2, 3 | 1, 2, 3 |
| `test_get_products_search_by_name` | 1 | 0 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_search_by_name` | 1 | 64 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_search_by_name` | 2 | 0 | 2, 1 | 2, 1 | 1, 2 | 2, 1 |
| `test_get_products_search_by_name` | 2 | 64 | 2, 1 | 2, 1 | 1, 2 | 2, 1 |
| `test_get_products_search_by_name` | 3 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_search_by_name` | 3 | 64 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_search_by_name` | 4 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_search_by_name` | 4 | 64 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_specification_filter` | 1 | 0 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_specification_filter` | 1 | 64 | 2, 1 | 1, 2 | 1, 2 | 2, 1 |
| `test_get_products_specification_filter` | 2 | 0 | 2, 1 | 2, 1 | 1, 2 | 2, 1 |
| `test_get_products_specification_filter` | 2 | 64 | 2, 1 | 2, 1 | 1, 2 | 1, 2 |
| `test_get_products_specification_filter` | 3 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_specification_filter` | 3 | 64 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_specification_filter` | 4 | 0 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_specification_filter` | 4 | 64 | 1, 2 | 1, 2 | 1, 2 | 1, 2 |
| `test_get_products_multiple_specifications[multiple-values]` | 1 | 0 | 4, 3, 2, 1 | 1, 2, 3, 4 | 1, 2, 3, 4 | 4, 3, 2, 1 |
| `test_get_products_multiple_specifications[multiple-specifications]` | 1 | 0 | 3, 1 | 1, 3 | 1, 3 | 3, 1 |
| `test_get_products_multiple_specifications[multiple-values]` | 1 | 64 | 4, 3, 2, 1 | 1, 2, 3, 4 | 1, 2, 3, 4 | 1, 2, 3, 4 |
| `test_get_products_multiple_specifications[multiple-specifications]` | 1 | 64 | 3, 1 | 1, 3 | 1, 3 | 1, 3 |
| `test_get_products_multiple_specifications[multiple-values]` | 2 | 0 | 4, 3, 2, 1 | 4, 3, 2, 1 | 1, 2, 3, 4 | 4, 3, 2, 1 |
| `test_get_products_multiple_specifications[multiple-specifications]` | 2 | 0 | 3, 1 | 3, 1 | 1, 3 | 3, 1 |
| `test_get_products_multiple_specifications[multiple-values]` | 2 | 64 | 4, 3, 2, 1 | 4, 3, 2, 1 | 1, 2, 3, 4 | 1, 3, 2, 4 |
| `test_get_products_multiple_specifications[multiple-specifications]` | 2 | 64 | 3, 1 | 3, 1 | 1, 3 | 1, 3 |
| `test_get_products_multiple_specifications[multiple-values]` | 3 | 0 | 4, 1, 3, 2 | 3, 1, 4, 2 | 1, 2, 3, 4 | 4, 1, 3, 2 |
| `test_get_products_multiple_specifications[multiple-specifications]` | 3 | 0 | 1, 3 | 3, 1 | 1, 3 | 1, 3 |
| `test_get_products_multiple_specifications[multiple-values]` | 3 | 64 | 4, 1, 3, 2 | 3, 1, 4, 2 | 1, 2, 3, 4 | 1, 2, 3, 4 |
| `test_get_products_multiple_specifications[multiple-specifications]` | 3 | 64 | 1, 3 | 3, 1 | 1, 3 | 1, 3 |
| `test_get_products_multiple_specifications[multiple-values]` | 4 | 0 | 1, 2, 4, 3 | 3, 1, 4, 2 | 1, 2, 3, 4 | 1, 2, 4, 3 |
| `test_get_products_multiple_specifications[multiple-specifications]` | 4 | 0 | 1, 3 | 3, 1 | 1, 3 | 1, 3 |
| `test_get_products_multiple_specifications[multiple-values]` | 4 | 64 | 1, 2, 4, 3 | 3, 1, 4, 2 | 1, 2, 3, 4 | 1, 2, 4, 3 |
| `test_get_products_multiple_specifications[multiple-specifications]` | 4 | 64 | 1, 3 | 3, 1 | 1, 3 | 1, 3 |
| `test_get_products_empty_catalog` | 1 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_empty_catalog` | 1 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_empty_catalog` | 2 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_empty_catalog` | 2 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_empty_catalog` | 3 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_empty_catalog` | 3 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_empty_catalog` | 4 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_empty_catalog` | 4 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[name]` | 1 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[price-range]` | 1 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[name]` | 1 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[price-range]` | 1 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[name]` | 2 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[price-range]` | 2 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[name]` | 2 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[price-range]` | 2 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[name]` | 3 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[price-range]` | 3 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[name]` | 3 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[price-range]` | 3 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[name]` | 4 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[price-range]` | 4 | 0 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[name]` | 4 | 64 | ∅ | ∅ | ∅ | ∅ |
| `test_get_products_no_matching_products[price-range]` | 4 | 64 | ∅ | ∅ | ∅ | ∅ |
