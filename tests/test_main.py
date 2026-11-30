import io
import unittest
from unittest.mock import patch

from strands import Agent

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

    def test_default_prompt(self):
        with patch.object(main, "agent") as mock_agent, patch.object(
            main.sys, "argv", ["main.py"]
        ):
            self.assertEqual(main.main(), 0)
            mock_agent.assert_called_once_with("Preséntate en una frase.")

    def test_custom_prompt(self):
        with patch.object(main, "agent") as mock_agent, patch.object(
            main.sys, "argv", ["main.py", "Hola", "mundo"]
        ):
            self.assertEqual(main.main(), 0)
            mock_agent.assert_called_once_with("Hola mundo")

    def test_provider_error(self):
        with patch.object(main, "agent", side_effect=RuntimeError("Sin credenciales")), patch.object(
            main.sys, "stderr", new_callable=io.StringIO
        ) as stderr:
            self.assertEqual(main.main(), 1)
            self.assertIn("No se pudo ejecutar el agente: Sin credenciales", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
