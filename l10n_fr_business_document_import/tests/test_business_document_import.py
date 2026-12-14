# Copyright 2016-2021 Akretion France (http://www.akretion.com/)
# @author: Alexis de Lattre <alexis.delattre@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase


class TestL10nFRBusinessDocumentImport(TransactionCase):
    def test_match_partner_siren_siret(self):
        partner1 = self.env["res.partner"].create(
            {
                "name": "France Telecom (siège)",
                "supplier_rank": 1,
                "is_company": True,
                "siren": "380129866",
                "nic": "46850",
            }
        )
        partner2 = self.env["res.partner"].create(
            {
                "name": "France Telecom Lyon",
                "supplier_rank": 1,
                "is_company": True,
                "siren": "380129866",
                "nic": "00014",
            }
        )
        bdio = self.env["business.document.import"]
        partner_dict = {"siren": "380 129 866"}
        res = bdio._match_partner(partner_dict, [])
        self.assertIn(res, [partner1, partner2])
        partner_dict = {"siret": "380 129 866 46850"}
        res = bdio._match_partner(partner_dict, [])
        self.assertEqual(res, partner1)
        partner_dict = {"siret": "380 129 866 00022"}
        res = bdio._match_partner(partner_dict, [])
        self.assertIn(res, [partner1, partner2])
        partner3 = self.env["res.partner"].create(
            {
                "name": "Renault",
                "is_company": True,
                "vat": "FR63441639465",
                "country_id": self.env.ref("base.fr").id,
            }
        )
        partner_dict = {"siren": "441639465"}
        self.assertEqual(bdio._match_partner(partner_dict, []), partner3)

    def test_check_company_siren_match_wrong_vat(self):
        company = self.env["res.company"].create(
            {"name": "French company", "country_id": self.env.ref("base.fr").id}
        )
        company.partner_id.write(
            {"siren": "380129866", "nic": "46850", "vat": "FR89380129866"}
        )
        bdio = self.env["business.document.import"]
        chatter_msg = []
        company_dict = {"siren": "380129866", "vat": "FR00380129866"}
        bdio._check_company(company_dict, chatter_msg, company=company)
        self.assertIn("FR00380129866", "".join(chatter_msg))
        with self.assertRaises(UserError):
            bdio._check_company({"siren": "441639465"}, [], company=company)
