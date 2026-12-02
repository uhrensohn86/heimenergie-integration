"""Validated tariff schedule. No implicit backdating of existing settings."""
from datetime import date
from decimal import Decimal, InvalidOperation
import re

MAX_ROWS = 256


def valid_date(value):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('Datum muss JJJJ-MM-TT sein.')
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError('Ungültiges Tarifdatum.') from exc
    if not 1900 <= parsed.year <= 2100:
        raise ValueError('Datum außerhalb des unterstützten Bereichs.')
    return value


def money(value, maximum):
    if not isinstance(value, str) or not re.fullmatch(r'\d{1,5}([.,]\d{1,6})?', value):
        raise ValueError('Ungültiger Preis. Bitte positive Dezimalzahl eingeben.')
    try:
        result = Decimal(value.replace(',', '.'))
    except InvalidOperation as exc:
        raise ValueError('Ungültiger Preis.') from exc
    if not 0 <= result <= maximum:
        raise ValueError('Preis außerhalb des zulässigen Bereichs.')
    return format(result, 'f')


def row(raw):
    if not isinstance(raw, dict):
        raise ValueError('Ungültiger Tarif.')
    return {'date': valid_date(raw.get('date')), 'price': money(raw.get('price'), 100),
            'base': money(raw.get('base'), 10000)}


def validate_state(raw):
    if not isinstance(raw, dict) or type(raw.get('revision')) is not int or raw['revision'] < 0:
        raise ValueError('Ungültige Tarifhistorie.')
    rows = raw.get('rows')
    if not isinstance(rows, list) or len(rows) > MAX_ROWS:
        raise ValueError('Ungültige Tarifliste.')
    rows = sorted((row(r) for r in rows), key=lambda r: r['date'])
    if len({r['date'] for r in rows}) != len(rows):
        raise ValueError('Doppelter Tarifstichtag.')
    return {'revision': raw['revision'], 'rows': rows}


def mutate_state(state, revision, action, *, date_value=None, price=None, base=None, old_date=None):
    state = validate_state(state)
    if type(revision) is not int or revision != state['revision']:
        raise ValueError('Tarifliste wurde geändert. Bitte neu laden.')
    rows = {r['date']: r for r in state['rows']}
    if action == 'delete':
        key = valid_date(old_date)
        if key not in rows:
            raise ValueError('Tarif nicht gefunden.')
        del rows[key]
    elif action in ('add', 'edit'):
        new = row({'date': date_value, 'price': price, 'base': base})
        key = new['date']
        if action == 'edit':
            old = valid_date(old_date)
            if old not in rows:
                raise ValueError('Tarif nicht gefunden.')
            del rows[old]
        if key in rows:
            raise ValueError('Für diesen Stichtag existiert bereits ein Tarif.')
        rows[key] = new
    else:
        raise ValueError('Unbekannte Aktion.')
    return validate_state({'revision': revision + 1, 'rows': list(rows.values())})
