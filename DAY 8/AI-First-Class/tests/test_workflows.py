import csv
import os
import tempfile
import uuid
from datetime import date, datetime
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from langgraph.types import Command
from pydantic import ValidationError

import agents
import graph as direct_workflow
import team as supervisor_workflow
import tools


class PharmacyWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_path_patch = patch.object(
            tools, "FILE_PATH", os.path.join(self.temp_dir.name, "orders.csv")
        )
        self.legacy_path_patch = patch.object(
            tools,
            "LEGACY_FILE_PATH",
            os.path.join(self.temp_dir.name, "data", "orders.csv"),
        )
        self.file_path_patch.start()
        self.legacy_path_patch.start()
        tools._STORE_INITIALIZED = False

    def tearDown(self):
        tools._STORE_INITIALIZED = False
        self.legacy_path_patch.stop()
        self.file_path_patch.stop()
        self.temp_dir.cleanup()

    def config(self):
        return {
            "configurable": {"thread_id": str(uuid.uuid4())},
            "recursion_limit": 20,
        }

    @staticmethod
    def order_details(medicine="paracetamol", qty=2):
        return agents.OrderDetails(
            name="Test Customer",
            medicine=medicine,
            qty=qty,
            date=date.today().isoformat(),
            order_type="pickup",
        )

    def extracted_order(self, medicine="paracetamol", qty=2):
        return patch.object(
            agents, "extract_order", return_value=self.order_details(medicine, qty)
        )

    @staticmethod
    def business_open():
        return patch(
            "agents.get_business_hours_status",
            return_value=(True, ""),
        )

    def read_orders(self):
        with open(tools.FILE_PATH, newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))

    def test_exact_medicine_matching_and_safe_suggestion(self):
        self.assertIsNone(tools.find_medicine("paracetamolabs"))
        self.assertEqual(tools.find_medicine("Vitamin-C"), "vitamin c")
        self.assertEqual(tools.suggest_medicine("paracetmol"), "paracetamol")

    def test_order_dates_reject_invalid_and_past_values(self):
        with self.assertRaises(ValidationError):
            agents.OrderDetails(date="2026-02-30")
        with self.assertRaises(ValidationError):
            agents.OrderDetails(date="2000-01-01")

    def test_medicine_price_and_pharmacy_faq(self):
        price = direct_workflow.graph.invoke(
            {"message": "What is the price of paracetamol?", "done": []},
            self.config(),
        )
        faq = supervisor_workflow.graph.invoke(
            {"message": "What are your Sunday timings?", "done": []},
            self.config(),
        )
        self.assertIn("Rs. 20", price["reply"])
        self.assertEqual(
            faq["reply"],
            (
                "Our pharmacy is open on Sunday from 8:00 AM to 12:00 PM "
                "and 4:00 PM to 8:00 PM, and closed from 12:00 PM to 4:00 PM."
            ),
        )
        self.assertIn("sales", faq["done"])

    def test_order_and_availability_request_completes_approval_workflow(self):
        message = (
            "Hi, I am Sunny. I want to order 10 paracetamol tablets for "
            "pickup today. Please check availability, calculate the total "
            "amount, and process my order."
        )
        details = agents.OrderDetails(
            name="Sunny",
            medicine="paracetamol",
            qty=10,
            date=date.today().isoformat(),
            order_type="pickup",
        )
        initial_stock = tools.get_available_stock("paracetamol")
        expected_total = tools.MEDICINES["paracetamol"]["price"] * details.qty
        config = self.config()

        with (
            patch("agents.extract_order", return_value=details),
            self.business_open(),
            self.assertLogs("team", level="INFO") as route_logs,
        ):
            pending = supervisor_workflow.graph.invoke(
                {"message": message, "done": []},
                config,
            )

        self.assertIn("__interrupt__", pending)
        self.assertEqual(pending["order"]["name"], "Sunny")
        self.assertEqual(pending["order"]["medicine"], "paracetamol")
        self.assertEqual(pending["order"]["qty"], 10)
        self.assertEqual(pending["order"]["total"], expected_total)
        self.assertIn(f"available stock: {initial_stock}", pending["reply"])
        self.assertIn(f"Rs. {expected_total}", pending["reply"])
        self.assertTrue(
            any("supervisor -> owner_approval" in line for line in route_logs.output)
        )

        with self.business_open():
            completed = supervisor_workflow.graph.invoke(
                Command(resume="yes"),
                config,
            )

        self.assertIn("sales", completed["done"])
        self.assertIn("owner_approval", completed["done"])
        self.assertIn("operations", completed["done"])
        self.assertEqual(completed["done"].count("operations"), 1)
        self.assertIn("INVOICE - Sailesh Medicals", completed["invoice"])
        self.assertIn(f"Total: Rs. {expected_total}", completed["invoice"])
        saved_orders = self.read_orders()
        self.assertEqual(len(saved_orders), 1)
        self.assertEqual(saved_orders[0]["name"], "Sunny")
        self.assertEqual(saved_orders[0]["qty"], "10")

    def test_business_hours_weekdays_and_opening_closing_boundaries(self):
        cases = (
            (datetime(2026, 12, 7, 8, 59), False, "today at 9:00 AM"),
            (datetime(2026, 12, 7, 9, 0), True, None),
            (datetime(2026, 12, 12, 20, 59), True, None),
            (datetime(2026, 12, 12, 21, 0), False, "Sunday, December 13 at 8:00 AM"),
            (datetime(2026, 12, 13, 7, 59), False, "today at 8:00 AM"),
            (datetime(2026, 12, 13, 8, 0), True, None),
            (datetime(2026, 12, 13, 11, 59), True, None),
            (datetime(2026, 12, 13, 12, 0), False, "today at 4:00 PM"),
            (datetime(2026, 12, 13, 15, 59), False, "today at 4:00 PM"),
            (datetime(2026, 12, 13, 16, 0), True, None),
            (datetime(2026, 12, 13, 19, 59), True, None),
            (datetime(2026, 12, 13, 20, 0), False, "Monday, December 14 at 9:00 AM"),
        )
        for current_time, expected_open, expected_message in cases:
            with self.subTest(current_time=current_time):
                is_open, message = tools.get_business_hours_status(current_time)
                self.assertEqual(is_open, expected_open)
                if expected_message:
                    self.assertIn(expected_message, message)
                else:
                    self.assertEqual(message, "")

        for weekday in range(6):
            current_time = datetime(2026, 12, 7 + weekday, 12, 0)
            self.assertTrue(tools.get_business_hours_status(current_time)[0])

    def test_timing_questions_return_schedule_for_the_relevant_day(self):
        response = tools.search_faq("What time do you open on Saturday?")
        self.assertEqual(
            response,
            "Our pharmacy is open Monday to Saturday, from 9:00 AM to 9:00 PM.",
        )
        sunday_response = tools.search_faq("What are the Sunday hours?")
        self.assertEqual(
            sunday_response,
            (
                "Our pharmacy is open on Sunday from 8:00 AM to 12:00 PM "
                "and 4:00 PM to 8:00 PM, and closed from 12:00 PM to 4:00 PM."
            ),
        )
        generic_response = tools.search_faq("What are your pharmacy timings?")
        self.assertEqual(
            generic_response,
            (
                "Our pharmacy is open Monday to Saturday, from 9:00 AM to "
                "9:00 PM. Our pharmacy is open on Sunday from 8:00 AM to "
                "12:00 PM and 4:00 PM to 8:00 PM, and closed from "
                "12:00 PM to 4:00 PM."
            ),
        )

    def test_after_hours_order_is_rejected_before_order_extraction(self):
        closed_times = (
            datetime(2026, 12, 13, 12, 0),
            datetime(2026, 12, 13, 20, 0),
            datetime(2026, 12, 12, 21, 0),
        )
        for current_time in closed_times:
            with self.subTest(current_time=current_time):
                is_open, closed_message = tools.get_business_hours_status(
                    current_time
                )
                self.assertFalse(is_open)
                with (
                    patch(
                        "agents.get_business_hours_status",
                        return_value=(is_open, closed_message),
                    ),
                    patch("agents.extract_order") as extract_order,
                ):
                    result = agents.sales(
                        {"message": "I want to order paracetamol", "done": []}
                    )

                self.assertEqual(result["reply"], closed_message)
                self.assertIn("sales", result["done"])
                extract_order.assert_not_called()

    def test_operations_rechecks_hours_before_saving_order(self):
        order = {
            "name": "Test Customer",
            "medicine": "paracetamol",
            "qty": 1,
            "date": date.today().isoformat(),
            "order_type": "pickup",
            "total": 20,
            "prescription_required": False,
            "prescription_verified": False,
            "order_id": "closed-hours-order",
        }
        _, closed_message = tools.get_business_hours_status(
            datetime(2026, 12, 13, 12, 0)
        )
        with patch(
            "agents.get_business_hours_status",
            return_value=(False, closed_message),
        ):
            result = agents.operations({"order": order, "done": []})

        self.assertEqual(result["reply"], closed_message)
        self.assertEqual(result["done"], ["operations"])
        self.assertFalse(os.path.exists(tools.FILE_PATH))

    def test_availability_inquiry_uses_current_inventory(self):
        result = direct_workflow.graph.invoke(
            {"message": "Is cetirizine available?", "done": []},
            self.config(),
        )
        self.assertIn("Stock: 50", result["reply"])

    def test_direct_and_supervisor_graph_save_order_once(self):
        for workflow in (direct_workflow.graph, supervisor_workflow.graph):
            with (
                self.subTest(workflow=workflow),
                self.extracted_order(),
                self.business_open(),
            ):
                config = self.config()
                pending = workflow.invoke(
                    {
                        "message": "I want to order 2 paracetamol for pickup",
                        "done": [],
                    },
                    config,
                )
                self.assertIn("__interrupt__", pending)
                result = workflow.invoke(Command(resume="yes"), config)
                self.assertIn("owner_approval", result["done"])
                self.assertIn("operations", result["done"])
                self.assertEqual(result["done"].count("operations"), 1)
                self.assertIn("saved successfully", result["reply"])
                self.assertEqual(len(self.read_orders()), 1)
                self.assertEqual(tools.get_available_stock("paracetamol"), 98)
                os.remove(tools.FILE_PATH)
                tools._STORE_INITIALIZED = False

    def test_insufficient_stock_is_rejected_without_new_order(self):
        existing = {
            "name": "Existing Customer",
            "medicine": "paracetamol",
            "qty": 100,
            "date": date.today().isoformat(),
            "order_type": "pickup",
            "total": 2000,
            "prescription_required": False,
            "prescription_verified": False,
            "order_id": "existing-order",
        }
        self.assertTrue(tools.save_order(existing))

        with self.extracted_order(qty=1), self.business_open():
            result = direct_workflow.graph.invoke(
                {
                    "message": "I want to order 1 paracetamol",
                    "done": [],
                },
                self.config(),
            )
        self.assertIn("Insufficient stock", result["reply"])
        self.assertNotIn("order", result)
        self.assertEqual(len(self.read_orders()), 1)

    def test_approval_saves_prescription_order_and_rejection_terminates(self):
        config = self.config()
        with self.extracted_order("amoxicillin", 1), self.business_open():
            interrupted = supervisor_workflow.graph.invoke(
                {
                    "message": "I want to order 1 amoxicillin for pickup",
                    "done": [],
                },
                config,
            )
        self.assertIn("__interrupt__", interrupted)
        with self.business_open():
            approved = supervisor_workflow.graph.invoke(
                Command(resume="yes"), config
            )
        self.assertIn("owner_approval", approved["done"])
        self.assertIn("operations", approved["done"])
        self.assertEqual(len(self.read_orders()), 1)
        self.assertEqual(tools.get_available_stock("amoxicillin"), 19)

        rejected_config = self.config()
        with self.extracted_order("omeprazole", 1), self.business_open():
            interrupted = supervisor_workflow.graph.invoke(
                {
                    "message": "I want to order 1 omeprazole for pickup",
                    "done": [],
                },
                rejected_config,
            )
        self.assertIn("__interrupt__", interrupted)
        rejected = supervisor_workflow.graph.invoke(
            Command(resume="no"), rejected_config
        )
        self.assertIn("decline", rejected["done"])
        self.assertNotIn("operations", rejected["done"])
        self.assertIn("not been approved", rejected["reply"])
        self.assertEqual(len(self.read_orders()), 1)

    def test_direct_graph_approval_and_rejection(self):
        approved_config = self.config()
        with self.extracted_order("amoxicillin", 1), self.business_open():
            approval_request = direct_workflow.graph.invoke(
                {
                    "message": "I want to order 1 amoxicillin for pickup",
                    "done": [],
                },
                approved_config,
            )
        self.assertIn("__interrupt__", approval_request)
        with self.business_open():
            approved = direct_workflow.graph.invoke(
                Command(resume="yes"), approved_config
            )
        self.assertIn("operations", approved["done"])
        self.assertEqual(len(self.read_orders()), 1)

        rejected_config = self.config()
        with self.extracted_order("omeprazole", 1), self.business_open():
            approval_request = direct_workflow.graph.invoke(
                {
                    "message": "I want to order 1 omeprazole for pickup",
                    "done": [],
                },
                rejected_config,
            )
        self.assertIn("__interrupt__", approval_request)
        rejected = direct_workflow.graph.invoke(
            Command(resume="no"), rejected_config
        )
        self.assertIn("decline", rejected["done"])
        self.assertNotIn("operations", rejected["done"])
        self.assertEqual(len(self.read_orders()), 1)

    def test_duplicate_order_id_does_not_deduct_stock_twice(self):
        order = {
            "name": "Test Customer",
            "medicine": "paracetamol",
            "qty": 3,
            "date": date.today().isoformat(),
            "order_type": "pickup",
            "total": 60,
            "prescription_required": False,
            "prescription_verified": False,
            "order_id": "stable-order-id",
        }
        self.assertTrue(tools.save_order(order))
        self.assertFalse(tools.save_order(order))
        self.assertEqual(len(self.read_orders()), 1)
        self.assertEqual(tools.get_available_stock("paracetamol"), 97)

    def test_legacy_csv_is_imported_and_normalized_without_losing_row(self):
        os.makedirs(os.path.dirname(tools.LEGACY_FILE_PATH))
        with open(
            tools.LEGACY_FILE_PATH, "w", newline="", encoding="utf-8"
        ) as file:
            file.write(
                "name,medicine,qty,date,order_type,total\n"
                "Legacy Customer,paracetamol,2,"
                f"{date.today().isoformat()},pickup,40,False\n"
            )

        self.assertEqual(tools.get_available_stock("paracetamol"), 98)
        records = self.read_orders()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["name"], "Legacy Customer")
        with open(tools.FILE_PATH, newline="", encoding="utf-8") as file:
            self.assertEqual(next(csv.reader(file)), tools.FIELDNAMES)

    def test_marketing_route_terminates_after_single_execution(self):
        fake_llm = SimpleNamespace(
            invoke=Mock(return_value=SimpleNamespace(content="Draft post"))
        )
        with patch.object(
            agents,
            "get_llm",
            return_value=fake_llm,
        ) as llm_invoke:
            result = supervisor_workflow.graph.invoke(
                {"message": "Create a social media post", "done": []},
                self.config(),
            )
        self.assertEqual(result["post"], "Draft post")
        self.assertEqual(result["done"], ["marketing"])
        llm_invoke.assert_called_once()
        fake_llm.invoke.assert_called_once()

    def test_missing_api_key_has_actionable_error(self):
        with patch.object(tools, "api_key", ""):
            with self.assertRaisesRegex(RuntimeError, "GROQ_API_KEY is missing"):
                tools.get_llm()


if __name__ == "__main__":
    unittest.main()
