import asyncio
import os
import unittest
from unittest.mock import patch

from main import Settings, WorkerRuntime, create_app, verify_bearer


class SettingsTests(unittest.TestCase):
    def test_missing_telegram_secrets_is_unconfigured(self):
        with patch.dict(os.environ, {}, clear=True):
            settings = Settings.from_env()
        self.assertFalse(settings.client_configured)

    def test_all_required_client_values_configure_mtproto(self):
        values = {
            "API_ID": "123456",
            "API_HASH": "hash-value",
            "TELEGRAM_SESSION_STRING": "session-value",
            "WORKER_API_TOKEN": "control-secret",
        }
        with patch.dict(os.environ, values, clear=True):
            settings = Settings.from_env()
        self.assertTrue(settings.client_configured)
        self.assertEqual(settings.api_id, 123456)

    def test_invalid_api_id_is_unconfigured(self):
        values = {
            "API_ID": "not-a-number",
            "API_HASH": "hash-value",
            "TELEGRAM_SESSION_STRING": "session-value",
        }
        with patch.dict(os.environ, values, clear=True):
            settings = Settings.from_env()
        self.assertFalse(settings.client_configured)

    def test_unconfigured_runtime_does_not_start_client(self):
        async def exercise():
            with patch.dict(os.environ, {}, clear=True):
                runtime = WorkerRuntime()
            await runtime.start()
            self.assertFalse(runtime.started)
            self.assertIsNone(runtime.client)
        import asyncio
        asyncio.run(exercise())


class WorkerTransitionTests(unittest.TestCase):
    def test_same_chat_transitions_are_serialized(self):
        async def exercise():
            runtime = WorkerRuntime()
            entered = asyncio.Event()
            release = asyncio.Event()
            order = []

            async def first():
                async with runtime.transition(-1001):
                    order.append("first")
                    entered.set()
                    await release.wait()
                    order.append("first_done")

            async def second():
                await entered.wait()
                async with runtime.transition(-1001):
                    order.append("second")

            first_task = asyncio.create_task(first())
            await entered.wait()
            second_task = asyncio.create_task(second())
            await asyncio.sleep(0)
            self.assertEqual(order, ["first"])
            release.set()
            await asyncio.gather(first_task, second_task)
            self.assertEqual(order, ["first", "first_done", "second"])

        asyncio.run(exercise())


class BearerAuthTests(unittest.TestCase):
    def test_valid_bearer(self):
        self.assertTrue(verify_bearer("Bearer secret", "secret"))

    def test_rejects_wrong_or_malformed_bearer(self):
        for supplied in (None, "", "Basic secret", "Bearer", "Bearer wrong"):
            with self.subTest(supplied=supplied):
                self.assertFalse(verify_bearer(supplied, "secret"))

    def test_missing_expected_secret_fails_closed(self):
        self.assertFalse(verify_bearer("Bearer secret", None))


class RouteContractTests(unittest.TestCase):
    def test_control_routes_match_supported_worker_operations(self):
        app = create_app(runtime=WorkerRuntime())
        paths = {route.path for route in app.routes}
        self.assertIn("/healthz", paths)
        self.assertIn("/play", paths)
        self.assertIn("/stop", paths)
        self.assertIn("/leave", paths)
        self.assertNotIn("/calls/{chat_id}/join", paths)


if __name__ == "__main__":
    unittest.main()
