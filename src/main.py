import sys

from src.agent import agent


def main() -> int:
    prompt = " ".join(sys.argv[1:]) or "Preséntate en una frase."
    try:
        agent(prompt)
    except Exception as error:
        print(f"No se pudo ejecutar el agente: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
