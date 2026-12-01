import { ArrowDownLeft, ArrowUp, CircleDot, Goal, MessageSquare, Plus } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import type { SubmitEvent } from 'react';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

type Message = { role: 'user' | 'assistant'; text: string };

const questions = [
  '¿Cómo quedó el Betis?',
  '¿Qué es el fuera de juego?',
  '¿Cómo funciona un 4-3-3?',
];

const answers = [
  '### Betis 0–1 Rayo Vallecano\n\nEn este **partido de ejemplo**, el Rayo se llevó los tres puntos en La Cartuja. El Betis tuvo más posesión, pero le costó convertirla en ocasiones claras.\n\n| Dato | Betis | Rayo |\n| :--- | ---: | ---: |\n| Goles | 0 | 1 |\n| Posesión | 59 % | 41 % |\n| Tiros a puerta | 3 | 4 |\n\n> Marcador y estadísticas de demostración. No son datos en directo.',
  '### Fuera de juego\n\nLa posición se mide **cuando un compañero juega el balón**, no cuando el atacante lo recibe.\n\n1. El atacante está en campo rival.\n2. Está más cerca de la portería que el balón y el penúltimo rival.\n3. Se sanciona solo si participa activamente en la jugada.\n\nMás información en las [reglas de IFAB](https://www.theifab.com/laws/latest/offside/).',
  '### El 4-3-3\n\nEl dibujo parte de **cuatro defensas, tres centrocampistas y tres delanteros**.\n\n- Los extremos pueden dar amplitud o atacar por dentro.\n- Los interiores conectan defensa y ataque.\n- El pivote protege el centro cuando el equipo pierde el balón.',
];

const demo: Message[] = [
  { role: 'user', text: questions[0] },
  { role: 'assistant', text: answers[0] },
];

export default function Chat() {
  const [threads, setThreads] = useState<Message[][]>([demo]);
  const [active, setActive] = useState(0);
  const [draft, setDraft] = useState('');
  const input = useRef<HTMLTextAreaElement>(null);
  const feed = useRef<HTMLDivElement>(null);
  const messages = threads[active];

  useEffect(() => {
    if (feed.current) feed.current.scrollTop = feed.current.scrollHeight;
  }, [messages]);

  function select(index: number) {
    setActive(index);
    setDraft('');
    input.current?.focus();
  }

  function start() {
    const empty = threads.findIndex((thread) => thread.length === 0);
    if (empty >= 0) {
      select(empty);
    } else {
      setThreads([...threads, []]);
      select(threads.length);
    }
  }

  function send(text: string) {
    const question = text.trim();
    if (!question) return;
    const index = questions.indexOf(question);
    const answer = answers[index] ?? 'Esta es una **demo sin backend**. Puedes probar las preguntas sugeridas sobre el Betis, el fuera de juego y el 4-3-3.';
    setThreads(threads.map((thread, position) => position === active ? [
      ...thread, { role: 'user', text: question }, { role: 'assistant', text: answer },
    ] : thread));
    setDraft('');
    input.current?.focus();
  }

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    send(draft);
  }

  return (
    <div className="workspace">
      <aside className="sidebar flex min-w-0 flex-col gap-5 p-4 md:gap-8 md:p-6" aria-label="Conversaciones">
        <div className="flex items-center justify-between gap-3 md:block">
          <div className="flex min-w-0 items-center gap-3">
            <span className="grid size-10 shrink-0 place-items-center rounded-xl bg-[#d6f472] text-[#202b1e]">
              <Goal size={23} strokeWidth={2.5} absoluteStrokeWidth aria-hidden="true" />
            </span>
            <div>
              <p className="text-[15px] font-bold tracking-tight text-white">Football Agent</p>
              <p className="micro mt-0.5 text-[#b6c1af]">Chat de fútbol</p>
            </div>
          </div>
          <button type="button" className="new-chat flex min-h-11 shrink-0 items-center gap-2 rounded-xl ps-3 pe-3.5 text-sm font-semibold md:mt-8 md:w-full" onClick={start}>
            <Plus size={17} strokeWidth={2} absoluteStrokeWidth aria-hidden="true" /> Nuevo chat
          </button>
        </div>

        <nav className="min-h-0" aria-label="Historial de esta pestaña">
          <p className="micro mb-2 px-2 text-[#b6c1af]">Conversaciones</p>
          <div className="flex gap-1 overflow-auto overscroll-contain md:max-h-[48dvh] md:flex-col">
            {threads.map((thread, index) => (
              <button key={index} type="button" aria-current={index === active ? 'true' : undefined}
                className="thread flex min-h-11 max-w-[16rem] shrink-0 items-center gap-2.5 rounded-lg border border-transparent px-3 text-left text-sm md:w-full"
                onClick={() => select(index)}>
                <MessageSquare className="shrink-0" size={16} strokeWidth={1.5} absoluteStrokeWidth aria-hidden="true" />
                <span className="truncate">{thread[0]?.text ?? 'Sin título'}</span>
              </button>
            ))}
          </div>
        </nav>
        <div className="mt-auto hidden items-center gap-2.5 border-t border-white/15 pt-4 text-sm text-[#c5d0bf] md:flex">
          <CircleDot size={15} strokeWidth={1.5} absoluteStrokeWidth className="text-[#d6f472]" aria-hidden="true" />
          Modo presentación
        </div>
      </aside>

      <main className="chat-panel min-h-0 min-w-0" aria-labelledby="chat-title">
        <header className="flex items-center justify-between gap-4 border-b border-[#dadfd4] px-5 py-4 sm:px-8">
          <div>
            <p className="micro text-[#4c6542]">Sala de chat</p>
            <h1 id="chat-title" className="mt-0.5 text-xl leading-tight font-bold tracking-tight sm:text-2xl">Hablemos de fútbol</h1>
          </div>
          <span className="micro flex shrink-0 items-center gap-1.5 rounded-full border border-[#c7d2be] bg-[#edf4e6] px-2.5 py-1.5 text-[#36522e]">
            <span className="size-1.5 rounded-full bg-[#54863f]" aria-hidden="true" /> Demo
          </span>
        </header>

        <div ref={feed} className="min-h-0 overflow-y-auto overscroll-contain px-4 sm:px-8" role="log" aria-label="Mensajes">
          <div className="mx-auto flex min-h-full w-full max-w-[47rem] flex-col gap-5 py-5 sm:gap-6 sm:py-7">
            {messages.length > 0 ? (
              <>
                <div className="micro flex items-center gap-3 text-[#5b6855] before:h-px before:flex-1 before:bg-[#dadfd4] after:h-px after:flex-1 after:bg-[#dadfd4]">Conversación</div>
                {messages.map((message, index) => message.role === 'user' ? (
                  <article key={index} className="min-w-0 max-w-[90%] self-end text-right sm:max-w-[80%]" aria-label="Tú">
                    <p className="micro mb-1.5 pe-1 text-[#53604d]">Tú</p>
                    <p className="user-message whitespace-pre-wrap rounded-2xl rounded-tr-md border border-[#d6dfcd] bg-[#e8efdf] px-4 py-2.5 text-left text-[15px]">{message.text}</p>
                  </article>
                ) : (
                  <article key={index} className="flex min-w-0 items-start gap-2.5 sm:gap-3" aria-label="Football Agent">
                    <span className="grid size-8 shrink-0 place-items-center rounded-lg bg-[#283b28] text-[#d6f472] sm:size-9">
                      <Goal size={18} strokeWidth={2} absoluteStrokeWidth aria-hidden="true" />
                    </span>
                    <div className="min-w-0 flex-1">
                      <p className="mb-1.5 text-sm font-semibold text-[#31402e]">Football Agent</p>
                      <div className="markdown rounded-[20px] rounded-tl-md border border-transparent bg-white p-3.5 sm:p-5">
                        <Markdown skipHtml disallowedElements={['img']} remarkPlugins={[remarkGfm]}
                          components={{ table: ({ children }) => <div className="table-scroll" tabIndex={0} role="region" aria-label="Tabla de la respuesta"><table>{children}</table></div> }}>
                          {message.text}
                        </Markdown>
                      </div>
                    </div>
                  </article>
                ))}
              </>
            ) : (
              <div className="my-auto py-6">
                <Goal size={34} strokeWidth={2.5} absoluteStrokeWidth className="mb-4 text-[#527648]" aria-hidden="true" />
                <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">¿De qué hablamos?</h2>
                <p className="mt-2 text-sm text-[#53604d]">Prueba una pregunta de la demo o escribe la tuya.</p>
                <div className="mt-5 flex flex-wrap gap-2">
                  {questions.map((question) => (
                    <button className="suggestion flex min-h-11 items-center gap-2 rounded-xl border border-[#a5b19d] bg-white ps-3 pe-2.5 text-sm hover:bg-[#edf4e6]" key={question} type="button" onClick={() => send(question)}>
                      {question}<ArrowDownLeft size={16} strokeWidth={1.5} absoluteStrokeWidth aria-hidden="true" />
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>

        <footer className="border-t border-[#dadfd4] px-4 py-3 sm:px-8 sm:py-4">
          <div className="mx-auto max-w-[47rem]">
            <form className="composer flex items-end gap-2 rounded-[21px] border border-[#7c8975] bg-white p-2" onSubmit={submit}>
              <label htmlFor="chat-input" className="sr-only">Mensaje</label>
              <textarea ref={input} id="chat-input" rows={2} value={draft} placeholder="Pregunta algo de fútbol…"
                aria-describedby="chat-note" className="min-h-11 w-full resize-none rounded-xl px-2.5 py-1 text-[15px] placeholder:text-[#566150]"
                onChange={(event) => setDraft(event.target.value)} onKeyDown={(event) => {
                  if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
                    event.preventDefault();
                    event.currentTarget.form?.requestSubmit();
                  }
                }} />
              <button className="send grid size-11 shrink-0 place-items-center rounded-xl bg-[#d6f472] text-[#202b1e] hover:bg-[#c8e665] disabled:bg-[#e8ede2] disabled:text-[#586252]" type="submit" disabled={!draft.trim()} aria-label="Enviar mensaje">
                <ArrowUp size={21} strokeWidth={2.5} absoluteStrokeWidth aria-hidden="true" />
              </button>
            </form>
            <p id="chat-note" className="mt-2 text-center text-xs text-[#53604d]">Respuestas simuladas · Enter para enviar · Mayús + Enter para nueva línea</p>
          </div>
        </footer>
      </main>
    </div>
  );
}
