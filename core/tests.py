from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile

class AppTests(TestCase):
    def test_dashboard_loads(self):
        response=self.client.get('/')
        self.assertContains(response,'Startup Intelligence')
    def test_csv_upload(self):
        csv=b"spend,outcome\n10,high\n20,low\n"
        r=self.client.post('/api/datasets/upload/',{'name':'test','file':SimpleUploadedFile('test.csv',csv,'text/csv')})
        self.assertEqual(r.status_code,200)
        self.assertTrue(r.json()['ok'])
