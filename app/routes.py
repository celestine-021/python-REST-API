from flask import Blueprint, jsonify, request
import requests

from . import models

bp = Blueprint('api', __name__)


@bp.route('/items', methods=['GET'])
def list_items():
    return jsonify(models.list_items())


@bp.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    item = models.get_item(item_id)
    if not item:
        return jsonify({'error': 'not found'}), 404
    return jsonify(item)


@bp.route('/items', methods=['POST'])
def create_item():
    data = request.get_json() or {}
    if not data.get('name'):
        return jsonify({'error': 'name required'}), 400
    item = models.add_item({
        'name': data.get('name'),
        'barcode': data.get('barcode'),
        'quantity': data.get('quantity', 0),
        'price': data.get('price', 0.0),
    })
    return jsonify(item), 201


@bp.route('/items/<int:item_id>', methods=['PATCH'])
def patch_item(item_id):
    data = request.get_json() or {}
    item = models.update_item(item_id, data)
    if not item:
        return jsonify({'error': 'not found'}), 404
    return jsonify(item)


@bp.route('/items/<int:item_id>', methods=['DELETE'])
def delete_item_route(item_id):
    ok = models.delete_item(item_id)
    if not ok:
        return jsonify({'error': 'not found'}), 404
    return jsonify({'deleted': True})


# External API integration (OpenFoodFacts)
@bp.route('/external', methods=['GET'])
def external_lookup():
    barcode = request.args.get('barcode')
    name = request.args.get('name')
    if barcode:
        url = f'https://world.openfoodfacts.org/api/v0/product/{barcode}.json'
        r = requests.get(url, timeout=5)
        if r.status_code != 200:
            return jsonify({'error': 'external api error'}), 502
        data = r.json()
        if data.get('status') != 1:
            return jsonify({'found': False})
        prod = data.get('product', {})
        return jsonify({'found': True, 'product': {
            'name': prod.get('product_name'),
            'brands': prod.get('brands'),
            'barcode': barcode
        }})
    if name:
        params = {'search_terms': name, 'search_simple': 1, 'action': 'process', 'json': 1}
        url = 'https://world.openfoodfacts.org/cgi/search.pl'
        r = requests.get(url, params=params, timeout=5)
        if r.status_code != 200:
            return jsonify({'error': 'external api error'}), 502
        data = r.json()
        products = data.get('products', [])[:5]
        results = []
        for p in products:
            results.append({'name': p.get('product_name'), 'brands': p.get('brands'), 'barcode': p.get('code')})
        return jsonify({'found': len(results) > 0, 'results': results})
    return jsonify({'error': 'barcode or name required'}), 400


@bp.route('/items/from_external', methods=['POST'])
def add_from_external():
    data = request.get_json() or {}
    barcode = data.get('barcode')
    if not barcode:
        return jsonify({'error': 'barcode required'}), 400
    # reuse external lookup
    url = f'https://world.openfoodfacts.org/api/v0/product/{barcode}.json'
    r = requests.get(url, timeout=5)
    if r.status_code != 200:
        return jsonify({'error': 'external api error'}), 502
    j = r.json()
    if j.get('status') != 1:
        return jsonify({'error': 'product not found'}), 404
    prod = j.get('product', {})
    item = models.add_item({
        'name': prod.get('product_name') or prod.get('generic_name') or 'Unknown',
        'barcode': barcode,
        'quantity': data.get('quantity', 0),
        'price': data.get('price', 0.0),
    })
    return jsonify(item), 201
