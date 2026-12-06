import { useCallback, useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";

import { ApiError, requestApi } from "../../lib/api/auth";
import { Button, StatusMessage } from "../../ui/primitives";
import { money } from "../billing/format";
import { ClientBiometrics } from "../biometrics/ClientBiometrics";
import type { ClientSummary } from "../clients/api";
import { RegisterPlanPayment } from "../checkout/Checkout";
import { DirectoryPager, DirectoryTag } from "../clients/directory-ui";
import {
  correctMembership, listActivePlans, listManagedPlans, listMemberships, registerMembership, savePlan,
  type CorrectionReason, type Membership, type Page, type Plan,
} from "./api";
import "./memberships.css";

type Loader<Result extends Page<unknown>> = (page: number, signal: AbortSignal) => Promise<Result>;

function usePage<Result extends Page<unknown>>(load: Loader<Result>) {
  const [query, setQuery] = useState({ page: 1 });
  const [outcome, setOutcome] = useState<{
    load: Loader<Result>; query: { page: number }; page: Result | null;
  }>();
  useEffect(() => {
    const controller = new AbortController();
    void load(query.page, controller.signal).then(
      page => { if (!controller.signal.aborted) setOutcome({ load, query, page }); },
      () => { if (!controller.signal.aborted) setOutcome({ load, query, page: null }); },
    );
    return () => controller.abort();
  }, [load, query]);
  const current = outcome?.load === load && outcome.query === query ? outcome : undefined;
  return {
    page: current?.page,
    reload: (page = query.page) => setQuery({ page }),
  };
}

function PageResult<Item>({ result, labels, children }: {
  result: { page?: Page<Item> | null; reload: (page?: number) => void };
  labels: { loading: string; error: string; empty: string; pager: string };
  children: (items: Item[]) => ReactNode;
}) {
  const { page, reload } = result;
  if (page === undefined) return <StatusMessage state="loading" title={labels.loading} />;
  if (page === null) return <>
    <StatusMessage state="error" title={labels.error} />
    <Button variant="secondary" onClick={() => reload()}>Tentar novamente</Button>
  </>;
  return <>
    {page.itens.length ? children(page.itens) : <StatusMessage state="empty" title={labels.empty} />}
    <DirectoryPager page={page} label={labels.pager} changePage={reload} />
  </>;
}

const plansLabels = {
  loading: "Carregando planos…", error: "Não foi possível consultar os planos.",
  empty: "Nenhum plano cadastrado.", pager: "Páginas de planos",
};

function accessLimit(limit: number | null) {
  return limit === null ? "Sem limite diário" : limit === 1 ? "1 entrada por dia" : limit + " entradas por dia";
}

const LAST_CIVIL_DATE = "9999-12-31";
const ACADEMY_DATE_FORMAT = new Intl.DateTimeFormat("sv-SE", { timeZone: "America/Sao_Paulo" });

function PlanForm({ plan, csrf, close, saved }: {
  plan?: Plan; csrf: string; close: () => void; saved: () => void;
}) {
  const [busy, setBusy] = useState(false);
  const locked = useRef(false);
  const [error, setError] = useState("");
  const [requestId, setRequestId] = useState(() => crypto.randomUUID());

  function maxDuration() {
    const today = ACADEMY_DATE_FORMAT.format(new Date());
    return (Date.parse(LAST_CIVIL_DATE) - Date.parse(today)) / 86_400_000 + 1;
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (locked.current) return;
    const data = new FormData(event.currentTarget);
    const duration = Number(data.get("duracao"));
    const limit = data.get("limite");
    if (!Number.isInteger(duration) || duration < 1 || duration > maxDuration()) {
      setError("Informe uma duração em dias que permita calcular o fim da matrícula.");
      return;
    }
    locked.current = true;
    setBusy(true);
    setError("");
    try {
      await savePlan({
        nome: String(data.get("nome")).trim(),
        duracao_dias: duration, limite_acessos: limit ? Number(limit) : null,
        preco_base: String(data.get("preco") ?? "").trim().replace(",", ".") || null,
        ativo: data.has("ativo"),
      }, csrf, requestId, plan);
      saved();
    } catch (reason) {
      setError(reason instanceof ApiError && reason.status === 409
        ? "Os dados do plano mudaram. Feche o formulário e consulte a versão atual."
        : "Não foi possível salvar o plano. Confira os dados e tente novamente.");
    } finally {
      locked.current = false;
      setBusy(false);
    }
  }

  return <form className="directory-form" aria-label={plan ? "Editar plano" : "Novo plano"}
    onSubmit={event => void submit(event)} onChange={() => setRequestId(crypto.randomUUID())}>
    <fieldset className="directory-group" disabled={busy}>
      <legend>{plan ? "Editar plano" : "Novo plano"}</legend>
      <label>Nome <input name="nome" defaultValue={plan?.nome} required maxLength={100} /></label>
      <label>Duração em dias <input name="duracao" type="number" required min={1} max={maxDuration()} defaultValue={plan?.duracao_dias} /></label>
      <label>Entradas por dia <input name="limite" type="number" min={1} max={2147483647} defaultValue={plan?.limite_acessos ?? ""} /></label>
      <p className="directory-meta">Deixe as entradas por dia em branco para acesso sem limite diário.</p>
      <label>Preço simulado em reais <input name="preco" inputMode="decimal"
        pattern="(0|[1-9][0-9]{0,9})([.,][0-9]{1,2})?" maxLength={13}
        defaultValue={plan?.preco_base?.replace(".", ",") ?? ""} /></label>
      <p className="directory-meta">Para oferecer este plano na compra simulada, informe um preço.</p>
      <label className="directory-choice"><input type="checkbox" name="ativo" defaultChecked={plan?.ativo ?? true} /> Plano ativo</label>
      <div className="directory-actions">
        <Button type="submit">{busy ? "Salvando…" : "Salvar plano"}</Button>
        <Button variant="secondary" onClick={close}>Cancelar</Button>
      </div>
    </fieldset>
    {error && <StatusMessage state="error" title={error} />}
  </form>;
}

export function PlansPage({ csrf }: { csrf: string }) {
  const plans = usePage(listManagedPlans);
  const [edit, setEdit] = useState<Plan | "new" | null>(null);
  const [notice, setNotice] = useState("");
  return <section className="directory" aria-labelledby="plans-title">
    <h2 id="plans-title">Planos da academia</h2>
    {notice && <p role="status">{notice}</p>}
    {edit === null ? <>
      <Button onClick={() => { setNotice(""); setEdit("new"); }}>Novo plano</Button>
      <PageResult result={plans} labels={plansLabels}>{items => (
        <ul className="directory-cards">{items.map(plan => <li className="directory-card" key={plan.id}>
          <h3>{plan.nome}</h3>
          <DirectoryTag tone={plan.ativo ? "positive" : "neutral"}>{plan.ativo ? "Ativo" : "Inativo"}</DirectoryTag>
          <p>{plan.duracao_dias} dias · {accessLimit(plan.limite_acessos)}</p>
          {plan.preco_base != null && <p>Preço simulado · {money(plan.preco_base)}</p>}
          <Button variant="secondary" onClick={() => { setNotice(""); setEdit(plan); }}
            aria-label={"Editar plano " + plan.nome}>Editar</Button>
        </li>)}</ul>
      )}</PageResult>
    </> : <PlanForm plan={edit === "new" ? undefined : edit} csrf={csrf}
      close={() => { setEdit(null); plans.reload(); }}
      saved={() => { setEdit(null); setNotice("Plano salvo."); plans.reload(1); }} />}
  </section>;
}

const labels: Record<Membership["situacao"], string> = {
  VIGENTE: "Vigente", FUTURA: "Futura", VENCIDA: "Vencida", ENCERRADA: "Encerrada",
};

function civilLabel(value: string) {
  return value.split("-").reverse().join("/");
}

function shiftDate(value: string, days: number) {
  if (!value) return "";
  const date = new Date(value + "T00:00:00Z");
  date.setUTCDate(date.getUTCDate() + days);
  if (!Number.isFinite(date.getTime()) || date.getUTCFullYear() > 9999) return "";
  return date.toISOString().slice(0, 10);
}

function EnrollForm({ client, csrf, latestEnd, confirmed, onConflict, saved }: {
  client: ClientSummary; csrf: string; latestEnd?: string; saved: (message: string) => void;
  confirmed: boolean; onConflict: () => void;
}) {
  const plans = usePage(listActivePlans);
  const earliest = latestEnd ? shiftDate(latestEnd, 1) : "";
  const [start, setStart] = useState(earliest);
  const [plan, setPlan] = useState<Plan>();
  const [busy, setBusy] = useState(false);
  const locked = useRef(false);
  const [error, setError] = useState("");
  const [requestId, setRequestId] = useState(() => crypto.randomUUID());
  const end = plan ? shiftDate(start, plan.duracao_dias - 1) : "";

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!confirmed || !plan || !start || !end || locked.current) return;
    locked.current = true;
    setBusy(true);
    setError("");
    try {
      const result = await registerMembership(client.id, plan, start, csrf, requestId);
      saved("Matrícula registrada até " + civilLabel(result.fim) + ".");
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 409) {
        setError("A matrícula não foi registrada. Confira a foto de referência, o histórico e o plano.");
        onConflict();
        setPlan(undefined);
        plans.reload(1);
      } else {
        setError("Não foi possível registrar a matrícula. Confira os dados e tente novamente.");
      }
    } finally {
      locked.current = false;
      setBusy(false);
    }
  }

  return <form className="directory-form membership-form" onSubmit={event => void submit(event)}
    onChange={() => setRequestId(crypto.randomUUID())}>
    <fieldset className="directory-group" disabled={busy || !confirmed}>
      <legend>{latestEnd ? "Renovar matrícula" : "Nova matrícula"}</legend>
      <PageResult result={plans} labels={{ ...plansLabels, empty: "Nenhum plano ativo disponível." }}>
        {items => <label>Plano <select value={plan?.id ?? ""} required
          onChange={event => setPlan(items.find(item => item.id === event.target.value))}>
          <option value="">Selecione um plano</option>
          {plan && !items.some(item => item.id === plan.id) && <option value={plan.id}>{plan.nome}</option>}
          {items.map(item => <option key={item.id} value={item.id}>{item.nome} · {item.duracao_dias} dias</option>)}
        </select></label>}
      </PageResult>
      <label>Início <input type="date" required value={start} min={earliest || undefined} max={LAST_CIVIL_DATE}
        onChange={event => setStart(event.target.value)} /></label>
      {plan && <p>{accessLimit(plan.limite_acessos)}. {end && "Válida até " + civilLabel(end) + ", inclusive."}</p>}
      {plan && start && !end && <StatusMessage state="error"
        title="A duração do plano ultrapassa a última data válida para este início. Escolha outro plano ou uma data anterior." />}
      <Button type="submit" disabled={!plan || !end}>{busy ? "Registrando…" : "Registrar matrícula"}</Button>
    </fieldset>
    {error && <StatusMessage state="error" title={error} />}
  </form>;
}

function CorrectionForm({ clientId, membership, csrf, close, saved }: {
  clientId: string; membership: Membership; csrf: string; close: () => void; saved: () => void;
}) {
  const plans = usePage(listActivePlans);
  const [plan, setPlan] = useState<Plan>();
  const [start, setStart] = useState(membership.inicio);
  const [reason, setReason] = useState<CorrectionReason | "">("");
  const [requestId, setRequestId] = useState(() => crypto.randomUUID());
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const changed = plan !== undefined || start !== membership.inicio;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!changed || !start || !reason || pending.current) return;
    pending.current = true;
    setBusy(true);
    setError("");
    try {
      await correctMembership(clientId, membership.id, plan, start, reason, csrf, requestId);
      saved();
    } catch (failure) {
      setError(failure instanceof ApiError && failure.status === 409
        ? "Confira as datas, o plano, a foto de referência e as outras matrículas deste cliente. Um período vencido só pode ser corrigido para datas passadas."
        : "Não foi possível salvar a correção. Confira os dados e tente novamente.");
    } finally {
      pending.current = false;
      setBusy(false);
    }
  }

  return <form className="directory-form membership-form" onSubmit={event => void submit(event)}
    onChange={() => setRequestId(crypto.randomUUID())}>
    <fieldset className="directory-group" disabled={busy}>
      <legend>Corrigir matrícula</legend>
      <p>Original · {membership.plano_nome ?? "Matrícula"} · {civilLabel(membership.inicio)} a {civilLabel(membership.fim)}</p>
      <PageResult result={plans} labels={{ ...plansLabels, empty: "Nenhum outro plano ativo disponível." }}>
        {items => <label>Plano corrigido <select value={plan?.id ?? ""}
          onChange={event => setPlan(items.find(item => item.id === event.target.value))}>
          <option value="">Manter plano registrado</option>
          {plan && !items.some(item => item.id === plan.id) && <option value={plan.id}>{plan.nome}</option>}
          {items.filter(item => item.id !== membership.plano_id).map(item =>
            <option key={item.id} value={item.id}>{item.nome} · {item.duracao_dias} dias</option>)}
        </select></label>}
      </PageResult>
      <label>Início corrigido <input type="date" required value={start} max="9999-12-31"
        onChange={event => setStart(event.target.value)} /></label>
      <label>Motivo da correção <select required value={reason}
        onChange={event => setReason(event.target.value as CorrectionReason | "")}>
        <option value="">Selecione o motivo</option>
        <option value="plano_incorreto">Plano incorreto</option>
        <option value="periodo_incorreto">Período incorreto</option>
        <option value="erro_de_registro">Erro de registro</option>
      </select></label>
      <div className="directory-actions">
        <Button type="submit" pending={busy} disabled={!changed || !start || !reason}>Salvar correção</Button>
        <Button variant="secondary" onClick={close}>Cancelar correção</Button>
      </div>
    </fieldset>
    {error && <StatusMessage state="error" title={error} />}
  </form>;
}

type PurchaseSummary = { plano: string; estado: "CONFIRMADO" | "RECUSADO" | "PENDENTE"; simulado_em: string };
const simulationLabels: Record<PurchaseSummary["estado"], string> = {
  CONFIRMADO: "Confirmada", RECUSADO: "Recusada", PENDENTE: "Pendente",
};

function LatestPurchase({ clientId }: { clientId: string }) {
  const [purchase, setPurchase] = useState<PurchaseSummary | null>();
  const [error, setError] = useState(false);
  useEffect(() => {
    const request = new AbortController();
    void requestApi("/v1/atendimento/clientes/" + encodeURIComponent(clientId) + "/ultima-compra-simulada",
      { signal: request.signal, cache: "no-store" })
      .then(response => response.json() as Promise<PurchaseSummary | null>)
      .then(result => { if (!request.signal.aborted) setPurchase(result); })
      .catch(() => { if (!request.signal.aborted) setError(true); });
    return () => request.abort();
  }, [clientId]);
  return <div className="directory-card">
    <h4>Última compra simulada</h4>
    {error ? <p>Não foi possível consultar a compra simulada.</p> : purchase === undefined
      ? <p>Consultando compra simulada…</p> : purchase === null
        ? <p>Nenhuma compra simulada registrada. A matrícula pode ser feita normalmente.</p>
        : <p>{purchase.plano} · {simulationLabels[purchase.estado]} · {new Date(purchase.simulado_em).toLocaleDateString("pt-BR")}</p>}
  </div>;
}

export function ClientMemberships({ client, csrf }: {
  client: ClientSummary; csrf: string;
}) {
  const load = useCallback((page: number, signal: AbortSignal) =>
    listMemberships(client.id, page, signal), [client.id]);
  const history = usePage(load);
  const [notice, setNotice] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);
  const [purchaseRefresh, setPurchaseRefresh] = useState(0);
  const [showPayment, setShowPayment] = useState(false);
  const [correction, setCorrection] = useState<Membership>();
  const eligible = client.ativo && ["ATIVO", "CONVIDADO"].includes(client.estado_conta);
  const firstPage = history.page?.pagina === 1 ? history.page : undefined;
  const latestEnd = firstPage?.ultimo_fim
    ?? firstPage?.itens.find(item => item.estado === "ATIVA")?.fim;
  return <>
    <h3>Matrículas de {client.nome}</h3>
    <LatestPurchase key={purchaseRefresh} clientId={client.id} />
    {eligible && <div className="directory-card">
      <Button variant="secondary" aria-expanded={showPayment} onClick={() => setShowPayment(value => !value)}>
        {showPayment ? "Fechar registro de pagamento" : "Registrar pagamento do plano"}
      </Button>
      {showPayment && <RegisterPlanPayment clientId={client.id} csrf={csrf}
        onSaved={() => setPurchaseRefresh(value => value + 1)} />}
    </div>}
    <ClientBiometrics key={client.id} clientId={client.id} csrf={csrf} refreshKey={refreshKey}
      onConfirmation={setConfirmed} />
    {notice && <p role="status">{notice}</p>}
    {eligible && !confirmed && <p>Confirme a foto de referência para registrar ou renovar a matrícula.</p>}
    {correction && <CorrectionForm key={correction.id} clientId={client.id} membership={correction} csrf={csrf}
      close={() => setCorrection(undefined)}
      saved={() => {
        setCorrection(undefined);
        setNotice("Matrícula corrigida. O registro original permanece no histórico.");
        history.reload(1);
      }} />}
    {eligible && firstPage && !correction && <EnrollForm key={latestEnd ?? "first"} client={client} csrf={csrf} latestEnd={latestEnd}
      confirmed={confirmed} onConflict={() => { setConfirmed(false); setRefreshKey(key => key + 1); }}
      saved={message => { setNotice(message); history.reload(1); }} />}
    {!eligible && <StatusMessage state="empty" title="O cadastro do cliente está inabilitado para novas matrículas." />}
    <PageResult result={history} labels={{
      loading: "Carregando histórico…", error: "Não foi possível consultar as matrículas.",
      empty: "Ainda não há matrículas para este cliente.", pager: "Páginas de matrículas",
    }}>{items => <ul className="directory-cards" aria-label="Histórico de matrículas">
      {items.map(item => <li className="directory-card" key={item.id}>
        <h4>{item.plano_nome ?? "Matrícula"}</h4>
        <p><time dateTime={item.inicio}>{civilLabel(item.inicio)}</time> a <time dateTime={item.fim}>{civilLabel(item.fim)}</time></p>
        <p>{labels[item.situacao]} · {accessLimit(item.limites_snapshot.limite_acessos)}</p>
        {item.proxima_cobranca_em && <p>Próximo ciclo de cobrança em <time dateTime={item.proxima_cobranca_em}>{civilLabel(item.proxima_cobranca_em)}</time>.</p>}
        {item.estado === "ATIVA" && <Button variant="secondary" disabled={correction !== undefined}
          onClick={() => { setNotice(""); setCorrection(item); }}>Corrigir matrícula</Button>}
      </li>)}
    </ul>}</PageResult>
    <Button variant="secondary" onClick={() => history.reload(1)}>Atualizar histórico</Button>
  </>;
}
