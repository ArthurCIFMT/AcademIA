import { useState, type FormEvent } from "react";

import { ApiError, requestApi } from "../../lib/api/auth";
import { Button, StatusMessage } from "../../ui/primitives";
import { supportedPhoto, toBase64 } from "../biometrics/PhotoInputs";

export function ProfilePhotoEditor({ csrf, onSaved }: { csrf: string; onSaved: () => void }) {
  const [file, setFile] = useState<File>();
  const [busy, setBusy] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");

  async function upload(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file || busy) return;
    const form = event.currentTarget;
    setBusy(true);
    setSaved(false);
    setError("");
    try {
      await requestApi("/v1/meu-perfil/foto", {
        method: "POST",
        cache: "no-store",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
        body: JSON.stringify({ imagem_base64: await toBase64(file) }),
      });
      form.reset();
      setFile(undefined);
      setSaved(true);
      onSaved();
    } catch (reason) {
      setError(reason instanceof ApiError && [413, 422].includes(reason.status)
        ? "Escolha uma foto JPEG ou PNG válida, de até 4 MB."
        : "Não foi possível salvar a foto. Tente novamente.");
    } finally {
      setBusy(false);
    }
  }

  return <section className="profile-card" aria-labelledby="profile-photo-title">
    <h3 id="profile-photo-title">Foto do perfil</h3>
    <p id="profile-photo-help">JPEG ou PNG, até 4 MB. A foto do perfil é separada da biometria da matrícula.</p>
    <form className="profile-photo-form" onSubmit={event => void upload(event)}>
      <label className="ac-field">Selecionar foto de perfil
        <input className="ac-field-control" type="file" accept="image/jpeg,image/png"
          aria-describedby="profile-photo-help" disabled={busy} onChange={event => {
            const selected = event.currentTarget.files?.[0];
            if (!selected) return;
            const valid = supportedPhoto(selected);
            setFile(valid ? selected : undefined);
            setError(valid ? "" : "Escolha uma foto JPEG ou PNG válida, de até 4 MB.");
            setSaved(false);
          }} />
      </label>
      {file && <p className="profile-selected-photo">Foto selecionada · <span>{file.name}</span></p>}
      <Button type="submit" pending={busy} disabled={!file}>Salvar foto</Button>
    </form>
    {saved && <StatusMessage state="success" title="Foto salva." />}
    {error && <StatusMessage state="error" title={error} />}
  </section>;
}
