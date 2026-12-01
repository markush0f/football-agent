import sys

from src.agent import agent


def main() -> int:
    try:
        if sys.argv[1:]:
            agent(" ".join(sys.argv[1:]))
            return 0

        print("Chat de fútbol. Escribe /salir para cerrar.")
        # Reutilizamos el mismo agente para conservar el contexto entre mensajes.
        while True:
            prompt = input("Tú: ").strip()
            if prompt == "/salir":
                break
            if prompt:
                agent(prompt)
                print()
    except (EOFError, KeyboardInterrupt):
        print()
    except Exception as error:
        print(f"No se pudo ejecutar el agente: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
