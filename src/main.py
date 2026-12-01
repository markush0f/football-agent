import argparse
import sys

from src.agent import agent
from src.conversations import load_turns, open_database, save_turn


def main() -> int:
    parser = argparse.ArgumentParser(description="Chat de fútbol")
    parser.add_argument("--resume", type=int, metavar="ID", help="Reanuda una conversación guardada")
    parser.add_argument("prompt", nargs="*")
    args = parser.parse_args()
    conversation_id = args.resume
    if conversation_id is not None and not 1 <= conversation_id < 2**63:
        parser.error("--resume requiere un ID válido")

    try:
        with open_database() as db:
            agent.messages.clear()
            if conversation_id is not None:
                for question, answer in load_turns(db, conversation_id):
                    agent.messages.extend([
                        {"role": "user", "content": [{"text": question}]},
                        {"role": "assistant", "content": [{"text": answer}]},
                    ])

            if not args.prompt:
                print("Chat de fútbol. Escribe /salir para cerrar.")
            prompts = [" ".join(args.prompt)] if args.prompt else iter(lambda: input("Tú: ").strip(), "/salir")
            for prompt in prompts:
                if not prompt.strip():
                    continue
                result = agent(prompt)
                answer = str(result).strip()
                if result.stop_reason not in {"end_turn", "stop_sequence"} or not answer:
                    raise RuntimeError("El modelo no devolvió una respuesta completa; turno no guardado")
                new_conversation = conversation_id is None
                conversation_id = save_turn(db, conversation_id, prompt, answer)
                if new_conversation:
                    print(f"\nConversación guardada: {conversation_id}")
                elif not args.prompt:
                    print()
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception as error:
        print(f"No se pudo ejecutar el agente: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
