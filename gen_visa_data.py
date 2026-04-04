import json

destinations = [
    ('PT', 'Portugal'), ('ES', 'Spain'), ('EE', 'Estonia'), ('DE', 'Germany'),
    ('AE', 'UAE'), ('HR', 'Croatia'), ('AL', 'Albania'), ('TH', 'Thailand'),
    ('ID', 'Indonesia (Bali)'), ('TR', 'Turkey'), ('MX', 'Mexico'), ('BR', 'Brazil'),
    ('CO', 'Colombia'), ('GE', 'Georgia'), ('MY', 'Malaysia'), ('PH', 'Philippines'),
    ('CR', 'Costa Rica'), ('MU', 'Mauritius'), ('IS', 'Iceland'), ('JP', 'Japan'),
]

origins = ['US', 'GB', 'DE', 'FR', 'JP', 'AU']

visa_free_days = {
    ('US','PT'): 90, ('US','ES'): 90, ('US','EE'): 90, ('US','DE'): 90,
    ('US','AE'): 30, ('US','HR'): 90, ('US','AL'): 90, ('US','TH'): 30,
    ('US','ID'): 30, ('US','TR'): 90, ('US','MX'): 180, ('US','BR'): 90,
    ('US','CO'): 90, ('US','GE'): 365, ('US','MY'): 90, ('US','PH'): 30,
    ('US','CR'): 90, ('US','MU'): 90, ('US','IS'): 90, ('US','JP'): 90,
    ('GB','PT'): 90, ('GB','ES'): 90, ('GB','EE'): 90, ('GB','DE'): 90,
    ('GB','AE'): 30, ('GB','HR'): 90, ('GB','AL'): 90, ('GB','TH'): 30,
    ('GB','ID'): 30, ('GB','TR'): 90, ('GB','MX'): 180, ('GB','BR'): 90,
    ('GB','CO'): 90, ('GB','GE'): 365, ('GB','MY'): 90, ('GB','PH'): 30,
    ('GB','CR'): 90, ('GB','MU'): 90, ('GB','IS'): 90, ('GB','JP'): 90,
    ('DE','PT'): 90, ('DE','ES'): 90, ('DE','EE'): 90, ('DE','DE'): 90,
    ('DE','AE'): 30, ('DE','HR'): 90, ('DE','AL'): 90, ('DE','TH'): 30,
    ('DE','ID'): 30, ('DE','TR'): 90, ('DE','MX'): 180, ('DE','BR'): 90,
    ('DE','CO'): 90, ('DE','GE'): 365, ('DE','MY'): 90, ('DE','PH'): 30,
    ('DE','CR'): 90, ('DE','MU'): 90, ('DE','IS'): 90, ('DE','JP'): 90,
    ('FR','PT'): 90, ('FR','ES'): 90, ('FR','EE'): 90, ('FR','DE'): 90,
    ('FR','AE'): 30, ('FR','HR'): 90, ('FR','AL'): 90, ('FR','TH'): 30,
    ('FR','ID'): 30, ('FR','TR'): 90, ('FR','MX'): 180, ('FR','BR'): 90,
    ('FR','CO'): 90, ('FR','GE'): 365, ('FR','MY'): 90, ('FR','PH'): 30,
    ('FR','CR'): 90, ('FR','MU'): 90, ('FR','IS'): 90, ('FR','JP'): 90,
    ('JP','PT'): 90, ('JP','ES'): 90, ('JP','EE'): 90, ('JP','DE'): 90,
    ('JP','AE'): 30, ('JP','HR'): 90, ('JP','AL'): 90, ('JP','TH'): 30,
    ('JP','ID'): 30, ('JP','TR'): 90, ('JP','MX'): 180, ('JP','BR'): 90,
    ('JP','CO'): 90, ('JP','GE'): 365, ('JP','MY'): 90, ('JP','PH'): 30,
    ('JP','CR'): 90, ('JP','MU'): 90, ('JP','IS'): 90, ('JP','JP'): 90,
    ('AU','PT'): 90, ('AU','ES'): 90, ('AU','EE'): 90, ('AU','DE'): 90,
    ('AU','AE'): 30, ('AU','HR'): 90, ('AU','AL'): 90, ('AU','TH'): 30,
    ('AU','ID'): 30, ('AU','TR'): 90, ('AU','MX'): 180, ('AU','BR'): 90,
    ('AU','CO'): 90, ('AU','GE'): 365, ('AU','MY'): 90, ('AU','PH'): 30,
    ('AU','CR'): 90, ('AU','MU'): 90, ('AU','IS'): 90, ('AU','JP'): 90,
}

dn_programs = {
    'PT':  ('digital_nomad', 180, 365, 75, 'EUR', 'online', 3280, 'EUR'),
    'ES':  ('digital_nomad', 365, 365, 80, 'EUR', 'online', 2700, 'EUR'),
    'EE':  ('digital_nomad', 365, 1095, 100, 'EUR', 'e_visa_portal', 3504, 'EUR'),
    'DE':  ('freelancer', 180, 730, 75, 'EUR', 'consulate', None, None),
    'AE':  ('virtual_work', 365, 365, 287, 'USD', 'e_visa_portal', 3500, 'USD'),
    'HR':  ('digital_nomad', 365, 730, 45, 'EUR', 'online', 2300, 'EUR'),
    'AL':  ('digital_nomad', 365, 365, 50, 'EUR', 'online', 1540, 'EUR'),
    'TH':  ('ltr', 365, 365, 10000, 'THB', 'online', None, None),
    'ID':  ('b211a', 60, 240, 100, 'USD', 'online', None, None),
    'TR':  ('digital_nomad', 180, 360, 60, 'USD', 'online', 1000, 'USD'),
    'BR':  ('digital_nomad', 180, 365, 75, 'USD', 'online', 1500, 'USD'),
    'CO':  ('digital_nomad', 180, 365, 52, 'USD', 'online', 750, 'USD'),
    'GE':  ('visa_free', 365, 365, 0, 'USD', '无需签证', None, None),
    'MY':  ('digital_nomad', 365, 365, 50, 'USD', 'online', 2400, 'USD'),
    'PH':  ('digital_nomad', 365, 365, 50, 'USD', 'online', 2000, 'USD'),
    'CR':  ('digital_nomad', 365, 365, 100, 'USD', 'online', 3000, 'USD'),
    'MU':  ('premium_visa', 365, 365, 0, 'USD', 'online', 1500, 'USD'),
    'IS':  ('long_stay', 90, 180, 80, 'EUR', 'consulate', None, None),
    'JP':  ('digital_nomad', 180, 180, 60, 'USD', 'consulate', 10000, 'USD'),
}

dest_scores = {
    'PT': (7.5, 9.0, 6.5, 8.5), 'ES': (7.5, 8.5, 7.0, 8.0),
    'EE': (8.8, 9.5, 7.5, 9.5), 'DE': (7.5, 7.0, 6.5, 9.0),
    'AE': (8.5, 9.0, 4.0, 9.5), 'HR': (7.8, 8.0, 8.0, 7.5),
    'AL': (7.2, 7.5, 9.0, 6.5), 'TH': (6.5, 7.0, 8.5, 7.0),
    'ID': (6.8, 8.0, 8.5, 5.5), 'TR': (6.5, 7.0, 8.0, 7.0),
    'MX': (7.5, 8.5, 8.5, 6.5), 'BR': (6.5, 7.0, 8.0, 5.5),
    'CO': (6.8, 7.5, 8.5, 5.5), 'GE': (8.0, 9.0, 9.0, 7.0),
    'MY': (7.3, 7.5, 8.5, 7.5), 'PH': (6.2, 7.0, 8.5, 5.0),
    'CR': (7.0, 8.0, 8.0, 6.0), 'MU': (7.5, 8.0, 7.5, 6.5),
    'IS': (7.8, 7.0, 3.5, 9.0), 'JP': (6.0, 6.5, 5.0, 9.0),
}

method_days = {'online': 30, 'consulate': 30, 'e_visa_portal': 15, '无需签证': 0}

dn_restrictions = {
    'digital_nomad': 'Cannot work for local companies',
    'freelancer': 'Must show freelance contracts or business plan',
    'virtual_work': 'Must work for overseas employer',
    'ltr': 'LTR Work visa — Long-Term Resident',
    'b211a': 'Cannot work for Indonesian entities',
    'premium_visa': 'Must prove monthly income',
    'long_stay': 'Can apply for residence after 90 days',
    'visa_free': 'Can stay 1 year visa-free',
}

dn_allowed = {
    'digital_nomad': ['remote_work', 'freelance'],
    'freelancer': ['freelance', 'remote_work'],
    'virtual_work': ['remote_work', 'freelance'],
    'ltr': ['remote_work', 'business'],
    'b211a': ['remote_work', 'tourism', 'business'],
    'premium_visa': ['remote_work', 'freelance', 'tourism'],
    'long_stay': ['remote_work', 'tourism'],
    'visa_free': ['remote_work', 'tourism', 'business'],
}

renewable = {'digital_nomad', 'freelancer', 'virtual_work', 'ltr', 'b211a', 'premium_visa'}

new_entries = []

for origin in origins:
    for dest_code, dest_name in destinations:
        days = visa_free_days.get((origin, dest_code), 90)
        fs, nf, col, inet = dest_scores[dest_code]

        # Visa-free entry
        new_entries.append({
            'id': f'{origin}->{dest_code}:visa_free:2024',
            'origin_country': origin,
            'destination_country': dest_code,
            'destination_name': dest_name,
            'visa_type': 'visa_free',
            'duration_days': days,
            'duration_days_max': days,
            'cost_amount': 0,
            'cost_currency': 'USD',
            'cost_note': f'Visa-free {days} days',
            'application_method': '无需签证',
            'processing_days': 0,
            'income_requirement': None,
            'income_currency': None,
            'allowed_activities': ['tourism', 'short_stay'],
            'restrictions': 'Cannot work remotely for local companies',
            'renewal_possible': False,
            'freedom_score': fs,
            'nomad_friendly': nf,
            'cost_of_living': col,
            'internet_speed': inet,
            'source_url': 'https://visaguide.world',
            'last_verified': '2024-03-01',
            'data_confidence': 'mock',
            'notes': f'{origin} passport holders can stay {dest_name} visa-free for {days} days'
        })

        # DN visa entry
        if dest_code in dn_programs:
            vt, vdays, vmax, vcost, vcurr, vmeth, vincome, vincome_curr = dn_programs[dest_code]
            new_entries.append({
                'id': f'{origin}->{dest_code}:{vt}:2024',
                'origin_country': origin,
                'destination_country': dest_code,
                'destination_name': dest_name,
                'visa_type': vt,
                'duration_days': vdays,
                'duration_days_max': vmax,
                'cost_amount': vcost,
                'cost_currency': vcurr,
                'cost_note': f'{vt} visa fee',
                'application_method': vmeth,
                'processing_days': method_days.get(vmeth, 30),
                'income_requirement': vincome,
                'income_currency': vincome_curr,
                'allowed_activities': dn_allowed.get(vt, ['remote_work']),
                'restrictions': dn_restrictions.get(vt, 'Cannot work for local companies'),
                'renewal_possible': vt in renewable,
                'freedom_score': fs + 0.5,
                'nomad_friendly': nf,
                'cost_of_living': col,
                'internet_speed': inet,
                'source_url': 'https://visaguide.world',
                'last_verified': '2024-03-01',
                'data_confidence': 'mock',
                'notes': f'{origin} passport holders: {vt} visa for {dest_name}'
            })

# Load existing data
with open('backend/data/visa_data.json', 'r') as f:
    existing = json.load(f)

# Merge
all_data = existing + new_entries

with open('backend/data/visa_data.json', 'w') as f:
    json.dump(all_data, f, indent=2, ensure_ascii=False)

print(f'Original entries: {len(existing)}')
print(f'New entries: {len(new_entries)}')
print(f'Total entries: {len(all_data)}')
