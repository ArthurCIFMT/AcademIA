import { useEffect, useRef, useState } from "react";

import { ApiError } from "../../lib/api/auth";
import { Button, StatusMessage } from "../../ui/primitives";
import { DirectoryPager } from "../clients/directory-ui";
import { transferAssignment, transferClients, transferInstructors, type Page, type Person, type TransferClient } from "./api";

function PersonPicker<T extends Person>({ type, load, disabled, onSelect }: {
  type: "cliente" | "instrutor";
  load: (term: string, page: number, signal: AbortSignal) => Promise<Page<T>>;
  disabled?: boolean;
  onSelect: (person: T) => void;
}) {
  const [query, setQuery] = useState({ term: "", page: 1 });
  const [items, setItems] = useState<Page<T> | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    void load(query.term, query.page, controller.signal).then(
      result => { if (!controller.signal.aborted) setItems(result); },
      () => { if (!controller.signal.aborted) setFailed(true); },
    );
    return () => controller.abort();
  }, [load, query]);

  function search(term: string, page: number) {
    setItems(null);
    setFailed(false);
    setQuery({ term, page });
  }

  return <>
    <form className="directory-actions directory-search" onSubmit={event => {
      event.preventDefault();
      search(String(new FormData(event.currentTarget).get("busca") ?? "").trim(), 1);
    }}>
      <label className="ac-field">
        Nome do {type}
        <input className="ac-field-control" name="busca" type="search" maxLength={254} disabled={disabled} />
      </label>
      <Button type="submit" variant="secondary" disabled={disabled}>Buscar {type}</Button>
    </form>
    {failed ? <>
      <StatusMessage state="error" title={`Não foi possível carregar a lista de ${type}s.`} />
      <Button variant="secondary" onClick={() => search(query.term, query.page)}>Tentar novamente</Button>
    </> : items ? <>
      {items.itens.length ? (
        <ul className="directory-cards">
          {items.itens.map(person => <li key={person.id}>
            <Button variant="secondary" disabled={disabled} onClick={() => onSelect(person)}>{person.nome}</Button>
          </li>)}
        </ul>
      ) : <StatusMessage state="empty" title={`Nenhum ${type} encontrado.`} />}
      <DirectoryPager label={`Páginas de ${type}s`} page={items} disabled={disabled} changePage={page => search(query.term, page)} />
    </> : <StatusMessage state="loading" title="Carregando resultados…" />}
  </>;
}

export function TransferPanel({ csrf, onTransferred }: { csrf: string; onTransferred: () => void }) {
  const [client, setClient] = useState<TransferClient | null>(null);
  const [instructor, setInstructor] = useState<Person | null>(null);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);

  function reset() {
    setClient(null);
    setInstructor(null);
    setError("");
  }

  async function save() {
    if (!client || !instructor || pending.current) return;
    pending.current = true;
    setBusy(true);
    setError("");
    try {
      await transferAssignment(client, instructor.id, csrf);
      setNotice(`${client.nome} está sob responsabilidade de ${instructor.nome}.`);
      reset();
      onTransferred();
    } catch (failure) {
      if (failure instanceof ApiError && failure.status === 409) {
        reset();
        setError("A designação mudou ou o instrutor ficou indisponível. Selecione novamente.");
      } else {
        setError("Não foi possível transferir o cliente.");
      }
    } finally {
      pending.current = false;
      setBusy(false);
    }
  }

  return <section className="directory-card" aria-labelledby="transfer-title">
    <h3 id="transfer-title">Transferir cliente</h3>
    {notice && <StatusMessage state="success" title={notice} />}
    {error && <StatusMessage state="error" title={error} />}
    {client ? <>
      <p><strong>{client.nome}</strong> · Responsável atual: {client.vigente?.instrutor.nome ?? "Sem instrutor"}</p>
      {instructor ? <>
        <p>Novo responsável: <strong>{instructor.nome}</strong></p>
        <div className="directory-actions">
          <Button pending={busy} onClick={() => void save()}>Confirmar transferência</Button>
          <Button variant="secondary" disabled={busy} onClick={() => setInstructor(null)}>Trocar destino</Button>
        </div>
      </> : <PersonPicker type="instrutor" load={transferInstructors} onSelect={setInstructor} />}
      <Button variant="secondary" disabled={busy} onClick={reset}>Trocar cliente</Button>
    </> : <PersonPicker type="cliente" load={transferClients} onSelect={item => {
      setNotice("");
      setError("");
      setClient(item);
    }} />}
  </section>;
}
