from datetime import date

from django.test import TestCase, override_settings
from organisations.tests.factories import OrganisationFactory


class TestOrganisationDetailView(TestCase):
    @classmethod
    def setUpTestData(cls):
        OrganisationFactory(
            official_identifier="TEST1",
            organisation_type="local-authority",
            start_date=date(2016, 10, 1),
        )

    def test_impossible_date_not_found(self):
        resp = self.client.get(
            "/organisations/local-authority/TEST1/2016-13-45/"
        )
        self.assertEqual(404, resp.status_code)


class TestProvisionalOrganisation(TestCase):
    @classmethod
    def setUpTestData(cls):
        OrganisationFactory(organisation_type="local-authority")
        OrganisationFactory(
            official_identifier="PROV",
            official_name="Provisional Council",
            organisation_type="local-authority",
            start_date=date(2016, 10, 1),
            provisional=True,
        )

    def test_show_provisional_organisations_setting_in_list(self):
        for url in ["/organisations/", "/organisations/local-authority/"]:
            with self.subTest(url=url):
                with override_settings(SHOW_PROVISIONAL_ORGANISATIONS=False):
                    self.assertNotContains(
                        self.client.get(url), "Provisional Council"
                    )
                with override_settings(SHOW_PROVISIONAL_ORGANISATIONS=True):
                    self.assertContains(
                        self.client.get(url), "Provisional Council"
                    )

    def test_show_provisional_organisations_detail(self):
        for url in [
            "/organisations/local-authority/PROV/",
            "/organisations/local-authority/PROV/2016-10-01/",
        ]:
            for show_provisional, status_code in [(False, 404), (True, 200)]:
                with (
                    self.subTest(url=url, show_provisional=show_provisional),
                    override_settings(
                        SHOW_PROVISIONAL_ORGANISATIONS=show_provisional
                    ),
                ):
                    self.assertEqual(
                        status_code, self.client.get(url).status_code
                    )
