import datetime
from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase

from brazil_compliance import simples_alerts, simples_months
from brazil_compliance.brazil.doctype.br_simples_nacional_month.br_simples_nacional_month import (
	get_missing_months,
	save_months,
)
from brazil_compliance.brazil.report.br_pgdas_d_revenue import br_pgdas_d_revenue
from brazil_compliance.brazil.report.br_simples_nacional_revenue import br_simples_nacional_revenue
from brazil_compliance.simples_months import (
	ANNEX_BY_FACTOR,
	ANNEX_III,
	ANNEX_IV,
	MONTHS,
	SimplesHistory,
	add_months,
	get_factor_r,
	get_months,
	get_window,
	get_withholding_rate,
)
from brazil_compliance.simples_tables import DOCTYPE as TABLE
from brazil_compliance.simples_tables import get_effective_rate, get_table, read_snapshot, sync_simples_tables
from brazil_compliance.tests.test_iss import SANTOS, SOFTWARE
from brazil_compliance.validators import iss

SIMPLES = "1 - Simples Nacional"
TODAY = "2027-03-10"


def month(year, number):
	return datetime.date(year, number, 1)


class TestSimplesTables(UnitTestCase):
	def test_every_year_has_every_annex(self):
		for year in range(2018, 2034):
			for annex in ("I", "II", "III", "IV", "V"):
				with self.subTest(year=year, annex=annex):
					self.assertTrue(get_table(annex, f"{year}-01-01"))
					self.assertTrue(get_table(annex, f"{year}-12-31"))
		self.assertIsNone(get_table("III", "2017-12-31"))

	def test_brackets_are_continuous(self):
		"""An error in a rate or in an amount to deduct would make a jump between two brackets."""
		for table in read_snapshot()["tables"]:
			for previous, bracket in zip(table["brackets"][:4], table["brackets"][1:5], strict=True):
				tax = [
					previous["up_to"] * item["rate"] / 100 - item["deduction"] for item in (previous, bracket)
				]
				self.assertAlmostEqual(*tax, places=2, msg=f"{table['annex']} {table['valid_from']}")

	def test_effective_rate(self):
		for annex, revenue, bracket, rate, iss_rate in (
			("III", 0, 1, 6, 2.01),
			("III", 180000, 1, 6, 2.01),
			("III", 300000, 2, 8.08, 2.5856),
			("III", 600000, 3, 10.56, 3.432),
			("IV", 1200000, 4, 10.685, 4.274),
			("V", 3000000, 5, 20.93, 4.91855),
		):
			with self.subTest(annex=annex, revenue=revenue):
				result = get_effective_rate(annex, revenue, "2027-01-01")
				self.assertEqual(result.bracket, bracket)
				self.assertAlmostEqual(result.rate, rate)
				self.assertAlmostEqual(result.iss, iss_rate)

	def test_maximum_iss(self):
		# 16.812% x 33.5% would be 5.63%: what passes 5% goes to the other taxes.
		result = get_effective_rate("III", 3000000, "2027-01-01")
		self.assertEqual(result.iss, 5)
		self.assertAlmostEqual(result.rate, 16.812)
		# The official table rounds the share of the excess: (effective rate - 5%) x 6.02%.
		self.assertAlmostEqual(result.taxes["IRPJ"], (16.812 - 5) * 0.0602, places=2)
		self.assertEqual(get_effective_rate("III", 3000000, "2030-01-01").iss, 4)

	def test_sixth_bracket_uses_the_fifth_for_icms_and_iss(self):
		result = get_effective_rate("I", 3700000, "2026-12-01")
		self.assertEqual(result.bracket, 6)
		self.assertAlmostEqual(result.taxes["ICMS"], (3700000 * 0.143 - 87300) / 3700000 * 33.5)
		self.assertAlmostEqual(result.taxes["IRPJ"], (3700000 * 0.19 - 378000) / 3700000 * 13.5)
		# 5.01% by the fifth bracket, limited to 5%.
		self.assertEqual(get_effective_rate("V", 3700000, "2027-01-01").iss, 5)


class TestSimplesRules(UnitTestCase):
	def test_window(self):
		start = month(2026, 11)
		for current, activity, first, last, factor in (
			(month(2026, 12), None, month(2025, 12), month(2026, 11), 1),
			(month(2027, 1), None, month(2025, 12), month(2026, 11), 1),
			(month(2027, 3), None, month(2026, 2), month(2027, 1), 1),
			# Start of activity until 2026: the month itself, then the average of the previous ones.
			(month(2026, 11), start, start, start, 12),
			(month(2026, 12), start, start, start, 12),
			(month(2027, 1), start, start, start, 12),
			(month(2027, 11), start, start, month(2027, 9), 12 / 11),
			(month(2027, 12), start, month(2026, 11), month(2027, 10), 1),
			(month(2026, 12), month(2025, 12), month(2025, 12), month(2026, 11), 1),
		):
			with self.subTest(current=current, activity=activity):
				months, result = get_window(current, activity)
				self.assertEqual((months[0], months[-1], result), (first, last, factor))
		for current in (month(2027, 2), month(2027, 3)):
			self.assertEqual(get_window(current, month(2027, 2)), ([], 0))

	def test_factor_r(self):
		self.assertEqual(get_factor_r(28, 100), 0.28)
		self.assertEqual(get_factor_r(0, 100), 0.01)
		self.assertEqual(get_factor_r(0, 0), 0.01)
		self.assertEqual(get_factor_r(10, 0), 0.28)
		self.assertEqual(get_factor_r(0, 0, has_months=False), 0.28)

	def test_alert_levels(self):
		for revenue, level in (
			(2880000, 0),
			(2880001, 1),
			(3600000, 1),
			(3600001, 2),
			(4320001, 3),
			(4800001, 4),
			(5760001, 5),
		):
			with self.subTest(revenue=revenue):
				self.assertEqual(simples_alerts.get_level(revenue, 3600000, 4800000), level)


class TestSimplesMonths(IntegrationTestCase):
	"""The invoices are written directly to the tables: a site without the setup wizard cannot submit one."""

	def setUp(self):
		self.enterContext(self.freeze_time(TODAY))
		# No other company of the site is of the same CNPJ root.
		frappe.db.set_value("Company", {"name": ["is", "set"]}, "tax_id", None)
		self.company = self.add_company("Brazil Simples Test", "BST", "11222333000181")
		self.items = {
			name: self.insert(
				"Item",
				f"Brazil Simples {name}",
				item_code=f"Brazil Simples {name}",
				is_stock_item=stock,
				is_fixed_asset=asset,
				br_simples_annex=annex,
			)
			for name, stock, asset, annex in (
				("Service", 0, 0, ANNEX_III),
				("Goods", 1, 0, None),
				("Asset", 0, 1, None),
			)
		}
		self.customer = self.insert("Customer", "Brazil Simples Customer", br_public_administration=1)

	def tearDown(self):
		frappe.db.rollback()
		frappe.clear_cache()

	def insert(self, doctype, name, **values):
		doc = frappe.get_doc({"doctype": doctype, "name": name, **values})
		doc.db_insert()
		return name

	def add_company(self, name, abbr, tax_id, **values):
		return self.insert(
			"Company",
			name,
			company_name=name,
			abbr=abbr,
			country="Brazil",
			tax_id=tax_id,
			br_crt=SIMPLES,
			default_currency="BRL",
			**values,
		)

	def invoice(self, day, amount, item="Service", **values):
		name = f"BR-SIMPLES-{frappe.generate_hash(length=8)}"
		row = {key: values.pop(key) for key in ("br_simples_annex",) if key in values}
		if item == "Service":
			row["br_national_service"] = SOFTWARE
		self.insert(
			"Sales Invoice",
			name,
			**{
				"docstatus": 1,
				"company": self.company,
				"customer": self.customer,
				"posting_date": day,
				"is_opening": "No",
				**values,
			},
		)
		self.insert(
			"Sales Invoice Item",
			f"{name}-1",
			parent=name,
			parenttype="Sales Invoice",
			parentfield="items",
			item_code=self.items[item],
			base_net_amount=amount,
			**row,
		)
		return name

	def add_month(self, year, number, payroll=0, **values):
		return frappe.get_doc(
			{
				"doctype": simples_months.DOCTYPE,
				"company": self.company,
				"month": MONTHS[number - 1],
				"year": year,
				"payroll": payroll,
				**values,
			}
		).insert()

	def add_history(self, revenue=50000, payroll=0, first=None, last=None):
		for item in get_months(first or month(2026, 1), last or month(2027, 1)):
			self.add_month(item.year, item.month, payroll, revenue_informed=1, domestic_revenue=revenue)

	def history(self, first=None, last=None):
		return SimplesHistory(self.company, first or month(2027, 3), last or month(2027, 3))

	def revenue(self, year, number):
		current = month(year, number)
		data = self.history(current, current).months[current]
		return data.domestic, data.export

	def test_revenue_of_the_invoices(self):
		self.invoice("2027-01-10", 1000)
		self.invoice("2027-01-31", 500, "Goods")
		self.invoice("2027-01-10", 9000, "Asset")
		self.invoice("2027-01-10", 9000, docstatus=0)
		self.invoice("2027-01-10", 9000, docstatus=2)
		self.invoice("2027-01-10", 9000, is_opening="Yes")
		self.invoice("2027-02-01", 70)
		self.assertEqual(self.revenue(2027, 1), (1500, 0))

	def test_exports(self):
		address = self.insert("Address", "Brazil Simples Abroad", country="Portugal")
		self.invoice("2027-01-10", 1000, br_iss_taxation="Exportação de Serviço")
		self.invoice("2027-01-10", 500, "Goods", shipping_address_name=address)
		# A service to a foreign customer is an export only when the invoice says so.
		self.invoice("2027-01-10", 200, customer_address=address, br_iss_taxation="Tributável")
		self.assertEqual(self.revenue(2027, 1), (200, 1500))

	def test_establishments_are_one_taxpayer(self):
		branch = self.add_company("Brazil Simples Branch", "BSB", "11.222.333/0002-62")
		self.add_company("Brazil Simples Other", "BSO", "19131243000197")
		self.invoice("2027-01-10", 1000)
		self.invoice("2027-01-10", 300, company=branch)
		self.invoice("2027-01-10", 9000, company="Brazil Simples Other")
		# Between the establishments.
		self.invoice("2027-01-10", 9000, "Goods", is_internal_customer=1, represents_company=branch)
		self.assertEqual(self.revenue(2027, 1), (1300, 0))

		self.add_month(2027, 1)
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc(
				{
					"doctype": simples_months.DOCTYPE,
					"company": branch,
					"month": "January",
					"year": 2027,
				}
			).insert()

	def test_returns(self):
		service, goods = self.invoice("2027-01-10", 1000), self.invoice("2027-01-10", 1000, "Goods")
		old = self.invoice("2026-12-10", 1000, "Goods")
		self.invoice("2027-02-10", 300)
		self.invoice("2027-03-01", 600)
		# A service returns to the month of its invoice; goods, to the month of the return.
		self.invoice("2027-02-10", -200, is_return=1, return_against=service)
		self.invoice("2027-02-10", -400, "Goods", is_return=1, return_against=goods)
		# Invoiced until 2026 and returned later: the original month.
		self.invoice("2027-02-10", -250, "Goods", is_return=1, return_against=old)
		history = self.history(month(2026, 12), month(2027, 3))
		revenue = [history.months[item].domestic for item in get_months(month(2026, 12), month(2027, 3))]
		# February has 100 more returned than sold, which reduces March.
		self.assertEqual(revenue, [750, 1800, 0, 500])

	def test_typed_revenue_replaces_the_invoices(self):
		self.invoice("2027-01-10", 1000)
		doc = self.add_month(2027, 1, revenue_informed=1, domestic_revenue=1200, export_revenue=30)
		self.assertEqual((doc.name, doc.title), ("BST-2027-01", "01/2027"))
		self.assertEqual(self.revenue(2027, 1), (1200, 30))
		doc.revenue_informed = 0
		doc.save()
		self.assertEqual((doc.domestic_revenue, self.revenue(2027, 1)), (0, (1000, 0)))

	def test_invalid_months(self):
		for year, number in ((2027, 4), (27, 1), (0, 1)):
			with self.subTest(year=year, number=number), self.assertRaises(frappe.ValidationError):
				self.add_month(year, number)
		with self.assertRaises(frappe.ValidationError):
			self.add_month(2027, 1, payroll=-1)

	def test_rbt12_and_factor_r(self):
		self.add_history(revenue=50000, payroll=14000)
		calculation = self.history().calculate(month(2027, 3))
		self.assertEqual(calculation.rbt12, {"domestic": 600000, "export": 0})
		self.assertEqual((calculation.missing_revenue, calculation.missing_payroll), ([], []))
		self.assertAlmostEqual(calculation.factor_r, 0.28)
		self.assertEqual(calculation.resolve_annex(ANNEX_BY_FACTOR), "III")
		self.assertAlmostEqual(calculation.get_rate("III").iss, 3.432)

	def test_payroll_not_informed_is_not_zero(self):
		self.add_history(revenue=50000)
		calculation = self.history().calculate(month(2027, 3))
		self.assertEqual((calculation.factor_r, len(calculation.missing_payroll)), (None, 12))
		frappe.db.set_value(simples_months.DOCTYPE, {"company": self.company}, "no_payroll", 1)
		self.assertEqual(self.history().calculate(month(2027, 3)).factor_r, 0.01)
		doc = frappe.get_doc(simples_months.DOCTYPE, "BST-2027-01")
		doc.payroll = 10
		doc.save()
		self.assertEqual(doc.no_payroll, 0)

	def test_factor_r_needs_the_revenue(self):
		for item in get_months(month(2026, 2), month(2027, 1)):
			self.add_month(item.year, item.month, 1000)
		self.assertIsNone(self.history().calculate(month(2027, 3)).factor_r)
		self.invoice("2027-03-01", 50, br_simples_annex=ANNEX_BY_FACTOR)
		_columns, data, message = br_pgdas_d_revenue.execute(
			{"company": self.company, "month": "March", "year": 2027}
		)
		self.assertEqual(data[0]["annex"], ANNEX_BY_FACTOR)
		self.assertIn("02/2026", message)

	def test_returns_before_the_months_asked_for(self):
		sold = self.invoice("2027-01-10", 3000000, "Goods")
		self.invoice("2027-02-10", -3000000, "Goods", is_return=1, return_against=sold)
		for item in get_months(month(2027, 3), month(2029, 6)):
			self.invoice(str(item), 50000)
		last = month(2029, 6)
		short, long = self.history(last, last), self.history(month(2028, 7), last)
		self.assertEqual(short.calculate(last).rbt12, long.calculate(last).rbt12)
		self.assertEqual(short.calculate(last).rbt12["domestic"], 0)

	def test_company_in_another_currency(self):
		self.add_history()
		frappe.db.set_value("Company", self.company, "default_currency", "USD")
		self.assertIn("BRL", get_withholding_rate(self.company, [ANNEX_III], TODAY)[1])
		self.assertRaises(frappe.ValidationError, self.history)

	def test_new_cnpj_root_cannot_repeat_a_month(self):
		other = self.add_company("Brazil Simples Other", "BSO", "19131243000197")
		self.add_month(2027, 1)
		self.add_month(2027, 2)
		self.add_month(2027, 1, company=other)
		doc = frappe.get_doc("Company", other)
		doc._doc_before_save = frappe.get_doc("Company", other)
		simples_months.validate_cnpj_root(doc)
		doc.tax_id = "11.222.333/0002-62"
		with self.assertRaisesRegex(frappe.ValidationError, "01/2027"):
			simples_months.validate_cnpj_root(doc)
		frappe.db.delete(simples_months.DOCTYPE, {"company": other})
		simples_months.validate_cnpj_root(doc)

	def test_start_of_activity(self):
		frappe.db.set_value("Company", self.company, "date_of_establishment", "2026-11-20")
		self.add_month(2026, 11, revenue_informed=1, domestic_revenue=10000)
		self.add_month(2026, 12, revenue_informed=1, domestic_revenue=20000)
		self.add_month(2027, 1, revenue_informed=1, domestic_revenue=30000)
		history = self.history()
		self.assertEqual(history.calculate(month(2027, 3)).rbt12["domestic"], 240000)
		self.assertIsNone(history.calculate(month(2026, 10)))
		self.assertEqual(history.get_limits(2026), (600000, 800000))
		self.assertEqual(history.get_limits(2027), (3600000, 4800000))

	def test_withholding_rate(self):
		# Nothing is assumed about the months before the first invoice.
		rate, reason = get_withholding_rate(self.company, [ANNEX_III], TODAY)
		self.assertEqual(rate, 0)
		self.assertIn("02/2026", reason)

		self.add_history(revenue=50000, payroll=1000)
		for annexes, expected in (
			([ANNEX_III], 3.43),
			([ANNEX_IV], 3.25),
			# Factor R of 2%: Anexo V, 17.85% x 19%.
			([ANNEX_BY_FACTOR], 3.39),
			([ANNEX_III, ANNEX_IV], 0),
			([ANNEX_III, None], 0),
		):
			with self.subTest(annexes=annexes):
				rate, reason = get_withholding_rate(self.company, annexes, TODAY)
				self.assertEqual((rate, reason is None), (expected, bool(expected)))

		frappe.db.delete(simples_months.DOCTYPE, {"company": self.company, "period": "2026-05-01"})
		self.invoice("2026-01-10", 50000)
		self.assertTrue(get_withholding_rate(self.company, [ANNEX_III], TODAY)[0])
		self.assertIn("05/2026", get_withholding_rate(self.company, [ANNEX_BY_FACTOR], TODAY)[1])

	def test_withholding_rate_in_the_first_months(self):
		for start, day, expected in (
			("2027-03-05", "2027-03-10", 2),
			("2027-02-28", "2027-03-10", 2),
			("2026-11-05", "2026-11-10", 2),
			# Until 2026 the second month already uses the table.
			("2026-11-05", "2026-12-10", 2.01),
			("2027-03-05", "2027-02-10", 0),
		):
			with self.subTest(start=start, day=day):
				frappe.db.set_value("Company", self.company, "date_of_establishment", start)
				self.assertEqual(get_withholding_rate(self.company, [ANNEX_III], day)[0], expected)

	def test_fill_in_previous_months(self):
		self.invoice("2027-02-10", 1000)
		self.add_month(2027, 1, revenue_informed=1)
		rows = get_missing_months(self.company)
		self.assertEqual((len(rows), rows[0]["month"], rows[-1]["month"]), (13, "01/2026", "02/2027"))
		self.assertEqual((rows[0]["domestic_revenue"], rows[-1]["domestic_revenue"]), (None, 1000))
		# Invoiced after the dialog was opened: the revenue still comes from the invoices.
		self.invoice("2027-02-11", 500)
		# An empty value is not zero.
		self.assertRaises(frappe.ValidationError, save_months, self.company, rows)
		for row in rows:
			row.update(payroll=0, domestic_revenue=row["domestic_revenue"] or 0)
		rows[0]["payroll"] = None
		self.assertRaises(
			frappe.ValidationError, save_months, self.company, [{**rows[0], "export_revenue": None}]
		)
		self.assertEqual(save_months(self.company, frappe.as_json(rows)), 13)
		self.assertEqual(get_missing_months(self.company), [])
		informed = frappe.get_all(
			simples_months.DOCTYPE, {"company": self.company, "revenue_informed": 1}, pluck="title"
		)
		self.assertEqual(len(informed), 13)
		self.assertNotIn("02/2027", informed)
		months = self.history().months
		self.assertEqual(months[month(2027, 2)].domestic, 1500)
		self.assertEqual((months[month(2026, 1)].payroll, months[month(2026, 2)].payroll), (None, 0))
		with self.assertRaises(frappe.ValidationError):
			save_months(self.company, rows)

	def test_fill_in_months_without_payroll(self):
		self.invoice("2027-02-10", 1000)
		self.add_month(2027, 1, revenue_informed=1, domestic_revenue=700)
		self.add_month(2027, 2)
		self.assertNotIn("02/2027", [row["month"] for row in get_missing_months(self.company)])
		# The payroll matters only with services subject to factor R.
		frappe.db.set_value("Item", self.items["Service"], "br_simples_annex", ANNEX_BY_FACTOR)
		rows = get_missing_months(self.company)[-2:]
		self.assertEqual([row["month"] for row in rows], ["01/2027", "02/2027"])
		self.assertEqual([row["domestic_revenue"] for row in rows], [700, 1000])
		for row in rows:
			row["payroll"] = 300
		self.assertEqual(save_months(self.company, rows), 2)
		months = self.history().months
		self.assertEqual([months[month(2027, number)].payroll for number in (1, 2)], [300, 300])
		self.assertEqual([months[month(2027, number)].informed for number in (1, 2)], [True, False])
		self.assertEqual(frappe.db.count(simples_months.DOCTYPE, {"company": self.company}), 2)

	def test_fill_in_the_months_before_another_one(self):
		rows = get_missing_months(self.company, "2026-06-01", 24)
		self.assertEqual((len(rows), rows[0]["month"], rows[-1]["month"]), (24, "06/2024", "05/2026"))
		# Never a month that has not ended.
		self.assertEqual(get_missing_months(self.company, "2030-01-01")[-1]["month"], "02/2027")
		row = {**rows[0], "domestic_revenue": 10}
		with self.assertRaises(frappe.ValidationError):
			save_months(self.company, [row])
		self.assertEqual(save_months(self.company, [row], "2026-06-01", 24), 1)

	def test_summary(self):
		self.add_history(revenue=300000, payroll=1000, last=month(2027, 3))
		doc = frappe.get_doc(simples_months.DOCTYPE, "BST-2027-03")
		summary = doc.get_summary()
		market = summary["markets"][0]
		self.assertEqual((market["rbt12"], market["year"], market["remaining"]), (3600000, 900000, 2700000))
		self.assertEqual([rate["bracket"] for rate in market["rates"]], [5, 5, 5, 5])
		self.assertEqual((summary["alerts"], summary["missing"]), ([], []))
		# Every month of the RBT12, and the ones after them.
		self.assertEqual((len(summary["months"]), summary["months"][-1]["month"]), (14, "02/2026"))
		frappe.db.set_value("Company", self.company, "br_crt", "3 - Regime Normal")
		self.assertIn("reason", doc.get_summary())

	def test_payroll_is_only_for_who_edits_it(self):
		self.add_history(last=month(2027, 3), payroll=1000)
		user = self.add_user("Accounts User")
		filters = {"company": self.company, "month": "March", "year": 2027}
		with self.set_user(user):
			summary = frappe.get_doc(simples_months.DOCTYPE, "BST-2027-03").get_summary()
			self.assertFalse(summary["show_payroll"])
			self.assertTrue(all(row["payroll"] is None for row in summary["months"]))
			columns, data, _message = br_simples_nacional_revenue.execute(filters)
			self.assertNotIn("payroll", [column["fieldname"] for column in columns])
			self.assertTrue(all(row["payroll"] is None for row in data))
			self.assertRaises(frappe.PermissionError, get_missing_months, self.company)
		with self.set_user(self.add_user("Sales User")), self.assertRaises(frappe.PermissionError):
			br_pgdas_d_revenue.execute(filters)

	def add_user(self, role, email=None):
		email = email or f"{frappe.scrub(role)}@example.com"
		doc = {"doctype": "User", "email": email, "first_name": role, "send_welcome_email": 0}
		return frappe.get_doc({**doc, "roles": [{"role": role}]}).insert().name

	def test_revenue_report(self):
		self.add_history()
		columns, data, message = br_simples_nacional_revenue.execute(
			{"company": self.company, "month": "March", "year": 2027, "annex": "Anexo IV"}
		)
		self.assertEqual((len(data), data[0]["month"], data[-1]["month"]), (12, "04/2026", "03/2027"))
		self.assertEqual((data[-1]["rbt12"], data[-1]["year"], data[-1]["bracket"]), (600000, 50000, 3))
		# The first months use revenue of 2025, which was not informed.
		self.assertTrue(data[0]["incomplete"])
		self.assertIn("04/2025", message)
		self.assertFalse(data[-1]["incomplete"])
		self.assertFalse([column for column in columns if "export" in column["fieldname"]])

	def test_pgdas_report(self):
		self.add_history(payroll=20000)
		service = {"br_iss_taxation": "Tributável", "br_iss_municipality": SANTOS}
		self.invoice("2027-03-01", 1000, **service)
		self.invoice("2027-03-02", 500, br_iss_withheld=1, **service)
		self.invoice("2027-03-02", 50, br_simples_annex=ANNEX_BY_FACTOR, **service)
		self.invoice("2027-03-03", 200, br_iss_taxation="Exportação de Serviço")
		self.invoice("2027-03-04", 80, "Goods")
		filters = {"company": self.company, "month": "March", "year": 2027}
		_columns, data, message = br_pgdas_d_revenue.execute(filters)
		rows = {(row["annex"], row["market"], row["iss"]): row for row in data[:-1]}
		self.assertEqual(
			{key: row["amount"] for key, row in rows.items()},
			{
				("Anexo I", "Domestic Market", None): 80,
				("Anexo III", "Domestic Market", "In the DAS"): 1050,
				("Anexo III", "Domestic Market", "Withheld by the customer"): 500,
				("Anexo III", "Foreign Market", "Exportação de Serviço"): 200,
			},
		)
		withheld = rows["Anexo III", "Domestic Market", "Withheld by the customer"]
		self.assertEqual((withheld["municipality"], withheld["public_administration"]), ("Santos/SP", "Yes"))
		self.assertEqual((data[-1]["amount"], message), (1830, None))

		frappe.db.set_value("Item", self.items["Service"], "br_simples_annex", None)
		name = self.invoice("2027-03-05", 7)
		frappe.db.set_value("Sales Invoice Item", f"{name}-1", "br_national_service", None)
		self.add_month(2027, 3, revenue_informed=1, domestic_revenue=2000)
		_columns, data, message = br_pgdas_d_revenue.execute(filters)
		self.assertIn("No annex", [row["annex"] for row in data])
		self.assertIn("No national tax code", [row.get("iss") for row in data])
		self.assertIn("National Tax Code", message)
		self.assertIn("<br>", message)

	def test_alerts_are_sent_once_for_each_level(self):
		branch = self.add_company("Brazil Simples Branch", "BSB", "11.222.333/0002-62")
		allowed = self.add_user("Accounts Manager")
		partial = self.add_user("Accounts Manager", "partial@example.com")
		# Reads only one of the establishments whose revenue is in the message.
		frappe.get_doc(
			{"doctype": "User Permission", "user": partial, "allow": "Company", "for_value": self.company}
		).insert()
		# Only the companies of the test, whatever the site has.
		frappe.db.set_value("Company", {"name": ["not in", [self.company, branch]]}, "br_crt", None)
		self.add_month(2027, 1, revenue_informed=1, domestic_revenue=3000000)

		def run(user=allowed):
			filters = {"for_user": user, "document_name": self.company}
			before = frappe.get_all("Notification Log", filters, pluck="name")
			simples_alerts.notify()
			filters["name"] = ["not in", before]
			return frappe.get_all(
				"Notification Log", filters, ["title", "description", "link"], order_by="creation"
			)

		# Without the notification, the level is not saved, and the next run tries again.
		with patch.object(simples_alerts, "make_notification_logs", side_effect=frappe.ValidationError):
			self.assertEqual(run(), [])
		sent = run()
		self.assertIn("80%", sent[0].description)
		self.assertEqual(sent[0].title, f"{self.company}: revenue near the Simples Nacional sublimit")
		self.assertIn("month=March&year=2027", sent[0].link)
		self.assertFalse(frappe.db.exists("Notification Log", {"for_user": partial}))
		self.assertEqual(run(), [])
		self.add_month(2027, 2, revenue_informed=1, domestic_revenue=700000, export_revenue=5000000)
		sent = " ".join(row.description for row in run())
		self.assertIn("from January of next year", sent)
		self.assertIn("Exports", sent)
		self.assertEqual(run(), [])

	def test_invoice_rate_and_tax_row(self):
		self.add_history(revenue=50000)
		frappe.db.set_value("Company", self.company, "br_iss_expense_account", "ISS Test")
		frappe.clear_document_cache("Company", self.company)

		def get_invoice(before=None, **values):
			doc = frappe.new_doc("Sales Invoice")
			doc.update(
				{
					"company": self.company,
					"br_iss_withheld": 1,
					"items": [{"br_national_service": SOFTWARE, "br_simples_annex": ANNEX_III}],
					"taxes": [{"charge_type": "On Net Total", "account_head": "ISS Test", "rate": -2}],
					**values,
				}
			)
			doc._doc_before_save = before
			iss.set_simples_withholding(doc)
			return doc

		doc = get_invoice()
		self.assertEqual((doc.br_iss_rate, doc.br_iss_rate_from_table, doc.taxes[0].rate), (3.43, 1, -3.43))
		# The date that ERPNext will put in the invoice, unless the user sets it.
		self.assertEqual(get_invoice(posting_date="2020-01-01").br_iss_rate, 3.43)
		self.assertEqual(get_invoice(posting_date="2020-01-01", set_posting_time=1).br_iss_rate, 0)
		# Calculated again while it is not typed.
		again = get_invoice(before=frappe._dict(br_iss_rate=3), br_iss_rate=3, br_iss_rate_from_table=1)
		self.assertEqual(again.br_iss_rate, 3.43)
		typed = get_invoice(before=doc, br_iss_rate=4, br_iss_rate_from_table=1)
		self.assertEqual((typed.br_iss_rate, typed.br_iss_rate_from_table), (4, 0))
		self.assertEqual(typed.taxes[0].rate, -4)
		# With other items, the row over the net total would not be the ISS.
		mixed = get_invoice(items=[{"br_national_service": SOFTWARE, "br_simples_annex": ANNEX_III}, {}])
		self.assertEqual((mixed.br_iss_rate, mixed.taxes[0].rate), (3.43, -2))
		self.assertFalse(get_invoice(br_iss_withheld=0).br_iss_rate)
		self.assertEqual(len(get_invoice(taxes=[]).taxes), 0)

		# The rate that the app wrote does not stay when it is no longer valid.
		row = {"charge_type": "On Net Total", "account_head": "ISS Test", "rate": -3.43}
		self.assertEqual(get_invoice(before=doc, br_iss_withheld=0, taxes=[row]).taxes[0].rate, 0)
		no_annex = [{"br_national_service": SOFTWARE}]
		self.assertEqual(get_invoice(before=doc, items=no_annex, taxes=[row]).taxes[0].rate, 0)
		self.assertEqual(get_invoice(items=no_annex).taxes[0].rate, -2)
		# Services that need separate invoices.
		services = [{"br_national_service": code, "br_simples_annex": ANNEX_III} for code in (SOFTWARE, "x")]
		several = get_invoice(items=services)
		self.assertEqual((several.br_iss_rate, several.taxes[0].rate), (0, -2))
		# An imported invoice keeps its date.
		with patch.dict(frappe.flags, in_import=True):
			self.assertEqual(get_invoice(posting_date="2020-01-01").br_iss_rate, 0)
		# A calculated rate of zero is a rate.
		with patch.object(iss, "get_withholding_rate", return_value=(0, None)):
			zero = get_invoice()
		self.assertEqual((zero.br_iss_rate, zero.br_iss_rate_from_table, zero.taxes[0].rate), (0, 1, 0))
		warnings = []
		self.assertTrue(iss.set_rate(zero, SOFTWARE, True, warnings))
		self.assertEqual(warnings, [])

	def test_rate_in_the_rows_of_the_template(self):
		self.add_history(revenue=50000)
		frappe.db.set_value("Company", self.company, "br_iss_expense_account", "ISS Test")
		frappe.clear_document_cache("Company", self.company)
		frappe.db.set_single_value("Accounts Settings", "add_taxes_from_item_tax_template", 0)
		frappe.db.set_single_value("Accounts Settings", "add_taxes_from_taxes_and_charges_template", 1)
		self.insert("Sales Taxes and Charges Template", "ISS Test", title="ISS Test", company=self.company)
		self.insert(
			"Sales Taxes and Charges",
			"ISS Test 1",
			parent="ISS Test",
			parenttype="Sales Taxes and Charges Template",
			parentfield="taxes",
			charge_type="On Net Total",
			account_head="ISS Test",
			rate=-2,
			idx=1,
		)

		def get_rates():
			doc = frappe.new_doc("Sales Invoice")
			item = {
				"item_code": self.items["Service"],
				"br_national_service": SOFTWARE,
				"br_simples_annex": ANNEX_III,
			}
			doc.update({"company": self.company, "br_iss_withheld": 1, "taxes_and_charges": "ISS Test"})
			doc.append("items", item)
			iss.set_simples_withholding(doc)
			return [row.rate for row in doc.taxes]

		self.assertEqual(get_rates(), [-3.43])
		frappe.db.set_single_value("Accounts Settings", "add_taxes_from_taxes_and_charges_template", 0)
		self.assertEqual(get_rates(), [])

	def test_tables_in_the_site_match_the_snapshot(self):
		self.assertEqual(sync_simples_tables(), {"inserted": 0, "updated": 0, "deleted": 0, "unchanged": 35})
		doc = frappe.get_doc(TABLE, "Anexo III - 2027")
		self.assertEqual((doc.brackets[5].nominal_rate, doc.brackets[0].iss), (32.9, 33.5))
		doc.brackets[0].db_set("iss", 1)
		self.assertEqual(sync_simples_tables()["updated"], 1)
