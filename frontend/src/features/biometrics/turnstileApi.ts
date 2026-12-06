import { requestApi } from "../../lib/api/auth";

export type LocalReceipt = {
  resultado: string;
  total_presentes: number;
  passagem_id: string | null;
  cliente_nome: string | null;
  falha_id: string | null;
  proxima_entrada_em: string | null;
};

export function submitTurnstile(path: string, data: object, csrf: string, signal: AbortSignal) {
  return requestApi("/v1/atendimento/catraca/" + path, {
    method: "POST", signal,
    headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
    body: JSON.stringify(data),
  });
}
