import { useEffect, useId, useRef, useState, type FormEvent } from "react";

import { ApiError } from "../../lib/api/auth";
import { Button, FormField, StatusMessage } from "../../ui/primitives";
import {
  listSessions, readSession, saveExercise, startSession,
  type ExerciseValues, type SessionExercise, type SessionHistory, type TrainingSession,
  type TrainingSessionSummary,
} from "./session-api";
import "./workout-sessions.css";

type Version = { id: string; dias: { titulo: string }[] };
type Retry = { inputs: string; id: string };
const date = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "short", timeStyle: "medium", timeZone: "America/Sao_Paulo",
});
const denied = (failure: unknown) => failure instanceof ApiError && [401, 403].includes(failure.status);

function describe(session: TrainingSessionSummary) {
  return session.dia_titulo + " · Ficha " + session.versao_numero + " · " + date.format(new Date(session.iniciada_em));
}

function keyFor(previous: Retry | null, payload: object): Retry {
  const inputs = JSON.stringify(payload);
  return previous?.inputs === inputs ? previous : { inputs, id: crypto.randomUUID() };
}

function errorMessage(failure: unknown) {
  if (failure instanceof ApiError) {
    if (denied(failure)) return "Esta sessão de treino não está disponível para o seu acesso.";
    if (failure.status === 409) return "Os dados da sessão mudaram. Recarregue a sessão para conferir antes de salvar.";
    if (failure.status === 422) return "Confira a carga e o total de repetições.";
    if (failure.status === 404) return "A ficha, o dia ou a sessão deixou de estar disponível.";
  }
  return "Não foi possível confirmar a operação. Tente novamente.";
}

function ExerciseForm({ item, busy, onSave }: {
  item: SessionExercise; busy: boolean; onSave: (values: ExerciseValues) => void;
}) {
  const [notice, setNotice] = useState("");
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    const load = String(fields.get("carga") ?? "").trim().replace(",", ".");
    const reps = String(fields.get("repeticoes") ?? "").trim();
    if (load && !/^[0-9]{1,6}(\.[0-9]{1,2})?$/.test(load)) {
      setNotice("Informe uma carga de 0 a 999999,99 kg, com até duas casas decimais.");
      return;
    }
    if (reps && (!/^[0-9]{1,5}$/.test(reps) || Number(reps) < 1 || Number(reps) > 10000)) {
      setNotice("Informe um total inteiro entre 1 e 10000 repetições.");
      return;
    }
    const submitter = (event.nativeEvent as SubmitEvent).submitter;
    setNotice("");
    onSave({
      carga_kg: load || null, repeticoes: reps ? Number(reps) : null,
      feito: submitter?.getAttribute("value") === "alternar" ? !item.feito : item.feito,
    });
  }

  return <form onSubmit={submit}>
    <fieldset disabled={busy} className="workout-session-item">
      <legend>{item.ordem}. {item.exercicio_nome}</legend>
      <p className="workout-session-state">{item.feito ? "Feito" : "A fazer"}</p>
      <div className="workout-session-fields">
        <FormField label="Carga usada (kg)">{field => <input {...field} name="carga"
          inputMode="decimal" maxLength={9} defaultValue={item.carga_kg?.replace(".", ",") ?? ""} />}</FormField>
        <FormField label="Total de repetições realizadas">{field => <input {...field} name="repeticoes"
          inputMode="numeric" maxLength={5} defaultValue={item.repeticoes ?? ""} />}</FormField>
      </div>
      {notice && <StatusMessage state="error" title={notice} />}
      <div className="workout-session-actions">
        <Button type="submit" variant="secondary">Salvar valores</Button>
        <Button type="submit" value="alternar">{item.feito ? "Desmarcar feito" : "Marcar como feito"}</Button>
      </div>
    </fieldset>
  </form>;
}

export function WorkoutSessions({ clientId, csrf, version, selectedDay }: {
  clientId: string; csrf: string; version: Version | null; selectedDay?: number;
}) {
  const heading = useId();
  const [choice, setChoice] = useState(0);
  const [page, setPage] = useState(1);
  const [historyOpen, setHistoryOpen] = useState(false);
  const [history, setHistory] = useState<SessionHistory | null>(null);
  const [active, setActive] = useState<TrainingSession | null>(null);
  const [editorGeneration, setEditorGeneration] = useState(0);
  const [refresh, setRefresh] = useState(0);
  const [error, setError] = useState<unknown>(null);
  const [saved, setSaved] = useState("");
  const [blocked, setBlocked] = useState(false);
  const [busy, setBusy] = useState(false);
  const operation = useRef<AbortController | null>(null);
  const startRetry = useRef<Retry | null>(null);
  const saveRetry = useRef<Retry | null>(null);
  const dayIndex = selectedDay ?? choice;
  const day = version?.dias[dayIndex];

  useEffect(() => () => operation.current?.abort(), []);
  useEffect(() => {
    if (!historyOpen || blocked) return;
    const controller = new AbortController();
    void listSessions(clientId, page, controller.signal).then(value => {
      if (!controller.signal.aborted) setHistory(value);
    }, (failure: unknown) => {
      if (controller.signal.aborted) return;
      setError(failure);
      if (denied(failure)) {
        operation.current?.abort();
        setBlocked(true);
        setActive(null);
        setHistory(null);
      }
    });
    return () => controller.abort();
  }, [clientId, historyOpen, page, refresh, blocked]);

  async function perform(action: (signal: AbortSignal) => Promise<void>) {
    if (operation.current || blocked) return;
    const controller = new AbortController();
    operation.current = controller;
    setBusy(true);
    setError(null);
    setSaved("");
    try {
      await action(controller.signal);
    } catch (failure) {
      if (controller.signal.aborted) return;
      setError(failure);
      if (denied(failure)) {
        setBlocked(true);
        setActive(null);
        setHistory(null);
      }
    } finally {
      operation.current = null;
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  function open(id: string) {
    return perform(async signal => {
      const value = await readSession(clientId, id, signal);
      if (signal.aborted) return;
      saveRetry.current = null;
      setActive(value);
      setEditorGeneration(previous => previous + 1);
    });
  }

  function start() {
    if (!version || !day) return;
    const payload = { versao_id: version.id, dia_ordem: dayIndex + 1 };
    const retry = keyFor(startRetry.current, payload);
    startRetry.current = retry;
    return perform(async signal => {
      const value = await startSession(clientId, csrf, { ...payload, solicitacao_id: retry.id }, signal);
      if (signal.aborted) return;
      startRetry.current = null;
      saveRetry.current = null;
      setActive(value);
      setHistoryOpen(true);
      setPage(1);
      setRefresh(previous => previous + 1);
      setSaved("Sessão iniciada.");
    });
  }

  function save(item: SessionExercise, values: ExerciseValues) {
    if (!active) return;
    const payload = { ...values, revisao: item.revisao };
    const retry = keyFor(saveRetry.current, { sessionId: active.id, ordem: item.ordem, ...payload });
    saveRetry.current = retry;
    return perform(async signal => {
      const value = await saveExercise(clientId, active.id, item.ordem, csrf, { ...payload, solicitacao_id: retry.id }, signal);
      if (signal.aborted) return;
      saveRetry.current = null;
      setActive(current => current?.id === active.id
        ? { ...current, itens: current.itens.map(entry => entry.ordem === value.ordem ? value : entry) }
        : current);
      setSaved(value.exercicio_nome + " · Execução salva.");
    });
  }

  const conflict = error instanceof ApiError && error.status === 409;
  return <section className="workout-sessions" aria-labelledby={heading} aria-busy={busy}>
    <h3 id={heading}>Sessões de treino</h3>
    {error != null && <StatusMessage state={conflict ? "conflict" : "error"} title={errorMessage(error)} />}
    {saved && !blocked && <StatusMessage state="success" title={saved} />}
    {!blocked && <>
      {version && version.dias.length > 0 && <>
        {selectedDay === undefined && <FormField label="Dia da sessão">{field =>
          <select {...field} value={dayIndex} disabled={busy} onChange={event => setChoice(Number(event.target.value))}>
            {version.dias.map((entry, index) => <option key={index} value={index}>{entry.titulo}</option>)}
          </select>
        }</FormField>}
        {day && <div className="workout-session-actions">
          <Button variant="secondary" disabled={busy} onClick={() => void start()}>
            Iniciar sessão · {day.titulo}
          </Button>
        </div>}
      </>}
      <Button variant="secondary" aria-expanded={historyOpen} disabled={busy}
        onClick={() => { setHistoryOpen(previous => !previous); setError(null); }}>
        {historyOpen ? "Ocultar histórico de sessões" : "Histórico de sessões"}
      </Button>
      {historyOpen && <div className="workout-session-history">
        {history?.pagina !== page && error == null && <StatusMessage state="loading" title="Carregando sessões…" />}
        {history?.pagina !== page && error != null && <Button variant="secondary"
          onClick={() => { setError(null); setRefresh(previous => previous + 1); }}>Tentar consultar histórico</Button>}
        {history?.pagina === page && <>
          {history.total === 0 && <StatusMessage state="empty" title="Nenhuma sessão registrada." />}
          <ul>{history.itens.map((session, index) => <li key={session.id}>
            <Button variant="secondary" disabled={busy} aria-pressed={active?.id === session.id}
              onClick={() => void open(session.id)}>
              Sessão {history.total - (page - 1) * history.limite - index} · {describe(session)}
            </Button>
          </li>)}</ul>
          <div className="workout-session-actions">
            {page > 1 && <Button variant="secondary" disabled={busy} onClick={() => setPage(page - 1)}>Página anterior</Button>}
            {page * history.limite < history.total && <Button variant="secondary" disabled={busy}
              onClick={() => setPage(page + 1)}>Próxima página</Button>}
          </div>
        </>}
      </div>}
      {active && <section className="workout-session-active">
        <h4>Exercícios realizados</h4>
        <p>{describe(active)}</p>
        <p>Registre os valores usados nesta sessão. Você pode deixar campos em branco ou informar carga zero.</p>
        <Button variant="secondary" disabled={busy} onClick={() => void open(active.id)}>Recarregar sessão</Button>
        {active.itens.map(item => <ExerciseForm key={active.id + ":" + editorGeneration + ":" + item.ordem}
          item={item} busy={busy} onSave={values => void save(item, values)} />)}
      </section>}
    </>}
  </section>;
}
