import io
import os
import unittest
from types import SimpleNamespace
from unittest.mock import call, patch

from strands import Agent

import src.conversations as conversations
import src.main as main
from src.agent import LLAMA_BASE_URL, LLAMA_MODEL, agent, prompt_path


class AgentTests(unittest.TestCase):
    def test_creates_agent_without_invoking_provider(self):
        self.assertIsInstance(agent, Agent)
        self.assertTrue(callable(agent))

    def test_uses_local_llama(self):
        self.assertEqual(agent.model.config["model_id"], LLAMA_MODEL)
        self.assertEqual(agent.model.client_args["base_url"], LLAMA_BASE_URL)

    def test_loads_football_system_prompt(self):
        self.assertEqual(agent.system_prompt, prompt_path.read_text(encoding="utf-8"))
        self.assertIn("fútbol", agent.system_prompt)


class ChatTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"POSTGRES_PASSWORD": "test"}))
        self.connect = self.enterContext(patch.object(conversations, "connect"))
        self.db = self.connect.return_value.__enter__.return_value
        self.db.execute.return_value.fetchone.return_value = (42,)
        self.agent = self.enterContext(patch.object(main, "agent"))
        self.agent.messages = []
        self.agent.return_value.stop_reason = "end_turn"
        self.agent.return_value.__str__.return_value = "Respuesta"

    def test_interactive_chat_reuses_agent_until_exit(self):
        with patch.object(
            main.sys, "argv", ["main.py"]
        ), patch("builtins.input", side_effect=["Hola", "  ", "Dame un ejemplo", "/salir"]), patch.object(
            main.sys, "stdout", new_callable=io.StringIO
        ):
            self.assertEqual(main.main(), 0)
        self.assertEqual(self.agent.call_args_list, [call("Hola"), call("Dame un ejemplo")])
        self.assertEqual([entry.args[1:] for entry in self.db.execute.call_args_list], [
            (), ((42, "Hola", "Respuesta"),), ((42, "Dame un ejemplo", "Respuesta"),),
        ])

    def test_custom_prompt(self):
        with patch.object(main.sys, "argv", ["main.py", "Hola", "mundo"]), patch.object(
            main.sys, "stdout", new_callable=io.StringIO
        ) as stdout:
            self.assertEqual(main.main(), 0)
        self.agent.assert_called_once_with("Hola mundo")
        self.assertIn("Conversación guardada: 42", stdout.getvalue())

    def test_resume_loads_history_and_appends_to_the_same_conversation(self):
        self.db.execute.return_value.fetchall.return_value = [("Pregunta anterior", "Respuesta anterior")]
        with patch.object(main.sys, "argv", ["main.py", "--resume", "42", "Siguiente"]):
            self.assertEqual(main.main(), 0)
        self.assertEqual(self.agent.messages, [
            {"role": "user", "content": [{"text": "Pregunta anterior"}]},
            {"role": "assistant", "content": [{"text": "Respuesta anterior"}]},
        ])
        self.agent.assert_called_once_with("Siguiente")
        self.assertEqual(self.db.execute.call_count, 3)
        self.assertEqual(self.db.execute.call_args.args[1], (42, "Siguiente", "Respuesta"))

    def test_resume_rejects_unknown_id(self):
        self.db.execute.return_value.fetchone.return_value = None
        with patch.object(main.sys, "argv", ["main.py", "--resume", "42"]), patch.object(
            main.sys, "stderr", new_callable=io.StringIO
        ) as stderr:
            self.assertEqual(main.main(), 1)
        self.assertIn("No existe la conversación 42", stderr.getvalue())
        self.agent.assert_not_called()

    def test_incomplete_response_is_not_saved(self):
        self.agent.return_value = SimpleNamespace(stop_reason="max_tokens")
        with patch.object(main.sys, "argv", ["main.py", "Hola"]), patch.object(
            main.sys, "stderr", new_callable=io.StringIO
        ) as stderr:
            self.assertEqual(main.main(), 1)
        self.assertIn("turno no guardado", stderr.getvalue())
        self.db.execute.assert_not_called()

    def test_provider_error(self):
        self.agent.side_effect = RuntimeError("Sin credenciales")
        with patch.object(main.sys, "stderr", new_callable=io.StringIO) as stderr, patch.object(
            main.sys, "argv", ["main.py", "Hola"]
        ):
            self.assertEqual(main.main(), 1)
        self.assertIn("No se pudo ejecutar el agente: Sin credenciales", stderr.getvalue())
        self.db.execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
