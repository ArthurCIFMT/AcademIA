import { useCallback, useRef, useState, type FormEvent } from "react";

import { ApiError } from "../../lib/api/auth";
import { Button, StatusMessage } from "../../ui/primitives";
import { civilDate, money } from "../billing/format";
import { useBillingPage } from "../billing/useBillingPage";
import { DirectoryPager, DirectoryTag } from "../clients/directory-ui";
import { offers, receipts, recordPlanPayment, type Outcome, type Receipt } from "./api";

const labels: Record<Outcome, string> = {
  CONFIRMADO: "Confirmado", PENDENTE: "Pendente", RECUSADO: "Recusado",
};
const timestamp = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "short", timeStyle: "short", timeZone: "America/Sao_Paulo",
});

const academyDay = new Intl.DateTimeFormat("sv-SE", { timeZone: "America/Sao_Paulo" });

export function RegisterPlanPayment({ clientId, csrf, onSaved }: {
  clientId: string; csrf: string; onSaved: () => void;
}) {
  const load = useCallback((page: number, signal: AbortSignal) =>
    offers(clientId, page, signal), [clientId]);
  const plans = useBillingPage(load);
  const [planId, setPlanId] = useState("");
  const [value, setValue] = useState("");
  const [date, setDate] = useState(() => academyDay.format(new Date()));
  const [id, setId] = useState(() => crypto.randomUUID());
  const [saved, setSaved] = useState<Receipt>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const submitting = useRef(false);
  const plan = plans.result?.itens.find(item => item.id === planId);

  function changeFields() {
    setId(crypto.randomUUID());
    setError("");
    setSaved(undefined);
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!plan || submitting.current) return;
    const amount = value.trim().replace(",", ".");
    if (!/^(0|[1-9][0-9]{0,9})(\.[0-9]{1,2})?$/.test(amount) || Number(amount) <= 0
        || !date || date > academyDay.format(new Date())) {
      setError("Informe um valor positivo e uma data de pagamento até hoje.");
      return;
    }
    submitting.current = true;
    setBusy(true);
    setError("");
    try {
      const receipt = await recordPlanPayment(clientId, {
        solicitacao_id: id, plano_id: plan.id, valor: amount, pago_em: date,
      }, csrf);
      setPlanId("");
      setValue("");
      setId(crypto.randomUUID());
      setSaved(receipt);
      onSaved();
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 409) {
        setError("O plano, o cliente ou a solicitação mudou. Confira os dados.");
        setPlanId("");
        setId(crypto.randomUUID());
        plans.reload(1);
      } else {
        setError("Não foi possível confirmar o pagamento. Confira os dados ou tente novamente.");
      }
    } finally {
      submitting.current = false;
      setBusy(false);
    }
  }

  return <>
    <p className="directory-meta">Registre um pagamento já recebido na demonstração acadêmica.</p>
    {plans.result === undefined ? <StatusMessage state="loading" title="Carregando planos…" />
      : plans.result === null ? <>
        <StatusMessage state="error" title="Não foi possível consultar os planos." />
        <Button variant="secondary" onClick={() => plans.reload()}>Tentar carregar planos</Button>
      </> : plans.result.itens.length === 0
        ? <StatusMessage state="empty" title="Nenhum plano ativo com preço cadastrado." />
        : <>
          <form className="directory-form" onSubmit={event => void submit(event)}>
            <fieldset className="directory-group" disabled={busy}>
              <legend>Dados do pagamento do plano</legend>
              <label className="ac-field">Plano pago
                <select className="ac-field-control" value={planId}
                  onChange={event => {
                    const selected = event.target.value;
                    setPlanId(selected);
                    setValue(plans.result?.itens.find(item => item.id === selected)?.preco_base ?? "");
                    changeFields();
                  }} required>
                  <option value="">Selecione um plano</option>
                  {plans.result.itens.map(item => <option key={item.id} value={item.id}>
                    {item.nome} · {item.duracao_dias} dias · {money(item.preco_base)}
                  </option>)}
                </select>
              </label>
              <label className="ac-field">Valor recebido
                <input className="ac-field-control" inputMode="decimal" maxLength={13} required value={value}
                  onChange={event => { setValue(event.target.value); changeFields(); }} />
              </label>
              <label className="ac-field">Data do pagamento do plano
                <input className="ac-field-control" type="date" required value={date}
                  max={academyDay.format(new Date())}
                  onChange={event => { setDate(event.target.value); changeFields(); }} />
              </label>
              <Button type="submit" pending={busy} disabled={!plan}>Confirmar pagamento do plano</Button>
            </fieldset>
          </form>
          <DirectoryPager page={plans.result} label="Páginas de planos pagos" disabled={busy}
            changePage={page => { setPlanId(""); setValue(""); changeFields(); plans.reload(page); }} />
        </>}
    {saved && <div role="status">
      <p>Pagamento do plano registrado.</p>
      <p>{saved.plano_nome_snapshot} · {money(saved.valor)}{saved.pago_em && " · " + civilDate(saved.pago_em)}</p>
      <p>Comprovante de registro <code>{saved.id}</code></p>
    </div>}
    {error && <StatusMessage state="error" title={error} />}
  </>;
}

export function PlanPaymentHistory() {
  const history = useBillingPage(receipts);
  return <section aria-label="Histórico de pagamentos de planos">
    <h3>Histórico de pagamentos de planos</h3>
    {history.result === undefined ? <StatusMessage state="loading" title="Carregando histórico…" />
      : history.result === null ? <>
        <StatusMessage state="error" title="Não foi possível consultar o histórico." />
        <Button variant="secondary" onClick={() => history.reload()}>Tentar carregar histórico</Button>
      </> : <>
        {history.result.itens.length === 0 ? <StatusMessage state="empty" title="Nenhum pagamento de plano neste histórico." />
          : <ul className="directory-cards" aria-label="Pagamentos de planos">{history.result.itens.map(receipt =>
            <li className="directory-card" key={receipt.id}>
              <h4>{receipt.plano_nome_snapshot}</h4>
              <DirectoryTag tone={receipt.estado === "CONFIRMADO" ? "positive" : "neutral"}>{labels[receipt.estado]}</DirectoryTag>
              <p>Valor simulado {money(receipt.valor)} · <time dateTime={receipt.simulado_em}>
                {timestamp.format(new Date(receipt.simulado_em))}
              </time></p>
              {receipt.pago_em && <p>Pago em {civilDate(receipt.pago_em)}</p>}
              <p className="directory-meta">Referência <code>{receipt.id}</code></p>
            </li>)}</ul>}
        <DirectoryPager page={history.result} label="Páginas de pagamentos de planos" changePage={history.reload} />
      </>}
  </section>;
}
