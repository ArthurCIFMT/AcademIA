import { StatusMessage } from "../../ui/primitives";

export function HealthDataNotice() {
  return <StatusMessage state="conflict" title="Treino gerado com informações de saúde incompletas.">
    A adequação ao seu caso não pôde ser verificada.
  </StatusMessage>;
}
