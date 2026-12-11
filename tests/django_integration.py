from django.test import SimpleTestCase, override_settings

@override_settings(ALLOWED_HOSTS=['testserver'])
class IntegrationTests(SimpleTestCase):
    def test_home(self):
        r=self.client.get('/')
        self.assertEqual(r.status_code,200)
        self.assertContains(r,'OpenKlest Online')
        self.assertContains(r,'/openklest-catalog/')
        self.assertContains(r,'/openklest-static/openklest/main.mjs')
        self.assertIn('max-age=300',r.headers['Cache-Control'])
        self.assertEqual(r.headers['X-Frame-Options'],'DENY')
    def test_methods(self):
        self.assertEqual(self.client.head('/').status_code,200)
        self.assertEqual(self.client.post('/').status_code,405)
        self.assertEqual(self.client.get('/upload/').status_code,404)
