"""Small presentation helpers; no model calls or provider data storage."""
from contextlib import contextmanager
from html import escape
from pathlib import Path

import streamlit as st


def style_page():
    st.html((Path(__file__).parent / 'assets' / 'provider.css').read_text(encoding='utf-8'))


def brand():
    st.html('''<div class="di-brand"><span class="di-brand-mark" aria-hidden="true">d<span>i</span></span>
    <span>Device Insight<small>A clearer record of what happened.</small></span></div>''')


def stepper(step):
    labels = ['Device', 'Describe', 'Check details', 'Download']
    items = []
    for number, label in enumerate(labels, 1):
        current = ' aria-current="step"' if number == step else ''
        status = 'done' if number < step else 'current' if number == step else 'next'
        items.append(f'<li class="{status}"{current}><span class="di-step-number">{number}</span><span>{label}</span></li>')
    st.html('<nav class="di-steps" aria-label="Event documentation steps"><ol>' + ''.join(items) + '</ol></nav>')


def device_note(device):
    st.html('<div class="di-device"><span>YOUR DEVICE</span><strong>' +
            escape(device['device']) + '</strong><span>' + escape(device['manufacturer']) + '</span></div>')


def fact_summary(facts, labels):
    rows = []
    for field, fact in facts.items():
        if fact['status'] == 'unanswered':
            continue
        badge = '<span class="di-unknown">Unknown</span>' if fact['status'] == 'unknown' else ''
        rows.append('<div class="di-fact"><dt>' + escape(labels[field]) + '</dt><dd>' +
                    escape(fact['value']) + badge + '</dd></div>')
    if rows:
        st.html('<dl class="di-facts">' + ''.join(rows) + '</dl>')


@contextmanager
def working(message, detail='This may take a moment.'):
    """An accessible fan shown only for the lifetime of real work."""
    slot = st.empty()
    slot.html('''<div class="di-working" role="status" aria-live="polite" aria-atomic="true">
      <svg class="di-fan" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
        <rect x="2" y="2" width="60" height="60" rx="14" fill="#f4f5ef" stroke="#ccd7ca"/>
        <circle cx="32" cy="32" r="23" fill="none" stroke="#dce4d8"/>
        <g class="di-fan-rotor" fill="#587b68">
          <path d="M30 30C16 25 16 13 26 12C37 11 41 21 34 30Z"/>
          <path d="M30 30C16 25 16 13 26 12C37 11 41 21 34 30Z" transform="rotate(90 32 32)"/>
          <path d="M30 30C16 25 16 13 26 12C37 11 41 21 34 30Z" transform="rotate(180 32 32)"/>
          <path d="M30 30C16 25 16 13 26 12C37 11 41 21 34 30Z" transform="rotate(270 32 32)"/>
        </g><circle cx="32" cy="32" r="5" fill="#dcb36b" stroke="#f4f5ef" stroke-width="2"/>
      </svg><div><strong>''' + escape(message) + '</strong><p>' + escape(detail) + '</p></div></div>')
    try:
        yield
    finally:
        slot.empty()
