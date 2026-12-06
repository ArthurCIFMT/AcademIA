import { useState } from "react";

import { StatusMessage } from "../../ui/primitives";
import { money } from "../billing/format";
import { DashboardChart } from "./DashboardChart";
import type { FinancialOverview, Indicator } from "./api";

const monthName = new Intl.DateTimeFormat("pt-BR", { month: "long", year: "numeric", timeZone: "UTC" });
const metrics = [
  ["cobrado", "Cobranças lançadas", "neutral"],
  ["recebido", "Pagamentos recebidos", "positive"],
  ["pendente", "Saldo a vencer", "warning"],
  ["vencido", "Saldo vencido", "critical"],
] as const;

type Period = "mes" | "ano" | "total";

export function FinancialPanel({ result }: { result: Indicator<FinancialOverview> }) {
  const [period, setPeriod] = useState<Period>("mes");
  return <section className="ac-card" aria-labelledby="dashboard-finance-title">
    <h3 id="dashboard-finance-title">Financeiro simulado</h3>
    <p className="dashboard-hint">
      Cobranças lançadas são valores a receber. Pagamentos recebidos são valores já registrados como pagos.
    </p>
    {result.estado === "DISPONIVEL" ? <>
      <label className="ac-field dashboard-finance-filter">Período financeiro
        <select className="ac-field-control" value={period} onChange={event => {
          const value = event.target.value;
          if (value === "mes" || value === "ano" || value === "total") setPeriod(value);
        }}>
          <option value="mes">Mês atual · {monthName.format(new Date(result.valor.competencia_atual + "T00:00:00Z"))}</option>
          <option value="ano">Ano atual · {result.valor.competencia_atual.slice(0, 4)}</option>
          <option value="total">Total registrado</option>
        </select>
      </label>
      <DashboardChart label="Valores financeiros do período" points={metrics.map(([field, label, tone]) => {
        const amount = result.valor[period][field];
        return { label, tone, value: Number(amount), formatted: money(amount) };
      })} />
    </> : <StatusMessage state="error" title="Financeiro temporariamente indisponível." />}
  </section>;
}
