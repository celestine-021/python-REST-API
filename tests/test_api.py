import pytest
from app import create_app
from app import models
import json
from unittest.mock import patch


@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as c:
        models.clear_inventory()
        yield c


def test_crud(client):
    # create
    rv = client.post('/items', json={'name': 'Apple', 'quantity': 10, 'price': 0.5})
    assert rv.status_code == 201
    data = rv.get_json()
    assert data['id'] == 1

    # list
    rv = client.get('/items')
    assert rv.status_code == 200
    items = rv.get_json()
    assert len(items) == 1

    # get
    rv = client.get('/items/1')
    assert rv.status_code == 200

    # patch
    rv = client.patch('/items/1', json={'quantity': 5})
    assert rv.status_code == 200
    assert rv.get_json()['quantity'] == 5

    # delete
    rv = client.delete('/items/1')
    assert rv.status_code == 200


def test_external_lookup_by_barcode(client):
    fake_response = {'status': 1, 'product': {'product_name': 'Test Product', 'brands': 'Acme'}}

    with patch('app.routes.requests.get') as mocked_get:
        class R:
            status_code = 200
            def json(self):
                return fake_response

        mocked_get.return_value = R()
        rv = client.get('/external', query_string={'barcode': '12345'})
        assert rv.status_code == 200
        j = rv.get_json()
        assert j['found'] is True
        assert j['product']['name'] == 'Test Product'
