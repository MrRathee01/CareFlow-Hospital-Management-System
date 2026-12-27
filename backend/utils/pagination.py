from flask import request


def get_pagination_params(default_per_page=20, max_per_page=100):
    """Parse ?page= and ?per_page= query params safely."""
    try:
        page = max(1, int(request.args.get('page', 1)))
    except (TypeError, ValueError):
        page = 1

    try:
        per_page = int(request.args.get('per_page', default_per_page))
        per_page = max(1, min(per_page, max_per_page))
    except (TypeError, ValueError):
        per_page = default_per_page

    return page, per_page


def paginate_query(query, serialize_fn=None, default_per_page=20):
    """Execute SQLAlchemy pagination and return items + metadata."""
    page, per_page = get_pagination_params(default_per_page=default_per_page)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    items = [serialize_fn(item) if serialize_fn else item.to_dict() for item in pagination.items]
    return {
        'items': items,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev,
        },
    }
