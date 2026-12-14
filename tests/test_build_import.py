"""Regression tests for PoE2 1.0 build import and trade filters."""
import json
import os
import unittest
from urllib.parse import parse_qs, urlparse

os.environ.setdefault('SECRET_KEY', 'test-only')
import app


class BuildImportTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()

    def test_duelist_build_weapon_and_gloves(self):
        build = {
            'name': 'Test Duelist', 'ascendancy': 'Duelist1',
            'skills': [{'id': 'Metadata/Items/Gem/SkillGemCyclone'}],
            'inventory_slots': [
                {'inventory_id': 'Weapon1', 'additional_text': 'Tyrant Blade\n1. Adds 1 to 4 Physical Damage\n2. +3 to Level of all Melee Skills'},
                {'inventory_id': 'Gloves1', 'additional_text': 'Titan Mitts\n1. +16% to Cold Resistance\n2. 5% increased Attack Speed'},
            ],
        }
        response = self.client.post('/api/import-build', json={'code': json.dumps(build)})
        self.assertEqual(response.status_code, 200)
        result = response.get_json()
        self.assertEqual(result['build_info']['ascendancy'], 'Master at Arms')
        self.assertEqual(result['slot_stats']['Weapon']['melee_skills'], 3)
        self.assertEqual(result['slot_stats']['Gloves']['attack_speed'], 5)
        self.assertEqual(result['skills'][0]['skill'], 'Cyclone')
        trade = self.client.post('/api/trade-link', json={
            'slot': 'Weapon', 'league': 'Conquerors of Wraeclast',
            'stats': result['slot_stats']['Weapon'],
        }).get_json()
        query = json.loads(parse_qs(urlparse(trade['url']).query)['q'][0])
        self.assertIn({'id': app.TRADE_STAT_IDS['melee_skills'], 'disabled': False, 'value': {'min': 3}},
                      query['query']['stats'][0]['filters'])

    def test_stat_keys(self):
        self.assertEqual(app.stats_from_mod_text('20% increased Critical Hit Chance'), {'crit_chance': 20})
        self.assertEqual(app.stats_from_mod_text('42% increased Physical Damage'), {'phys_damage': 42})

    def test_skill_only_preserves_weights(self):
        build = {'name': 'Skill Only', 'skills': ['Metadata/Items/Gem/SkillGemCyclone']}
        response = self.client.post('/api/import-build', json={'code': json.dumps(build)})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['weights'], {})


if __name__ == '__main__':
    unittest.main()
