// B10: annex material taken from the code itself, so the thesis shows the prompts that ran.
// Writes to Tesis/Desarollo/borradores/tablas/ (the chapter \inputs them):
//   anx-prompt-juez.tex       UMBRELA relevance prompt (umbrela.ts) with the job card format
//   anx-prompt-generador.tex  RagService's system message and the note added when the filter is relaxed
//   anx-consultas-prueba.tex  the 100 test queries with id, category, language and text (longtable)
// Needs backend/dist (pnpm build):
//   node evaluation/analysis/annexes.mjs
import { readFileSync, writeFileSync } from 'fs';
import { dirname, join, resolve } from 'path';
import { fileURLToPath } from 'url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const dist = join(root, 'backend/dist/src');
const out = join(root, 'Tesis/Desarollo/borradores/tablas');
const { umbrelaPrompt, jobCard, PROMPT_VERSION } = await import(join(dist, 'eval/relevance/umbrela.js'));
const { RagService } = await import(join(dist, 'rag/rag.service.js'));

// LaTeX-escaped monospace text that keeps the prompt's line breaks and wraps long lines.
const escape = (text) =>
  text
    .replace(/\\/g, '\\textbackslash{}')
    .replace(/([#$%&_{}])/g, '\\$1')
    .replace(/~/g, '\\textasciitilde{}')
    .replace(/\^/g, '\\textasciicircum{}')
    .replace(/</g, '\\textless{}')
    .replace(/>/g, '\\textgreater{}');
const block = (text) =>
  [
    '\\begin{quote}',
    '\\small\\ttfamily\\raggedright',
    text
      .split('\n')
      .map((line) => (line.trim() ? escape(line) : ''))
      .join('\\\\\n')
      .replace(/(\\\\\n){2,}/g, '\\\\[0.6em]\n'),
    '\\end{quote}',
    '',
  ].join('\n');
const header = (what) => `% Generado por evaluation/analysis/annexes.mjs desde ${what}; no editar a mano.\n`;

// Judge: the prompt with placeholders, and the card format with each field's placeholder.
const card = jobCard({
  title: '<title>', company: '<company>', location: '<location>', jobType: '<job type>', isRemote: true,
  minSalary: '<min>', maxSalary: '<max>', skills: ['<skills>'], summary: '<summary>',
  description: '<first 1,500 characters of the description>',
});
writeFileSync(join(out, 'anx-prompt-juez.tex'),
  header(`backend/src/eval/relevance/umbrela.ts (${PROMPT_VERSION})`) +
  block(umbrelaPrompt('<search need>', '<job card>')) +
  'La ficha de la oferta (\\texttt{<job card>}) tiene este formato; los campos sin dato dicen \\texttt{not stated}, y \\texttt{Remote} vale \\texttt{yes} o \\texttt{not stated}:\n' +
  block(card));

// Generator: system message with the context placeholder, and the relaxed-filter variant's extra line.
const system = RagService.prototype.buildSystemMessage.call({}, '<job postings>', '', false);
const relaxed = RagService.prototype.buildSystemMessage.call({}, '<job postings>', '', true);
const note = relaxed.split('\n').find((line) => !system.split('\n').includes(line));
writeFileSync(join(out, 'anx-prompt-generador.tex'),
  header('backend/src/rag/rag.service.ts (buildSystemMessage)') +
  block(system) +
  'Cuando ningún resultado cumple todas las restricciones y el filtro se relaja, el mensaje agrega antes de las ofertas:\n' +
  block(note));

// Test queries.
const lines = readFileSync(join(root, 'evaluation/datasets/queries.v2.draft.jsonl'), 'utf8').split('\n');
const queries = lines.filter((l) => l.trim() && !l.startsWith('//')).map((l) => JSON.parse(l));
const categories = {
  exact: 'Exacta', semantic_vocab_mismatch: 'Vocabulario', constraint: 'Restricción', noisy: 'Ruidosa',
  aggregation: 'Agregación',
};
const rows = queries.map((q) =>
  `    \\texttt{${escape(q.id)}} & ${categories[q.category] ?? escape(q.category)} & ${q.lang} & ${escape(q.text)} \\\\\n    \\hline`);
writeFileSync(join(out, 'anx-consultas-prueba.tex'),
  header('evaluation/datasets/queries.v2.draft.jsonl') +
  [
    '{\\footnotesize',
    '\\begin{longtable}{|l|l|c|p{9.2cm}|}',
    `    \\caption{Las ${queries.length} consultas del conjunto de prueba} \\label{tab:anx-consultas-prueba} \\\\`,
    '    \\hline',
    '    \\textbf{Id} & \\textbf{Categoría} & \\textbf{Idioma} & \\textbf{Consulta} \\\\',
    '    \\hline',
    '    \\endfirsthead',
    '    \\hline',
    '    \\textbf{Id} & \\textbf{Categoría} & \\textbf{Idioma} & \\textbf{Consulta} \\\\',
    '    \\hline',
    '    \\endhead',
    ...rows,
    '\\end{longtable}',
    '}',
    '\\vspace{-1.2em}{\\centering\\fuente{elaboración propia}}',
    '',
  ].join('\n'));
console.log(`${queries.length} queries; prompts written to ${out}`);
