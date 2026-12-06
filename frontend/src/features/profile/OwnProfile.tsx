import { useEffect, useState, type FormEvent } from "react";

import { requestApi } from "../../lib/api/auth";
import { ProfilePhotoEditor } from "./ProfilePhotoEditor";
import { Button, StatusMessage } from "../../ui/primitives";
import "./own-profile.css";

type Profile = {
  email: string;
  endereco: string | null;
  nome_cliente: string | null;
  data_nascimento: string | null;
  telefone: string | null;
  nome_funcionario: string | null;
  cargo: string | null;
  data_admissao: string | null;
  foto_disponivel: boolean;
};

const endpoint = "/v1/meu-perfil";

function dateLabel(value: string) {
  return value.split("-").reverse().join("/");
}

function ProfilePhoto({ name, available }: { name: string; available: boolean }) {
  const [url, setUrl] = useState<string>();
  useEffect(() => {
    const controller = new AbortController();
    let objectUrl: string | undefined;
    if (available && typeof URL.createObjectURL === "function") {
      void requestApi(endpoint + "/foto", { signal: controller.signal, headers: { Accept: "image/jpeg" } })
        .then(response => response.blob())
        .then(image => {
          if (controller.signal.aborted) return;
          objectUrl = URL.createObjectURL(image);
          setUrl(objectUrl);
        }).catch(() => { /* As iniciais permanecem disponíveis. */ });
    }
    return () => {
      controller.abort();
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [available]);
  return available && url
    ? <img className="profile-avatar" width={80} height={80} src={url} alt="Minha foto de perfil" onError={() => setUrl(undefined)} />
    : <span className="profile-avatar profile-initials" aria-hidden="true">{name.trim().split(/\s+/).slice(0, 2).map(part => part.charAt(0)).join("").toLocaleUpperCase("pt-BR")}</span>;
}

export function OwnProfile({ csrf }: { csrf: string }) {
  const [profile, setProfile] = useState<Profile>();
  const [address, setAddress] = useState("");
  const [editingAddress, setEditingAddress] = useState(false);
  const [photoRevision, setPhotoRevision] = useState(0);
  const [loadError, setLoadError] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<"saved" | "error">();

  useEffect(() => {
    const request = new AbortController();
    void requestApi(endpoint, { cache: "no-store", signal: request.signal })
      .then(response => response.json() as Promise<Profile>)
      .then(result => {
        if (request.signal.aborted) return;
        setProfile(result);
      }).catch(() => { if (!request.signal.aborted) setLoadError(true); });
    return () => request.abort();
  }, [attempt]);

  function editAddress() {
    setAddress(profile?.endereco ?? "");
    setNotice(undefined);
    setEditingAddress(true);
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    setBusy(true);
    setNotice(undefined);
    try {
      const response = await requestApi(endpoint + "/endereco", {
        method: "PATCH", cache: "no-store",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
        body: JSON.stringify({ endereco: address.trim() || null }),
      });
      const result = await response.json() as Profile;
      setProfile(result);
      setEditingAddress(false);
      setNotice("saved");
    } catch {
      setNotice("error");
    } finally {
      setBusy(false);
    }
  }

  const name = profile?.nome_cliente || profile?.nome_funcionario;

  return <section className="own-profile" aria-labelledby="profile-title">
    <h2 id="profile-title">Meu perfil</h2>
    {loadError ? <>
      <StatusMessage state="error" title="Não foi possível carregar seu perfil." />
      <Button onClick={() => { setLoadError(false); setAttempt(value => value + 1); }}>Tentar novamente</Button>
    </> : !profile ? <StatusMessage state="loading" title="Carregando perfil…" /> : <>
      <header className="profile-identity">
        <ProfilePhoto key={photoRevision} name={name ?? profile.email} available={profile.foto_disponivel || photoRevision > 0} />
        <div>
          {name && <h3>{name}</h3>}
          <p>{profile.email}</p>
        </div>
      </header>
      <div className="profile-grid">
        <ProfilePhotoEditor csrf={csrf} onSaved={() => setPhotoRevision(revision => revision + 1)} />
        {(profile.data_nascimento || profile.telefone || profile.nome_funcionario) && (
          <section className="profile-card" aria-labelledby="profile-details">
            <h3 id="profile-details">Dados cadastrais</h3>
            <dl>
              {profile.data_nascimento && <div><dt>Data de nascimento</dt><dd>{dateLabel(profile.data_nascimento)}</dd></div>}
              {profile.telefone && <div><dt>Telefone</dt><dd>{profile.telefone}</dd></div>}
              {profile.nome_funcionario && profile.nome_funcionario !== name && (
                <div><dt>Nome no cadastro de funcionário</dt><dd>{profile.nome_funcionario}</dd></div>
              )}
              {profile.cargo && <div><dt>Cargo</dt><dd>{profile.cargo}</dd></div>}
              {profile.data_admissao && <div><dt>Data de admissão</dt><dd>{dateLabel(profile.data_admissao)}</dd></div>}
            </dl>
          </section>
        )}
        <section className="profile-card" aria-labelledby="profile-address">
          <h3 id="profile-address">Endereço</h3>
          {editingAddress ? (
            <form className="profile-address-form" onSubmit={event => void save(event)}>
              <label className="ac-field">Endereço (opcional)
                <textarea className="ac-field-control" autoComplete="street-address" rows={3} maxLength={300}
                  value={address} disabled={busy} onChange={event => { setAddress(event.target.value); setNotice(undefined); }} />
              </label>
              <div className="profile-address-actions">
                <Button type="submit" pending={busy}>Salvar endereço</Button>
                <Button variant="secondary" disabled={busy} onClick={() => {
                  setEditingAddress(false);
                  setNotice(undefined);
                }}>Cancelar</Button>
              </div>
            </form>
          ) : <>
            <p className="profile-address-value">{profile.endereco ?? "Nenhum endereço cadastrado."}</p>
            <Button variant="secondary" className="profile-action" onClick={editAddress}>
              {profile.endereco ? "Alterar endereço" : "Adicionar endereço"}
            </Button>
          </>}
          {notice === "saved" && <StatusMessage state="success" title="Endereço salvo." />}
          {notice === "error" && <StatusMessage state="error" title="Não foi possível salvar o endereço. Tente novamente." />}
        </section>
      </div>
    </>}
  </section>;
}
