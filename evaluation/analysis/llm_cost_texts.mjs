// A9: the exact texts the platform sends to and receives from the generator model for each query of an
// eval:generate run, so llm_costs.py can count their tokens offline (no cache records token usage).
//   - Classification: QueryClassifierService.classify() runs with a stand-in LLM that records the prompt and
//     answers with the cached classification (evaluation/classifications/, current classifier version), so the
//     regex routing decides exactly as in the platform whether the LLM is called. The output text is the cached
//     result serialized as JSON (the raw completion is not kept: an approximation of a few tokens).
//   - Generation: RagService's system message rebuilt from the run's contexts, the question as the user
//     message, and the stored answer as the output.
// Needs backend/dist (pnpm build). Writes JSONL to stdout:
//   node evaluation/analysis/llm_cost_texts.mjs <generate run dir> > texts.jsonl
import { readFileSync } from 'fs';
import { dirname, join, resolve } from 'path';
import { fileURLToPath } from 'url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const dist = join(root, 'backend/dist/src');
const { QueryClassifierService, CLASSIFIER_VERSION } = await import(join(dist, 'query/query-classifier.service.js'));
const { RagService } = await import(join(dist, 'rag/rag.service.js'));

const run = process.argv[2];
if (!run) {
  console.error('usage: node llm_cost_texts.mjs <generate run dir>');
  process.exit(2);
}
const load = (f) => readFileSync(f, 'utf8').split('\n').filter((l) => l.trim() && !l.startsWith('//')).map((l) => JSON.parse(l));
const config = JSON.parse(readFileSync(join(run, 'config.json'), 'utf8'));
const cache = new Map(
  load(join(root, 'evaluation/classifications', `${config.model?.replace(/[/:]/g, '_') ?? 'qwen_qwen3.8-27b'}.jsonl`))
    .filter((c) => c.classifierVersion === CLASSIFIER_VERSION)
    .map((c) => [c.query, c.result]),
);

for (const a of load(join(run, 'answers.jsonl'))) {
  const calls = [];
  const llm = {
    complete: async (prompt) => {
      const result = cache.get(a.question);
      if (!result) throw new Error(`no cached classification for ${a.queryId}`);
      const output = JSON.stringify(result);
      calls.push({ prompt, output });
      return output;
    },
  };
  await new QueryClassifierService(llm).classify(a.question, { strict: true });
  const system = a.contexts?.length
    ? RagService.prototype.buildSystemMessage.call({}, a.contexts.join('\n\n'), '', a.filterRelaxed ?? false)
    : null;
  process.stdout.write(JSON.stringify({
    queryId: a.queryId,
    classifier: calls[0] ?? null,
    generation: system ? { system, user: a.question, output: a.answer } : null,
  }) + '\n');
}
