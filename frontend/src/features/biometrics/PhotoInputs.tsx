import { useEffect, useRef, type ChangeEvent } from "react";
import { Button } from "../../ui/primitives";

export function supportedPhoto(file: File) {
  return (!file.type || ["image/jpeg", "image/png"].includes(file.type))
    && file.size > 0 && file.size <= 4 * 1024 * 1024;
}

export function toBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const data = typeof reader.result === "string" ? reader.result.split(",", 2)[1] : undefined;
      if (data) resolve(data);
      else reject(new Error("Foto inválida."));
    };
    reader.onerror = () => reject(new Error("Erro ao ler a foto."));
    reader.readAsDataURL(file);
  });
}

export function PhotoPicker({ photo, onSelect }: { photo?: File; onSelect: (file?: File) => void }) {
  const fileInput = useRef<HTMLInputElement>(null);
  const cameraInput = useRef<HTMLInputElement>(null);

  function choose(event: ChangeEvent<HTMLInputElement>) {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = "";
    if (file) onSelect(file);
  }

  return <div className="face-picker">
    <input hidden ref={fileInput} type="file" aria-label="Selecionar foto"
      accept="image/jpeg,image/png" onChange={choose} />
    <input hidden ref={cameraInput} type="file" aria-label="Tirar foto no celular"
      accept="image/*" capture="user" onChange={choose} />
    <div className="directory-actions">
      <Button variant="secondary" onClick={() => fileInput.current?.click()}>Escolher arquivo</Button>
      <Button variant="secondary" onClick={() => cameraInput.current?.click()}>Tirar foto</Button>
      {photo && <Button variant="secondary" onClick={() => onSelect()}>Remover seleção</Button>}
    </div>
    {photo && <SelectedPhoto file={photo} />}
  </div>;
}

function SelectedPhoto({ file }: { file: File }) {
  const preview = useRef<HTMLImageElement>(null);
  useEffect(() => {
    const image = preview.current;
    if (!image || typeof URL.createObjectURL !== "function") return;
    const url = URL.createObjectURL(file);
    image.src = url;
    return () => {
      image.removeAttribute("src");
      URL.revokeObjectURL(url);
    };
  }, [file]);
  return <figure className="face-preview">
    {typeof URL.createObjectURL === "function" && <img ref={preview} alt="Prévia da foto selecionada" />}
    <figcaption role="status">Foto selecionada para envio · {file.name}</figcaption>
  </figure>;
}
