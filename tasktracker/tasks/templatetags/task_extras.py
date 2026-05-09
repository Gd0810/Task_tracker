from django import template
import datetime

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Get item from dict by key: {{ mydict|get_item:key }}"""
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None


@register.filter
def previous_day(date):
    """Return the previous day"""
    if date:
        return date - datetime.timedelta(days=1)
    return None


@register.filter
def next_day(date):
    """Return the next day"""
    if date:
        return date + datetime.timedelta(days=1)
    return None


@register.filter
def split(value, delimiter=','):
    """Split a string by delimiter"""
    return value.split(delimiter)


@register.filter
def multiply(value, arg):
    return value * arg


@register.filter
def percentage(value, total):
    if total == 0:
        return 0
    return round((value / total) * 100)
