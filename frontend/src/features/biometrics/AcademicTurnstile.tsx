import { useEffect, useRef, useState, type FormEvent } from "react";

import { ApiError, requestApi } from "../../lib/api/auth";
import { Button, StatusMessage } from "../../ui/primitives";
import { useAccessQuery } from "../attendance/useAccessQuery";
import { ManualAccessForm } from "../manual-access/ManualAccessForm";
import { PhotoPicker, supportedPhoto, toBase64 } from "./PhotoInputs";
import { submitTurnstile, type LocalReceipt } from "./turnstileApi";
import "./biometrics.css";

const messages: Record<string, string> = {
  ENTRADA_PERMITIDA: "Entrada registrada.",
  SAIDA_PERMITIDA: "Saída registrada.",
  LOTACAO_ZERO: "Não há pessoas na academia para registrar uma saída.",
  INTERVALO_12_HORAS: "O cliente já entrou nas últimas 12 horas.",
  SEM_MATRICULA_VIGENTE: "O cliente precisa de uma matrícula vigente.",
  CLIENTE_INABILITADO: "A conta ou o perfil do cliente está inativo.",
  LIMITE_DIARIO: "O limite diário de entradas do plano foi atingido.",
  IDENTIFICACAO_FORA_DA_JANELA: "A identificação expirou. Use uma nova captura.",
  CAPTURA_INVALIDA: "Use uma foto com um único rosto visível.",
  FALHA_PROVEDOR: "O CompreFace está indisponível. Você pode tentar outra vez.",
  DESCONHECIDO: "Nenhuma referência ativa corresponde à foto.",
  PONTUACAO_BAIXA: "Similaridade insuficiente para identificar o cliente.",
  AMBIGUO: "Mais de uma referência corresponde à foto.",
};

const time = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "short", timeStyle: "short", timeZone: "America/Sao_Paulo",
});

async function loadOccupancy(signal: AbortSignal) {
  return (await requestApi("/v1/acesso/lotacao", { signal })).json() as Promise<{ total_presentes: number }>;
}

export function AcademicTurnstile({ csrf }: { csrf: string }) {
  const { data } = useAccessQuery(loadOccupancy);
  const [photo, setPhoto] = useState<File>();
  const [receipt, setReceipt] = useState<LocalReceipt>();
  const [confirmedTotal, setConfirmedTotal] = useState<number>();
  const [busy, setBusy] = useState<"entrada" | "saida">();
  const [error, setError] = useState("");
  const pending = useRef<AbortController | null>(null);
  const entryId = useRef<string | null>(null);
  const exitId = useRef<string | null>(null);
  const total = confirmedTotal ?? data?.total_presentes;
  useEffect(() => () => pending.current?.abort(), []);

  function showReceipt(value: LocalReceipt) {
    setReceipt(value);
    setConfirmedTotal(value.total_presentes);
  }

  function choose(file?: File) {
    setReceipt(undefined);
    entryId.current = null;
    setError(file && !supportedPhoto(file) ? "Selecione uma foto JPG ou PNG de até 4 MB." : "");
    setPhoto(file && supportedPhoto(file) ? file : undefined);
  }

  async function operate(direction: "entrada" | "saida", selected?: File) {
    if (pending.current) return;
    const controller = new AbortController();
    pending.current = controller;
    setBusy(direction);
    setError("");
    const operation = direction === "entrada" ? entryId : exitId;
    operation.current ??= crypto.randomUUID();
    try {
      const payload = selected
        ? { evento_id: operation.current, imagem_base64: await toBase64(selected) }
        : { evento_id: operation.current };
      const response = await submitTurnstile(direction === "entrada" ? "entradas" : "saidas",
        payload, csrf, controller.signal);
      const value = await response.json() as LocalReceipt;
      if (!controller.signal.aborted) {
        showReceipt(value);
        operation.current = null;
        if (selected && value.resultado !== "FALHA_PROVEDOR") setPhoto(undefined);
      }
    } catch (failure) {
      if (!controller.signal.aborted) setError(failure instanceof ApiError && failure.status === 422
        ? "A foto não foi aceita. Use JPG ou PNG com até 4096 px por lado."
        : "Não foi possível concluir. Tente novamente com os mesmos dados.");
    } finally {
      pending.current = null;
      if (!controller.signal.aborted) setBusy(undefined);
    }
  }

  function submitEntry(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (photo) void operate("entrada", photo);
  }

  return <section className="directory" aria-labelledby="academic-turnstile-title">
    <h2 id="academic-turnstile-title">Biometria catraca</h2>
    <p>A entrada aprovada pela biometria já registra a passagem.</p>
    <p aria-live="polite">Lotação atual · {total ?? "—"}</p>
    <form className="directory-form" onSubmit={submitEntry}>
      <fieldset className="directory-group" disabled={!!busy}>
        <legend>Foto para a entrada</legend>
        <PhotoPicker photo={photo} onSelect={choose} />
        <Button type="submit" disabled={!photo} pending={busy === "entrada"} pendingLabel="Verificando…">
          Registrar entrada
        </Button>
      </fieldset>
    </form>
    <section className="academic-turnstile-exit" aria-labelledby="academic-turnstile-exit-title">
      <h3 id="academic-turnstile-exit-title">Saída da academia</h3>
      <Button variant="secondary" disabled={!!busy} pending={busy === "saida"}
        onClick={() => void operate("saida")}>Registrar saída</Button>
    </section>
    {error && <StatusMessage state="error" title={error} />}
    {receipt && <StatusMessage state={receipt.passagem_id ? "success" : "conflict"}
      title={messages[receipt.resultado] ?? "A entrada não atendeu às regras de acesso."}>
      {receipt.cliente_nome && <><span>{receipt.cliente_nome}</span><br /></>}
      {receipt.proxima_entrada_em && <span>Nova tentativa a partir de {time.format(new Date(receipt.proxima_entrada_em))}.</span>}
    </StatusMessage>}
    {receipt?.falha_id && <ManualAccessForm key={receipt.falha_id} failureId={receipt.falha_id}
      csrf={csrf} onLocalResult={showReceipt} />}
  </section>;
}
