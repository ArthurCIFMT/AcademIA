type EquipmentExample = { nome: string; categoria: string; src: string; illustration?: true };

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
  },
  "7c39e199-7eaf-543a-bdea-a4bd43faee81": {
    "nome": "Banco reto",
    "categoria": "Apoio",
    "src": "/images/equipamento-banco-reto.webp",
    "illustration": true
  },
  "a7e628e2-603f-5df5-9804-7a906e8b0399": {
    "nome": "Banco ajustável",
    "categoria": "Apoio",
    "src": "/images/equipamento-banco-ajustavel.webp",
    "illustration": true
  },
  "7e51311b-d9a0-5f83-962f-c96e60efca52": {
    "nome": "Suporte de agachamento",
    "categoria": "Estrutura",
    "src": "/images/equipamento-rack.webp",
    "illustration": true
  },
  "b63682ea-a732-510b-8d22-d60da88b5fe5": {
    "nome": "Cadeira extensora",
    "categoria": "Musculação",
    "src": "/images/equipamento-extensora.webp",
    "illustration": true
  },
  "d08ac12c-32a2-5695-9571-86d6fcfa7e8b": {
    "nome": "Mesa flexora",
    "categoria": "Musculação",
    "src": "/images/equipamento-flexora.webp",
    "illustration": true
  },
  "4e379b63-ee1f-5772-a1f2-8b821efb1631": {
    "nome": "Estação de polia alta e baixa",
    "categoria": "Musculação",
    "src": "/images/equipamento-polia.webp",
    "illustration": true
  }
};
