"""Deterministic editing/export helpers. No guessing contacts or changing observations."""
import difflib
import re
from event_pipeline import FIELDS

CONTACTS = {
    'stryker': {'name': 'Stryker', 'url': 'https://www.stryker.com/us/en/about/contact.html',
                'scope': 'Official contact directory. Choose your product group and region.'},
    'medtronic': {'name': 'Medtronic', 'url': 'https://www.medtronic.com/en-us/healthcare-professionals/services/service-and-repair/service-directory.html',
                  'scope': 'Official service directory for listed product groups. It directs product complaints to the appropriate phone contact.'},
}


def company_key(value):
    return re.sub(r'[^a-z0-9]', '', value.casefold())


def spelling_notices(text):
    common = {'devcie':'device', 'stoppd':'stopped', 'procedre':'procedure', 'patinet':'patient', 'malfuncton':'malfunction'}
    words = set(re.findall(r'\b[a-z]+\b', text.casefold()))
    return [f'{word} → {replacement}' for word,replacement in common.items() if word in words]


def contact_for(value):
    # Exact canonical spelling only: fuzzy suggestions never determine a destination.
    return CONTACTS.get(company_key(value))


def company_suggestion(value, choices=()):
    if not value.strip() or company_key(value) in CONTACTS:
        return None
    candidates = {company_key(s): s for s in list(choices) + [v['name'] for v in CONTACTS.values()]}
    match = difflib.get_close_matches(company_key(value), candidates, n=1, cutoff=.80)
    return candidates[match[0]] if match and company_key(value) != match[0] else None


def missing_device(device):
    return [name for key, name in [('manufacturer', 'company'), ('device', 'device/model')]
            if device.get(key, '').strip().casefold() in ('', 'unknown', 'not known')]


def export_name(company, suffix='txt'):
    safe = re.sub(r'[^a-zA-Z0-9]+', '-', company).strip('-').lower()[:70] or 'unknown-company'
    return f'{safe}-device-event-draft.{suffix}'


def short_summary(device, facts):
    lines = ['DEVICE EVENT SUMMARY — FOR REVIEW',
             f"Company: {device['manufacturer']} | Device: {device['device']}",
             'Draft only. Not submitted to the manufacturer, FDA, or any institution.', '']
    for key, fact in facts.items():
        lines.append(f"{FIELDS[key]}: {fact['value'] or 'Not provided'}")
    lines.append('\nUnknown or missing details may require manufacturer follow-up. Review before sharing.')
    return '\n'.join(lines)


def handoff_text(company, draft, destination=None):
    return (f'TO: {company} — provider-entered company, not independently verified\n'
            'DELIVERY: Downloaded for your review. This website has not sent this document.\n'
            + ('OFFICIAL CONTACT: ' + destination['url'] + '\n' if destination else
               'CONTACT: No verified destination is configured for this company. Check the product labeling or manufacturer website.\n')
            + '\n' + draft)
