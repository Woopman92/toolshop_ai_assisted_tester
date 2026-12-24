"""JSON Schema for a successful guest product catalog response."""

GET_PRODUCTS_SCHEMA = {
    '$schema': 'https://json-schema.org/draft/2020-12/schema',
    'type': 'object',
    'required': ['current_page', 'data', 'from', 'last_page', 'per_page', 'to', 'total'],
    'properties': {
        'current_page': {'type': 'integer'},
        'from': {'type': 'integer'},
        'last_page': {'type': 'integer'},
        'per_page': {'type': 'integer'},
        'to': {'type': 'integer'},
        'total': {'type': 'integer'},
        'data': {
            'type': 'array',
            'items': {
                'type': 'object',
                'required': [
                    'id',
                    'name',
                    'description',
                    'price',
                    'is_location_offer',
                    'is_rental',
                    'in_stock',
                    'co2_rating',
                    'is_eco_friendly',
                    'brand',
                    'category',
                    'product_image'
                ],
                'properties': {
                    'id': {'type': 'string'},
                    'name': {'type': 'string'},
                    'description': {'type': 'string'},
                    'price': {'type': 'number'},
                    'is_location_offer': {'type': 'boolean'},
                    'is_rental': {'type': 'boolean'},
                    'in_stock': {'type': 'boolean'},
                    'co2_rating': {'type': 'string'},
                    'is_eco_friendly': {'type': 'boolean'},
                    'brand': {
                        'type': 'object',
                        'required': ['id', 'name'],
                        'properties': {
                            'id': {'type': 'string'},
                            'name': {'type': 'string'},
                        },
                    },
                    'category': {
                        'type': 'object',
                        'required': ['id', 'name', 'slug'],
                        'properties': {
                            'id': {'type': 'string'},
                            'name': {'type': 'string'},
                            'slug': {'type': 'string'},
                        },
                    },
                    'product_image': {
                        'type': 'object',
                        'required': ['id', 'by_name', 'by_url', 'source_name', 'source_url', 'file_name', 'title'],
                        'properties': {
                            'id': {'type': 'string'},
                            'by_name': {'type': 'string'},
                            'by_url': {'type': 'string'},
                            'source_name': {'type': 'string'},
                            'source_url': {'type': 'string'},
                            'file_name': {'type': 'string'},
                            'title': {'type': 'string'},
                        },
                    },
                },
            },
        },
    },
}

# The local paginator returns null boundaries on empty pages, unlike OpenAPI.
GET_PRODUCTS_EMPTY_PAGE_SCHEMA = {
    **GET_PRODUCTS_SCHEMA,
    'properties': {
        **GET_PRODUCTS_SCHEMA['properties'],
        'from': {'type': 'null'},
        'to': {'type': 'null'},
        'data': {'type': 'array', 'maxItems': 0},
    },
}
