# IA em DevOps — Trabalho agêntico (Slidev)

Conversão editável baseada na apresentação nativa Space, revisão 10, 86 slides (78 de aula + 8 de consulta). Esta branch é uma entrega isolada em subdiretório; não substitui a fonte original.

## Estado

- Fonte: Space `page_f7d3df76d8c881919a93bcbc0c697ad5`, revisão 10.
- Conversão: camadas editáveis Slidev para textos, tabelas, formas e conectores; imagens nativas preservadas em `public/native-assets`.
- Build validado localmente com `npm ci` e `npm run build`.
- DORA: fontes e escopo da versão ROI v.2026.1 documentados em `DORA-SOURCES.md`.

## Rodar

```bash
cd slides/ia-devops-trabalho-agentico
npm ci
npm run dev
```

Abra o endereço local exibido pelo Slidev. Para gerar a distribuição: `npm run build`.

## Limites conhecidos

As fontes Calibri/Arial podem produzir quebras de linha ligeiramente diferentes do PowerPoint. O PDF de referência não foi usado como substituto das camadas editáveis. A apresentação nativa informou ausência de notas e efeitos exportáveis; portanto não há notas/efeitos nativos a reproduzir.

Consulte `MANIFEST.txt`, `resultado-qa.json` e `DORA-SOURCES.md` para cobertura e referências.
