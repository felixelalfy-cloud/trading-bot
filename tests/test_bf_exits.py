"""Reconcile paper exits with a fake broker, including a new engine reading the saved ledger."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from datetime import date

from alpaca.common.exceptions import APIError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import bf_live


class Broker:
    def __init__(self):
        self.qty = 10
        self.orders = {}
        self.requests = []
        self.fail_lookup = False
        self.lose_response = False
        self.fail_submit = False

    def get_all_positions(self):
        if self.fail_lookup:
            raise TimeoutError("positions unavailable")
        return [SimpleNamespace(symbol="QQQ", qty=str(self.qty))] if self.qty else []

    def get_orders(self, request):
        return []

    def get_order_by_client_id(self, cid):
        if cid not in self.orders:
            error = APIError(json.dumps({"message": "order not found"}))
            error._http_error = SimpleNamespace(response=SimpleNamespace(status_code=404))
            raise error
        return self.orders[cid]

    def submit_order(self, request):
        self.requests.append(request)
        if self.fail_submit:
            raise TimeoutError("request never reached broker")
        assert request.client_order_id not in self.orders
        order = SimpleNamespace(status="new", filled_qty="0")
        self.orders[request.client_order_id] = order
        if self.lose_response:
            raise TimeoutError("broker accepted but response was lost")
        return order


class ExitTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.enterContext(patch.multiple(bf_live, LEDGER=str(Path(temp.name) / "ledger.json"),
                                         DRY=False, log=lambda *args: None))
        self.enterContext(patch.dict(os.environ, GITHUB_ACTIONS="false"))
        self.broker = Broker()
        self.engine = self.restart()
        self.engine.ledger["open_daily"]["QQQ"] = {"sid": "mrd", "since": "2026-12-10"}

    def restart(self, day=11):
        engine = bf_live.Engine.__new__(bf_live.Engine)
        engine.cfg = {"virtual_equity": 50000, "strategies": [{"id": "mrd", "kind": "mrd"}]}
        engine.tc = self.broker
        engine.today = date(2026, 12, day)
        engine.tag = f"bf{engine.today:%m%d}"
        engine.done, engine.open, engine.n_orders = set(), {}, 0
        engine.ledger = engine.load_ledger()
        engine.adopt_open()
        return engine

    def test_position_timeout_retains_intent_across_restart(self):
        self.broker.fail_lookup = True
        self.engine.close("QQQ", "MRD exit")
        self.assertIn("QQQ", self.engine.ledger["open_daily"])
        self.assertEqual(self.broker.requests, [])
        self.broker.fail_lookup = False
        engine = self.restart()
        engine.time_exits(600)
        self.assertEqual(self.broker.requests[0].qty, 10)

    def test_lost_response_and_partial_fill_do_not_submit_another_exit(self):
        self.broker.lose_response = True
        self.engine.close("QQQ", "MRD exit")
        cid = self.broker.requests[0].client_order_id
        self.broker.orders[cid].status = "partially_filled"
        self.broker.orders[cid].filled_qty = "4"
        self.broker.qty = 6
        engine = self.restart(day=14)
        engine.time_exits(600)
        self.assertEqual(engine.open["QQQ"]["qty"], 6)
        self.assertEqual(len(self.broker.requests), 1)
        self.assertIn("QQQ", engine.ledger["open_daily"])

    def test_failed_submit_reuses_the_saved_order_id_after_restart(self):
        self.broker.fail_submit = True
        self.engine.close("QQQ", "MRD exit")
        self.broker.fail_submit = False
        engine = self.restart()
        engine.time_exits(600)
        first, retry = self.broker.requests
        self.assertEqual(first.client_order_id, retry.client_order_id)
        self.assertEqual(retry.qty, 10)

    def test_rejection_and_canceled_partial_retry_only_remaining_shares(self):
        self.engine.close("QQQ", "MRD exit")
        first = self.broker.requests[0].client_order_id
        self.broker.orders[first].status = "rejected"
        engine = self.restart()
        engine.time_exits(600)
        second = self.broker.requests[1].client_order_id
        self.assertNotEqual(first, second)
        self.broker.orders[second].status = "canceled"
        self.broker.orders[second].filled_qty = "4"
        engine.time_exits(600)
        self.assertEqual(len(self.broker.requests), 2)  # positions endpoint still stale
        self.broker.qty = 6
        engine.time_exits(600)
        order = self.broker.requests[2]
        self.assertEqual(order.qty, 6)
        self.broker.orders[order.client_order_id].status = "filled"
        self.broker.orders[order.client_order_id].filled_qty = "6"
        self.broker.qty = 0
        engine = self.restart()
        engine.time_exits(600)
        self.assertNotIn("QQQ", engine.open)
        self.assertNotIn("QQQ", engine.ledger["open_daily"])
        self.assertNotIn("QQQ", engine.load_ledger()["pending_exits"])


if __name__ == "__main__":
    unittest.main()
