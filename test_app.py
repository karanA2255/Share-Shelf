"""
Automated Integration and Unit Tests for ShareShelf Flask Website and DSA Components.
"""
import unittest
import json
from app import app
import database

class ShareShelfTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()

    def test_homepage(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'ShareShelf', response.data)
        self.assertIn(b'Smart Redistribution', response.data)
        self.assertIn(b'Landfill Waste Diverted', response.data)

    def test_explore_page(self):
        response = self.client.get('/explore')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Available Resources Catalog', response.data)
        self.assertIn(b'Trie indexed', response.data)

    def test_dsa_showcase_page(self):
        response = self.client.get('/dsa')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Max-Heap Priority Queue', response.data)
        self.assertIn(b'Trie (Prefix Tree)', response.data)
        self.assertIn(b'Haversine Great-Circle', response.data)

    def test_smart_matches_page(self):
        response = self.client.get('/matches')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Smart Redistribution Engine', response.data)

    def test_impact_page(self):
        response = self.client.get('/impact')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Platform Redistribution Impact', response.data)

    def test_trie_search_api(self):
        response = self.client.get('/api/search?q=alg')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(len(data) >= 1)
        self.assertIn('Algorithms', data[0]['title'])

    def test_priority_queue_api(self):
        response = self.client.get('/api/priority_queue')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('heap_tree', data)
        self.assertIn('sorted_priorities', data)
        self.assertTrue(len(data['heap_tree']) > 0)

    def test_match_calculator_api(self):
        # Fetch an available resource and request from database
        res = database.get_all_resources(status='Available')[0]
        req = database.get_all_requests(status='Pending')[0]

        payload = {'resource_id': res['id'], 'request_id': req['id']}
        response = self.client.post('/api/match_calculator',
                                    data=json.dumps(payload),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('composite_score', data)
        self.assertIn('breakdown', data)
        self.assertIn('distance_km', data)

    def test_quick_user_switching(self):
        # Switch to Alex (Donor)
        res_donor = self.client.get('/switch_user/alex_student', follow_redirects=True)
        self.assertEqual(res_donor.status_code, 200)
        self.assertIn(b'Donor Portal', res_donor.data)

        # Switch to Hope Shelter (Receiver)
        res_receiver = self.client.get('/switch_user/hope_shelter', follow_redirects=True)
        self.assertEqual(res_receiver.status_code, 200)
        self.assertIn(b'Receiver Portal', res_receiver.data)

        # Switch to Admin
        res_admin = self.client.get('/switch_user/admin', follow_redirects=True)
        self.assertEqual(res_admin.status_code, 200)
        self.assertIn(b'Admin Console', res_admin.data)

if __name__ == '__main__':
    unittest.main()
