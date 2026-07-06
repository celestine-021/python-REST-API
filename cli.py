import click
import requests
import json

BASE = 'http://127.0.0.1:5000'


@click.group()
def cli():
    pass


@cli.command()
def list_items():
    r = requests.get(f'{BASE}/items')
    print(json.dumps(r.json(), indent=2))


@cli.command()
@click.option('--name', prompt=True)
@click.option('--barcode', default=None)
@click.option('--quantity', default=0)
@click.option('--price', default=0.0)
def add(name, barcode, quantity, price):
    payload = {'name': name, 'barcode': barcode, 'quantity': quantity, 'price': price}
    r = requests.post(f'{BASE}/items', json=payload)
    print(r.status_code, r.json())


@cli.command()
@click.argument('item_id', type=int)
def delete(item_id):
    r = requests.delete(f'{BASE}/items/{item_id}')
    print(r.status_code, r.json())


@cli.command()
@click.argument('barcode')
def fetch(barcode):
    r = requests.get(f'{BASE}/external', params={'barcode': barcode})
    print(r.status_code, r.json())


if __name__ == '__main__':
    cli()
