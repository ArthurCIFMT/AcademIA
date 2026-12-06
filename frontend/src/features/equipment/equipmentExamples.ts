type EquipmentExample = { nome: string; categoria: string; src: string };

// IDs do seed catalogo-demonstracao-v1, gerados pelo namespace de seed_catalog.py.
export const equipmentExamples: Readonly<Record<string, EquipmentExample | undefined>> = {
  "c53f067e-e818-50b2-bbcd-779e99453bed": {
    "nome": "Esteira ergométrica",
    "categoria": "Cardiorrespiratório",
    "src": "/images/equipamento-esteira.webp"
  },
  "5780fa6a-3c37-5aba-b7d9-7fe47f352c1c": {
    "nome": "Bicicleta ergométrica",
    "categoria": "Cardiorrespiratório",
    "src": "/images/equipamento-bicicleta.webp"
  },
  "58c84fa4-95d5-527a-9732-1c1217632281": {
    "nome": "Elíptico",
    "categoria": "Cardiorrespiratório",
    "src": "/images/equipamento-eliptico.webp"
  },
  "394fdf35-2b49-516c-8e9b-aa46bfecf826": {
    "nome": "Remo ergométrico",
    "categoria": "Cardiorrespiratório",
    "src": "/images/equipamento-remo.webp"
  },
  "426d0dd3-b6c2-514a-982c-d92b889ba001": {
    "nome": "Barra olímpica",
    "categoria": "Pesos livres",
    "src": "/images/equipamento-barra.webp"
  },
  "72499af5-7026-503d-89fc-ba773bf139a6": {
    "nome": "Conjunto de anilhas",
    "categoria": "Pesos livres",
    "src": "/images/equipamento-anilhas.webp"
  },
  "f8722b2a-54fd-550e-add1-a455af7c32ac": {
    "nome": "Colchonete",
    "categoria": "Acessório",
    "src": "/images/equipamento-colchonete.webp"
  },
  "8a9900ca-4fe2-5b7f-bb10-0e0cc04fd373": {
    "nome": "Faixas elásticas",
    "categoria": "Acessório",
    "src": "/images/equipamento-elastico.webp"
  },
  "f65ba15f-5ebb-591d-bea6-565ef686bb5e": {
    "nome": "Conjunto de halteres",
    "categoria": "Pesos livres",
    "src": "/images/equipamento-halteres.webp"
  },
  "ff10dc3a-6742-5232-b92c-c338edebc240": {
    "nome": "Leg press 45 graus",
    "categoria": "Musculação",
    "src": "/images/equipamento-leg-press.webp"
  }
};
