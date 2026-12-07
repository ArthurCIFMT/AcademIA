import { requestApi } from "../../lib/api/auth";

export type TrainingSessionSummary = {
  id: string;
  versao_id: string;
  versao_numero: number;
  origem: "MANUAL" | "IA";
  dia_ordem: number;
  dia_titulo: string;
  iniciada_em: string;
};

export type ExerciseValues = { carga_kg: string | null; repeticoes: number | null; feito: boolean };
export type SessionExercise = ExerciseValues & {
  schema_version: 1;
  ordem: number;
  exercicio_nome: string;
  revisao: number;
};
export type TrainingSession = TrainingSessionSummary & { schema_version: 1; itens: SessionExercise[] };
export type SessionHistory = {
  schema_version: 1; itens: TrainingSessionSummary[]; pagina: number; limite: number; total: number;
};

const base = (clientId: string) => "/v1/treinos/clientes/" + encodeURIComponent(clientId) + "/sessoes";
const detail = (clientId: string, sessionId: string) => base(clientId) + "/" + encodeURIComponent(sessionId);

export async function listSessions(clientId: string, page: number, signal: AbortSignal): Promise<SessionHistory> {
  const response = await requestApi(base(clientId) + "?pagina=" + page, { signal });
  return response.json() as Promise<SessionHistory>;
}

export async function readSession(clientId: string, sessionId: string, signal: AbortSignal): Promise<TrainingSession> {
  const response = await requestApi(detail(clientId, sessionId), { signal });
  return response.json() as Promise<TrainingSession>;
}

export async function startSession(
  clientId: string, csrf: string, data: { versao_id: string; dia_ordem: number; solicitacao_id: string },
  signal: AbortSignal,
): Promise<TrainingSession> {
  const response = await requestApi(base(clientId), {
    method: "POST", signal, headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
    body: JSON.stringify({ schema_version: 1, ...data }),
  });
  return response.json() as Promise<TrainingSession>;
}

export async function saveExercise(
  clientId: string, sessionId: string, position: number, csrf: string,
  data: ExerciseValues & { revisao: number; solicitacao_id: string }, signal: AbortSignal,
): Promise<SessionExercise> {
  const response = await requestApi(detail(clientId, sessionId) + "/itens/" + position, {
    method: "PUT", signal, headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
    body: JSON.stringify({ schema_version: 1, ...data }),
  });
  return response.json() as Promise<SessionExercise>;
}
